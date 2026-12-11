import pytest

from utils.linear import InconsistentSystem, LinearSystem


def test_a_direct_assignment_has_a_value():
    system = LinearSystem()
    system.add({"a": 1}, 5)

    assert system.value("a") == 5


def test_a_variable_with_no_equations_has_no_value():
    system = LinearSystem()
    system.add({"a": 1}, 5)

    assert system.value("b") is None


def test_values_chain_through_differences():
    system = LinearSystem()
    system.add({"b": 1, "a": -1}, 10)  # b = a + 10
    system.add({"c": 1, "b": -1}, -3)  # c = b - 3
    assert system.value("c") is None

    system.add({"a": 1}, 1)

    assert system.value("c") == 8


def test_a_variable_can_be_fixed_while_its_neighbours_stay_free():
    # x is the midpoint of b + 1 and f + 1, and a is the midpoint of b and f.
    system = LinearSystem()
    system.add({"a": 1}, 0)
    system.add({"a": 2, "b": -1, "f": -1}, 0)
    system.add({"x": 2, "b": -1, "f": -1}, 2)

    assert system.value("x") == 1
    assert system.value("b") is None


def test_repeated_variables_in_one_equation_are_combined():
    system = LinearSystem()
    system.add({"a": 1}, 4)
    system.add({"m": 2, "a": -1}, 0)

    assert system.value("m") == 2


def test_a_contradiction_raises():
    system = LinearSystem()
    system.add({"a": 1}, 1)

    with pytest.raises(InconsistentSystem):
        system.add({"a": 1}, 2)


def test_a_redundant_equation_is_accepted():
    system = LinearSystem()
    system.add({"a": 1, "b": -1}, 2)
    system.add({"b": 1}, 1)
    system.add({"a": 1}, 3)

    assert system.value("a") == 3
