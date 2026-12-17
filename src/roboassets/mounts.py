"""Removable workcell fittings. Profile dimensions are illustrative, in mm."""

from dataclasses import replace
from itertools import groupby

from . import construction as c
from .construction import Block, rim, rod, row
from .displays import Display
from .model import Site

# Five 10 mm bands specify a cross-section from front to back. Each pair
# gives the band width and centerline. All profiles have the same area.
PROFILES = {
    "oblong": ((36, 0),) * 5,
    "girder": ((60, 0), (20, 0), (20, 0), (20, 0), (60, 0)),
    "diamond": ((20, 0), (40, 0), (60, 0), (40, 0), (20, 0)),
    "waist": ((48, 0), (32, 0), (20, 0), (32, 0), (48, 0)),
    "crossbar": ((30, 0), (30, 0), (60, 0), (30, 0), (30, 0)),
    "double_rib": ((20, 0), (60, 0), (20, 0), (60, 0), (20, 0)),
    "spindle": ((20, 0), (48, 0), (44, 0), (48, 0), (20, 0)),
    "trident": ((48, 0), (16, 0), (52, 0), (16, 0), (48, 0)),
    "dogleg": ((36, -12), (36, -12), (36, 0), (36, 12), (36, 12)),
    "stair": ((36, -12), (36, -6), (36, 0), (36, 6), (36, 12)),
    "crank": ((44, -8), (24, -12), (44, 0), (24, 12), (44, 8)),
    "zigzag": ((36, -10), (36, 7), (36, 0), (36, -7), (36, 10)),
}


def _bands(profile):
    start = -25
    for (width, x), same in groupby(profile):
        depth = 10 * len(list(same))
        yield x - width / 2, x + width / 2, start, start + depth
        start += depth


def _socket(profile):
    # Offset the complete outline by 1.5 mm. At a step in the profile
    # the open space spans both adjacent bands for the entire tolerance.
    blocks = [Block(c.iron, 116, 100, 9, name="floor")]
    # Front and back shoulders leave 53 mm between their inside faces.
    blocks.extend(row(2, 76.5, Block(c.teal, 116, 23.5, 39, z=9), "y"))
    bands = list(_bands(profile))
    breaks = sorted({value for _, _, a, b in bands for value in (a - 1.5, b + 1.5)})
    for a, b in zip(breaks, breaks[1:], strict=False):
        edges = [(lo, hi) for lo, hi, start, end in bands if end + 1.5 > a and start - 1.5 < b]
        left = min(lo for lo, _ in edges) - 1.5
        right = max(hi for _, hi in edges) + 1.5
        for x1, x2 in ((-58, left), (right, 58)):
            blocks.append(Block(c.teal, x2 - x1, b - a, 39, (x1 + x2) / 2, (a + b) / 2, 9))
    return blocks


