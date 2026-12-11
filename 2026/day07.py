from collections import defaultdict
from collections.abc import Callable
from functools import lru_cache
import itertools
from typing import NamedTuple, NewType, assert_never

from aocd.examples import Example

from utils.grid import Position, compute_new_position, subtract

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
    # From Reddit.
    Example(
        input_data="""A is at 0,0
A is between SHOVEL and X
SHOVEL is +10,+10 from X""",
        answer_b="-5,-5",
    ),
    # From Reddit, with D renamed to X: X is fixed even though B, C, E and F
    # never are.
    Example(
        input_data="""A is at 0,0
A is between B and F
C is +1,+1 from B
X is between C and E
E is +1,+1 from F""",
        answer_b="1,1",
    ),
]


# A PureLocation is how it appears in the input data "A", "SHOVEL", etc.
# May share co-ordinates with other PureLocations``
Name = str
Identifier = NewType("Identifier", str)
Delta = tuple[int, int]
Anchored = tuple[Identifier, Delta]
Equalities = dict[Name, Anchored]  # Unknown for now


class DirectedGraph:
    # For each item, what does it need to know the value of
    # So for A + B = C, C requires A and B
    requires: dict[str, list[Name]]
    # and the reverse, what needs this?
    # So for A + B = C, A and B are both required by C
    required_by: dict[Name, list[Name]]

    def __init__(self):
        self.requires = defaultdict(list)
        self.required_by = defaultdict(list)

    def add_dependency(self, dependent: Name, dependency: Name):
        """If A needs to know the value of B before it can be computed, then `add_dependency(A, B)`"""
        self.requires[dependent].append(dependency)
        self.required_by[dependency].append(dependent)


class AtStatement(NamedTuple):
    """A statement wth no dependencies"""

    location: Name
    value: Position


class FromStatement(NamedTuple):
    """A statement with a single dependency"""

    location: Name
    source: Name
    delta: Delta


class BetweenStatement(NamedTuple):
    """A statement with 2 dependencies"""

    location: Name
    left: Name
    right: Name


Statement = AtStatement | FromStatement | BetweenStatement
Statements = list[Statement]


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
        val = instructions[location]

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


def parse_statements(data: str) -> Statements:
    return [parse_line(line) for line in data.splitlines()]


def evaluate_equalities(
    statements: Statements, existing_equalities: Equalities
) -> Equalities:
    """What locations are equal to other locations?

    Say A, B, C, D, E and F are all equal to each other.

    A and B are found to be equal, between them they determine an identifier to use for both of them (A).
    C and D are found to be equal, they determine an identifer for both of them (C).
    A and D are found to be equal, they both already have an identifier, so they use the one provided by the identity function (A).
      -> D's indentifier changes from C to A
      -> As a consequence, anything else that had an identifier of C also needs to change to A
    B and E are found to be equal, only B has an identifier, so they use that (A).
    C and F are found to be equal, only C has an identifier, so they use that (C).

    If G is known to be F + (1, 1), then the equality entry becomes `{G: (F, (1, 1)}`
    """
    equalities: Equalities = dict(existing_equalities)

    def add_equality(left: Name, right: Name, delta: Delta) -> None:
        # left is right + delta
        # Example: If B is A + (1, 1)
        #          then `add_equality(B, A, (1, 1))`

        losing_identifier = losing_delta = None
        pair = anchored_location(equalities, left), anchored_location(equalities, right)
        match pair:
            case (left_id, left_delta), (right_id, right_delta) if left_id == right_id:

                # Nothing to do here, they both have identities already.
                # Just a sanity check - does `delta` match what they already have?
                print(f"{delta=}, {left_delta=}, {right_delta=}")
                assert left_delta == delta
                assert right_delta == delta

            case (left_id, left_delta), (right_id, right_delta):
                # Group 1: identifier A, and B = A + (2, 0)
                # Group 2: identifier C, and D = C + (0, 3)
                # New fact: B = D + (1, 1)
                losing_identifier = right_id
                losing_delta = subtract(left_delta, delta, right_delta)

            case _:
                assert_never(pair)

        if losing_identifier and losing_delta is not None:
            equalities[losing_identifier] = losing_delta

            for key, (curr_id, curr_delta) in equalities.items():
                # All of these keys need the losing identifier's delta added
                if curr_id == losing_identifier:
                    equalities[key] = left_id, subtract(curr_delta, losing_delta)

    for (left, *others) in statements_by_detail(statements):
        for right in others:
            left_id, left_delta = anchored_location(equalities, left)
            right_id, right_delta = anchored_location(equalities, right)

            print(left_id, left_delta, right_id, right_delta)

            return equalities
            add_equality(left, right)

    for location_statements in statements_by_location(statements).values():
        for statement_1, statement_2 in itertools.combinations(location_statements, 2):
            match statement_1, statement_2:
                case FromStatement(_, source_1, delta_1), FromStatement(
                    _, source_2, delta_2
                ):
                    # Same subject, same delta: "A is +1,+0 from P" and "A is +1,+0 from Q"
                    #     -> P = Q
                    # Different subjects, same delta: "A is +1,+0 from P" and "B is +1,+0 from Q"
                    #     -> P != Q
                    # Different subjects, same source and same delta: "A is +1,+0 from P" and "B is +1,+0 from P"
                    #     -> A = B

                    # In this block, `location` will be the same for both statements
                    # So if the deltas match, the sources are aliases
                    if delta_1 == delta_2:
                        add_equality(source_1, source_2)

                case BetweenStatement(_, left_1, right_1), BetweenStatement(
                    _, left_2, right_2
                ):
                    # (A is between X and Y) and (A is between Y and Z) mean X and Z are equal (because 'between' is half-way)
                    # Source in this block will always match, so it's ignored.
                    left_1 = anchored_location(equalities, left_1)
                    left_2 = anchored_location(equalities, left_2)
                    right_1 = anchored_location(equalities, right_1)
                    right_2 = anchored_location(equalities, right_2)

                    if left_1 == left_2:
                        # Equal rights! Justice for all!
                        add_equality(right_1, right_2)

                    if right_1 == right_2:
                        add_equality(left_1, left_2)

                    if left_1 == right_2:
                        add_equality(left_2, right_1)

                    if right_1 == left_2:
                        add_equality(left_1, right_2)

                case _:
                    pass

    return equalities


