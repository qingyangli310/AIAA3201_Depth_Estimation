#!/usr/bin/env python3
"""Run one configured course-video baseline on the shared 70-frame clip."""

import argparse
from pathlib import Path

from _entrypoint import load_config, run_script, value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("framewise", "video"))
    parser.add_argument("--config", type=Path, default=Path("configs/course_video.yaml"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    config = load_config(args.config)
    frames = int(value(config, "data.frames", 70))
    if args.mode == "framewise":
        command = [
            "--repo", str(value(config, "models.depth_anything_repo")),
            "--frames", str(value(config, "data.frame_directory")),
            "--output-dir", str(args.output or value(config, "output.framewise")),
            "--encoder", str(value(config, "framewise.encoder", "vits")),
            "--input-size", str(value(config, "framewise.input_size", 518)),
            "--max-frames", str(frames),
            "--warmup-frames", str(value(config, "runtime.warmup_frames", 3)),
        ]
        if value(config, "runtime.require_cuda", True):
            command.append("--require-cuda")
        run_script("scripts/internal/video/run_depth_anything_v2.py", command)
    else:
        command = [
            "--repo", str(value(config, "models.video_depth_anything_repo")),
            "--video", str(value(config, "data.video")),
            "--output-dir", str(args.output or value(config, "output.video")),
            "--encoder", str(value(config, "video.encoder", "vits")),
            "--input-size", str(value(config, "video.input_size", 518)),
            "--max-len", str(value(config, "data.requested_frames", 100)),
            "--max-res", str(value(config, "video.max_resolution", 640)),
        ]
        if frames < int(value(config, "data.requested_frames", 100)):
            command.append("--allow-short-clip")
        if value(config, "runtime.require_cuda", True):
            command.append("--require-cuda")
        run_script("scripts/internal/video/run_video_depth_anything.py", command)


if __name__ == "__main__":
    main()

