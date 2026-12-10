#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$ROOT_DIR"

: "${SINTEL_DATASET:?Set SINTEL_DATASET to the Sintel dataset root}"
: "${SINTEL_VIDEOS:?Set SINTEL_VIDEOS to the lossless Clean-video directory}"
: "${SINTEL_FRAMES:?Set SINTEL_FRAMES to one frame directory per sequence}"
: "${RAFT_PAIRS:?Set RAFT_PAIRS to one flows.npz per sequence}"
: "${DEPTH_PRO_2_REPO:?Set DEPTH_PRO_2_REPO to the Depth Pro 2 checkout}"
: "${DEPTH_PRO_BOUNDARY_REPO:?Set DEPTH_PRO_BOUNDARY_REPO to the boundary evaluator checkout}"

OUTPUT_ROOT=${OUTPUT_ROOT:-outputs/sintel_hplus}
PYTHON_BIN=${PYTHON_BIN:-.venv/bin/python}
DEPTH_PRO_PYTHON=${DEPTH_PRO_PYTHON:-$DEPTH_PRO_2_REPO/.venv/bin/python}
export OPENBLAS_NUM_THREADS=${OPENBLAS_NUM_THREADS:-2}
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2}
export PYTHONPATH=${PYTHONPATH:-src}

if [[ ${1:-} == score ]]; then
    for method in hplus fused; do
        filename=depths.npy
        [[ $method != hplus ]] || filename=inverse_depths_metric.npz
        "$PYTHON_BIN" scripts/internal/sintel/score_sintel.py \
            --dataset "$SINTEL_DATASET" --videos "$SINTEL_VIDEOS" \
            --predictions "$OUTPUT_ROOT/$method" --filename "$filename" \
            --domain inverse --boundary-repo "$DEPTH_PRO_BOUNDARY_REPO" \
            --jobs "${SCORE_JOBS:-1}" --output "$OUTPUT_ROOT/$method.json"
    done
    exit 0
fi

shard=${1:-0}
parts=${2:-1}
index=0
for video in "$SINTEL_VIDEOS"/*.mkv; do
    sequence=${video##*/}
    sequence=${sequence%.mkv}
    index=$((index + 1))
    (( (index - 1) % parts == shard )) || continue

    frames="$SINTEL_FRAMES/$sequence"
    flows="$RAFT_PAIRS/$sequence/flows.npz"
    hplus="$OUTPUT_ROOT/hplus/$sequence"
    fused="$OUTPUT_ROOT/fused/$sequence"
    frame_count=$(find "$frames" -maxdepth 1 -name '*.png' | wc -l | tr -d ' ')
    mkdir -p "$hplus" "$fused"

    if [[ ! -s "$hplus/inverse_depths_metric.npz" ]]; then
        "$DEPTH_PRO_PYTHON" scripts/internal/video/run_depth_pro_2.py \
            --repo "$DEPTH_PRO_2_REPO" --video "$video" --output-dir "$hplus" \
            --model depthpro2-h --window 50 --overlap 0 \
            --expected-frames "$frame_count" > "$hplus/inference.log" 2>&1
    fi
    if [[ ! -s "$fused/depths.npy" ]]; then
        "$PYTHON_BIN" scripts/internal/sintel/run_bidirectional_fusion.py \
            --frames "$frames" --depths "$hplus/inverse_depths_metric.npz" \
            --flow-pairs "$flows" --output "$fused/depths.npy" \
            --max-frames "$frame_count" --alpha 0.45 \
            --motion-scale-pixels 80 > "$fused/fusion.log" 2>&1
    fi
    printf '%s %s\n' "$sequence" "$frame_count"
done
