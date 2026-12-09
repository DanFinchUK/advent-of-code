from collections import Counter, defaultdict, namedtuple
import collections
from collections.abc import Callable
from functools import lru_cache
import itertools
import operator
from pprint import pprint
from typing import Literal, NamedTuple, NewType, TypeAlias, assert_never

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


# A PureLocation is how it appears in the input data "A", "SHOVEL", etc.
# May share co-ordinates with other PureLocations
PureLocation = str
AliasedLocation = str
Equalities = dict[PureLocation, PureLocation]  # Unknown for now


class DirectedGraph:
    # For each item, what does it need to know the value of
    # So for A + B = C, C requires A and B
    requires: dict[str, list[PureLocation]]
    # and the reverse, what needs this?
    # So for A + B = C, A and B are both required by C
    required_by: dict[PureLocation, list[PureLocation]]

    def __init__(self):
        self.requires = defaultdict(list)
        self.required_by = defaultdict(list)

    def add_dependency(self, dependent: PureLocation, dependency: PureLocation):
        """If A needs to know the value of B before it can be computed, then `add_dependency(A, B)`"""
        self.requires[dependent].append(dependency)
        self.required_by[dependency].append(dependent)


class AtStatement(NamedTuple):
    """A statement wth no dependencies"""

    location: PureLocation
    value: Position


class FromStatement(NamedTuple):
    """A statement with a single dependency"""

    location: PureLocation
    source: str
    delta: Position


