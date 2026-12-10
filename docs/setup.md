# Setup

## Core utilities

The reusable package targets Python 3.10 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
```

This installs NumPy, OpenCV, PyYAML, and the test tooling used by the local
package. PyTorch is optional because the correct CUDA build is machine-specific.

For the NYU Depth V2 utilities, install the static-depth extras as well:

```bash
python -m pip install -e '.[dev,static]'
```

## External model repositories

Clone official implementations beneath the ignored `external/` directory and
follow their environment instructions. Record the exact upstream commit in the
experiment metadata.

```bash
mkdir -p external
git clone https://github.com/DepthAnything/Depth-Anything-V2.git \
  external/Depth-Anything-V2
git clone https://github.com/DepthAnything/Video-Depth-Anything.git \
  external/Video-Depth-Anything
```

Depth Pro 2 and UniDepth are treated the same way. Do not commit external
repositories, model weights, access tokens, or machine-specific environments.

## Local directories

```text
data/         decoded frames and benchmark datasets
checkpoints/  downloaded model weights and Torch caches
external/     official upstream repositories
outputs/      predictions, logs, figures, and videos
```

The repository keeps a README in each tracked directory while ignoring its
generated contents.

## CUDA environment

The recorded CUDA package versions are in `environments/cuda.txt`. They are an
experiment record rather than a portable lock file. Install a PyTorch build
compatible with the local driver first, then install this package without
replacing that build.

## Public commands

Use the five top-level commands in `scripts/` for normal operation. Files under
`scripts/internal/static/` and `scripts/internal/sintel/`, together with the remaining detailed
video utilities, are implementation or historical reproduction entry points.
