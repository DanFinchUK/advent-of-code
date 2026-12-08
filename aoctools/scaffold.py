"""Create a new day's solution file."""

from pathlib import Path

from aoctools.paths import REPO_ROOT, solution_path

STUB = '''\
# from aocd.examples import Example
#
# Uncomment to replace the examples aocd scrapes from the puzzle page:
# EXAMPLES = [Example(input_data="""...""", answer_a="...", answer_b="...")]
# or to add your own after them:
# EXTRA_EXAMPLES = [Example(input_data="""...""", answer_b="...")]


def part_a(data: str) -> int:
    return None


def part_b(data: str) -> int:
    return None
'''


def create_day(year: int, day: int, root: Path = REPO_ROOT) -> Path:
    path = solution_path(year, day, root)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as handle:
        handle.write(STUB)
    return path
