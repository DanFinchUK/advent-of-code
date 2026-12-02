from collections import defaultdict
import functools
import itertools
from operator import itemgetter
import operator
from typing import Literal, cast

import aocd

from utils.grid import Position3D, euclidean_distance

type PositionsWithDistance = tuple[Position3D, Position3D, float]


def calculate(data: str, part: Literal["a", "b"]) -> int:
    # The example connects fewer pairs than the real input
    iteration_limit = aocd.extra.get("n_pairs", 1000)
    positions: list[Position3D] = [
        cast(Position3D, tuple(map(int, p)))
        for row in data.splitlines()
        if (p := row.split(","))
    ]

    distances: list[PositionsWithDistance] = sorted(
        [
            (p, q, euclidean_distance(p, q))
            for p, q in itertools.combinations(positions, 2)
        ],
        key=itemgetter(2),
    )

    # [
    #   [(a, b, c), (d, e, f)],
    #   [(g, h, i), (j, k, l)]
    # ]
    # => (a, b, c) is connected to (d, e, f)
    # => (g, h, i) is connected to (j, k, l)
    # circuits: list[set[Position3D]] = [{p} for p in positions]

    circuits = {p: i for i, p in enumerate(positions)}

    def circuit_length(circuit: int) -> int:
        result = len([v for v in circuits.values() if v == circuit])
        assert result > 0
        return result

    def num_circuits() -> int:
        return len(set(circuits.values()))

    def sorted_circuits() -> list[tuple[int, list[Position3D]]]:
        formed_circuits: dict[int, list[Position3D]] = defaultdict(list)
        for k, v in circuits.items():
            formed_circuits[v].append(k)

        return sorted(
            formed_circuits.items(),
            key=lambda c: len(c[1]),
            reverse=True,
        )

    def size_of_top_circuits(n: int) -> int:
        circuits = sorted_circuits()[:n]
        return functools.reduce(operator.mul, [len(v) for _, v in circuits])

    def change_circuit_for_all_members(current: int, target: int):
        # Change the circuit for all positions currently in `current` to be in `target`
        for position, circuit in circuits.items():
            if circuit == current:
                circuits[position] = target

    count = 0
    while distances:
        count += 1
        p, q, _ = distances.pop(0)
        cp, cq = circuits[p], circuits[q]

        if cp != cq:
            if circuit_length(cq) > circuit_length(cp):
                change_circuit_for_all_members(cp, cq)
            else:
                change_circuit_for_all_members(cq, cp)

        # Do we have what we need to determine the answer?
        if part == "a" and count == iteration_limit:
            return size_of_top_circuits(3)

        if part == "b" and num_circuits() == 1:
            return p[0] * q[0]

    raise ValueError("puzzle never resolved")


def part_a(data: str) -> int:
    return calculate(data, "a")


def part_b(data: str) -> int:
    return calculate(data, "b")
