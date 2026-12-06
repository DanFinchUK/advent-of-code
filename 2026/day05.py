# from aocd.examples import Example
#
# Uncomment to override the examples aocd scrapes from the puzzle page:
# EXAMPLES = [Example(input_data="""...""", answer_a="...", answer_b="...")]


import itertools


def press_button(value: str, button) -> str:
    value = int(value)

    if button.startswith("*"):
        return str(value * int(button[1:]))

    if button.startswith("/"):
        return str(value // int(button[1:]))

    if "->" in button:
        left, right = button.split("->")
        if value < 10:
            return right
        return str(value).replace(left, right)

    if button == "oct":
        return oct(value)[2:]

    if button == "bksp":
        if value < 10:
            return "0"
        return str(value)[:-1]

    if value == 0:
        return button

    return str(value) + button


def generate_combinations(data: str, max_length=3):
    buttons = [button[1:-1] for button in data.split()]

    for length in range(1, max_length + 1):
        yield from itertools.product(buttons, repeat=length)


def part_a(data: str) -> int:
    combos = generate_combinations(data)

    results = {}
    for combo in combos:
        value = "0"

        for button in combo:
            value = press_button(value, button)

        results[int(value)] = combo

    return sum(results.keys())


def part_b(data: str) -> int:
    # We're limited to showing 4 digits, so our range is 0-9,999
    # and anything that would take us over 9,999 is irrelevant
    buttons = [button[1:-1] for button in data.split()]
    work: list[tuple[int, str]] = [(0, button) for button in buttons]

    # Screen value and button press results seen
    value_results: set[int] = {0}

    while work:
        work_item = work.pop()
        value, button = str(work_item[0]), work_item[1]

        result = press_button(value, button)
        if len(result) > 4:
            continue

        result = int(result)

        # If we haven't already done these, add them to the queue
        if result not in value_results:
            work.extend([(result, button) for button in buttons])

        value_results.add(result)

    return sum(value_results)
