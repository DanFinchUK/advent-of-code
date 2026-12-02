"""Check a day's solution against the puzzle's worked examples."""

import json
import os
from dataclasses import dataclass
from types import ModuleType
from typing import Literal

from aocd.examples import Example

from aoctools.plugin import parts

Status = Literal["pass", "fail", "skip", "error"]


@dataclass(frozen=True)
class ExampleResult:
    index: int
    part: str
    expected: str | None
    actual: object
    error: str | None

    @property
    def status(self) -> Status:
        if self.error is not None:
            return "error"
        if self.expected is None or self.actual is None:
            return "skip"
        return "pass" if str(self.actual) == str(self.expected) else "fail"


def examples_for(module: ModuleType, puzzle) -> list[Example]:
    """The file's own EXAMPLES if it has them, otherwise what aocd scraped."""
    override = getattr(module, "EXAMPLES", None)
    return list(override) if override is not None else puzzle.examples


def run_part(part, example: Example) -> tuple[object, str | None]:
    # Some puzzles use smaller parameters for examples; aocd exposes those the
    # same way its own runner does.
    if example.extra:
        os.environ["AOCD_EXTRA"] = json.dumps(example.extra)
    try:
        return part(example.input_data), None
    except Exception as err:
        return None, repr(err)
    finally:
        os.environ.pop("AOCD_EXTRA", None)


def check_examples(module: ModuleType, examples: list[Example]) -> list[ExampleResult]:
    results = []
    for index, example in enumerate(examples):
        for name, part, expected in zip("ab", parts(module), example.answers):
            actual, error = run_part(part, example)
            results.append(ExampleResult(index, name, expected, actual, error))
    return results


def describe(result: ExampleResult) -> str:
    match result.status:
        case "pass":
            return f"pass ({result.actual})"
        case "fail":
            return f"fail: expected {result.expected}, got {result.actual}"
        case "error":
            return f"error: {result.error}"
        case _:
            reason = "no example answer" if result.expected is None else "not solved yet"
            return f"skip ({reason})"


def report(results: list[ExampleResult]) -> int:
    """Print one line per result; return how many failed or errored."""
    for result in results:
        print(f"example {result.index + 1} part {result.part}: {describe(result)}")
    return sum(result.status in ("fail", "error") for result in results)
