"""Check a day's solution against the puzzle's worked examples."""

import json
import os
import traceback
from dataclasses import dataclass, field
from types import ModuleType
from typing import Literal

from aocd.examples import Example

from aoctools import verbose
from aoctools.plugin import parts

Status = Literal["pass", "fail", "skip", "error"]


@dataclass(frozen=True)
class ExampleResult:
    index: int
    part: str
    expected: str | None
    actual: object
    error: str | None
    extra: dict = field(default_factory=dict)

    @property
    def status(self) -> Status:
        if self.error is not None:
            return "error"
        if self.expected is None or self.actual is None:
            return "skip"
        return "pass" if str(self.actual) == str(self.expected) else "fail"


def examples_for(module: ModuleType, puzzle) -> list[Example]:
    """The file's own EXAMPLES if it has them, otherwise what aocd scraped,
    followed by any EXTRA_EXAMPLES."""
    override = getattr(module, "EXAMPLES", None)
    examples = list(override) if override is not None else list(puzzle.examples)
    return examples + list(getattr(module, "EXTRA_EXAMPLES", []))


def run_part(part, example: Example) -> tuple[object, str | None]:
    # Some puzzles use smaller parameters for examples; aocd exposes those the
    # same way its own runner does.
    if example.extra:
        os.environ["AOCD_EXTRA"] = json.dumps(example.extra)
    try:
        return part(example.input_data), None
    except Exception:
        limit = None if verbose.is_on() else -3
        return None, traceback.format_exc(limit=limit).rstrip()
    finally:
        os.environ.pop("AOCD_EXTRA", None)


def check_examples(module: ModuleType, examples: list[Example]) -> list[ExampleResult]:
    results = []
    for index, example in enumerate(examples):
        for name, part, expected in zip("ab", parts(module), example.answers):
            # Part 2 often has its own example that part 1 can't parse, so
            # only run a part on examples that have an answer for it.
            if expected is None:
                actual, error = None, None
            else:
                actual, error = run_part(part, example)
            results.append(
                ExampleResult(index, name, expected, actual, error, example.extra or {})
            )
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
            return "skip (returned None)"


def describe_extra(extra: dict) -> str:
    """The example's own parameters, which the part reads from aocd.extra."""
    return ", ".join(f"{key}={value}" for key, value in extra.items())


def report_part(name: str, results: list[ExampleResult]) -> None:
    # Only examples with an answer for this part test it.
    relevant = [result for result in results if result.expected is not None]
    numbers = ", ".join(str(result.index + 1) for result in relevant)
    if not relevant:
        print(f"part {name}: no examples yet")
    elif all(result.status == "skip" for result in relevant):
        label = "example" if len(relevant) == 1 else "examples"
        print(f"part {name}: not solved yet ({label} {numbers})")
    else:
        print(f"part {name}")
        for result in relevant:
            print(f"  example {result.index + 1}: {describe(result)}")


def report(results: list[ExampleResult]) -> int:
    """Print results grouped by part; return how many failed or errored."""
    # An example's extra values are the same for both parts, so list them once.
    extras = {result.index: result.extra for result in results if result.extra}
    for index, extra in extras.items():
        print(f"example {index + 1} aocd.extra: {describe_extra(extra)}")
    for name in "ab":
        report_part(name, [result for result in results if result.part == name])
    return sum(result.status in ("fail", "error") for result in results)
