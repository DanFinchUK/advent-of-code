import operator

directions = {
    "L": operator.sub,
    "R": operator.add,
}


def count_zeroes(data: str) -> tuple[int, int]:
    position = 50
    p1_count = 0
    p2_count = 0

    for instruction in data.splitlines():
        direction: str = instruction[0]
        amount: int = int(instruction[1:])
        fn = directions[direction]

        for x in range(amount):
            position = fn(position, 1) % 100
            if position == 0:
                p2_count += 1

        if position % 100 == 0:
            p1_count += 1

    return p1_count, p2_count


def part_a(data: str) -> int:
    return count_zeroes(data)[0]


def part_b(data: str) -> int:
    return count_zeroes(data)[1]
