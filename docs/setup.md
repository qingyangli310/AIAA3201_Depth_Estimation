# Setup

The project uses pretrained models for inference and **training-free**
refinement of saved predictions. It requires no additional training or
fine-tuning. Run these Bash examples from the project root. Prepare the data
using [Datasets](datasets.md) and download the weights using
[Pretrained checkpoints](../checkpoints/README.md). Use fresh output
directories and keep data, weights and generated predictions outside Git.

## Recorded experiment environments

Sizes below are width × height. A named input-size setting does not imply a
square encoder tensor. CUDA versions in the table identify the PyTorch
wheel build. The matching host driver and system toolkit versions were not
recorded consistently.

| Experiment | Recorded hardware and software | Inference and input |
| --- | --- | --- |
| Depth Anything V2-Small, Figure 6 | RTX A6000, Linux, Python 3.10.12, PyTorch 2.1.2+cu118, OpenCV 4.11.0 | FP32, `vits`, `input_size=518`, 70 source RGB frames at 960 × 540. Predictions were saved at 960 × 540. |
| Video Depth Anything-Small, Figure 6 | RTX A6000, Python 3.10.12, PyTorch 2.1.2+cu118, OpenCV 4.11.0. xFormers was absent. | Offline FP16, relative-depth `vits`, `input_size=518`, `max_res=640`. The 960 × 540 source provided 70 frames. Saved predictions were 640 × 360 float32. |
| UniDepthV2 ViT-S, 795-image NYU development run | RTX 3080. The recorded development setup specifies Python 3.10.12 and PyTorch 2.5.1 with CUDA 12.4. The preserved constraint file pins TorchVision 0.20.1, torchaudio 2.5.1 and xFormers 0.0.28.post3. A per-run package freeze was not recovered. | Official `infer()` autocast defaults, with float32 saved predictions. RGB is 640 × 480, resolution level 3, with a reported 658 × 490 encoder input. |
| UniDepthV2 ViT-S, 654-image NYU report test run | CPU, Python 3.14.7, PyTorch 2.14.1+cpu, TorchVision 0.29.1, NumPy 2.5.3, h5py 3.16.0 and huggingface-hub 2.4.0. No CUDA or xFormers was recorded. The CPU model was not recorded in the recovered manifest. | RGB-only FP32 encoder input, 658 × 490 from 640 × 480 RGB, resolution level 3. |
| Depth Pro 2-H+, Sintel and earlier retained course run | RTX A6000, Python 3.12.12, PyTorch 2.7.1+cu118. The surviving environment contains TorchVision 0.22.1+cu118, PyAV 19.0.2 and timm 1.0.31. These secondary packages are a current snapshot, not a historical lock. | BF16 buffered inference, window 50, overlap 0. Native 1024 × 436 Sintel clips and the 960 × 540 course clip. Metric depth and inverse depth were saved as float32. |
| RAFT-Small, Sintel | RTX A6000, Python 3.11.14, PyTorch 2.5.1+cu121 and TorchVision 0.20.1+cu121. | FP32 bidirectional `C_T_V2` flow at 1024 × 436. The wrapper pads to multiples of eight for inference and crops the output back to the source dimensions. |
| RAFT-Small, earlier retained H+ course run | RTX A6000, Python 3.10.12, PyTorch 2.1.2+cu118 and TorchVision 0.16.2+cu118. | FP32 bidirectional `C_T_V2` flow at 960 × 540 for all 69 adjacent pairs. The wrapper uses the same padding and cropping rule. |

| Depth Pro 2-H+ and RAFT-Small, original Table 4 run | RTX A6000, Python 3.14.6, PyTorch 2.9.1+cu126 and TorchVision 0.24.1+cu126 for flow. The exact Apple source commit and other package versions were not recorded in the inference manifest. | H+ BF16 in a 50-frame buffered window with zero overlap. RAFT-Small FP32 with `C_T_V2` for all 69 bidirectional pairs. Both used the native 960 × 540 course clip. |

