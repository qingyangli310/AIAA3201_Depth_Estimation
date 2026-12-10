# Static and Video Depth Estimation

Course project for static metric-depth evaluation and temporally consistent
video depth. The main contribution is **flow-guided same-layer sampling**: at a
depth discontinuity, temporal warping keeps bilinear taps that agree with the
current inverse-depth layer instead of mixing foreground and background.

## Main result

The controlled evaluation uses Depth Pro 2-H+ predictions and shared
RAFT-Small flow on all 23 MPI Sintel Clean training sequences (1,064 frames).

| Method | Jitter x100 (lower) | Boundary F1 (higher) |
| --- | ---: | ---: |
| Original H+ | 1.5655 | 45.06 |
| Ordinary two-sided fusion | 1.3169 | 44.89 |
| Fusion with boundary gate | 1.3250 | 45.01 |
| **Fusion with same-layer sampling** | **1.3133** | **45.71** |

Same-layer sampling reduces trajectory jitter by 16.1% and improves boundary
F1 by 0.65 points relative to the local H+ rerun. See the
[Sintel experiment record](experiments/sintel/same_layer/README.md) for the
complete protocol, independent evaluator, per-sequence results, and limits of
the comparison.

## Video Results

Both previews show zero-based frame 30 of the official rollercoaster clip,
extracted from the recorded comparison videos.

**Figure 6. Relative depth with Depth Anything V2-Small and VDA-S.**
From left to right, the panels show the source RGB, framewise DA-V2-S,
original VDA-S, and VDA-S with bidirectional flow fusion and edge gating.

![Figure 6, frame 30. RGB, framewise DA-V2-S, original VDA-S, and flow-refined VDA-S](assets/figure-6-course-depth.png)

**Figure 7. Metric inverse depth with Depth Pro 2-H+.**
From left to right, the panels show the source RGB, original H+,
H+ with Boundary Gate, and H+ with Same-Layer Sampling. The three depth
panels share a fixed 0.017–0.158 m⁻¹ Viridis scale.

![Figure 7, frame 30. RGB, original H+, H+ with Boundary Gate, and H+ with Same-Layer Sampling](assets/figure-7-same-layer.png)

### Video Downloads

[Download depth_results.zip from the v1.0 release](https://github.com/qingyangli310/AIAA3201_Depth_Estimation/releases/download/v1.0/depth_results.zip).
All three videos cover the official source clip's full 70 frames at 24 FPS.

| Video | Description |
| --- | --- |
| `rollercoaster_depth_h264.mp4` | Baseline depth comparison |
| `rollercoaster_blur_h264.mp4` | VDA-S depth-aware background blur |
| `rollercoaster_same_layer_h264.mp4` | Final H+ Same-Layer Sampling comparison |

### Experiment Links

- [Course Video Experiments](experiments/course_video/README.md)
- [Sintel Same-Layer Sampling Experiments](experiments/sintel/same_layer/README.md)
- [Evaluation Protocol](docs/evaluation_protocol.md)

The [original Table 4 run record](experiments/course_video/source/hplus_course_rollercoaster_20261210/README.md)
includes all 69 transition scores, the run configuration, and the evaluator
for cached predictions. The Figure 7 video was regenerated from cached
inputs and was verified visually.

## Repository layout

```text
configs/        Four reviewed experiment configurations
src/aiaa3201/   Reusable stereo, metric-depth, video, fusion, and metric code
scripts/        Five public entry points plus compatibility/internal tools
tests/          Deterministic unit tests for reusable code
experiments/    Protocols and small evidence grouped by benchmark
paper/          Final report sources, figures, and compiled PDF location
assets/         Small README and report-ready figures
docs/           Setup, datasets, evaluation protocol, and limitations
```

Code imported by more than one command belongs in `src/aiaa3201`. `scripts`
contains thin runnable entry points. `docs` contains explanations and small
evidence files, but no private paths, model weights, or duplicate source trees.

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev,static]'
```

Model-specific commands additionally use official Depth Anything, Video Depth
Anything, Depth Pro 2, or UniDepth environments. Their repositories and
checkpoints are intentionally not vendored here. See [setup](docs/setup.md).

## Public entry points

```bash
python scripts/run_middlebury.py --all
python scripts/run_nyu.py --check-data
python scripts/run_course_video.py framewise
python scripts/run_sintel.py --help
python scripts/evaluate_sintel.py --help
```

Each command reads the matching YAML file under `configs/`. Benchmark-specific
protocols and result evidence are indexed in [experiments](experiments/README.md).
See the [source index](experiments/sources.md) for submission verification
status and the commands for regenerating missing inputs.
Older low-level commands remain available for exact historical reproduction,
but they are not the recommended starting point.

Read [setup](docs/setup.md), [datasets](docs/datasets.md), the
[evaluation protocol](docs/evaluation_protocol.md), and
[limitations](docs/limitations.md) before reporting new results.

The small unit suite does not download models or datasets:

```bash
python -m unittest discover -s tests -v
```

## Data and outputs

Datasets, checkpoints, full prediction arrays, logs, and generated videos are
not committed. Small JSON/CSV summaries and representative images may be kept
under `experiments` or `assets` when needed to support a reported result.
See [data](data/README.md), [checkpoints](checkpoints/README.md), and
[outputs](outputs/README.md).

## Paper and license

The final report belongs under `paper/`; see [paper status](paper/README.md).
The current `LICENSE` reserves all rights until the authors choose an explicit
open-source license. Citation metadata is provided in `CITATION.cff`.