def unresolved_statements(statements: Statements) -> Statements: ...


# Group statements by their Location to get all statements for a given location
def statements_by_location(statements: Statements) -> dict[str, Statements]:
    result: defaultdict[str, Statements] = defaultdict(list)
    for statement in statements:
        result[statement.location].append(statement)
    return result


# Group Between and From statements by their values, to get duplicates
def statements_by_detail(statements: Statements) -> list[list[Name]]:
    result: defaultdict[frozenset[Name] | tuple[Name, Delta], list[Name]] = defaultdict(
        list
    )
    for statement in statements:
        match statement:
            case BetweenStatement(location, left, right):
                result[frozenset((left, right))].append(location)
            case FromStatement(location, source, delta):
                result[(source, delta)].append(location)
            case AtStatement():
                pass

    return list(result.values())


def anchored_location(equalities: Equalities, location: Name) -> Anchored:
    default: Anchored = (Identifier(location), (0, 0))
    return equalities.get(location, default)


def part_b(data: str) -> str:
    statements: list[Statement] = parse_statements(data)
    equalities = evaluate_equalities(statements, dict())
    location_coords: dict[Identifier, Position] = dict()

    def set_location_coords(location: Name, value: Position):
        identifier, _ = anchored_location(equalities, location)

        if existing_coord := location_coords.get(identifier):
            assert existing_coord == value
            return

        location_coords[identifier] = value

    progress = True
    while progress:
        progress = False

        for statement in statements:
            match statement:
                case AtStatement(location, value):
                    set_location_coords(location, value)

                case FromStatement(location, source, delta):
                    location = anchored_location(equalities, location)
                    source = anchored_location(equalities, source)

                    coords = (
                        location_coords.get(location),
                        location_coords.get(source),
                    )

                    match coords:
                        case ((x, y), None):
                            # X is (-1, -1) from Y
                            # X is known, Y is unknown
                            set_location_coords(
                                source,
                                compute_new_position((x, y), delta, iterations=-1),
                            )
                            progress = True

                        case (None, (x, y)):
                            set_location_coords(
                                location, compute_new_position((x, y), delta)
                            )
                            progress = True

                        case _:
                            pass

                case BetweenStatement(location, left, right):
                    location = anchored_location(equalities, location)
                    left = anchored_location(equalities, left)
                    right = anchored_location(equalities, right)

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
                            progress = True

                        case ((locx, locy), None, (rightx, righty)):
                            set_location_coords(
                                left,
                                (
                                    (locx * 2) - rightx,
                                    (locy * 2) - righty,
                                ),
                            )
                            progress = True

                        case (None, (leftx, lefty), (rightx, righty)):
                            set_location_coords(
                                location,
                                (
                                    (leftx + rightx) // 2,
                                    (lefty + righty) // 2,
                                ),
                            )
                            progress = True

                        case ((locx, locy), (leftx, lefty), (rightx, righty)):
                            # We already know all of the co-ords for these, nothing to do
                            pass

                        case _:
                            # We may not know enough to do anything, that's fine
                            pass

                case _:
                    assert_never(statement)

        stored_equalities = dict(equalities)
        equalities = evaluate_equalities(statements, equalities)

        if stored_equalities != equalities:
            progress = True

    xx, xy = location_coords[Identifier("X")]
    return f"{xx},{xy}"
