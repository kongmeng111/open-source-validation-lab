"""Generate a deterministic public-domain fixture and export it using PNNX."""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import onnx
from onnx import TensorProto, helper, numpy_helper


def main():
    p = argparse.ArgumentParser()
    p.add_argument("bundle", type=Path)
    args = p.parse_args()
    out = args.bundle.resolve()
    out.mkdir(parents=True, exist_ok=False)
    rng = np.random.default_rng(20261208)
    w = rng.uniform(-0.5, 0.5, (4, 3, 1, 1)).astype(np.float32)
    b = np.array([-1, -0.1, 0.25, 1], dtype=np.float32)
    images = [
        rng.integers(0, 256, (8, 8, 3), dtype=np.uint8),
        np.broadcast_to(np.arange(8, dtype=np.uint8)[None, :, None] * np.array([20, 12, 32], dtype=np.uint8), (8, 8, 3)).copy(),
        np.zeros((8, 8, 3), dtype=np.uint8),
    ]
    nodes = [
        helper.make_node("Conv", ["image", "weights", "bias"], ["pre"], kernel_shape=[1, 1]),
        helper.make_node("Relu", ["pre"], ["features"]),
    ]
    graph = helper.make_graph(nodes, "synthetic-conv-relu", [
        helper.make_tensor_value_info("image", TensorProto.FLOAT, [1, 3, 8, 8])
    ], [
        helper.make_tensor_value_info("features", TensorProto.FLOAT, [1, 4, 8, 8])
    ], [numpy_helper.from_array(w, "weights"), numpy_helper.from_array(b, "bias")])
    model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 13)], ir_version=8)
    onnx.checker.check_model(model)
    onnx.save(model, out / "fixture.onnx")
    for i, img in enumerate(images):
        x = img.transpose(2, 0, 1).astype(np.float32) / np.float32(255.0)
        expected = np.maximum(0, np.einsum("oc,chw->ohw", w[:, :, 0, 0], x) + b[:, None, None])
        np.save(out / f"image_{i}.npy", img, allow_pickle=False)
        np.save(out / f"expected_{i}.npy", expected, allow_pickle=False)
    # The wheel CLI shim imports torch even for ONNX. Invoke the bundled native
    # executable so this fixture can run without PyTorch/CUDA.
    binary = "pnnx.exe" if sys.platform == "win32" else "pnnx"
    exe = Path(importlib.metadata.distribution("pnnx").locate_file(f"pnnx/{binary}")).resolve()
    if not exe.is_file():
        raise RuntimeError(f"Native PNNX binary missing: {exe}")
    subprocess.run([str(exe), "fixture.onnx", "inputshape=[1,3,8,8]", "fp16=0"], check=True, cwd=out)
    param = out / "fixture.ncnn.param"
    # Derive graph endpoints rather than assuming PNNX blob naming is stable.
    lines = [line.split() for line in param.read_text(encoding="utf-8").splitlines()[2:]]
    endpoints = [row[4] for row in lines if row[0] == "Input" and row[2:4] == ["0", "1"]]
    produced = [b for row in lines for b in row[4 + int(row[2]):4 + int(row[2]) + int(row[3])]]
    consumed = {b for row in lines for b in row[4:4 + int(row[2])]}
    leaves = [b for b in produced if b not in consumed]
    if len(endpoints) != 1 or len(leaves) != 1 or endpoints == leaves:
        raise RuntimeError(f"Expected one input and one output, found {endpoints!r} -> {leaves!r}")
    names = [param.name, "fixture.ncnn.bin"] + [
        f"{kind}_{i}.npy" for i in range(len(images)) for kind in ("image", "expected")
    ]
    manifest = {
        "version": 1, "input": endpoints[0], "output": leaves[0],
        "cases": len(images), "export_versions": {
            lib: importlib.metadata.version(lib) for lib in ("numpy", "onnx", "pnnx")
        }, "sha256": {name: hashlib.sha256((out / name).read_bytes()).hexdigest() for name in names}
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Exported {out}; copy manifest.json and its listed files to the target.")


if __name__ == "__main__":
    main()
