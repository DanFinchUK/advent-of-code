# from aocd.examples import Example
#
# Uncomment to override the examples aocd scrapes from the puzzle page:
# EXAMPLES = [Example(input_data="""...""", answer_a="...", answer_b="...")]

import itertools
waypoints = 'roygbv'  # repeated forever

def distance(curr, targ):
    return (waypoints.index(targ) - waypoints.index(curr) - 1) % len(waypoints) + 1

def part_a(data: str):
    return sum(
        distance(curr, targ)
        for curr, targ in itertools.pairwise('r' + data)
    )


def part_b(data: str):
    return part_a(''.join(sorted(data, key=lambda i: distance('r', i), reverse=True)))
    

