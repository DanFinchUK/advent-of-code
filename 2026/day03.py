# from aocd.examples import Example
#
# Uncomment to override the examples aocd scrapes from the puzzle page:
# EXAMPLES = [Example(input_data="""...""", answer_a="...", answer_b="...")]


import itertools
from typing import Generator

from utils.grid import Position, parse_grid

Corners = list[Position, Position, Position, Position]


def all_corners_valid(valid_positions: set[Position], corners: Corners) -> bool:
    return all(x >= 0 and y >= 0 for x, y in corners) and all(
        corner in valid_positions for corner in corners
    )


def find_target_corners(
    valid_positions: set[Position], start: Position, max_x: int, max_y: int
) -> Corners:
    pos_x, pos_y = start

    valid_squares = []

    # Filter the `valid_positions` set down to squares below and to the right of `start`
    candidate_corners = [
        (x, y)
        for x, y in valid_positions
        if x > pos_x and x <= max_x and y >= pos_y and y <= max_y
    ]

    for x, y in candidate_corners:
        diff_x, diff_y = (x - pos_x, y - pos_y)
        top_right = (x, y)
        bottom_right = (x - diff_y, y + diff_x)
        bottom_left = (pos_x - diff_y, pos_y + diff_x)

        corners = [start, top_right, bottom_left, bottom_right]
        valid = all_corners_valid(valid_positions, corners)

        if valid:
            valid_squares.append(corners)

    return valid_squares


def deconstruct_data(data: str):
    # Build a structure that looks like this to represent the hash locations:
    # [
    #   [0, 2],
    #   [],
    #   [0, 2],
    # ]
    source_rows = data.splitlines()
    rows = [
        [col_idx for col_idx, cell in enumerate(row) if cell == "#"]
        for row in source_rows
    ]
    max_x, max_y = len(source_rows[0]), len(source_rows)
    valid_positions = set([(x, y) for y, row in enumerate(rows) for x in row])

    # print(f'\n{data=}, {rows=}, {max_x=}, {max_y=}, {valid_positions=}')
    return rows, valid_positions, max_x, max_y


def part_a(data: str) -> int:
    rows, valid_positions, max_x, _ = deconstruct_data(data)

    # For each position, assume it is the top-left of a square;
    # are there any other items on this row that could be a top-right corner?
    valid_squares = []
    for row_idx, row in enumerate(rows):
        for left in row:
            squares = find_target_corners(
                valid_positions, (left, row_idx), max_x, row_idx
            )
            valid_squares.extend(squares)

    return len(valid_squares)


def part_b(data: str) -> int:
    rows, valid_positions, max_x, max_y = deconstruct_data(data)

    # For each position, assume it is the top-left of a square;
    # are there any other items on this row that could be a top-right corner?
    valid_squares = []
    for row_idx, row in enumerate(rows):
        for left in row:
            squares = find_target_corners(
                valid_positions, (left, row_idx), max_x, max_y
            )
            valid_squares.extend(squares)

    return len(valid_squares)
