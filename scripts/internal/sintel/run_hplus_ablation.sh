#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$ROOT_DIR"

: "${SINTEL_FRAMES:?Set SINTEL_FRAMES to one frame directory per sequence}"
: "${RAFT_PAIRS:?Set RAFT_PAIRS to one flows.npz per sequence}"

OUTPUT_ROOT=${OUTPUT_ROOT:-outputs/sintel_hplus}
PYTHON_BIN=${PYTHON_BIN:-.venv/bin/python}
export PYTHONPATH=${PYTHONPATH:-src}

run_variant() {
    local name=$1
    shift
    for baseline in "$OUTPUT_ROOT"/hplus/*; do
        [[ -d $baseline ]] || continue
        local sequence=${baseline##*/}
        local output="$OUTPUT_ROOT/ablation/$name/$sequence"
        mkdir -p "$output"
        if [[ ! -s "$output/depths.npy" ]]; then
            "$PYTHON_BIN" scripts/internal/sintel/run_bidirectional_fusion.py \
                --frames "$SINTEL_FRAMES/$sequence" \
                --depths "$baseline/inverse_depths_metric.npz" \
                --flow-pairs "$RAFT_PAIRS/$sequence/flows.npz" \
                --output "$output/depths.npy" --alpha 0.45 "$@" \
                > "$output/run.log" 2>&1
        fi
        printf '%s %s\n' "$name" "$sequence"
    done
}

run_variant ordinary --motion-scale-pixels 80
run_variant boundary_gate --motion-scale-pixels 80 --boundary-protection
run_variant same_layer --motion-scale-pixels 80 --same-layer-warp