The DA-V2-S CPU pilot under `assets/results/` is separate from Figure 6.
The surviving course GPU environment contains NumPy 1.26.4, Decord 0.6.0,
imageio 2.37.0, imageio-ffmpeg 0.4.7 and einops 0.8.2. Those versions describe
the environment inspected after the runs. See the [course VDA record](../assets/results/video_depth_anything_runtime.json),
[NYU CPU test record](../experiments/nyu/source/nyu_test654_cpu_r3_v1/README.md)
and [Sintel H+ runtime record](../experiments/sintel/same_layer/results/hplus_runtime.json).

## Prepare source checkouts

These are the [official source revisions](../checkpoints/README.md) tied to
the project records. TorchVision comes from a matching wheel. The original
Depth Pro checkout supplies only the Boundary F1 evaluation code. The
listed commit is the one found on the retained evaluator checkout, whose
revision was not serialized by the historical scorer.

```bash
mkdir -p external
git clone https://github.com/DepthAnything/Depth-Anything-V2.git external/Depth-Anything-V2
git -C external/Depth-Anything-V2 checkout --detach a561b849ebae10a6f5ef49e26c83cbbcd36c71bf

git clone https://github.com/DepthAnything/Video-Depth-Anything.git external/Video-Depth-Anything
git -C external/Video-Depth-Anything checkout --detach 4f5ae23172ba60fd7bc11ef671cca678842c7072

git clone https://github.com/lpiccinelli-eth/UniDepth.git external/UniDepth
git -C external/UniDepth checkout --detach 8d8cfe4c7ee15297099983607febf0d4f32eb3d6

git clone https://github.com/apple-aiml-research/ml-depth-pro-2.git external/ml-depth-pro-2
git -C external/ml-depth-pro-2 checkout --detach aa389cbb0b74341664ed663a0966c859905cd6c0

git clone https://github.com/apple/ml-depth-pro.git external/ml-depth-pro
git -C external/ml-depth-pro checkout --detach 9e65e4dbe9568d23c546fcec53302b10445e109e
test -f external/ml-depth-pro/src/depth_pro/eval/boundary_metrics.py
```

## Recommended reproduction environments

