# from aocd.examples import Example
#
# Uncomment to override the examples aocd scrapes from the puzzle page:
# EXAMPLES = [Example(input_data="""...""", answer_a="...", answer_b="...")]
import aocd

from collections import defaultdict
from functools import cached_property

from utils.graphs import find_all_paths
from utils.grid import manhattan_distance


class BasicGraph:
    data: dict[int, list[int]]
    distances: dict[tuple[int, int], int]
    coordinates: dict[int, tuple[int, int]]

    def __init__(self):
        self.data = defaultdict(list)
        self.distances = dict()
        self.coordinates = dict()

    def load_data(self, data: str):
        for line in data.splitlines():
            light, others = line.split("-")
            for other in others.split(","):
                self.add_two_way_edge(int(light), int(other))

    def add_two_way_edge(self, source, dest):
        self.data[source].append(dest)
        self.data[dest].append(source)

    @cached_property
    def corners(self):
        return [key for key, value in self.data.items() if len(value) == 2]

    @cached_property
    def edges(self):
        return [key for key, value in self.data.items() if len(value) == 3]

    @cached_property
    def internal(self):
        return [key for key, value in self.data.items() if len(value) == 4]

    def shortest_path_between(self, start, end) -> int:
        if (start, end) in self.distances:
            return self.distances[(start, end)]

        queue = [([], start)]
        self.distances[(start, start)] = 0

        while queue:
            # What path have we travelled so far, and where are we going next?
            path, target = queue.pop(0)

            # From this location, where can we go next?
            for next_target in self.data[target]:
                pair = (start, next_target)
                if pair in self.distances:
                    # We've been here before, no need to continue?
                    continue

                # Otherwise, record the progress and stick it in the queue
                self.distances[pair] = len(path) + 1
                queue.append(([*path, target], next_target))
            # self.distances.setdefault((start, target), len(path))

        # For now, return the length. We may need the full path later
        return self.distances[(start, end)]

    def set_coordinate(self, position, location):
        self.coordinates[position] = location


def part_a(data: str) -> int:
    # Build an undirected graph,
    #   find the corners,
    #   find the edges,
    #   find the center.
    # Save the cheerleader?
    graph = BasicGraph()
    graph.load_data(data)

    # One internal square has the same distance to every corner
    for point in graph.internal:
        distances = set(
            [graph.shortest_path_between(corner, point) for corner in graph.corners]
        )
        if len(distances) == 1:
            return point

    return None


def part_b(data: str) -> str:
    extra = aocd.extra

    x1 = aocd.extra.get("x1", 47)
    y1 = aocd.extra.get("y1", 30)
    p1 = (x1, y1)
    x2 = aocd.extra.get("x2", 29)
    y2 = aocd.extra.get("y2", 59)
    p2 = (x2, y2)
    x3 = aocd.extra.get("x3", 56)
    y3 = aocd.extra.get("y3", 35)
    p3 = (x3, y3)
    pk = aocd.extra.get("pk", 2026)

    graph = BasicGraph()
    graph.load_data(data)

    graph.set_coordinate(1, (x1, y1))
    graph.set_coordinate(2, (x2, y2))
    graph.set_coordinate(3, (x3, y3))

    # Determine the co-ordinate for `pk`.
    # Use triangulation?

    """
    4--9--2
    |  |  |
    1--6--5
    |  |  |
    3--8--7

    Point 1 is at (x=11, y=20) and has distance 3 to 7
    Point 2 is at (x=10, y=22) (left and above 1) and has distance 2 to 7
    Point 3 is at (x=12, y=20) (directly right of 1) and has distance 2 to 7
    """

    # Prime the distances dictionary
    d1 = graph.shortest_path_between(1, pk)
    d2 = graph.shortest_path_between(2, pk)
    d3 = graph.shortest_path_between(3, pk)

    # Now, use these distances to determine where the search area is
    area_1 = set(
        [
            (x, y)
            for x in range(x1 - d1, x1 + d1 + 1)
            for y in range(y1 - d1, y1 + d1 + 1)
        ]
    )
    area_2 = set(
        [
            (x, y)
            for x in range(x2 - d2, x2 + d2 + 1)
            for y in range(y2 - d2, y2 + d2 + 1)
        ]
    )
    area_3 = set(
        [
            (x, y)
            for x in range(x3 - d3, x3 + d3 + 1)
            for y in range(y3 - d3, y3 + d3 + 1)
        ]
    )
    viable_positions = area_1 & area_2 & area_3

    for position in viable_positions:
        # Now calculate the manhattan distance from 1, 2, 3's co-ords to here
        # Then compare that value to d1/d2/d3
        m1 = manhattan_distance(p1, position)
        m2 = manhattan_distance(p2, position)
        m3 = manhattan_distance(p3, position)

        if m1 == d1 and m2 == d2 and m3 == d3:
            return f"{position[0]},{position[1]}"
