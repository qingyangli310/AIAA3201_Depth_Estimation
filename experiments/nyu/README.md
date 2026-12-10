# NYU Depth V2

The public entry point is `scripts/run_nyu.py`. The model receives RGB only.
The test ground truth is used for final evaluation. The course evaluator uses
the fixed crop and metric-depth range in the [evaluation protocol](../../docs/evaluation_protocol.md).

## Table 2 evidence

The [original CPU test record](source/nyu_test654_cpu_r3_v1/README.md) contains
metrics for all 654 official test images, the summary, and the ordered image
manifest. The report values are AbsRel 0.1169, RMSE 0.4017 m and δ1 0.8900.

## CPU rerun

Prepare `data/nyu/nyu_depth_v2_labeled.mat` and `data/nyu/splits.mat`, install
the project's `static` extras, and install UniDepth at the source revision
listed in the original record in the same CPU Python environment. Put the
downloaded UniDepthV2 ViT-S `config.json` and `model.safetensors` in
`checkpoints/unidepth-v2-vits14/`. The CPU config specifies the model,
resolution level, data split and output directory for reproduction.

```bash
python scripts/run_nyu.py --config configs/nyu_unidepth_cpu.yaml --check-data
python scripts/run_nyu.py --config configs/nyu_unidepth_cpu.yaml --output outputs/nyu_test654_cpu_rerun
```

Save reruns in a fresh output directory and record their model, environment,
input checksums and ordered IDs. Treat any CUDA run as a separate result. If a
new run is chosen for Table 2 and its values differ, update the report, README
and evidence index together. See the [source index](../sources.md) for the
795-image development record.

