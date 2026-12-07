from utils.graphs import bfs_distances

# The day 6 example grid:
#   4--9--2
#   |  |  |
#   1--6--5
#   |  |  |
#   3--8--7
GRID = {
    1: [4, 6, 3],
    2: [9, 5],
    3: [1, 8],
    4: [9, 1],
    5: [2, 6, 7],
    6: [9, 1, 5, 8],
    7: [5, 8],
    8: [6, 3, 7],
    9: [4, 6, 2],
}


def test_distances_from_a_mapping():
    assert bfs_distances(GRID, 1) == {
        1: 0,
        4: 1, 6: 1, 3: 1,
        9: 2, 5: 2, 8: 2,
        2: 3, 7: 3,
    }  # fmt: skip


def test_distances_from_a_neighbour_function():
    open_cells = {(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)}

    def neighbours(cell: tuple[int, int]) -> list[tuple[int, int]]:
        x, y = cell
        steps = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        return [step for step in steps if step in open_cells]

    assert bfs_distances(neighbours, (0, 0))[(2, 2)] == 4


def test_unreachable_nodes_are_left_out():
    assert bfs_distances({"a": ["b"], "c": ["a"]}, "a") == {"a": 0, "b": 1}


def test_start_without_an_entry_is_distance_zero():
    assert bfs_distances({}, "x") == {"x": 0}
