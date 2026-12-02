from aoctools.loader import load_solution

solution = load_solution(2023, 13)
Day = solution.Day

test_data = """
#.##..##.
..#.##.#.
##......#
##......#
..#.##.#.
..##..##.
#.#.##.#.

#...##..#
#....#..#
..##..###
#####.##.
#####.##.
..##..###
#....#..#
""".strip()


def test_run_step_1():
    assert Day(test_data).run_step_1() == 405


def test_run_step_2():
    assert Day(test_data).run_step_2() == 400
