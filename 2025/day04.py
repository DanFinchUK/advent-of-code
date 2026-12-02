from utils.grid import Direction, Position, all_relative_point_occupation, parse_grid


def check_grid(grid) -> list[Position]:
    valid_positions = []
    for point in grid:
        occupation = all_relative_point_occupation(grid, point)
        del occupation[Direction.NONE]
        if len(occupation) < 4:
            valid_positions.append(point)

    return valid_positions


def part_a(data: str) -> int:
    grid = parse_grid(data)
    return len(check_grid(grid))


def part_b(data: str) -> int:
    grid = parse_grid(data)
    result = 0

    removables = [(-1, -1)]  # Dummy initialization
    while removables:
        removables = check_grid(grid)
        result += len(removables)

        for removable in removables:
            del grid[removable]

    return result