class BetweenStatement(NamedTuple):
    """A statement with 2 dependencies"""

    location: PureLocation
    left: str
    right: str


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
    """
    equalities: Equalities = dict(existing_equalities)

    def add_equality(left: PureLocation, right: PureLocation):
        existing_left = equalities.get(left)
        existing_right = equalities.get(right)

        losing_identifier: PureLocation | None = None

        if existing_left and existing_right:
            identifier = min(existing_left, existing_right)
            losing_identifier = max(existing_left, existing_right)
        elif existing_left and not existing_right:
            identifier = existing_left
        elif existing_right and not existing_left:
            identifier = existing_right
        else:
            identifier = min(left, right)

        equalities[left] = identifier
        equalities[right] = identifier

        if losing_identifier:
            for key, value in equalities.items():
                if value == losing_identifier:
                    equalities[key] = value

    for statement_1, statement_2 in itertools.combinations(statements, 2):
        match statement_1, statement_2:
            case AtStatement(), AtStatement():
                pass

            case AtStatement(), BetweenStatement():
                pass

            case AtStatement(), FromStatement():
                pass

            case FromStatement(), AtStatement():
                pass

            case FromStatement(location_1, source_1, delta_1), FromStatement(
                location_2, source_2, delta_2
            ):
                """
                Same subject, same delta: "A is +1,+0 from P" and "A is +1,+0 from Q"
                    -> P = Q
                Different subjects, same delta: "A is +1,+0 from P" and "B is +1,+0 from Q"
                    -> P != Q
                Different subjects, same source and same delta: "A is +1,+0 from P" and "B is +1,+0 from P"
                    -> A = B
                """
                if location_1 == location_2 and delta_1 == delta_2:
                    add_equality(source_1, source_2)

                if source_1 == source_2 and delta_1 == delta_2:
                    add_equality(location_1, location_2)

            case FromStatement(), BetweenStatement():
                pass

            case BetweenStatement(), AtStatement():
                pass

            case BetweenStatement(_, left_1, right_1), BetweenStatement(
                _, left_2, right_2
            ):
                if left_1 == left_2:
                    # Equal rights! Justice for all!
                    add_equality(right_1, right_2)

                if right_1 == right_2:
                    add_equality(left_1, left_2)

                if left_1 == right_2:
                    add_equality(left_2, right_1)

                if right_1 == left_2:
                    add_equality(left_1, right_2)

            case BetweenStatement(), FromStatement():
                pass

            case _:
                assert_never((statement_1, statement_2))
        pass

    return equalities


def unresolved_statements(statements: Statements) -> Statements: ...


# Group statements by their Location to get all statements for a given location
def statements_by_location(
    statements: Statements,
) -> dict[str, Statements]: ...  # itertools.group_by?


# Group Between and From statements by their values, to get duplicates
def statements_by_detail(
    statements: Statements,
) -> dict[tuple[str, str | Position], list[str]]: ...


def location_identifier(
    equalities: Equalities, location: PureLocation
) -> AliasedLocation:
    return equalities.get(location, location)


def part_b(data: str) -> str:
    graph = DirectedGraph()
    statements: list[Statement] = parse_statements(data)
    equalities = evaluate_equalities(statements, dict())
    locations: dict[AliasedLocation, Position] = dict()

    queue: collections.deque[Statement] = collections.deque(
        [statement for statement in statements if isinstance(statement, AtStatement)]
    )

    while queue:
        statement = queue.popleft()
        identifier = location_identifier(equalities, statement.location)

        print(
            statement,
        )
        return None

    """
    location_statements: defaultdict[str, list[Statement]] = defaultdict(list)
    location_coords: dict[str, Position] = {}
    unresolved_statements: set[Statement] = set()

    # A couple of dicts to help figure out duplicates latere
    # (left, right): [locations]
    between_statements: defaultdict[tuple[str, str], list[str]] = defaultdict(list)
    # (source, delta): [locations]
    from_statements: defaultdict[tuple[str, Position], list[str]] = defaultdict(list)


    


    for line in data.splitlines():
        statement = parse_line(line)
        location_statements[statement.location].append(statement)
        unresolved_statements.add(statement)

        match statement:
            case AtStatement():
                # Statements which say "At X" are our starting points.
                queue.append(statement.location)

            case FromStatement(location, source, delta):
                graph.add_dependency(location, source)

                # (A is +3,+4 from X) and (B is +3,+4 from X) mean A and B are equal.
                from_statements[(source, delta)].append(location)

            case BetweenStatement(location, left, right):
                graph.add_dependency(location, left)
                graph.add_dependency(location, right)

                # (A is between X and Y) and (B is between X and Y) mean A and B are equal.
                between_statements[(left, right)].append(location)

            case _:
                assert_never(statement)

    # Before continuing, determine if any locations are alias
    # We can do this by looking at pairs of statements for any given location
    # If two From statements have the same delta, the targets _must_ be equal
    # If two Between statements declare the same lefts or rights, the other must be equal
    aliases: defaultdict[str, set[str]] = defaultdict(set)

    def add_alias(left: str, right: str):
        existing_left_alias = aliases[left]
        existing_right_alias = aliases[right]

        aliases[left].add(right)
        aliases[right].add(left)

        # If there were existing aliases, then the new one becomes another alias for those as well
        for left_alias in existing_left_alias:
            if left_alias == right:
                continue

            aliases[left_alias].add(right)
            aliases[right].add(left_alias)

        for right_alias in existing_right_alias:
            if right_alias == left:
                continue

            aliases[right_alias].add(left)
            aliases[left].add(right_alias)

    # First pass: which statements for the same location result in equivalences?
    # (A is between X and Y) and (A is between Y and Z) mean X and Z are equal (because 'between' is half-way)
    for location, statements in location_statements.items():
        for s1, s2 in itertools.combinations(statements, 2):
            match (s1, s2):
                case FromStatement(_, source_1, delta_1), FromStatement(_, source_2, delta_2):
                    if delta_1 == delta_2:
                        add_alias(source_1, source_2)

                case BetweenStatement(_, left_1, right_1), BetweenStatement(_, left_2, right_2):
                    if left_1 == left_2:
                        # Equal rights! Justice for all!
                        add_alias(right_1, right_2)

                    if right_1 == right_2:
                        add_alias(left_1, left_2)

                    if left_1 == right_2:
                        add_alias(left_2, right_1)

                    if right_1 == left_2:
                        add_alias(left_1, right_2)                    

                case _:
                    pass

    # Second pass: which statements for different locations result in equivalences?
    # (A is between X and Y) and (B is between X and Y) mean A and B are equal.
    # (A is +3,+4 from X) and (B is +3,+4 from X) mean A and B are equal.
    for locations in [*between_statements.values(), *from_statements.values()]:
        if len(locations) < 2:
            continue

        left = locations.pop(0)
        for right in locations:
            add_alias(left, right)

    """

    def set_location_coords(base_location: str, value: Position):
        if location_coords.get(base_location):
            return

        # If this location is an alias of any other locations, handle them all together
        locations: list[str] = [base_location, *aliases.get(base_location, set())]

        for location in locations:
            # Set the co-ords and enqueue any dependents
            print(
                f"{" Also setting alias" if base_location != location else "Setting location of"} {location=} to be {value=}"
            )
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
                        print(statement)

                        print(
                            {
                                l: location_coords.get(l)
                                for l in [location, *aliases.get(location, set())]
                            },
                            {
                                l: location_coords.get(l)
                                for l in [source, *aliases.get(source, set())]
                            },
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
