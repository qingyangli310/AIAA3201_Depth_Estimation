# Table 2 — original NYU Depth V2 CPU test run

The `nyu_test654_cpu_r3_v1` archive supplied the report's NYU test row. The
mean AbsRel is **0.1169**, RMSE is **0.4017 m**, and δ1 is **0.8900** over
all 654 images in the official test split. The files were recovered from the
original run's workspace archive.

- [`metrics.csv`](metrics.csv) contains the per-image metrics in official split order.
- [`summary.json`](summary.json) contains the original unrounded run averages.
- [`run.json`](run.json) contains the ordered, zero-based image IDs, model
  revision, package versions, precision, input sizes, and evaluation protocol.
  The `model_source` path is shown relative to the original workspace.

We checked that the CSV IDs and manifest IDs match `testNdxs - 1` in the
official `splits.mat` in order. The CSV averages reproduce the values in the
summary. Test metrics use the course crop `[45:471, 41:601]` at 480 × 640,
finite ground-truth depth strictly between 0.001 and 10 m, prediction clipping
to that interval, and equal image weights. The run used RGB only and applied
no scale alignment.

## Model and recorded environment

The run used UniDepthV2 ViT-S (`lpiccinelli/unidepth-v2-vits14`) with
[UniDepth source revision `8d8cfe4`](https://github.com/lpiccinelli-eth/UniDepth/tree/8d8cfe4c7ee15297099983607febf0d4f32eb3d6)
and resolution level 3. The recorded environment used Python 3.14.7,
PyTorch 2.14.1+cpu, torchvision 0.29.1, NumPy 2.5.3, h5py 3.16.0 and
huggingface-hub 2.4.0. The encoder input was 490 × 658 in float32.

SHA-256 checksums for the recovered results and local reference inputs:

```text
0c961ec56cffd91833f1c622eba30090e6ad297f826eac5015ed97f1cdfa82d0  metrics.csv
fbd391efd8839cb30abaefc7b98c58af98252b84a65c3f06ed4fbee856d9d069  summary.json
6e081404491a8bfba2f066beaa9713ef6046f9007aa5f799f2a350506a580cee  splits.mat
ecc1f898690debe387d10329cca5d9d66a0a447ce83c3a2a7ae3673c7ce43cfe  config.json (checkpoint directory)
93705cb3295dd7476b44911b8a55f5215bf74e8d5eccd27cecdb1b338270a648  model.safetensors
```

The checkpoint checksums were computed from the archived local files during
recovery. See the [NYU experiment guide](../../README.md) for the separate CPU
rerun command.
