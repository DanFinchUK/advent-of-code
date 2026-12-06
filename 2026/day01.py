# from aocd.examples import Example
#
# Uncomment to override the examples aocd scrapes from the puzzle page:
# EXAMPLES = [Example(input_data="""...""", answer_a="...", answer_b="...")]

import operator
import functools
from collections import Counter


def part_a(data: str) -> int:
    counts = Counter(map(int, data.splitlines()))
    return functools.reduce(operator.mul, [k for k, v in counts.most_common(3)])


def part_b(data: str) -> int:
    counts = Counter(map(int, data.splitlines()))
    return functools.reduce(operator.mul, [k for k, v in counts.most_common()[-3:]])
