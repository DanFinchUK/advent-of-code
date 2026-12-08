"""`uv run day`: create today's solution file, or run it.

uv run day              first time: create YYYY/dayNN.py; after: run and submit
uv run day --test       run against the puzzle's examples instead
uv run day --no-submit  run on real input without submitting
uv run day 5 -y 2025    another day or year
uv run day -v           show whole tracebacks when a part fails
"""

import argparse
import sys
import traceback
from datetime import datetime

from aocd.models import Puzzle
from aocd.models import _load_users as load_users
from aocd.runner import run_for
from aocd.utils import AOC_TZ

from aoctools import verbose
from aoctools.examples import check_examples, examples_for, report
from aoctools.loader import load_solution
from aoctools.parser_update import stamp_path, update_parser
from aoctools.paths import REPO_ROOT, solution_path
from aoctools.scaffold import create_day

PLUGIN = "repo"


def days_in_event(year: int) -> int:
    """Events ran 25 days until 2025 cut them to 12."""
    return 12 if year >= 2025 else 25


def now() -> datetime:
    return datetime.now(AOC_TZ)


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    today = now()
    in_december = today.month == 12
    parser = argparse.ArgumentParser(
        prog="day", description="Create or run an Advent of Code day."
    )
    parser.add_argument(
        "day", nargs="?", type=int, help="puzzle day (default: today, in December)"
    )
    parser.add_argument(
        "-y", "--year", type=int, help="puzzle year (default: the latest event)"
    )
    parser.add_argument(
        "--test", action="store_true", help="run against the puzzle's examples"
    )
    parser.add_argument("--no-submit", action="store_true", help="don't submit answers")
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="show the whole traceback when a part fails",
    )
    args = parser.parse_args(argv)

    if args.year is None:
        args.year = today.year if in_december else today.year - 1
    last_day = days_in_event(args.year)
    if args.day is None:
        if not in_december:
            parser.error("it's not December, so say which day: uv run day 5")
        if today.day > last_day:
            parser.error(
                f"the {args.year} event is over after day {last_day}, "
                "so say which day: uv run day 5"
            )
        args.day = today.day
    if not 1 <= args.day <= last_day:
        parser.error(f"{args.year} has days 1 to {last_day}, not {args.day}")
    unlocks = datetime(args.year, 12, args.day, tzinfo=AOC_TZ)
    if unlocks > today:
        parser.error(f"{args.year} day {args.day} isn't out yet")
    return args


def create(year: int, day: int) -> int:
    path = create_day(year, day, REPO_ROOT)
    print(f"Created {path.relative_to(REPO_ROOT)}")
    print(f"Puzzle: https://adventofcode.com/{year}/day/{day}")
    return 0


def test(year: int, day: int) -> int:
    update_parser(now().date(), stamp_path(REPO_ROOT))
    try:
        module = load_solution(year, day, REPO_ROOT)
    except Exception:
        traceback.print_exc(limit=-3)
        return 1
    examples = examples_for(module, Puzzle(year, day))
    if not examples:
        print(
            "aocd found no examples for this puzzle. "
            "Add EXAMPLES or EXTRA_EXAMPLES to the day file (see the comment at its top)."
        )
        return 1
    return 1 if report(check_examples(module, examples)) else 0


def run(year: int, day: int, submit: bool) -> int:
    failures = run_for(
        plugs=[PLUGIN],
        years=[year],
        days=[day],
        datasets=load_users(),
        autosubmit=submit,
    )
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.verbose:
        verbose.turn_on()
    if not solution_path(args.year, args.day, REPO_ROOT).exists():
        return create(args.year, args.day)
    if args.test:
        return test(args.year, args.day)
    return run(args.year, args.day, submit=not args.no_submit)


if __name__ == "__main__":
    sys.exit(main())
