# Experiment sources and verification

Development repository: [AIAA3201_project](https://github.com/qingyangli310/AIAA3201_project).

| Report | Original branch and commit | Evidence |
| --- | --- | --- |
| Table 1, Middlebury | `feat/static-depth`, [d2c1b53](https://github.com/qingyangli310/AIAA3201_project/tree/d2c1b53ffe89e851f782e6a6da6147a29266c1d1/results/middlebury) | `results/middlebury/{stereo_bm,stereo_bm_f2,stereo,stereoSGBM_B}/metrics_all.csv`, copied under `middlebury/source/`. |
| Table 2, NYU | UniDepthV2 code revision `8d8cfe4`; original CPU test archive `nyu_test654_cpu_r3_v1`. The 795-image development run is from `feat/static-depth`, [d2c1b53](https://github.com/qingyangli310/AIAA3201_project/tree/d2c1b53ffe89e851f782e6a6da6147a29266c1d1/results/nyu). | [Original 654-image CPU test record](nyu/source/nyu_test654_cpu_r3_v1/README.md), including `metrics.csv`, `summary.json`, and `run.json`. The 795-image development record is under [`nyu/source/`](nyu/source/). |
| Table 3, Sintel | `part3`, [141524d](https://github.com/qingyangli310/AIAA3201_project/tree/141524d1d8bf527ab849275ff5e88f561a8329eb/docs/experiments/sintel_hplus) | [Final four-method JSON](sintel/same_layer/results/same_layer_warp_sintel23.json). |
| Table 4, course video | `feat/video-depth`, [5308922](https://github.com/qingyangli310/AIAA3201_project/tree/5308922792f0143d0814ad108a11d1d8aefd496b) for course baselines. The final H+ run uses the sampler from `part3`, [141524d](https://github.com/qingyangli310/AIAA3201_project/tree/141524d1d8bf527ab849275ff5e88f561a8329eb). See the linked record for the archived script hashes and model provenance. | [Original three-variant course-server diagnostic, 10 December 2026](course_video/source/hplus_course_rollercoaster_20261210/README.md). |

The historical release contains `depth_results.zip` with two presentation videos. The final Table 4 diagnostic was recovered from the later course-server run. The raw prediction and flow arrays remain in the course-server archive. The NYU test record was recovered from the original workspace archive.

## NYU test verification and rerun

The recovered [CPU test record](nyu/source/nyu_test654_cpu_r3_v1/README.md) reproduces the report's averages from the original CSV. Its 654 IDs match the official test split in order. Use the [CPU rerun instructions](nyu/README.md#cpu-rerun) for a new run, with a fresh output directory and its own manifest and metrics. Keep the full prediction arrays outside Git.

## Course-video rerun inputs

Use the original 70-frame clip, the exact Depth Pro 2 checkout and H+ checkpoint, and CUDA with BF16 support for H+ inference. Use matching PyTorch and torchvision with RAFT-Small weights in the project environment. Set `DP2_PYTHON`, `DP2_REPO` and `COURSE_CLIP` to the original environment, checkout and clip. Use a fresh output directory.

```bash
out=outputs/course_hplus_rerun
python scripts/internal/video/extract_video_frames.py --video "$COURSE_CLIP" \
  --output-dir "$out/frames" --max-frames 70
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
python scripts/internal/video/evaluate_course_hplus.py --video "$COURSE_CLIP" \
  --original "$out/original/inverse_depths_metric.npz" \
  --boundary-gate "$out/boundary_gate.npy" --same-layer "$out/same_layer.npy" \
  --output "$out/table4_diagnostics.json"
```

The Table 4 script uses Farnebäck at 480 × 270, a shared valid mask, and the original H+ 2nd-to-98th percentile span. It averages all 69 temporal scores equally and uses the baseline's strongest 10% of Sobel gradients for edge strength. Use this entry point to compare reruns with the archived table and record software versions with any new run.

## Validation status

All 49 unit tests passed in the submission checkout. Real-data probes reached the five commands' implementations. Middlebury lacked `data/middlebury/trainingQ`. NYU lacked its dataset and split files. Both course-video modes lacked the upstream checkouts and checkpoints. Sintel fusion lacked H+ predictions and paired cached RAFT flow. Sintel evaluation lacked the ground-truth depth tree, lossless clips, model predictions and boundary evaluator checkout. Real-cache regression requires the exact RGB, inverse-depth and flow arrays used by the reference run.
