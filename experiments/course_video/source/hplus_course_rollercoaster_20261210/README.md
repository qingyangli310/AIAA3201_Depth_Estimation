# Table 4 — final H+ diagnostic on the course video

The [original course-server run record](hplus_course_rollercoaster_results.json)
contains the aggregate and all 69 per-transition diagnostics for the 70-frame
course rollercoaster clip. This run was completed on 10 December 2026. The
record retains the original values and software metadata with local server
paths expressed relative to the run directory.

| Variant | Temporal change (↓) | Edge strength retained |
| --- | ---: | ---: |
| Original H+ | 0.9323% | 100.00% |
| H+ with boundary gate | 0.8400% | 99.51% |
| H+ with same-layer sampling | 0.8311% | 99.68% |

Relative to original H+, motion-aligned change decreases by 9.90% for the
boundary gate and 10.86% for same-layer sampling. The 10.86% and 99.68%
values are the rounded figures used in the report abstract. The course clip
has no ground-truth depth.

## Scoring protocol

- Use the official 960 × 540, 24 fps clip and all 70 available frames.
- Downsample RGB frames and inverse-depth maps to 480 × 270 by area
  resampling for the temporal diagnostic. Estimating Farnebäck flow in both
  directions uses grayscale RGB frames and parameters `0.5, 4, 21, 4, 5, 1.2, 0`
  in OpenCV argument order. The RAFT-Small fields are used in fusion.
- Use the same mask for all three variants. Keep warped points inside the
  one-pixel interpolation border, with no more than one pixel of forward–backward
  flow error and no more than 20 levels of 8-bit luma difference.
- For each transition and variant, compute the mean absolute difference between
  the current inverse depth and the bilinearly aligned next inverse depth.
  Express the difference as a percentage of the original H+ inverse-depth
  2nd-to-98th percentile span. Compute the span on finite positive baseline
  samples from every frame at spatial stride two. Average the 69 transition
  scores with equal weights.
- Compute Sobel magnitude at the native 960 × 540 resolution. In each frame,
  select the pixels at or above the 90th percentile of original H+ Sobel
  magnitude. Report the ratio of mean gradient strengths on that common mask
  relative to original H+, averaged equally across frames.

Use the [Table 4 evaluator](../../../../scripts/internal/video/evaluate_course_hplus.py)
with cached predictions, or follow the [reproduction commands](../../../sources.md#course-video-rerun-inputs).

## Run configuration and provenance

Original H+ was inferred in buffered BF16 mode with a 50-frame window and zero
overlap, on an RTX A6000 with Python 3.14.6 and PyTorch 2.9.1+cu126.
Torchvision 0.24.1+cu126 provided RAFT-Small `C_T_V2` FP32 bidirectional flow
at 960 × 540. Both fusion variants used the same H+ predictions and RAFT fields,
radius 1, `alpha=0.45` and an 80-pixel motion scale. The gate used the existing
boundary protection. The same-layer variant used matching and edge ratios of
1.15 and a minimum bilinear weight of 0.25. The JSON records the complete
runtime and fusion settings.

The same-layer sampler in the archived runner matches the sampler in the
[development revision `141524d`](https://github.com/qingyangli310/AIAA3201_project/tree/141524d1d8bf527ab849275ff5e88f561a8329eb/docs/experiments/sintel_hplus/code/implementation)
byte for byte. The archived SHA-256 fingerprints below identify the actual
scripts used by the run, including the original scoring and rendering script.
The server inference record has no Git SHA for the Apple source checkout, so
the checkpoint checksums identify the recorded model weights.

```text
7268cbecd9806a1e90a416de50dc02e50b4ae01428d5971837cf679dd0c87cb8  davis_rollercoaster.mp4
ae39cfb7b08539f84db4a1e550761716adffb570d5c9ac3aa43a84a818340a2a  depthpro2-h-eivtm5w7m5.pt
37fd480f30883879bfed412716fc26e6f5fdd1dbc22fe7a3e37fa659a0a817c4  depthpro2-fov-ew55zg4kq7.pt
4dccdcf2e198fa0c2cf3ba1e5cbfd38bfe91b63070e95522caa48c77e9aca13b  run_depth_pro_2.py
6f2ac426c2156399b4dad35dccb625e6529cf5684d8f8670ee6423d0f7904a87  compute_raft_small_flows.py
ea1e89bacaf901b5df04497615afb2b33e991dbba96850bb2ed1e54fa563c106  run_bidirectional_fusion.py
dff90d441aff7a70d363c192c78a88e3c68909e1728367dd0e8f999a7b155055  edge_aware_warp.py
925b751a0b334f90db22820e5566e103d03c07558fb25a8e85954322d1d7b507  advanced_temporal_fusion.py
87071341eb48d81b4cbbc292c8d3ccbd84b08be5f135aa9b7d3be7567bf783e4  render_hplus_course_three.py
```

Full predictions and optical-flow arrays are archived on the course server.
