from aoctools.loader import load_solution


def write(root, year, day, body):
    path = root / str(year) / f"day{day:02d}.py"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)


def test_same_day_in_two_years_loads_separate_modules(tmp_path):
    write(tmp_path, 2023, 5, "VALUE = 2023\n")
    write(tmp_path, 2024, 5, "VALUE = 2024\n")

    first = load_solution(2023, 5, tmp_path)
    second = load_solution(2024, 5, tmp_path)

    assert (first.VALUE, second.VALUE) == (2023, 2024)


def test_main_guard_does_not_run(tmp_path):
    write(
        tmp_path,
        2026,
        1,
        "if __name__ == '__main__':\n    raise SystemExit('ran')\nOK = True\n",
    )

    assert load_solution(2026, 1, tmp_path).OK


def test_dataclasses_work_in_loaded_module(tmp_path):
    write(
        tmp_path,
        2026,
        3,
        "from dataclasses import dataclass\n@dataclass\nclass Point:\n    x: int\n",
    )

    assert load_solution(2026, 3, tmp_path).Point(1).x == 1
