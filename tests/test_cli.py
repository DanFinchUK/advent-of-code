import os
from datetime import datetime
from types import SimpleNamespace

import pytest
from aocd.examples import Example
from aocd.utils import AOC_TZ

from aoctools import cli


@pytest.fixture
def env(tmp_path, monkeypatch):
    calls = SimpleNamespace(run_for=[], puzzles=[])

    def fake_run_for(**kwargs):
        calls.run_for.append(kwargs)
        return 0

    def fake_puzzle(year, day):
        calls.puzzles.append((year, day))
        return SimpleNamespace(examples=[Example("abc", "3", "6")])

    monkeypatch.setattr(cli, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(cli, "run_for", fake_run_for)
    monkeypatch.setattr(cli, "Puzzle", fake_puzzle)
    monkeypatch.setattr(cli, "load_users", lambda: {"default": "token"})
    monkeypatch.setattr(cli, "update_parser", lambda today, stamp: None)
    monkeypatch.setattr(cli, "now", lambda: datetime(2026, 12, 2, 9, tzinfo=AOC_TZ))
    calls.root = tmp_path
    return calls


def write_day(root, body, year=2026, day=2):
    path = root / str(year) / f"day{day:02d}.py"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)


def test_first_run_creates_todays_file_and_runs_nothing(env, capsys):
    assert cli.main([]) == 0

    assert (env.root / "2026" / "day02.py").exists()
    assert env.run_for == []
    assert "https://adventofcode.com/2026/day/2" in capsys.readouterr().out


def test_test_flag_on_missing_file_also_just_creates(env):
    assert cli.main(["--test"]) == 0

    assert (env.root / "2026" / "day02.py").exists()
    assert env.puzzles == []


def test_existing_file_runs_and_submits(env):
    write_day(env.root, "def part_a(d): return 1\ndef part_b(d): return 2\n")

    assert cli.main([]) == 0

    [call] = env.run_for
    assert (call["years"], call["days"], call["plugs"]) == ([2026], [2], ["repo"])
    assert call["autosubmit"] is True


def test_no_submit_flag(env):
    write_day(env.root, "def part_a(d): return 1\ndef part_b(d): return 2\n")

    cli.main(["--no-submit"])

    assert env.run_for[0]["autosubmit"] is False


def test_test_flag_checks_examples(env, capsys):
    write_day(env.root, "def part_a(d): return len(d)\ndef part_b(d): return 6\n")

    assert cli.main(["--test"]) == 0

    assert env.run_for == []
    assert "part b\n  example 1: pass (6)\n" in capsys.readouterr().out


def test_failing_example_exits_non_zero(env):
    write_day(env.root, "def part_a(d): return 99\ndef part_b(d): return None\n")

    assert cli.main(["--test"]) == 1


def test_no_examples_available_is_an_error(env, monkeypatch, capsys):
    monkeypatch.setattr(cli, "Puzzle", lambda y, d: SimpleNamespace(examples=[]))
    write_day(env.root, "def part_a(d): return 1\ndef part_b(d): return 2\n")

    assert cli.main(["--test"]) == 1
    assert "EXAMPLES" in capsys.readouterr().out


def test_solution_that_fails_to_import_is_reported(env, capsys):
    write_day(env.root, "raise ValueError('bad file')\n")

    assert cli.main(["--test"]) == 1
    assert "bad file" in capsys.readouterr().err


def test_day_and_year_arguments(env):
    write_day(env.root, "def part_a(d): return 1\ndef part_b(d): return 2\n", 2025, 5)

    cli.main(["5", "-y", "2025"])

    assert (env.run_for[0]["years"], env.run_for[0]["days"]) == ([2025], [5])


def test_day_required_outside_december(env, monkeypatch):
    monkeypatch.setattr(cli, "now", lambda: datetime(2027, 3, 1, tzinfo=AOC_TZ))

    with pytest.raises(SystemExit) as exit_info:
        cli.main([])
    assert exit_info.value.code == 2


def test_outside_december_defaults_to_last_event(env, monkeypatch):
    monkeypatch.setattr(cli, "now", lambda: datetime(2027, 3, 1, tzinfo=AOC_TZ))

    cli.main(["4"])

    assert (env.root / "2026" / "day04.py").exists()


def test_future_puzzle_is_refused(env):
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["9"])
    assert exit_info.value.code == 2
    assert not (env.root / "2026" / "day09.py").exists()


def test_day_past_end_of_twelve_day_event_is_refused(env, monkeypatch):
    monkeypatch.setattr(cli, "now", lambda: datetime(2026, 12, 20, tzinfo=AOC_TZ))

    with pytest.raises(SystemExit) as exit_info:
        cli.main(["13"])
    assert exit_info.value.code == 2
    assert not (env.root / "2026" / "day13.py").exists()


def test_default_day_after_event_ends_asks_for_a_day(env, monkeypatch, capsys):
    monkeypatch.setattr(cli, "now", lambda: datetime(2026, 12, 20, tzinfo=AOC_TZ))

    with pytest.raises(SystemExit):
        cli.main([])
    assert "over" in capsys.readouterr().err


def test_older_events_still_have_25_days(env):
    write_day(env.root, "def part_a(d): return 1\ndef part_b(d): return 2\n", 2023, 25)

    cli.main(["25", "-y", "2023"])

    assert env.run_for[0]["days"] == [25]


def test_test_flag_checks_parser_before_examples(env, monkeypatch):
    order = []
    monkeypatch.setattr(
        cli, "update_parser", lambda today, stamp: order.append("update")
    )
    original = cli.Puzzle
    monkeypatch.setattr(
        cli, "Puzzle", lambda y, d: order.append("examples") or original(y, d)
    )
    write_day(env.root, "def part_a(d): return 3\ndef part_b(d): return 6\n")

    cli.main(["--test"])

    assert order == ["update", "examples"]


def test_real_run_does_not_check_parser(env, monkeypatch):
    calls = []
    monkeypatch.setattr(cli, "update_parser", lambda today, stamp: calls.append(1))
    write_day(env.root, "def part_a(d): return 3\ndef part_b(d): return 6\n")

    cli.main([])

    assert calls == []


@pytest.mark.parametrize("flag", ["-v", "--verbose"])
def test_verbose_flag_turns_on_full_tracebacks(env, monkeypatch, flag):
    monkeypatch.delenv("AOCTOOLS_VERBOSE", raising=False)
    write_day(env.root, "def part_a(d): return 1\ndef part_b(d): return 2\n")

    cli.main([flag, "--no-submit"])

    assert os.environ.get("AOCTOOLS_VERBOSE") == "1"


def test_tracebacks_stay_short_without_verbose(env, monkeypatch):
    monkeypatch.delenv("AOCTOOLS_VERBOSE", raising=False)
    write_day(env.root, "def part_a(d): return 1\ndef part_b(d): return 2\n")

    cli.main(["--no-submit"])

    assert "AOCTOOLS_VERBOSE" not in os.environ
