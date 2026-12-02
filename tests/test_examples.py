from types import SimpleNamespace

from aocd.examples import Example

from aoctools.examples import ExampleResult, check_examples, examples_for, report


def solution(part_a, part_b=lambda data: None, **extra):
    return SimpleNamespace(part_a=part_a, part_b=part_b, __file__="day.py", **extra)


def statuses(results):
    return [(r.part, r.status) for r in results]


def test_matching_answer_passes():
    module = solution(lambda data: len(data), lambda data: 6)
    results = check_examples(module, [Example("abc", "3", "6")])

    assert statuses(results) == [("a", "pass"), ("b", "pass")]


def test_wrong_answer_fails():
    results = check_examples(solution(lambda data: 4), [Example("abc", "3")])

    assert statuses(results) == [("a", "fail"), ("b", "skip")]


def test_unwritten_part_is_skipped_not_failed():
    results = check_examples(solution(lambda data: 3), [Example("abc", "3", "6")])

    assert statuses(results) == [("a", "pass"), ("b", "skip")]


def test_exception_is_reported_as_error():
    def broken(data):
        raise ValueError("boom")

    [result_a, result_b] = check_examples(solution(broken), [Example("abc", "3")])

    assert result_a.status == "error"
    assert "boom" in result_a.error
    assert result_b.status == "skip"


def test_file_examples_override_scraped_ones():
    override = [Example("mine", "1")]
    puzzle = SimpleNamespace(examples=[Example("scraped", "2")])

    assert examples_for(solution(lambda d: 0, EXAMPLES=override), puzzle) == override
    assert examples_for(solution(lambda d: 0), puzzle) == puzzle.examples


def test_report_counts_failures_and_errors(capsys):
    results = [
        ExampleResult(0, "a", "3", 3, None),
        ExampleResult(0, "b", "6", 7, None),
        ExampleResult(1, "a", "1", None, "ValueError('boom')"),
        ExampleResult(1, "b", None, 5, None),
    ]

    assert report(results) == 2
    out = capsys.readouterr().out
    assert "example 1 part a: pass (3)" in out
    assert "example 1 part b: fail: expected 6, got 7" in out
    assert "boom" in out


def test_part_is_not_run_on_example_without_its_answer():
    def part_a(data):
        raise AssertionError("part a ran on the part b example")

    results = check_examples(solution(part_a, lambda data: 2), [Example("x", None, "2")])

    assert statuses(results) == [("a", "skip"), ("b", "pass")]


def test_error_shows_where_in_the_day_file():
    def broken(data):
        return [][0]

    [result, _] = check_examples(solution(broken), [Example("abc", "3")])

    assert "IndexError" in result.error
    assert "in broken" in result.error
