"""Opposing rotary jaws with independently leveled precision tips."""

from math import asin, degrees

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from ..model import Finish
from .bodywork import panel
from .coupling import carbon, ceramic, copper, end_effector
from .hardware import cyan, cylinder, pin, visor

_blue = c.Stock("polymer", Finish((51, 84, 143), 0.33), 0.42)
_ruby = c.Stock("rubber", Finish((188, 38, 86), 0.24), 0.81)
SAMPLES = {
    "wire": ("gold_pin", (0.5, 19)),
    "chip": ("logic_chip", (5, 10, 2)),
    "crystal": ("optic_blank", (4, 15)),
    "bead": ("ceramic_bead", (6,)),
    "relay": ("relay_block", (22, 11, 12)),
}


def tweezer_positions(opening, *, offset=0.0):
    """Aim flat tips at parallel faces 0.5–32 mm apart. Offset is in metres."""
    distances = (0.014 - opening / 2 + offset, 0.014 - opening / 2 - offset)
    if not 0.0005 <= opening <= 0.032 or not all(
        -0.002 - 1e-14 <= d <= 0.01375 + 1e-14 for d in distances
    ):
        raise ValueError("Both contact planes must be between 0.25 and 16 mm from center")
    q = {}
    for side, d in zip(("left", "right"), distances, strict=True):
        angle = asin(d / 0.057)
        q[side + "_lever"] = angle
        q[side + "_tip"] = -angle
    return q


def _body():
    yield rod(_blue, "z", 12, 54, z=22)
    yield rod(c.steel, "z", 3, 52, z=30)
    yield panel(ceramic, 61, 39, 26, 0, 0, 44, 11)
    yield panel(_blue, 62, 37, 13, 0, 0, 48, 6)
    yield panel(visor, 38, 4, 10, 0, -18.5, 48, 1)
    yield from row(5, 5, B(cyan, 3, 1, 4, 0, -20.5, 46))
    yield panel(carbon, 52, 34, 9, 0, 0, 57, 4)
    yield rod(c.steel, "z", 8, 10, z=61)
    yield rod(visor, "z", 2, 8, z=69)
    yield cylinder("optical_axis", cyan, "z", 1, 6, z=71)
    for x in (-17, 17):
        for s in (-1, 1):
            yield panel(_blue, 17, 5, 24, x, s * 10, 68, 2)
            yield rod(c.steel, "y", 7, 15, x, s * 11, 62.5)
            yield rod(copper, "y", 2, 10, x, s * 15, 65)
            yield rod(carbon, "y", 1, 5, x, s * 16, 67.5)


def _lever(x):
    yield rod(carbon, "y", 15, 15, x, 0, 62.5)
    yield panel(_blue, 11, 12, 26, x, 0, 84, 4)
    yield panel(ceramic, 9, 10, 18, x, 0, 98, 3)
    yield panel(c.steel, 5, 7, 20, x, 0, 113, 2)
    yield panel(copper, 2, 2, 13, x, -3.5, 112, 0.75)
    yield panel(c.steel, 5, 12, 4, x, 0, 121, 1.55)
    yield from row(2, 11.6, panel(c.steel, 4.6, 1.6, 6, x, 0, 124, 0.7), "y")
    yield from row(2, 11.6, rod(c.steel, "y", 1.6, 5.5, x, 0, 124.25), "y")
    yield from row(2, 11, rod(c.steel, "y", 2, 4, x, -6, 83), "z")


def _tip(name, s):
    x = s * 17
    yield rod(carbon, "y", 8, 5.7, x, 0, 124.15)
    yield rod(copper, "y", 10, 3.8, x, 0, 125.1)
    yield panel(c.steel, 3.6, 5.4, 17, x, 0, 135, 1.3)
    yield panel(ceramic, 3.3, 5.2, 9, x, 0, 144.5, 1)
    yield panel(_ruby, 1.6, 5, 8, x - 2.2 * s, 0, 145, 0.34, name + "_pad")
    yield from row(3, 3, B(_blue, 1, 5, 1, x + 1.6 * s, 0, 144), "z")


def tweezers():
    links = []
    sites = [pin("sight", "optical_axis", "inspect")]
    for side, s in (("left", -1), ("right", 1)):
        axis = "y" if s < 0 else "-y"
        lever = side + "_lever"
        x = 17 * s
        links.extend(
            (
                (
                    lever,
                    "base",
                    axis,
                    (x, 0, 70),
                    (-2.1, 13.96),
                    0.046,
                    0.66,
                    2.8,
                    tuple(_lever(x)),
                ),
                (
                    side + "_tip",
                    lever,
                    axis,
                    (x, 0, 127),
                    (-13.96, 2.1),
                    0.009,
                    0.19,
                    3.2,
                    tuple(_tip(side, s)),
                ),
            )
        )
        sites.append(pin(side + "_contact", side + "_pad", "pick pinch", (-s, 0, 0)))
    poses = {}
    for title, (_, size) in SAMPLES.items():
        gap = size[0] * (0.001 if len(size) == 3 else 0.002)
        poses[title] = {k: degrees(v) for k, v in tweezer_positions(gap).items()}
    return end_effector(0.225, _body(), links, sites, poses)
