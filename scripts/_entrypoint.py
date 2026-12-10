"""Shared helpers for the five public experiment entry points."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).resolve().parents[1]


def load_config(path: Path) -> dict[str, Any]:
    """Load one YAML mapping and fail clearly on malformed configuration."""
    with path.open(encoding="utf-8") as stream:
        value = yaml.safe_load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"Expected a YAML mapping: {path}")
    return value


def value(config: dict[str, Any], dotted_key: str, default: Any = None) -> Any:
    current: Any = config
    for key in dotted_key.split("."):
        if not isinstance(current, dict) or key not in current:
            return default
        current = current[key]
    return current


def run_script(relative_path: str, arguments: list[str]) -> None:
    """Use the same interpreter and a real script path for worker processes."""
    result = subprocess.run([sys.executable, str(ROOT / relative_path), *arguments])
    if result.returncode:
        raise SystemExit(result.returncode)

