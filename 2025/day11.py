from aocd.examples import Example
from frozendict import frozendict

from utils.graphs import find_all_paths

EXAMPLES = [
    Example(
        input_data="""
aaa: you hhh
you: bbb ccc
bbb: ddd eee
ccc: ddd eee fff
ddd: ggg
eee: out
fff: out
ggg: out
hhh: ccc fff iii
iii: out
""".strip(),
        answer_a="5",
    ),
    Example(
        input_data="""
svr: aaa bbb
aaa: fft
fft: ccc
bbb: tty
tty: ccc
ccc: ddd eee
ddd: hub
hub: fff
eee: dac
dac: fff
fff: ggg hhh
ggg: out
hhh: out
""".strip(),
        answer_b="2",
    ),
]


def parse_devices(data: str) -> frozendict:
    devices = {}
    for row in data.splitlines():
        key, values = row.split(": ")
        devices[key] = tuple(values.split())

    return frozendict(devices)


def part_a(data: str) -> int:
    devices = parse_devices(data)
    paths = find_all_paths(devices, "you", "out")
    return len(list(paths))


def part_b(data: str) -> int:
    devices = parse_devices(data)

    fft_dac_paths = find_all_paths(devices, "fft", "dac")

    if fft_dac_paths:
        srv_fft_paths = find_all_paths(devices, "svr", "fft")
        dac_out_paths = find_all_paths(devices, "dac", "out")
        return len(srv_fft_paths) * len(fft_dac_paths) * len(dac_out_paths)

    srv_dac_paths = find_all_paths(devices, "svr", "fft")
    fft_out_paths = find_all_paths(devices, "fft", "out")
    return len(srv_dac_paths) * len(fft_dac_paths) * len(fft_out_paths)
