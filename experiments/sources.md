# Experiment sources and verification

Development repository: [AIAA3201_project](https://github.com/qingyangli310/AIAA3201_project).

| Report | Original branch and commit | Evidence |
| --- | --- | --- |
| Table 1, Middlebury | `feat/static-depth`, [d2c1b53](https://github.com/qingyangli310/AIAA3201_project/tree/d2c1b53ffe89e851f782e6a6da6147a29266c1d1/results/middlebury) | `results/middlebury/{stereo_bm,stereo_bm_f2,stereo,stereoSGBM_B}/metrics_all.csv`, copied under `middlebury/source/`. |
| Table 2, NYU | UniDepthV2 code revision `8d8cfe4`; original CPU test archive `nyu_test654_cpu_r3_v1`. The 795-image development run is from `feat/static-depth`, [d2c1b53](https://github.com/qingyangli310/AIAA3201_project/tree/d2c1b53ffe89e851f782e6a6da6147a29266c1d1/results/nyu). | [Original 654-image CPU test record](nyu/source/nyu_test654_cpu_r3_v1/README.md), including `metrics.csv`, `summary.json`, and `run.json`. The 795-image development record is under [`nyu/source/`](nyu/source/). |
| Table 3, Sintel | `part3`, [141524d](https://github.com/qingyangli310/AIAA3201_project/tree/141524d1d8bf527ab849275ff5e88f561a8329eb/docs/experiments/sintel_hplus) | [Final four-method JSON](sintel/same_layer/results/same_layer_warp_sintel23.json). |
| Table 4, course video | `feat/video-depth`, [5308922](https://github.com/qingyangli310/AIAA3201_project/tree/5308922792f0143d0814ad108a11d1d8aefd496b) for course baselines. `part3`, [141524d](https://github.com/qingyangli310/AIAA3201_project/tree/141524d1d8bf527ab849275ff5e88f561a8329eb) for fusion code. | The final three-variant diagnostic and its run commit remain unlocated. The [follow-up release](https://github.com/qingyangli310/AIAA3201_project/releases/tag/project3-spring-followup-2026-12-07) tags `d4ad130a2b121c26ef69fb14aac50e11aa7ca519` and contains an earlier qualitative comparison. |

Both original Release ZIPs were inspected, including the nested `depth_results.zip`, which contains two presentation videos. The follow-up preview JSON is explicitly qualitative and its runner produces ordinary fusion and a boundary gate. The course-video diagnostic record and cached prediction and flow arrays were outside those releases. The NYU test record was recovered separately from the original workspace archive.

## NYU test verification and rerun

The recovered [CPU test record](nyu/source/nyu_test654_cpu_r3_v1/README.md) reproduces the report's averages from the original CSV. Its 654 IDs match the official test split in order. Use the [CPU rerun instructions](nyu/README.md#cpu-rerun) for a new run, with a fresh output directory and its own manifest and metrics. Keep the full prediction arrays outside Git.

## Course-video rerun inputs

Use the original 70-frame clip, the exact Depth Pro 2 checkout and H+ checkpoint, and CUDA with BF16 support for H+ inference. Use matching PyTorch and torchvision with RAFT-Small weights in the project environment. Set `DP2_PYTHON`, `DP2_REPO` and `COURSE_CLIP` to the original environment, checkout and clip. Use a fresh output directory.

```bash
out=outputs/course_hplus_rerun
mkdir -p "$out/frames"
ffmpeg -i "$COURSE_CLIP" -start_number 0 "$out/frames/%06d.png"
"$DP2_PYTHON" scripts/internal/video/run_depth_pro_2.py --repo "$DP2_REPO" \
  --video "$COURSE_CLIP" --output-dir "$out/original" --model depthpro2-h \
  --window 50 --overlap 0 --precision bf16 --expected-frames 70
python scripts/internal/video/compute_raft_small_flows.py --frames "$out/frames" \
  --output-dir "$out/raft" --width 960 --height 540 --max-frames 70 --device cuda
python scripts/internal/sintel/run_bidirectional_fusion.py --frames "$out/frames" \
  --depths "$out/original/inverse_depths_metric.npz" --flow-pairs "$out/raft/flows.npz" \
  --output "$out/boundary_gate.npy" --max-frames 70 --alpha 0.45 \
  --motion-scale-pixels 80 --boundary-protection
python scripts/internal/sintel/run_bidirectional_fusion.py --frames "$out/frames" \
  --depths "$out/original/inverse_depths_metric.npz" --flow-pairs "$out/raft/flows.npz" \
  --output "$out/same_layer.npy" --max-frames 70 --alpha 0.45 \
  --motion-scale-pixels 80 --same-layer-warp
```

These commands regenerate candidate inputs for diagnostics. To regenerate the final table, recover the final run configuration and scorer, verify their frame IDs, flow resolution, validity mask and aggregation, then evaluate the three arrays under that protocol. The checked-in generic video evaluator uses a 1–99 percentile proximity range. Its scores alone cannot replace the final Table 4 record.

## Validation status

All 49 unit tests passed in the submission checkout. Real-data probes reached the five commands' implementations. Middlebury lacked `data/middlebury/trainingQ`. NYU lacked its dataset and split files. Both course-video modes lacked the upstream checkouts and checkpoints. Sintel fusion lacked H+ predictions and paired cached RAFT flow. Sintel evaluation lacked the ground-truth depth tree, lossless clips, model predictions and boundary evaluator checkout. Real-cache regression requires the exact RGB, inverse-depth and flow arrays used by the reference run.
