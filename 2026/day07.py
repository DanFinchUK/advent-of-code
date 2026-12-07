from collections.abc import Callable
from functools import lru_cache

from aocd.examples import Example

# aocd's parser picked "SHOVEL" as the answer; the real one is below.
EXAMPLES = [
    Example(
        input_data="""A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B""",
        answer_a="10185,13797",
    )
]


def make_locator(data: str) -> Callable[[str], tuple[int, int]]:
    @lru_cache
    def determine_location(location: str) -> tuple[int, int]:
        try:
            val = instructions[location]
        except KeyError:
            print(f"No known instruction for {location=}")
            return None

        if val.startswith("between"):
            left, right = val[8:].split(" and ")
            lx, ly = determine_location(left)
            rx, ry = determine_location(right)
            return ((rx + lx) // 2, (ry + ly) // 2)

        elif val.startswith("at"):
            x, y = map(int, val[3:].split(","))
            return (x, y)

        elif "from" in val:
            delta, source = val.split(" from ")
            sx, sy = determine_location(source)
            dx, dy = tuple(map(int, delta.split(",")))
            return (sx + dx, sy + dy)

        else:
            raise NotImplementedError

    # This is the actual body of `process_instructions`
    instructions: dict[str, str] = dict(
        line.split(" is ", 1) for line in data.splitlines()
    )
    return determine_location


def part_a(data: str) -> str:
    locate = make_locator(data)
    rx, ry = locate("SHOVEL")
    return f"{rx},{ry}"


def part_b(data: str) -> str:
    locate = make_locator(data)
    print(locate("X"))
    return ""
    # print(f'{rx},{ry}')
