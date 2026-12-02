from utils.ranges import merge_ranges


def parse(data: str) -> tuple[list[range], list[int]]:
    fresh_ranges, ingredients = data.split("\n\n")
    ingredients = list(map(int, ingredients.splitlines()))

    ranges = []
    for str_range in fresh_ranges.splitlines():
        minval, maxval = map(int, str_range.split("-"))
        # Be sure to make it inclusive at the top
        ranges.append(range(minval, maxval + 1))

    return ranges, ingredients


def part_a(data: str) -> int:
    ranges, ingredients = parse(data)

    fresh_ingredients = [
        ingredient for ingredient in ingredients if any(ingredient in r for r in ranges)
    ]
    return len(fresh_ingredients)


def part_b(data: str) -> int:
    ranges, _ = parse(data)
    merged_ranges = merge_ranges(ranges)
    return sum(len(r) for r in merged_ranges)
