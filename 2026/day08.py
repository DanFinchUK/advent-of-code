# from aocd.examples import Example
#
# Uncomment to replace the examples aocd scrapes from the puzzle page:
# EXAMPLES = [Example(input_data="""...""", answer_a="...", answer_b="...")]
# or to add your own after them:
# EXTRA_EXAMPLES = [Example(input_data="""...""", answer_b="...")]


import math


def steps_required(starting: int, target: int) -> int:
    remaining = target - starting
    if remaining <= 0:
        return 0

    return math.ceil((-1 + math.sqrt(1 + (8 * remaining))) / 2)


def length_before_step(starting: int, steps: int) -> int:
    return starting + (steps * (steps + 1)) // 2


def part_a(data: str) -> str:
    seed, start, length = (line.split(": ", 1)[1] for line in data.splitlines())
    start, length = int(start), int(length)

    result = seed
    steps = steps_required(len(seed), start + length)
    for step in range(steps):
        result += result[step : step * 2 + 1][::-1]

    return result[start - 1 : start - 1 + length]


def get_seed_index_from_index(seed: str, target_index: int) -> int:
    step_added_in = steps_required(len(seed), target_index + 1)
    first_step_value_copied_from = (step_added_in - 1) * 2
    value_length_before_step = length_before_step(len(seed), step_added_in - 1)
    target_offset_in_step = target_index - value_length_before_step
    target_value_copied_from = first_step_value_copied_from - target_offset_in_step

    print(
        f"{target_index=}, {step_added_in=}, {first_step_value_copied_from=}, {value_length_before_step=}, {target_offset_in_step=}, {target_value_copied_from=}"
    )

    if target_value_copied_from >= len(seed):
        target_value_copied_from = get_seed_index_from_index(
            seed, target_value_copied_from
        )

    print(f"Final: {target_value_copied_from=}")
    return target_value_copied_from


def part_b(data: str) -> str:
    seed, start, length = (line.split(": ", 1)[1] for line in data.splitlines())
    start, length = int(start), int(length)
    start += 100_000_000_000_000

    # steps = steps_required(len(value), start + length)

    # print(f'{start=}, {length=}')

    # Index 17 of the test data:
    #  Added in step 5 (1-indexed), was the 3rd char added of the 5
    #  'c' copied from index 6 (which step 2 copied from index 2)

    # Step 1 inserts from index `len(seed)` then each step inserts at 1-indexed-step minus 1 more than the previous step did.
    # This is the same triangle logic I wrote for steps_required.
    target_indicies = range(start - 1, start - 1 + length)
    return "".join(
        [
            seed[get_seed_index_from_index(seed, target_index)]
            for target_index in target_indicies
        ]
    )

    # Rather than actually make one massive string, do something with offsets and such?
    # We don't need anything _before_ the bit we're reading from, so each step could chop off the front -
    # it would just need to keep track of the offset.

    # Working through the puzzle example:
    # Step 1:
    # abcde
    # ^    v
    # abcdea
    #
    # Start length = 5
    # Read from, to = 0, 1
    # Characters added = 1 (step #)
    # End length = 6
    # Available to trim = 1 (won't need the a next time)

    # Step 2:
    # abcdea
    #  ^^   vv
    # abcdeacb
    #
    # Start length = 6
    #  - if pre-trimmed, would be 5
    # Read from, to = 1, 3
    #  - if pre-trimmed, would be 0, 2 - right side grows
    # Characters added = 2 (step #)
    # End length = 8
    # Available to trim = 2 (won't need the a or b next time)
    #  - if pre-trimmed, would be 1, as we move along 1 character for the start index

    # Step 3:
    # abcdeacb
    #   ^^^   vvv
    # abcdeacbedc
    #
    # Start length: 8
    #  - if pre-trimmed, would be 6
    # Read from, to = 2, 5
    #  - if pre-trimmed, would be 0, 3
    # Characters added = 3 (step #)
    # End length = 11
    # Available to trim = 2 (won't need a, b or c next time)
    #  - if pre-trimmed, would still be 1

    # Note: this approach still requires running every step.
    # In my input, that's 14 million steps, which is slow.
    # Is there another, better way to determine how this might look after 14M steps?
