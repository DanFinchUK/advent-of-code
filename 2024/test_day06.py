from aoctools.loader import load_solution

solution = load_solution(2024, 6)
Day = solution.Day

test_data = """
....#.....
.........#
..........
..#.......
.......#..
..........
.#..^.....
........#.
#.........
......#...
""".strip()


def test_run_step_1():
    assert Day(test_data).run_step_1() == 41


def test_run_step_2():
    assert Day(test_data).run_step_2() == 6
