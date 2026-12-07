"""aocd runner plugin: lets `aoc` and `uv run day` call our solutions."""

import sys
import traceback
from collections.abc import Callable
from types import ModuleType

from aoctools import verbose
from aoctools.loader import load_solution

Part = Callable[[str], object]


def parts(module: ModuleType) -> tuple[Part, Part]:
    """Return the two part functions, adapting the 2022-2024 `Day` class style."""
    if hasattr(module, "part_a"):
        return module.part_a, module.part_b
    day_class = getattr(module, "Day", None)
    if day_class is not None:
        return (
            lambda data: day_class(data).run_step_1(),
            lambda data: day_class(data).run_step_2(),
        )
    raise AttributeError(
        f"{module.__file__} defines neither part_a/part_b nor a Day class"
    )


def solve(year: int, day: int, data: str) -> tuple[object, object]:
    part_a, part_b = parts(load_solution(year, day))
    try:
        return part_a(data), part_b(data)
    except Exception:
        # aocd cuts errors down to one line, so print the whole traceback first.
        if verbose.is_on():
            # Start below aocd's progress line rather than on the end of it.
            print(file=sys.stderr)
            traceback.print_exc()
        raise