These isolated Linux environments are starting points. Reuse the recorded
driver-compatible wheels where available and record the resolved versions
with `python -m pip freeze`. Preserve the original run evidence separately
from new results. [PyTorch's wheel matrix](https://pytorch.org/get-started/previous-versions/)
lists matching CUDA builds. Use FFmpeg and FFprobe for video preparation and
verification.

### Course relative-depth baselines and course RAFT

Use Python 3.10 with the CUDA 11.8 wheel pair. The repository's video
requirements avoid replacing the pinned wheel pair with the older pins in
the upstream VDA requirements file. xFormers is optional for this inference path.

```bash
python3.10 -m venv .venv-course
.venv-course/bin/python -m pip install torch==2.1.2 torchvision==0.16.2 \
  --index-url https://download.pytorch.org/whl/cu118
.venv-course/bin/python -m pip install -e . -r environments/cuda.txt
```

### NYU CPU report test and separate CUDA development run

For the test, prefer the archived Python and CPU wheel pair in the table
when available. For a portable starting point, the following uses Python
3.12 and the matching 2.5.1 CPU wheels. This alternative has not been
validated against the original run. Keep the checkpoint and evaluation
protocol fixed and record the new environment. The optional CUDA acceleration
packages in UniDepth's requirements are skipped for CPU inference.

```bash
python3.12 -m venv .venv-nyu-cpu
.venv-nyu-cpu/bin/python -m pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 \
  --index-url https://download.pytorch.org/whl/cpu
nyu_cpu_requirements=$(mktemp)
grep -Ev '^(torch|torchvision|torchaudio|triton|xformers)([<>=!~;[:space:]]|$)' \
  external/UniDepth/requirements.txt > "$nyu_cpu_requirements"
.venv-nyu-cpu/bin/python -m pip install -r "$nyu_cpu_requirements" -e '.[static]'
.venv-nyu-cpu/bin/python -m pip install --no-deps -e external/UniDepth
rm "$nyu_cpu_requirements"
```

Use a separate Python 3.10 environment for a CUDA development run. The
constraints in this repository describe the development setup. The xFormers
wheel must match the PyTorch build and accelerator platform.

```bash
python3.10 -m venv .venv-nyu-cuda
.venv-nyu-cuda/bin/python -m pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 \
  --index-url https://download.pytorch.org/whl/cu124
.venv-nyu-cuda/bin/python -m pip install -c environments/nyu-constraints.txt \
  --extra-index-url https://download.pytorch.org/whl/cu124 \
  -e '.[static]' -e external/UniDepth
```

### Depth Pro 2-H+ and Sintel RAFT

Use a Python 3.12 environment for H+ with CUDA 11.8 and BF16-capable hardware.
The H+ runner also imports OpenCV for output handling. The upstream package
installs PyAV, timm and its other runtime dependencies.

```bash
python3.12 -m venv .venv-hplus
.venv-hplus/bin/python -m pip install torch==2.7.1 torchvision==0.22.1 \
  --index-url https://download.pytorch.org/whl/cu118
.venv-hplus/bin/python -m pip install -e external/ml-depth-pro-2 'opencv-python-headless>=4.8,<5'

python3.11 -m venv .venv-sintel
.venv-sintel/bin/python -m pip install torch==2.5.1 torchvision==0.20.1 \
  --index-url https://download.pytorch.org/whl/cu121
.venv-sintel/bin/python -m pip install -e '.[static]'
export TORCH_HOME="$PWD/checkpoints/torch"
```

Use `.venv-sintel` for the Sintel RAFT cache, fusion and scoring. Use
`.venv-course` for the course RAFT cache. Only the flow generation and H+
inference require CUDA in these paths. Reuse the corresponding `flows.npz`
and `inverse_depths_metric.npz` if the original caches are available.

## Inference and evaluation

### DA-V2-S and VDA-S on the course clip

The two public modes read the configuration in
[`configs/course_video.yaml`](../configs/course_video.yaml). Video mode runs
offline on the original MP4 with the short-clip allowance.

```bash
course_out=outputs/course_baselines_rerun
frames=data/davis_rollercoaster/frames
.venv-course/bin/python scripts/run_course_video.py framewise --output "$course_out/da_v2"
.venv-course/bin/python scripts/run_course_video.py video --output "$course_out/vda"

.venv-course/bin/python scripts/internal/video/make_three_panel_comparison.py \
  --frames "$frames" --framewise-depths "$course_out/da_v2/depths.npy" \
  --video-depths "$course_out/vda/depths.npz" --output "$course_out/baselines.mp4" \
  --max-frames 70 --fps 24 --low-percentile 1 --high-percentile 99

ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=width,height,avg_frame_rate,nb_read_frames \
  -of json "$course_out/baselines.mp4"
```

This is the qualitative evaluation of DA-V2-S and VDA-S on the matched clip.
Inspect zero-based frames 30, 56 and 66 and compare temporal stability during
playback. The clip provides no depth ground truth. For the Figure 6 blur
application, set `VDA_FUSED_DEPTHS` to the archived
`project3_evidence_20261206/course_fused.npy` result for the same clip. The
release preserves the original four-panel comparison and blur video.

```bash
: "${VDA_FUSED_DEPTHS:?Set VDA_FUSED_DEPTHS to the archived Figure 6 fused VDA array}"
.venv-course/bin/python scripts/internal/video/make_depth_blur_application.py \
  --frames "$frames" --original-depths "$course_out/vda/depths.npz" \
  --improved-depths "$VDA_FUSED_DEPTHS" --output "$course_out/depth_blur.mp4" \
  --max-frames 70 --fps 24 --focus-threshold 0.45 --transition-width 0.12 --blur-kernel 31
```

### UniDepthV2 ViT-S on NYU Depth V2

The inference entry point also computes AbsRel, RMSE and δ1 under the
[course protocol](evaluation_protocol.md). `--limit 0` selects every image
in the chosen official split. The CUDA development command below explicitly
reads the verified local weights. The CPU test uses the checked-in CPU
configuration and the same local weight directory.

```bash
.venv-nyu-cpu/bin/python scripts/run_nyu.py --config configs/nyu_unidepth_cpu.yaml --check-data

.venv-nyu-cuda/bin/python scripts/internal/static/run_nyu_inference.py \
  --data-dir data/nyu --split train --limit 0 \
  --model checkpoints/unidepth-v2-vits14 --resolution-level 3 --device cuda \
  --visualize 3 --output outputs/nyu_train795_rerun

.venv-nyu-cpu/bin/python scripts/run_nyu.py --config configs/nyu_unidepth_cpu.yaml \
  --split test --limit 0 --output outputs/nyu_test654_cpu_rerun
```

Preserve each run's `run.json`, `metrics.csv` and `summary.json` for
environment, split and score verification.

### Depth Pro 2-H+ and RAFT-Small on Sintel Clean

The following reproduces the input and four-variant workflow under the
[documented Sintel protocol](../experiments/sintel/same_layer/README.md). It
expects the lossless MKVs and matching PNGs described in [Datasets](datasets.md).
RAFT-Small is used as a fusion input. The evaluation below scores depth
against ground truth. It does not measure standalone RAFT endpoint error.

```bash
SINTEL_DATASET=data/benchmarks/sintel
SINTEL_VIDEOS="$SINTEL_DATASET/videos"
DP2_REPO=external/ml-depth-pro-2
BOUNDARY_REPO=external/ml-depth-pro
SINTEL_OUT=outputs/sintel_hplus_rerun
export TORCH_HOME="$PWD/checkpoints/torch"
mkdir -p "$SINTEL_OUT/independent"

for frames in "$SINTEL_DATASET"/sintel/*/clean; do
  seq=$(basename "$(dirname "$frames")")
  count=$(find -L "$frames" -maxdepth 1 -name 'frame_*.png' -type f | wc -l | tr -d ' ')
  original="$SINTEL_OUT/hplus/$seq/inverse_depths_metric.npz"
  flows="$SINTEL_OUT/raft/$seq/flows.npz"

  .venv-hplus/bin/python scripts/internal/video/run_depth_pro_2.py \
    --repo "$DP2_REPO" --video "$SINTEL_VIDEOS/$seq.mkv" \
    --output-dir "$SINTEL_OUT/hplus/$seq" --model depthpro2-h --mode buffered \
    --window 50 --overlap 0 --precision bf16 --device cuda --expected-frames "$count"

  .venv-sintel/bin/python scripts/internal/video/compute_raft_small_flows.py \
    --frames "$frames" --output-dir "$SINTEL_OUT/raft/$seq" \
    --width 1024 --height 436 --max-frames "$count" --device cuda

  fusion_args=(--frames "$frames" --depths "$original" --flow-pairs "$flows"
    --max-frames "$count" --alpha 0.45 --motion-scale-pixels 80)
  .venv-sintel/bin/python scripts/internal/sintel/run_bidirectional_fusion.py \
    "${fusion_args[@]}" --output "$SINTEL_OUT/ordinary/$seq/depths.npy"
  .venv-sintel/bin/python scripts/internal/sintel/run_bidirectional_fusion.py \
    "${fusion_args[@]}" --boundary-protection --output "$SINTEL_OUT/boundary_gate/$seq/depths.npy"
  .venv-sintel/bin/python scripts/run_sintel.py \
    --frames "$frames" --depths "$original" --flow-pairs "$flows" \
    --output "$SINTEL_OUT/same_layer/$seq/depths.npy"

  .venv-sintel/bin/python scripts/internal/sintel/independent_sintel.py \
    --dataset "$SINTEL_DATASET" --sequence "$seq" --reference original \
    --prediction original "$original" \
    --prediction ordinary "$SINTEL_OUT/ordinary/$seq/depths.npy" \
    --prediction boundary_gate "$SINTEL_OUT/boundary_gate/$seq/depths.npy" \
    --prediction same_layer "$SINTEL_OUT/same_layer/$seq/depths.npy" \
    --output "$SINTEL_OUT/independent/$seq.json"
done

.venv-sintel/bin/python scripts/internal/sintel/score_sintel.py \
  --dataset "$SINTEL_DATASET" --videos "$SINTEL_VIDEOS" \
  --predictions "$SINTEL_OUT/hplus" --filename inverse_depths_metric.npz \
  --domain inverse --boundary-repo "$BOUNDARY_REPO" --output "$SINTEL_OUT/hplus.json"

for variant in ordinary boundary_gate same_layer; do
  .venv-sintel/bin/python scripts/evaluate_sintel.py \
    --dataset "$SINTEL_DATASET" --videos "$SINTEL_VIDEOS" --predictions "$SINTEL_OUT/$variant" \
    --boundary-repo "$BOUNDARY_REPO" --output "$SINTEL_OUT/$variant.json"
done
```

The public Same-Layer entry point reads the checked-in configuration,
including the 1.15 edge and matching ratios and 0.25 minimum matching weight.
The two scorers use different alignment and aggregation. Keep their
outputs separate as described in the experiment record.

### Depth Pro 2-H+ and RAFT-Small on the course clip

Use the H+ model and buffered settings above. The example uses the
earlier retained CUDA 11.8 environments as a reproduction starting point.
The original Table 4 archive used the separate CUDA 12.6 environment listed
above. The RAFT cache covers all 70 frames at 960 × 540.
The course frames and H+ predictions must use the same decoded RGB sequence.

```bash
COURSE_CLIP=external/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4
COURSE_FRAMES=data/davis_rollercoaster/frames
COURSE_HPLUS_OUT=outputs/course_hplus_rerun
DP2_REPO=external/ml-depth-pro-2
export TORCH_HOME="$PWD/checkpoints/torch"

.venv-hplus/bin/python scripts/internal/video/run_depth_pro_2.py \
  --repo "$DP2_REPO" --video "$COURSE_CLIP" --output-dir "$COURSE_HPLUS_OUT/original" \
  --model depthpro2-h --mode buffered --window 50 --overlap 0 \
  --precision bf16 --device cuda --expected-frames 70

.venv-course/bin/python scripts/internal/video/compute_raft_small_flows.py \
  --frames "$COURSE_FRAMES" --output-dir "$COURSE_HPLUS_OUT/raft" \
  --width 960 --height 540 --max-frames 70 --device cuda

course_fusion_args=(--frames "$COURSE_FRAMES"
  --depths "$COURSE_HPLUS_OUT/original/inverse_depths_metric.npz"
  --flow-pairs "$COURSE_HPLUS_OUT/raft/flows.npz"
  --max-frames 70 --alpha 0.45 --motion-scale-pixels 80
  --fb-threshold 1.5 --photo-threshold 0.08 --depth-threshold 0.08)
.venv-course/bin/python scripts/internal/sintel/run_bidirectional_fusion.py \
  "${course_fusion_args[@]}" --boundary-protection --output "$COURSE_HPLUS_OUT/boundary_gate.npy"
.venv-course/bin/python scripts/internal/sintel/run_bidirectional_fusion.py \
  "${course_fusion_args[@]}" --same-layer-warp --edge-ratio 1.15 --match-ratio 1.15 \
  --minimum-layer-weight 0.25 --output "$COURSE_HPLUS_OUT/same_layer.npy"

ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=avg_frame_rate,nb_read_frames -of json "$COURSE_CLIP"
```

For qualitative evaluation, inspect original H+, Boundary Gate and
Same-Layer output at zero-based frames 30, 56 and 66 using the common
Figure 7 Viridis range of 0.017–0.158 m⁻¹. The
[v1.0 videos](https://github.com/qingyangli310/AIAA3201_Depth_Estimation/releases/tag/v1.0)
include the comparison rendered from cached inputs. The [original Table 4 record](../experiments/course_video/source/hplus_course_rollercoaster_20261210/README.md)
and the dedicated scorer document the historical measurements. Use the
following command to evaluate either the original archived arrays or an
explicitly labeled rerun. The output path must be new.

```bash
.venv-course/bin/python scripts/internal/video/evaluate_course_hplus.py \
  --video "$COURSE_CLIP" --original "$COURSE_HPLUS_OUT/original/inverse_depths_metric.npz" \
  --boundary-gate "$COURSE_HPLUS_OUT/boundary_gate.npy" \
  --same-layer "$COURSE_HPLUS_OUT/same_layer.npy" \
  --output "$COURSE_HPLUS_OUT/table4_diagnostic.json"
```
