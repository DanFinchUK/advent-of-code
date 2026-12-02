import functools
import operator

operator_mapping = {
    "*": operator.mul,
    "+": operator.add,
}


def part_a(data: str) -> int:
    lines = data.splitlines()
    problems = []
    # Structure: [{ "values": [1, 2, 3], "operator": mul }, {...}]

    for symbol in lines[-1].split():
        problems.append(
            {
                "values": [],
                "operator": operator_mapping[symbol],
            }
        )

    for line in lines[:-1]:
        for i, v in enumerate(line.split()):
            problems[i]["values"].append(int(v))

    return sum(map(lambda p: functools.reduce(p["operator"], p["values"]), problems))


def part_b(data: str) -> int:
    lines = data.splitlines()
    problems = []
    # Structure: [{ "values": [1, 2, 3], "operator": mul }, {...}]

    current_problem = {"operator": None, "values": []}
    for column in range(len(lines[-1]) - 1, -1, -1):
        symbol = lines[-1][column].strip()
        current_problem["operator"] = operator_mapping.get(
            symbol,
            current_problem["operator"],
        )

        column_value = "".join(line[column] for line in lines[:-1]).strip()

        if column_value:
            current_problem["values"].append(int(column_value))

        if not column_value or column == 0:
            # Push the current value and operator into the list
            problems.append(current_problem)

            # Reset the current problem back to default
            current_problem = {"operator": None, "values": []}

    return sum(map(lambda p: functools.reduce(p["operator"], p["values"]), problems))
