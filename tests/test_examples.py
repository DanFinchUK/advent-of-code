from types import SimpleNamespace

import pytest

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


def test_extra_examples_are_added_after_scraped_ones():
    extra = [Example("mine", None, "1")]
    puzzle = SimpleNamespace(examples=[Example("scraped", "2")])

    module = solution(lambda d: 0, EXTRA_EXAMPLES=extra)

    assert examples_for(module, puzzle) == puzzle.examples + extra


def test_extra_examples_are_added_after_an_override():
    override = [Example("fixed", "1")]
    extra = [Example("mine", None, "2")]
    puzzle = SimpleNamespace(examples=[Example("scraped", "3")])

    module = solution(lambda d: 0, EXAMPLES=override, EXTRA_EXAMPLES=extra)

    assert examples_for(module, puzzle) == override + extra


def test_report_counts_failures_and_errors(capsys):
    results = [
        ExampleResult(0, "a", "3", 3, None),
        ExampleResult(0, "b", "6", 7, None),
        ExampleResult(1, "a", "1", None, "ValueError('boom')"),
        ExampleResult(1, "b", None, 5, None),
    ]

    assert report(results) == 2
    out = capsys.readouterr().out
    assert "part a\n  example 1: pass (3)\n" in out
    assert "part b\n  example 1: fail: expected 6, got 7\n" in out
    assert "boom" in out


def test_report_leaves_out_examples_without_an_answer_for_that_part(capsys):
    results = [
        ExampleResult(0, "a", "16", 16, None),
        ExampleResult(0, "b", None, None, None),
        ExampleResult(1, "a", None, None, None),
        ExampleResult(1, "b", "32", 32, None),
    ]

    report(results)
    out = capsys.readouterr().out
    assert "example 2" not in out.split("part b")[0]
    assert "example 1" not in out.split("part b")[1]
    assert "no example answer" not in out


def test_report_summarises_an_unsolved_part_on_one_line(capsys):
    results = [
        ExampleResult(0, "a", "16", 16, None),
        ExampleResult(0, "b", None, None, None),
        ExampleResult(4, "a", None, None, None),
        ExampleResult(4, "b", "32", None, None),
        ExampleResult(5, "a", None, None, None),
        ExampleResult(5, "b", "33", None, None),
    ]

    report(results)
    out = capsys.readouterr().out
    assert "part b: not solved yet (examples 5, 6)\n" in out
    assert "32" not in out and "33" not in out


def test_report_says_when_a_part_has_no_examples(capsys):
    report(
        [ExampleResult(0, "a", "16", 16, None), ExampleResult(0, "b", None, None, None)]
    )

    assert "part b: no examples yet\n" in capsys.readouterr().out


def test_part_is_not_run_on_example_without_its_answer():
    def part_a(data):
        raise AssertionError("part a ran on the part b example")

    results = check_examples(
        solution(part_a, lambda data: 2), [Example("x", None, "2")]
    )

    assert statuses(results) == [("a", "skip"), ("b", "pass")]


def test_error_shows_where_in_the_day_file():
    def broken(data):
        return [][0]

    [result, _] = check_examples(solution(broken), [Example("abc", "3")])

    assert "IndexError" in result.error
    assert "in broken" in result.error


def test_results_carry_the_example_extra():
    example = Example("abc", "3", extra={"steps": 10})

    [result_a, _] = check_examples(solution(lambda data: 3), [example])

    assert result_a.extra == {"steps": 10}


def test_report_shows_each_examples_extra_once_before_the_parts(capsys):
    extra = {"x1": 11, "pk": 7}
    report(
        [
            ExampleResult(0, "a", "3", 3, None, extra),
            ExampleResult(0, "b", "12,22", None, None, extra),
            ExampleResult(1, "a", "4", 4, None, {"pk": 9}),
            ExampleResult(1, "b", None, None, None, {"pk": 9}),
        ]
    )

    out = capsys.readouterr().out
    assert out.startswith(
        "example 1 aocd.extra: x1=11, pk=7\nexample 2 aocd.extra: pk=9\npart a\n"
    )
    assert out.count("aocd.extra") == 2


def test_report_leaves_out_extra_when_there_is_none(capsys):
    report(
        [ExampleResult(0, "a", "3", 3, None), ExampleResult(0, "b", None, None, None)]
    )

    assert "extra" not in capsys.readouterr().out


def deep_failure(data):
    def outermost():
        return middle()

    def middle():
        return innermost()

    def innermost():
        return {}["SHOVEL"]

    return outermost()


def test_error_keeps_only_the_last_few_frames(monkeypatch):
    monkeypatch.delenv("AOCTOOLS_VERBOSE", raising=False)

    [result, _] = check_examples(solution(deep_failure), [Example("abc", "3")])

    assert "in innermost" in result.error
    assert "in deep_failure" not in result.error


def test_verbose_error_shows_every_frame(monkeypatch):
    monkeypatch.setenv("AOCTOOLS_VERBOSE", "1")

    [result, _] = check_examples(solution(deep_failure), [Example("abc", "3")])

    assert "in deep_failure" in result.error
    assert "in innermost" in result.error
