from collections import Counter, defaultdict, namedtuple
import collections
from collections.abc import Callable
from functools import lru_cache
import operator
from pprint import pprint
from typing import Literal, NamedTuple, assert_never

from aocd.examples import Example

from utils.grid import Position, compute_new_position

# aocd's parser picked "SHOVEL" as the answer; the real one is below.
EXTRA_EXAMPLES = [
    #     Example(
    #         input_data="""F is between E and X
    # A is at 100,200
    # G is between H and J
    # D is +10,-20 from E
    # B is at 140,260
    # C is between A and B
    # F is +20,+40 from A
    # D is at 150,210""",
    #         answer_b="100,250",
    #     ),
    # Hand-made for part b: B is only found from A's statement, and then B's
    # own statement has to be read backwards to find X.
    Example(
        input_data="""B is -5,+5 from X
A is +10,+20 from B
A is at 100,200""",
        answer_b="95,175",
    ),
]


class DirectedGraph:
    # For each item, what does it need to know the value of
    # So for A + B = C, C requires A and B
    requires: dict[str, list[str]]
    # and the reverse, what needs this?
    # So for A + B = C, A and B are both required by C
    required_by: dict[str, list[str]]

    def __init__(self):
        self.requires = defaultdict(list)
        self.required_by = defaultdict(list)

    def add_dependency(self, dependent: str, dependency: str):
        """If A needs to know the value of B before it can be computed, then `add_dependency(A, B)`"""
        self.requires[dependent].append(dependency)
        self.required_by[dependency].append(dependent)


class AtStatement(NamedTuple):
    """A statement wth no dependencies"""

    location: str
    value: Position
    order = 1
    resolved = False


class FromStatement(NamedTuple):
    """A statement with a single dependency"""

    location: str
    source: str
    delta: Position
    order = 2
    resolved = False


class BetweenStatement(NamedTuple):
    """A statement with 2 dependencies"""

    location: str
    left: str
    right: str
    order = 3
    resolved = False


Statement = AtStatement | FromStatement | BetweenStatement


def parse_line(line: str) -> Statement:
    location, val = line.split(" is ", 1)

    if val.startswith("between"):
        left, right = val[8:].split(" and ")
        return BetweenStatement(location, left, right)

    elif val.startswith("at"):
        x, y = map(int, val[3:].split(","))
        return AtStatement(location, (x, y))

    elif "from" in val:
        delta, source = val.split(" from ")
        dx, dy = map(int, delta.split(","))
        return FromStatement(location, source, (dx, dy))

    raise NotImplementedError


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
    graph = DirectedGraph()

    location_statements: defaultdict[str, list[Statement]] = defaultdict(list)
    location_coords: dict[str, Position] = {}
    unresolved_statements: set[Statement] = set()

    queue: collections.deque[str] = collections.deque([])

    for line in data.splitlines():
        statement = parse_line(line)
        location_statements[statement.location].append(statement)
        unresolved_statements.add(statement)

        match statement:
            case AtStatement():
                # Statements which say "At X" are our starting points.
                queue.append(statement.location)

            case FromStatement(location, source):
                graph.add_dependency(location, source)

            case BetweenStatement(location, left, right):
                graph.add_dependency(location, left)
                graph.add_dependency(location, right)

            case _:
                assert_never(statement)

    def set_location_coords(location: str, value: Position):
        if location_coords.get(location):
            return

        # print(f'    {location=}, {graph.required_by[location]=}, {graph.requires[location]=}')

        # Set the co-ords and enqueue any dependents
        location_coords[location] = value

        # If anything depends on this value, add it to the queue to be checked.
        # Note: for each dependency, should we check to see if all of its dependants are resolved?
        queue.append(location)
        for req_location in graph.required_by[location]:
            queue.append(req_location)

    known_coords = len(location_coords)
    while queue:
        # print(f"\n=== {queue=} ===\n")
        location = queue.popleft()
        statements = location_statements[location]

        # print()
        # print(f"Working on {location=}: {len(statements)} statement(s):\n {statements=}")

        for statement in statements:
            if statement not in unresolved_statements:
                continue

            match statement:
                case AtStatement(location, value):
                    print(f"  Setting location of {location=} to be {value=}")
                    set_location_coords(location, value)
                    unresolved_statements.remove(statement)

                case FromStatement(location, source, delta):
                    if coords := location_coords.get(location):
                        # X is (-1, -1) from Y
                        # X is known, Y is unknown
                        print(
                            f"  We can set {source=} as a delta of {delta=} from {coords=}"
                        )
                        set_location_coords(
                            source, compute_new_position(coords, delta, iterations=-1)
                        )
                        unresolved_statements.remove(statement)

                    elif coords := location_coords.get(source):
                        print(
                            f"  We can set {location=} as a delta of {delta=} from {coords=}"
                        )
                        set_location_coords(
                            location, compute_new_position(coords, delta)
                        )
                        unresolved_statements.remove(statement)

                    else:
                        print(
                            f"  Can't figure out either of {location=} or {source=} yet"
                        )

                case BetweenStatement(location, left, right):
                    # If we have any two positions, we can figure out the other.
                    coords = (
                        location_coords.get(location),
                        location_coords.get(left),
                        location_coords.get(right),
                    )
                    # Example: left=10, right=20, loc=15
                    #
                    # right = (loc * 2) - left
                    # left = (loc * 2) - right
                    # loc = (left + right) / 2
                    match coords:
                        case ((locx, locy), (leftx, lefty), None):
                            set_location_coords(
                                right,
                                (
                                    (locx * 2) - leftx,
                                    (locy * 2) - lefty,
                                ),
                            )
                            unresolved_statements.remove(statement)
                        case ((locx, locy), None, (rightx, righty)):
                            set_location_coords(
                                left,
                                (
                                    (locx * 2) - rightx,
                                    (locy * 2) - righty,
                                ),
                            )
                            unresolved_statements.remove(statement)
                        case (None, (leftx, lefty), (rightx, righty)):
                            set_location_coords(
                                location,
                                (
                                    (leftx + rightx) // 2,
                                    (lefty + righty) // 2,
                                ),
                            )
                            unresolved_statements.remove(statement)
                        case ((locx, locy), (leftx, lefty), (rightx, righty)):
                            # We already know all of the co-ords for these, nothing to do
                            unresolved_statements.remove(statement)
                            pass
                        case _:
                            # We may not know enough to do anything, that's fine
                            pass

                case _:
                    assert_never(statement)

        if len(queue) == 0 and len(location_coords) != known_coords:
            # We're close to done, time to create a load more work!
            queue.extend({statement.location for statement in unresolved_statements})
            known_coords = len(location_coords)

    # print(len(unresolved_statements))

    xx, xy = location_coords["X"]
    return f"{xx},{xy}"
