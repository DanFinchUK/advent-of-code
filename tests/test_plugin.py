import pytest

from aoctools import plugin
from aoctools.loader import load_solution


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setattr(
        plugin, "load_solution", lambda y, d: load_solution(y, d, tmp_path)
    )
    return tmp_path


def write(root, body):
    path = root / "2026" / "day01.py"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)


def test_solve_calls_part_functions(root):
    write(
        root,
        "def part_a(data): return len(data)\ndef part_b(data): return data.upper()\n",
    )

    assert plugin.solve(2026, 1, "abc") == (3, "ABC")


def test_solve_adapts_day_class(root):
    write(
        root,
        "class Day:\n"
        "    def __init__(self, data): self.data = data\n"
        "    def run_step_1(self): return len(self.data)\n"
        "    def run_step_2(self): return self.data[::-1]\n",
    )

    assert plugin.solve(2026, 1, "abc") == (3, "cba")


def test_unsolved_part_stays_none(root):
    write(root, "def part_a(data): return 1\ndef part_b(data): return None\n")

    assert plugin.solve(2026, 1, "") == (1, None)


def test_file_without_parts_is_an_error(root):
    write(root, "X = 1\n")

    with pytest.raises(AttributeError, match="part_a"):
        plugin.solve(2026, 1, "")
