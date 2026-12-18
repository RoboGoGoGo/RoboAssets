"""Adjustable vacuum array with four floating plungers and vented bellows.

The piston and rail displacements are kinematic. No adhesion or pneumatic
model is attached to the four seal sites.
"""

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from ..model import Finish
from .bodywork import panel, turned
from .coupling import carbon, copper, end_effector
from .hardware import amber, cyan, pin, visor

_violet = c.Stock("rubber", Finish((130, 93, 183), 0.52), 0.89)
_gold = c.Stock("polymer", Finish((243, 162, 24), 0.38), 0.44)

# Outer wall, contact lip, then inner wall returning to the inlet. The open
# throat runs all the way through the two convolutions and the wide skirt.
_CUP = (
    (8, 0),
    (8, 4),
    (10, 5),
    (17, 7),
    (17.5, 8),
    (17, 9),
    (11, 11),
    (11, 12),
    (18, 14),
    (18.5, 15),
    (18, 16),
    (12, 18),
    (12, 20),
    (21, 25),
    (22, 26),
    (22, 27),
    (20, 27),
    (10, 21),
    (10, 17),
    (15.5, 15),
    (9, 13),
    (9, 10),
    (14.5, 8),
    (7, 6),
    (6, 4),
    (6, 0),
    (8, 0),
)


def _manifold():
    yield rod(carbon, "z", 22, 64, z=22)
    yield panel(_gold, 208, 61, 28, 0, 0, 48, 10)
    yield panel(carbon, 224, 54, 15, 0, 0, 56, 6)
    yield panel(visor, 64, 6, 16, 0, -30, 45, 2)
    yield from row(4, 12, rod(cyan, "y", 3, 6, 0, -33, 42))
    for x in (-65, 65):
        yield rod(copper, "y", 13, 15, x, -33, 39)
        yield rod(carbon, "y", 7, 18, x, -41, 37.5)
        yield rod(c.steel, "y", 1, 11, x, -45, 41)
        yield rod(visor, "y", 1, 8, x, -46, 42)
    yield B(c.iron, 225, 47, 4, z=63)
    yield from row(2, 33, rod(c.steel, "x", 225, 8, z=63), "y")
    for x in (-115, 115):
        yield panel(carbon, 9, 54, 24, x, 0, 61, 4)
        yield from row(2, 33, rod(c.steel, "x", 3, 8, x * 1.042, 0, 63), "y")


def _crossbar(x):
    yield panel(carbon, 40, 51, 13, x, 0, 77.5, 3.5)
    yield panel(c.steel, 34, 146, 13, x, 0, 86.5, 5)
    yield panel(_gold, 30, 61, 11, x, 0, 97, 5)
    yield rod(visor, "z", 5, 21, x, 0, 102)
    yield rod(cyan, "z", 2, 14, x, 0, 107)
    for y in (-54, 54):
        yield rod(carbon, "z", 20, 37, x, y, 79)
        yield rod(copper, "z", 8, 28, x, y, 98)
        yield rod(c.iron, "z", 2, 23, x, y, 106)
        yield rod(c.steel, "z", 2, 20, x, y, 108)


def _plunger(key, x, y):
    yield rod(c.steel, "z", 25, 12, x, y, 98)
    yield from row(4, 3, rod(c.iron, "z", 1.6, 16, x, y, 116), "z")
    yield rod(amber, "z", 6, 20, x, y, 122)
    yield rod(carbon, "z", 3, 18, x, y, 127)
    yield turned(_violet, x, y, 129, _CUP, key + "_cup")


def vacuum():
    links, sites = [], []
    poses = {"compact": {}, "span": {}, "seal": {}, "step": {}}
    for side, s in (("left", -1), ("right", 1)):
        x = 63 * s
        rail = side + "_rail"
        links.append(
            (
                rail,
                "base",
                "slide_x" if s > 0 else "slide_-x",
                (x, 0, 71),
                (-35, 27),
                0.18,
                75,
                0.22,
                tuple(_crossbar(x)),
            )
        )
        poses["compact"][rail] = -35
        poses["span"][rail] = 27
        for row_name, y in (("front", -54), ("rear", 54)):
            key = side + "_" + row_name
            links.append(
                (
                    key,
                    rail,
                    "slide_-z",
                    (x, y, 108),
                    (0, 12),
                    0.045,
                    32,
                    0.13,
                    tuple(_plunger(key, x, y)),
                )
            )
            sites.append(pin(key + "_seal", key + "_cup", "seal lift release"))
            poses["seal"][key] = 8
            poses["step"][key] = 12 if s < 0 else 2
    return end_effector(0.79, _manifold(), links, sites, poses)
