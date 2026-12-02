import re


def parse_ranges(data: str) -> list[range]:
    ranges = []
    for r in data.split(","):
        start, end = map(int, r.split("-"))
        ranges.append(range(start, end + 1))  # Ranges in the puzzle are inclusive
    return ranges


def part_a(data: str) -> int:
    result = 0
    for values in parse_ranges(data):
        for value in values:
            if re.fullmatch(r"\b(\d+)\1\b", str(value)):
                result += value
    return result


def part_b(data: str) -> int:
    result = 0
    for values in parse_ranges(data):
        for value in values:
            if re.fullmatch(r"\b(\d+)\1+\b", str(value)):
                result += value
    return result
