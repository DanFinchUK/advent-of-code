import pytest

from aoctools.loader import load_solution
from aoctools.scaffold import create_day


def test_creates_stub_in_new_year_folder(tmp_path):
    path = create_day(2026, 2, tmp_path)

    assert path == tmp_path / "2026" / "day02.py"
    assert "def part_a(data: str) -> int:" in path.read_text()


def test_stub_parts_return_none(tmp_path):
    create_day(2026, 2, tmp_path)
    module = load_solution(2026, 2, tmp_path)

    assert (module.part_a("x"), module.part_b("x")) == (None, None)


def test_refuses_to_overwrite(tmp_path):
    create_day(2026, 2, tmp_path)
    with pytest.raises(FileExistsError):
        create_day(2026, 2, tmp_path)
