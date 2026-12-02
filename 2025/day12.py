def part_a(data: str) -> int:
    *shape_data, region_data = data.split("\n\n")

    shapes = [shape.count("#") for shape in shape_data]

    regions = [
        (tuple(map(int, bits[0].split("x"))), list(map(int, bits[1].split())))
        for region in region_data.split("\n")
        if (bits := region.split(": "))
    ]

    valid_regions = 0
    for region in regions:
        [width, height], quantities = region
        area = width * height

        shape_space_consumption = 0
        for index, quantity in enumerate(quantities):
            shape_space_consumption += shapes[index] * quantity

        if shape_space_consumption < area:
            valid_regions += 1

    return valid_regions


def part_b(data: str) -> None:
    # Day 12 has no second puzzle.
    return None