def _heads():
    yield "locator", "align", 87, [rod(c.steel, "z", 47, 28), rod(c.brass, "z", 19, 16, z=47)]
    yield (
        "cable_saddle",
        "route",
        95,
        [Block(c.iron, 81, 37, 12), *row(2, 65, Block(c.orange, 16, 37, 45, z=12))],
    )
    yield (
        "roller_rest",
        "guide",
        205,
        [*row(2, 66, Block(c.steel, 9, 32, 45)), rod(c.rubber, "x", 57, 34, z=22)],
    )
    yield "platform", "place", 198, [Block(c.steel, 36, 34, 46), Block(c.wood, 142, 98, 11, z=46)]
    yield (
        "parts_cup",
        "store",
        118,
        [Block(c.yellow, 98, 74, 6), *rim(c.yellow, 98, 74, 52, 4, z=6)],
    )
    yield (
        "limit_stop",
        "stop",
        156,
        [Block(c.iron, 68, 16, 57), Block(c.rubber, 65, 8, 40, y=-12, z=15)],
    )
    yield (
        "wire_comb",
        "route",
        106,
        [Block(c.iron, 103, 34, 9), *row(7, 16, Block(c.mint, 6, 22, 46, z=9))],
    )
    yield "spool_pin", "thread", 97, [rod(c.wood, "z", 9, 67), rod(c.steel, "z", 105, 12, z=9)]
    yield (
        "flag",
        "view",
        75,
        [
            rod(c.steel, "z", 75, 12),
            Block(c.yellow, 101, 12, 54, z=75),
            *row(3, 26, Block(c.iron, 11, 2, 34, y=-7, z=85)),
        ],
    )
    yield (
        "carry_loop",
        "pull",
        176,
        [*row(2, 65, Block(c.steel, 11, 21, 62)), Block(c.rubber, 86, 24, 18, z=62)],
    )
    yield (
        "work_light",
        "aim",
        210,
        [
            Block(c.iron, 24, 25, 58),
            Block(c.blue, 74, 26, 52, z=58),
            Block(c.white, 64, 4, 42, y=-15, z=63),
        ],
    )
    yield (
        "index_fork",
        "align",
        189,
        [Block(c.iron, 72, 22, 18), *row(2, 48, rod(c.brass, "z", 63, 14, z=18))],
    )
    yield (
        "card_clip",
        "slot",
        67,
        [Block(c.teal, 78, 24, 14), *row(2, 9, Block(c.steel, 74, 4, 24, z=14), "y")],
    )
    yield (
        "bit_tray",
        "sort",
        128,
        [
            Block(c.orange, 122, 83, 6),
            *rim(c.orange, 122, 83, 23, 4, z=6),
            *row(2, 39, Block(c.orange, 3, 75, 23, z=6)),
        ],
    )
    yield "buffer", "cushion", 112, [rod(c.steel, "z", 31, 34), rod(c.rubber, "z", 27, 61, z=31)]


def _range(key, profile):

    group = Display(key + "_mounts", "workcell")
    group.product(key + "_socket", 681, *_socket(profile), grip=1, target=("dock", 0, (0, 0, 1)))
    foot = [
        Block(c.blue, hi - lo, b - a, 39, (lo + hi) / 2, (a + b) / 2)
        for lo, hi, a, b in _bands(profile)
    ]
    for name, action, grams, head in _heads():
        blocks = [
            *foot,
            Block(c.blue, 84, 64, 8, z=39, name="shoulder"),
            *(replace(part, z=part.z + 47) for part in head),
        ]
        # Select the accessible working surface rather than a frame member.
        index, offset = {
            "parts_cup": (0, (0, 0, 1)),
            "bit_tray": (0, (0, -0.5, 1)),
            "card_clip": (0, (0, 0, 1)),
            "cable_saddle": (0, (0, 0, 1)),
            "wire_comb": (0, (0.5, 0, 1)),
            "limit_stop": (-1, (0, -1, 0)),
            "flag": (1, (0, -1, 0)),
            "work_light": (-1, (0, -1, 0)),
        }.get(name, (-1, (0, 0, 1)))
        pos = len(foot) + 1 + index if index >= 0 else index
        blocks[pos] = replace(blocks[pos], name="tool")
        group.add(
            key + "_" + name,
            grams + 123,
            None,
            *blocks,
            grip=len(foot),
            sites=(
                Site("shoulder", "shoulder", ("insert",), (0, 0, -1)),
                Site("tool", "tool", (action,), offset),
            ),
        )
    return group.arrange()


GROUPS = tuple(_range(key, profile) for key, profile in PROFILES.items())


def _build(name, kit, finish):
    return _DESIGNS[name].build(name, finish)


_DESIGNS = {name: d for group in GROUPS for name, d in group.items.items()}


def kits(kit_type):
    for name, d in _DESIGNS.items():
        key = d.family.removesuffix("_mounts")
        part = name.removeprefix(key + "_")
        yield (
            name,
            kit_type(
                d.family,
                d.environment,
                d.actions,
                ("profile_" + key, "mount_" + part),
                d.materials,
                _build,
            ),
        )
