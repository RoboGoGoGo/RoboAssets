"""Four independent slides for picking a workpiece by its internal diameter."""

from math import cos, pi, sin

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from ..machined import TURNINGS
from ..model import Finish
from .bodywork import panel, turned
from .coupling import carbon, copper, end_effector, pad
from .hardware import amber, cyan, cylinder, pin, visor

_case = c.Stock("polymer", Finish((143, 61, 60), 0.33), 0.42)
_DIRECTIONS = (
    ("right", 1, 0, "x"),
    ("rear", 0, 1, "y"),
    ("left", -1, 0, "-x"),
    ("front", 0, -1, "-y"),
)
WORKPIECES = {
    "bushing": "flanged_bronze_bushing",
    "race": "bearing_inner_race",
    "pulley": "poly_v_pulley",
    "ferrule": "pipe_ferrule",
}


def bore_positions(diameter):
    """Displacements in metres for a centered, circular bore."""
    if not 0.032 <= diameter <= 0.080:
        raise ValueError("Expected a bore between 32 and 80 mm")
    return {key + "_slide": diameter / 2 - 0.016 for key, *_ in _DIRECTIONS}


def _housing():
    yield rod(carbon, "z", 10, 76, z=22)
    yield rod(c.steel, "z", 6, 101, z=29)
    yield turned(_case, 0, 0, 34, ((0, 0), (50, 0), (56, 4), (58, 6), (58, 22), (56, 24), (0, 24)))
    yield rod(copper, "z", 3, 116, z=54)
    yield rod(carbon, "z", 6, 117, z=58)
    yield panel(visor, 48, 9, 17, 0, -54, 45, 4)
    yield from row(4, 7, B(cyan, 4, 2, 5, -3, -58, 43))
    for i in range(4):
        a = (2 * i + 1) * pi / 4
        x, y = cos(a), sin(a)
        yield rod(c.iron, "z", 3, 10, 48 * x, 48 * y, 64)
        yield rod(c.steel, "z", 1.5, 6, 48 * x, 48 * y, 67)
        yield rod(carbon, "z", 1, 3, 48 * x, 48 * y, 68.5)
        yield rod(amber, "z", 2, 7, 33 * x, 33 * y, 64)
    yield rod(c.steel, "z", 6, 14, z=64)
    yield rod(visor, "z", 1.5, 11, z=70)
    for _, x, y, axis in _DIRECTIONS:
        along = axis[-1]
        cross = "x" if y else "y"
        yield B(c.iron, 48 if x else 18, 18 if x else 48, 4, 33 * x, 33 * y, 64)
        yield from row(2, 11, rod(c.steel, along, 48, 4, 33 * x, 33 * y, 66), cross)
        for i in range(6):
            r = 17 + i * 7
            yield B(copper, 1 if x else 5, 5 if x else 1, 1, r * x, r * y, 68)


def _slide(key, x, y):
    yield panel(carbon, 23 if x else 16, 16 if x else 23, 12, x * 20, y * 20, 76, 3)
    yield panel(_case, 18 if x else 14, 14 if x else 18, 5, x * 20, y * 20, 82, 2)
    yield rod(c.steel, "z", 4, 8, 24 * x, 24 * y, 84)
    yield rod(carbon, "z", 1, 4, 24 * x, 24 * y, 88)
    px, py = 11.5 * x, 11.5 * y
    yield rod(c.steel, "z", 17, 12, px, py, 82)
    yield rod(copper, "z", 4, 13, px, py, 95)
    yield rod(carbon, "z", 6, 10, px, py, 99)
    yield cylinder(key + "_pad", pad, "z", 40, 9, px, py, 105)
    yield rod(amber, "z", 3, 8, px, py, 145)
    yield rod(c.steel, "z", 2, 5, px, py, 148)


def bore_gripper():
    links, sites = [], []
    for key, x, y, axis in _DIRECTIONS:
        links.append(
            (
                key + "_slide",
                "base",
                "slide_" + axis,
                (11.5 * x, 11.5 * y, 70),
                (0, 24),
                0.072,
                64,
                0.09,
                tuple(_slide(key, x, y)),
            )
        )
        sites.append(pin(key + "_contact", key + "_pad", "expand grasp", (x, y, 0)))
    poses = {
        title: {k: 1000 * v for k, v in bore_positions(TURNINGS[model].bore / 1000).items()}
        for title, model in WORKPIECES.items()
    }
    return end_effector(0.63, _housing(), links, sites, poses)
