from utils.grid import manhattan_distance, ring


def test_ring_of_zero_is_the_centre():
    assert list(ring((3, 4), 0)) == [(3, 4)]


def test_ring_points_are_exactly_d_away_with_no_repeats():
    points = list(ring((3, 4), 5))

    assert len(points) == len(set(points)) == 20
    assert all(manhattan_distance((3, 4), point) == 5 for point in points)


def test_ring_of_one_is_the_four_neighbours():
    assert set(ring((0, 0), 1)) == {(1, 0), (-1, 0), (0, 1), (0, -1)}
