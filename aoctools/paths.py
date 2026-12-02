"""Where solution files live."""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def solution_path(year: int, day: int, root: Path = REPO_ROOT) -> Path:
    return root / str(year) / f"day{day:02d}.py"
