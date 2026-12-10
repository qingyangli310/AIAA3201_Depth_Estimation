#!/usr/bin/env python3
"""Run the configured Middlebury BM or SGBM baseline."""

import argparse
from pathlib import Path

from _entrypoint import load_config, run_script, value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/middlebury.yaml"))
    parser.add_argument("--method", choices=("bm", "sgbm"))
    parser.add_argument("--variant", choices=("baseline", "tuned"), default="tuned")
    parser.add_argument("--scene")
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    config = load_config(args.config)
    method = args.method or value(config, "method", "sgbm")
    command = [
        "--data-root", str(value(config, "data.root", "data/middlebury/trainingQ")),
        "--output", str(Path(value(config, f"output.{method}", f"outputs/middlebury/{method}")) / args.variant),
    ]
    parameters = value(config, f"parameters.{method}.{args.variant}", {})
    for name, parameter in parameters.items():
        command += ["--" + name.replace("_", "-"), str(parameter)]
    all_scenes = args.all or (args.scene is None and value(config, "data.all_scenes", True))
    command.extend(["--all"] if all_scenes else ["--scene", args.scene or "Adirondack"])
    target = "scripts/internal/static/run_stereo_bm.py" if method == "bm" else "scripts/internal/static/run_stereo_sgbm.py"
    run_script(target, command)


if __name__ == "__main__":
    main()

