"""Keep aocd-example-parser current during December.

The parser ships its table of hand-checked examples inside the package and
gets a new release every few days while an event runs, so `day --test`
upgrades it once a day before reading examples.
"""

import importlib.metadata
import os
import subprocess
from datetime import date
from pathlib import Path

from aoctools.paths import REPO_ROOT

PACKAGE = "aocd-example-parser"


def stamp_path(root: Path = REPO_ROOT) -> Path:
    """Records the last day we checked; lives in the venv so it's never committed."""
    return root / ".venv" / "aoc-example-parser-checked"


def update_due(today: date, stamp: Path) -> bool:
    if today.month != 12:
        return False
    try:
        return stamp.read_text().strip() != today.isoformat()
    except FileNotFoundError:
        return True


def update_parser(
    today: date,
    stamp: Path,
    run=subprocess.run,
    version=importlib.metadata.version,
) -> None:
    if not update_due(today, stamp):
        return
    before = version(PACKAGE)
    # `uv run` sets UV to the uv binary it was started with.
    uv = os.environ.get("UV", "uv")
    try:
        for command in (["lock", "--upgrade-package", PACKAGE], ["sync"]):
            run([uv, *command], cwd=REPO_ROOT, check=True, capture_output=True)
    except (subprocess.CalledProcessError, OSError):
        print(f"Couldn't update {PACKAGE} (offline?); using {before}")
        return
    stamp.parent.mkdir(parents=True, exist_ok=True)
    stamp.write_text(today.isoformat())
    after = version(PACKAGE)
    if after != before:
        print(f"Updated {PACKAGE} {before} -> {after}; commit uv.lock")
