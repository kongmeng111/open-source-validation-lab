# Windows PNNX export → Raspberry Pi ncnn CPU parity

A self-contained Conv-ReLU model generated for this example. It uses three
synthetic RGB arrays (seeded random, gradient, black), an ONNX model, and
independently calculated NumPy reference tensors. No downloaded model, private
inputs or trained weights are required. This tests numerical transport, not
accuracy or realistic throughput.

This repository publishes an independent example and a [verification summary for all ten projects](STATUS.md). It is not affiliated with those upstream projects and does not claim upstream acceptance.

Unzip `sample-bundle.zip` here to obtain the optional Linux-generated control directory. Windows export and Raspberry Pi execution have not been tested on those platforms.

## Export on Windows (PowerShell, x64 and Python 3.12)

Run from this directory, with no prior `bundle` directory:

```powershell
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install numpy==2.5.5 onnx==1.23.2
& .\.venv\Scripts\python.exe -m pip install --no-deps pnnx==20261020
& .\.venv\Scripts\python.exe .\export_fixture.py .\bundle
```

The exporter invokes the wheel's native binary (not its PyTorch-importing
Python shim); equivalent native PNNX CLI run from the bundle directory is:
`pnnx fixture.onnx inputshape=[1,3,8,8] fp16=0`. The script validates the
ONNX graph and discovers ncnn graph endpoint names from its generated param.
Copy `manifest.json` and only the files listed in its `sha256` map, or use
the included `sample-bundle/` as the already-exported Linux control. The
sample bundle's binary is original toy model **weights**, not an executable.

## Run on Raspberry Pi (Python 3.12)

Copy `run_pi.py` and your exported bundle to the Pi. From that directory:

```sh
uname -m
ldd --version | head -1
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.5.5 ncnn==1.0.20261020
python run_pi.py ./bundle --threads 1 --warmup 20 --runs 100 > pi-1t.json
python run_pi.py ./bundle --threads 4 --warmup 20 --runs 100 > pi-4t.json
```

No matching wheel? Use a Python/OS ABI supported by both packages or build
ncnn's Python bindings using the official instructions before reporting a
result. The pinned ncnn version advertises CPython 3.12 AArch64 and armv7l
wheels; availability of compatible dependencies on older Pi OS or 32-bit
systems is not established by that alone. Avoid mixing 32-bit and 64-bit
builds in a performance comparison.

The script checks file integrity and all three float32 outputs before timing
inference. Any parity or load error exits without timing claims. Vulkan and
FP16 are disabled. The timings are warm-cache NumPy array loading,
transposition/normalization and Mat construction, extractor creation and
network inference, then output copying and example post-processing. Initial
model loading and first-call warm-up are deliberately outside the timed loop.
Use an actual camera-image workflow for codec or end-to-end application
benchmarking; these `.npy` timings do not measure image decoding.

## Evidence and scope

- `linux-x86_64-smoke.json` records a Linux x86_64 CPU run with 20 warmups and
  100 timed runs, one thread. All three cases passed at rtol=1e-5, atol=1e-6;
  maximum observed absolute error was 1.1920929e-7.
- Windows export and Raspberry Pi execution have **not** been run for this
  example. A 3B result should record Pi model, OS, CPU architecture, ncnn
  build, thread count, thermal/throttling state, and the JSON output.
- Upstream: [ncnn conversion guide](https://github.com/Tencent/ncnn/wiki/use-ncnn-with-pytorch-or-onnx),
  [PNNX](https://github.com/pnnx/pnnx), and
  [ncnn contribution guide](https://github.com/Tencent/ncnn/wiki/how-to-be-a-contributor.zh).
  This is an independent reproducible example, not an upstream patch.
