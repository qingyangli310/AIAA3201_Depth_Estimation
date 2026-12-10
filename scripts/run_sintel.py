#!/usr/bin/env python3
"""Apply configured two-sided same-layer fusion to one Sintel sequence."""

import argparse
from pathlib import Path

from _entrypoint import load_config, run_script, value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/sintel_same_layer.yaml"))
    parser.add_argument("--frames", type=Path, required=True)
    parser.add_argument("--depths", type=Path, required=True)
    parser.add_argument("--flow-pairs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    config = load_config(args.config)
    command = [
        "--frames", str(args.frames), "--depths", str(args.depths),
        "--flow-pairs", str(args.flow_pairs), "--output", str(args.output),
        "--max-frames", str(value(config, "data.max_frames", 50)),
        "--alpha", str(value(config, "fusion.alpha", 0.45)),
        "--fb-threshold", str(value(config, "fusion.fb_threshold", 1.5)),
        "--photo-threshold", str(value(config, "fusion.photo_threshold", 0.08)),
        "--depth-threshold", str(value(config, "fusion.depth_threshold", 0.08)),
        "--motion-scale-pixels", str(value(config, "fusion.motion_scale_pixels", 80)),
    ]
    if value(config, "sampling.enabled", True):
        command += [
            "--same-layer-warp",
            "--edge-ratio", str(value(config, "sampling.edge_ratio", 1.15)),
            "--match-ratio", str(value(config, "sampling.match_ratio", 1.15)),
            "--minimum-layer-weight", str(value(config, "sampling.minimum_layer_weight", 0.25)),
        ]
    if value(config, "fusion.boundary_protection", False):
        command.append("--boundary-protection")
    run_script("scripts/internal/sintel/run_bidirectional_fusion.py", command)


if __name__ == "__main__":
    main()

