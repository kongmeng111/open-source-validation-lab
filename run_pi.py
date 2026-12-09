"""Check CPU parity before timing ncnn phases. No hardware claims are inferred."""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import statistics
from time import perf_counter_ns

import ncnn
import numpy as np


def timings(samples):
    return {"median_ms": round(statistics.median(samples) / 1e6, 6),
            "p95_ms": round(float(np.percentile(samples, 95)) / 1e6, 6)}


def execute(net, bundle, i, manifest):
    t0 = perf_counter_ns()
    img = np.load(bundle / f"image_{i}.npy", allow_pickle=False)
    t1 = perf_counter_ns()
    data = np.ascontiguousarray(img.transpose(2, 0, 1), dtype=np.float32) / np.float32(255.0)
    mat = ncnn.Mat(data).clone()
    t2 = perf_counter_ns()
    ex = net.create_extractor()
    if ex.input(manifest["input"], mat) != 0:
        raise RuntimeError("ncnn input failed")
    code, result = ex.extract(manifest["output"])
    if code != 0:
        raise RuntimeError(f"ncnn extract failed: {code}")
    t3 = perf_counter_ns()
    y = np.array(result, copy=True)
    # Example post-processing whose cost is reported separately.
    top_channel = int(y.mean(axis=(1, 2)).argmax())
    t4 = perf_counter_ns()
    return y, top_channel, [t1-t0, t2-t1, t3-t2, t4-t3, t4-t0]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("bundle", type=Path)
    p.add_argument("--threads", type=int, default=1)
    p.add_argument("--warmup", type=int, default=20)
    p.add_argument("--runs", type=int, default=100)
    args = p.parse_args()
    if min(args.threads, args.warmup, args.runs) < 1:
        p.error("threads, warmup and runs must all be positive")
    manifest = json.loads((args.bundle / "manifest.json").read_text(encoding="utf-8"))
    for name, expected in manifest["sha256"].items():
        if Path(name).name != name or hashlib.sha256((args.bundle / name).read_bytes()).hexdigest() != expected:
            raise RuntimeError(f"Bundle integrity check failed: {name}")
    net = ncnn.Net()
    net.opt.use_vulkan_compute = False
    net.opt.num_threads = args.threads
    net.opt.use_fp16_packed = False
    net.opt.use_fp16_storage = False
    net.opt.use_fp16_arithmetic = False
    if net.load_param(str(args.bundle / "fixture.ncnn.param")) != 0:
        raise RuntimeError("ncnn parameter load failed")
    if net.load_model(str(args.bundle / "fixture.ncnn.bin")) != 0:
        raise RuntimeError("ncnn weights load failed")
    parity = []
    for i in range(manifest["cases"]):
        y, label, _ = execute(net, args.bundle, i, manifest)
        expected = np.load(args.bundle / f"expected_{i}.npy", allow_pickle=False)
        np.testing.assert_allclose(y, expected, rtol=1e-5, atol=1e-6)
        parity.append({"case": i, "max_abs_error": float(np.max(np.abs(y-expected))), "top_channel": label})
    for i in range(args.warmup):
        execute(net, args.bundle, i % manifest["cases"], manifest)
    samples = [execute(net, args.bundle, i % manifest["cases"], manifest)[2] for i in range(args.runs)]
    phases = ["read_npy", "preprocess_to_mat", "extractor_and_cpu_inference", "postprocess", "end_to_end"]
    print(json.dumps({
        "platform": platform.platform(), "machine": platform.machine(),
        "runtime_versions": {lib: importlib.metadata.version(lib) for lib in ("numpy", "ncnn")},
        "export_versions": manifest["export_versions"], "threads": args.threads,
        "warmup": args.warmup, "runs": args.runs, "parity": parity,
        "timings": {k: timings([s[j] for s in samples]) for j, k in enumerate(phases)},
    }, indent=2))


if __name__ == "__main__":
    main()
