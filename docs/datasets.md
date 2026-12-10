# Datasets

Run the commands from the repository root in Bash after installing the
dependencies in [Setup](setup.md). The preparation commands use `curl`,
`unzip`, FFmpeg, and FFprobe. Keep downloaded datasets and generated outputs
outside Git and follow each provider's terms.

## 1. Middlebury Stereo 2014

Use the **15 quarter-resolution training pairs** from
[Middlebury Stereo Evaluation v3](https://vision.middlebury.edu/stereo/submit3/),
the benchmark split used for the course stereo exercise. The
[2014 dataset page](https://vision.middlebury.edu/stereo/data/scenes2014/)
describes the source imagery. Only the `MiddEval3/trainingQ` entries are needed.

| Download | Required content |
| --- | --- |
| [MiddEval3-data-Q.zip](https://vision.middlebury.edu/stereo/submit3/zip/MiddEval3-data-Q.zip) | `im0.png`, `im1.png`, and the quarter-resolution `calib.txt` for each training scene |
| [MiddEval3-GT0-Q.zip](https://vision.middlebury.edu/stereo/submit3/zip/MiddEval3-GT0-Q.zip) | Left-view `disp0GT.pfm` and `mask0nocc.png` for each training scene |

### Prepare and check

```bash
mkdir -p data/downloads/middlebury data/middlebury/trainingQ
mb_downloads=data/downloads/middlebury
mb_stage=$(mktemp -d)
for archive in MiddEval3-data-Q.zip MiddEval3-GT0-Q.zip; do
  curl -fL --retry 3 -o "$mb_downloads/$archive" \
    "https://vision.middlebury.edu/stereo/submit3/zip/$archive"
  unzip -tq "$mb_downloads/$archive"
  unzip -oq "$mb_downloads/$archive" 'MiddEval3/trainingQ/*' -d "$mb_stage"
done
cp -R "$mb_stage/MiddEval3/trainingQ/." data/middlebury/trainingQ/
python scripts/internal/static/run_stereo_sgbm.py \
  --data-root data/middlebury/trainingQ --check-data
```

```text
data/middlebury/trainingQ/<scene>/
  im0.png
  im1.png
  calib.txt
  disp0GT.pfm
  mask0nocc.png
```

The check opens all 15 scenes, checks the image, mask and disparity dimensions
against calibration, and checks for finite, positive ground-truth disparities.
The loader requires the mask file. The reported MAE and coverage use the
course validity rules based on finite positive ground truth and finite
nonnegative predicted disparity, with MAE on their intersection.

### Run

Table 1 uses both OpenCV StereoBM and StereoSGBM. The configuration preserves
the course disparity-to-depth conversion with the supplied quarter-resolution
calibration and millimetre-to-metre conversion.

```bash
python scripts/run_middlebury.py --all --method bm --variant baseline
python scripts/run_middlebury.py --all --method bm --variant tuned
python scripts/run_middlebury.py --all --method sgbm --variant baseline
python scripts/run_middlebury.py --all --method sgbm --variant tuned
```

## 2. NYU Depth V2

Download the [labeled MATLAB file](https://horatio.cs.nyu.edu/mit/silberman/nyu_depth_v2/nyu_depth_v2_labeled.mat)
from the [official NYU Depth V2 project page](https://cs.nyu.edu/~fergus/datasets/nyu_depth_v2.html)
and the [official splits.mat](https://horatio.cs.nyu.edu/mit/silberman/indoor_seg_sup/splits.mat)
linked in the course brief. Use all **795** `trainNdxs` images for development
and all **654** `testNdxs` images for the held-out evaluation. The loader
converts the MATLAB IDs to zero-based IDs. RGB comes from `images` and filled
metric ground truth comes from `depths`. The pretrained UniDepthV2 ViT-S
receives RGB only.

### Prepare and check

Keep both files in MATLAB format. The loader reads the labeled HDF5 file directly.

```bash
mkdir -p data/nyu
curl -fL --retry 3 -o data/nyu/nyu_depth_v2_labeled.mat \
  https://horatio.cs.nyu.edu/mit/silberman/nyu_depth_v2/nyu_depth_v2_labeled.mat
curl -fL --retry 3 -o data/nyu/splits.mat \
  https://horatio.cs.nyu.edu/mit/silberman/indoor_seg_sup/splits.mat
python scripts/run_nyu.py --check-data
```

```text
data/nyu/
  nyu_depth_v2_labeled.mat
  splits.mat
```

The data-only check validates that the splits partition all 1,449 images
without duplicates or overlap, checks the RGB and depth array shapes, then
reads every pair to detect missing or truncated data. It should report
`{'train': 795, 'test': 654}`.

### Run

Use the [UniDepthV2 ViT-S checkpoint](https://huggingface.co/lpiccinelli/unidepth-v2-vits14).
Table 2 uses the course crop `[45:471, 41:601]` at 480 × 640 with the
0.001–10 m depth limits, equal per-image averaging and the model's original
metric scale. `--limit 0` uses every ID in the selected split.

```bash
python scripts/run_nyu.py --split train --limit 0 --output outputs/nyu_development
python scripts/run_nyu.py --split test --limit 0 --output outputs/nyu_test
```

## 3. DAVIS Rollercoaster course video

Use [davis_rollercoaster.mp4](https://github.com/DepthAnything/Video-Depth-Anything/raw/refs/heads/main/assets/example_videos/davis_rollercoaster.mp4)
from the official [Video Depth Anything example videos](https://github.com/DepthAnything/Video-Depth-Anything/tree/main/assets/example_videos).
The course approved using **all 70 available frames** at **960 × 540 and
24 FPS**. Keep the original frame order and rate without padding. The clip
has no ground-truth depth. It supports the Figure 6 and Figure 7 visual
comparisons and the motion-aligned diagnostics described in the report.

### Prepare and check

Set up the two baseline model checkouts and their Small checkpoints as in
[Setup](setup.md). The video-mode configuration reads the MP4 directly from
the upstream checkout. If that checkout already contains a playable copy of
the file, use it in place. Otherwise download the official MP4 to the path below.

```bash
clip=external/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4
frames=data/davis_rollercoaster/frames
mkdir -p "$(dirname "$clip")" "$frames"
curl -fL --retry 3 -o "$clip" \
  https://github.com/DepthAnything/Video-Depth-Anything/raw/refs/heads/main/assets/example_videos/davis_rollercoaster.mp4
ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=width,height,avg_frame_rate,nb_read_frames -of json "$clip"
ffmpeg -nostdin -v error -n -i "$clip" -start_number 0 "$frames/%06d.png"
test "$(find "$frames" -maxdepth 1 -type f -name '*.png' | wc -l | tr -d ' ')" -eq 70
```

```text
external/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4
data/davis_rollercoaster/frames/000000.png
                              ...
                              000069.png
```

FFprobe should report width `960`, height `540`, frame rate `24/1`, and
`70` decoded frames. Use a fresh frames directory for decoding. The PNG
filenames follow the zero-based indexing used by the report.

### Run

```bash
python scripts/run_course_video.py framewise
python scripts/run_course_video.py video
```

The framewise entry runs Depth Anything V2-Small on the PNGs. The video entry
runs Video Depth Anything-Small on the MP4 with the documented shorter-clip
setting. Both use the project configuration and the same course sequence.
For the Figure 7 H+ path, set `COURSE_CLIP` to the MP4 above and use the
[course-video H+ and RAFT commands](../experiments/sources.md#course-video-rerun-inputs).
Those commands record the 70-frame H+ and RAFT inputs and the separate
Boundary Gate and Same-Layer fusion entry points.

## 4. MPI Sintel Clean

Use all **23 Clean training sequences** and **1,064 RGB frames** at
**1024 × 436** for the final benchmark in Table 3. Download the following
archives from the official [MPI Sintel downloads](https://sintel.is.tue.mpg.de/downloads)
and [depth training data](https://sintel.is.tue.mpg.de/depth) pages.

| Download | Required archive paths |
| --- | --- |
| [MPI-Sintel-training_images.zip](https://files.is.tue.mpg.de/sintel/MPI-Sintel-training_images.zip) | `training/clean/<sequence>/frame_*.png` |
| [MPI-Sintel-training_extras.zip](https://files.is.tue.mpg.de/sintel/MPI-Sintel-training_extras.zip) | `training/flow/<sequence>/*.flo`, `training/occlusions/<sequence>/*.png`, and `training/invalid/<sequence>/*.png` |
| [MPI-Sintel-depth-training-20150305.zip](https://files.is.tue.mpg.de/jwulff/sintel/MPI-Sintel-depth-training-20150305.zip) | `training/depth/<sequence>/*.dpt`, in metres |

### Prepare

The scorer reads ground truth under `training/` and Clean RGB under
`sintel/<sequence>/clean/`. The symlink below exposes each original RGB
directory at the expected location. The scorer also requires a lossless MKV
per sequence. Lossless RGB H.264 preserves the original PNG pixel values and
matches the format used by the archived 24 FPS clips.

```bash
downloads=data/downloads/sintel
SINTEL_DATASET=data/benchmarks/sintel
SINTEL_VIDEOS="$SINTEL_DATASET/videos"
mkdir -p "$downloads" "$SINTEL_DATASET" "$SINTEL_VIDEOS"
for archive in MPI-Sintel-training_images.zip MPI-Sintel-training_extras.zip; do
  curl -fL --retry 3 -o "$downloads/$archive" \
    "https://files.is.tue.mpg.de/sintel/$archive"
done
curl -fL --retry 3 -o "$downloads/MPI-Sintel-depth-training-20150305.zip" \
  https://files.is.tue.mpg.de/jwulff/sintel/MPI-Sintel-depth-training-20150305.zip
for archive in "$downloads"/*.zip; do
  unzip -tq "$archive"
done
unzip -oq "$downloads/MPI-Sintel-training_images.zip" 'training/clean/*' -d "$SINTEL_DATASET"
unzip -oq "$downloads/MPI-Sintel-training_extras.zip" \
  'training/flow/*' 'training/occlusions/*' 'training/invalid/*' -d "$SINTEL_DATASET"
unzip -oq "$downloads/MPI-Sintel-depth-training-20150305.zip" \
  'training/depth/*' -d "$SINTEL_DATASET"
for source in "$SINTEL_DATASET"/training/clean/*/; do
  sequence=$(basename "$source")
  mkdir -p "$SINTEL_DATASET/sintel/$sequence"
  ln -s "../../training/clean/$sequence" "$SINTEL_DATASET/sintel/$sequence/clean"
  ffmpeg -nostdin -v error -n -framerate 24 -start_number 1 \
    -i "${source}frame_%04d.png" -an -c:v libx264rgb -crf 0 -pix_fmt bgr24 \
    "$SINTEL_VIDEOS/$sequence.mkv"
done
```

```text
data/benchmarks/sintel/
  training/
    clean/<sequence>/frame_0001.png
    depth/<sequence>/frame_0001.dpt
    flow/<sequence>/frame_0001.flo
    occlusions/<sequence>/frame_0001.png
    invalid/<sequence>/frame_0001.png
  sintel/<sequence>/clean/     # Symlink to training/clean/<sequence>
  videos/<sequence>.mkv
```

### Check

The following data-only command checks the full RGB/depth frame inventory,
the flow, occlusion masks and invalid masks needed by the scorer for every
adjacent frame pair. It compares decoded MKV pixels with the original Clean PNGs.

```bash
python - "$SINTEL_DATASET" "$SINTEL_VIDEOS" <<'PY'
from pathlib import Path
import sys

import cv2

sys.path.insert(0, "scripts/internal/sintel")
from evaluate_sintel_jitter import read_sintel_array
from score_sintel import validate_frames

dataset, videos = map(Path, sys.argv[1:])
training = dataset / "training"
sequences = sorted(p.name for p in (dataset / "sintel").iterdir() if p.is_dir())
assert len(sequences) == 23
for directory in ("clean", "depth", "flow", "occlusions", "invalid"):
    assert {p.name for p in (training / directory).iterdir() if p.is_dir()} == set(sequences)

total = 0
for seq in sequences:
    rgb = sorted((dataset / "sintel" / seq / "clean").glob("frame_*.png"))
    stems = [f"frame_{n:04d}" for n in range(1, len(rgb) + 1)]
    assert 2 <= len(rgb) <= 50 and [p.stem for p in rgb] == stems, seq
    for kind, ext, expected in (
        ("depth", "dpt", stems),
        ("flow", "flo", stems[:-1]),
        ("occlusions", "png", stems[:-1]),
    ):
        assert sorted(p.stem for p in (training / kind / seq).glob(f"*.{ext}")) == expected, (seq, kind)
    depths = validate_frames(dataset, seq, videos / f"{seq}.mkv", read_sintel_array)
    for rgb_path, depth_path in zip(rgb, depths):
        assert cv2.imread(str(rgb_path)).shape == (436, 1024, 3), rgb_path
        assert read_sintel_array(depth_path, 1).shape == (436, 1024), depth_path
    total += len(rgb)
assert total == 1064, total
print(f"{len(sequences)} sequences, {total} Clean frames verified")
PY
```

### Run

Use the [Sintel experiment record](../experiments/sintel/same_layer/README.md#reproduce-the-same-layer-run)
to prepare BF16 H+ inverse-depth predictions and native-resolution
bidirectional RAFT-Small fields. H+ uses a 50-frame buffered window and zero
overlap. The course experiment uses the full available training sequences
under the configured per-sequence cap of 50. The ground-truth flow, invalid
masks and occlusion masks are evaluation inputs. The fusion command uses
the estimated RAFT-Small fields.

Set `ORIGINAL_PREDICTIONS` and `RAFT_PAIRS` to the directories containing the
cached per-sequence arrays. Set `DEPTH_PRO_REPO` to the evaluator checkout
containing `src/depth_pro/eval/boundary_metrics.py`. Use a fresh
`SAME_LAYER_PREDICTIONS` output directory.

```bash
SAME_LAYER_PREDICTIONS=outputs/sintel/same_layer
for frames in "$SINTEL_DATASET"/sintel/*/clean; do
  sequence=$(basename "$(dirname "$frames")")
  python scripts/run_sintel.py --frames "$frames" \
    --depths "$ORIGINAL_PREDICTIONS/$sequence/inverse_depths_metric.npz" \
    --flow-pairs "$RAFT_PAIRS/$sequence/flows.npz" \
    --output "$SAME_LAYER_PREDICTIONS/$sequence/depths.npy"
done
python scripts/evaluate_sintel.py --dataset "$SINTEL_DATASET" \
  --videos "$SINTEL_VIDEOS" --predictions "$SAME_LAYER_PREDICTIONS" \
  --boundary-repo "$DEPTH_PRO_REPO" --output outputs/sintel/same_layer_project.json
```

See the same experiment record for the ordinary fusion and Boundary Gate
variants and the independent evaluator's fixed-alignment protocol.
