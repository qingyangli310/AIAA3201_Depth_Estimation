#!/usr/bin/env python3
"""Evaluate a directory of Sintel predictions with the project scorer."""

import argparse
from pathlib import Path

from _entrypoint import load_config, run_script, value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/sintel_same_layer.yaml"))
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--videos", type=Path, required=True)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--boundary-repo", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sequence", action="append")
    args = parser.parse_args()
    config = load_config(args.config)
    command = [
        "--dataset", str(args.dataset), "--videos", str(args.videos),
        "--predictions", str(args.predictions),
        "--filename", str(value(config, "evaluation.filename", "depths.npy")),
        "--domain", str(value(config, "evaluation.domain", "inverse")),
        "--boundary-repo", str(args.boundary_repo),
        "--jobs", str(value(config, "evaluation.jobs", 1)),
        "--output", str(args.output),
    ]
    for sequence in args.sequence or []:
        command += ["--sequence", sequence]
    run_script("scripts/internal/sintel/score_sintel.py", command)


if __name__ == "__main__":
    main()

