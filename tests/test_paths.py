from pathlib import Path

from aoctools.paths import REPO_ROOT, solution_path


def test_solution_path_is_zero_padded(tmp_path):
    assert solution_path(2026, 2, tmp_path) == tmp_path / "2026" / "day02.py"


def test_repo_root_is_this_checkout():
    assert REPO_ROOT == Path(__file__).resolve().parent.parent
