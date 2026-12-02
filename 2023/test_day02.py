from aoctools.loader import load_solution

solution = load_solution(2023, 2)
Day = solution.Day

test_data = """
Game 1: 3 blue, 4 red; 1 red, 2 green, 6 blue; 2 green
Game 2: 1 blue, 2 green; 3 green, 4 blue, 1 red; 1 green, 1 blue
Game 3: 8 green, 6 blue, 20 red; 5 blue, 4 red, 13 green; 5 green, 1 red
Game 4: 1 green, 3 red, 6 blue; 3 green, 6 red; 3 green, 15 blue, 14 red
Game 5: 6 red, 1 blue, 3 green; 2 blue, 1 red, 2 green
""".strip()


def test_run_step_1():
    assert Day(test_data).run_step_1() == 8


def test_run_step_2():
    assert Day(test_data).run_step_2() == 2286
