# from aocd.examples import Example
#
# Uncomment to override the examples aocd scrapes from the puzzle page:
# EXAMPLES = [Example(input_data="""...""", answer_a="...", answer_b="...")]


def determine_solution_length(data):
    return next(
        width
        for width in range(1, len(data) + 1)
        if all(len(set(data[col::width]) - {"?"}) <= 1 for col in range(width))
    )


def part_a(data: str) -> int:
    return sum(determine_solution_length(line) for line in data.splitlines())


def part_b(data: str) -> int:
    data = data.replace("\n", "")
    return determine_solution_length(data)
