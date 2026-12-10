#!/usr/bin/env python3
"""Run configured RGB-only UniDepthV2 inference on NYU Depth V2."""

import argparse
from pathlib import Path

from _entrypoint import load_config, run_script, value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/nyu_unidepth.yaml"))
    parser.add_argument("--split", choices=("train", "test"))
    parser.add_argument("--limit", type=int)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check-data", action="store_true")
    args = parser.parse_args()
    config = load_config(args.config)
    command = ["--data-dir", str(value(config, "data.root", "data/nyu"))]
    if args.check_data:
        command.append("--check-data")
    else:
        command += [
            "--split", args.split or str(value(config, "data.split", "train")),
            "--limit", str(args.limit if args.limit is not None else value(config, "data.limit", 0)),
            "--output", str(args.output or value(config, "output.directory", "outputs/nyu_unidepth")),
            "--model", str(value(config, "model.id", "lpiccinelli/unidepth-v2-vits14")),
            "--device", str(value(config, "runtime.device", "cuda")),
            "--resolution-level", str(value(config, "model.resolution_level", 3)),
            "--visualize", str(value(config, "output.preview_images", 3)),
        ]
    run_script("scripts/internal/static/run_nyu_inference.py", command)


if __name__ == "__main__":
    main()

