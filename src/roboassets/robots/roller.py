"""Motorized pinch rolls. Coupled presets assume rolling without slip."""

from math import degrees, pi

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from ..model import Finish
from .bodywork import panel, turned
from .coupling import carbon, ceramic, copper, end_effector, pad
from .hardware import amber, cyan, pin, visor

_leaf = c.Stock("polymer", Finish((54, 126, 96), 0.28), 0.5)
RADIUS = 0.014
# Opening, workpiece rotation and longitudinal feed, in metres and radians.
OPERATIONS = {
    "can": (0.064, 0, 0),
    "quarter_turn": (0.064, pi / 2, 0),
    "tube": (0.025, 0, 0),
    "strip": (0.003, 0, 0),
    "advance": (0.003, 0, 0.036),
}


def roller_positions(opening, *, turn=0.0, feed=0.0):
    """Turn a cylinder about +Z in radians, or advance a flat strip along +Y in metres.

    Both rubber wheels turn the same way for a cylindrical workpiece. They
    counter-rotate to feed stock through the nip. Angles specify wheel motion,
    not a constraint on a free object.
    """
    if not 0.002 <= opening <= 0.096 or (turn and feed):
        raise ValueError("Use a 2–96 mm opening and either a turn or a feed")
    q = {}
    for side, s in (("left", -1), ("right", 1)):
        angle = -(turn * opening / 2 + s * feed) / RADIUS
        if not -4 * pi <= angle <= 4 * pi:
            raise ValueError("Wheel travel exceeds two revolutions")
        q[side + "_carriage"] = (0.096 - opening) / 2
        q[side + "_roll"] = angle
    return q


def _drive():
    yield rod(c.steel, "z", 9, 69, z=22)
    yield panel(_leaf, 120, 58, 35, 0, 0, 45, 16)
    yield panel(carbon, 172, 59, 22, 0, 0, 58, 9)
    yield panel(ceramic, 176, 52, 19, 0, 0, 58, 8)
    yield panel(visor, 80, 3, 12, 0, -29, 58, 1.4)
    yield from row(7, 6, B(cyan, 4, 1.5, 5, 10, -30, 56))
    yield rod(amber, "y", 3, 9, -29, -30, 53.5)
    yield panel(_leaf, 161, 56, 6, 0, 0, 70, 2.2)
    for s in (-1, 1):
        x = 80 * s
        yield panel(carbon, 12, 52, 14, x + 3 * s, 0, 73, 5.5)
        yield from row(2, 32, rod(c.steel, "z", 4, 9, x + 3 * s, 0, 79), "y")
        yield from row(3, 5, panel(_leaf, 3, 2, 11, s * 65, -26, 58, 0.7))
    yield from row(2, 34, rod(c.steel, "x", 151, 6, 0, 0, 73), "y")
    yield rod(copper, "x", 151, 5, 0, 0, 73)
    for i in range(-6, 7):
        yield B(carbon, 1.3, 5, 1, i * 11, -23, 73)


def _carriage(x):
    yield panel(carbon, 28, 50, 14, x, 0, 86, 4.8)
    yield panel(_leaf, 26, 54, 11, x, 0, 87, 4)
    yield from row(2, 41, rod(c.steel, "z", 4, 7, x, 0, 93), "y")
    yield rod(_leaf, "z", 18, 27, x, 0, 93)
    yield rod(copper, "z", 4, 27, x, 0, 106)
    yield rod(carbon, "z", 6, 22, x, 0, 111)
    yield rod(c.steel, "z", 3, 14, x, 0, 116)


def _roll(side, x):
    # Shallow circumferential grooves, a contrasting end cap and an
    # off-axis index mark reveal rotation even on a cylindrical part.
    profile = [(0, 0), (12.5, 0), (14, 1.5)]
    for z in (8, 15, 39, 46):
        profile.extend(((14, z - 1), (13, z - 0.4), (13, z + 0.4), (14, z + 1)))
    profile.extend(((14, 52.5), (12.5, 54), (0, 54)))
    yield turned(pad, x, 0, 119, profile, side + "_pad")
    yield rod(c.steel, "z", 2, 23, x, 0, 173)
    yield rod(_leaf, "z", 3, 22, x, 0, 175)
    yield rod(carbon, "z", 2, 9, x, 0, 178)
    yield rod(c.steel, "z", 2, 6, x, 0, 180)
    yield panel(amber, 3, 7, 2, x, -7, 178, 0.8, side + "_index")


def roller():
    links, sites = [], []
    for side, s in (("left", -1), ("right", 1)):
        x = s * 62
        slide = side + "_carriage"
        links.extend(
            (
                (
                    slide,
                    "base",
                    "slide_x" if s < 0 else "slide_-x",
                    (x, 0, 79),
                    (0, 47),
                    0.14,
                    88,
                    0.17,
                    tuple(_carriage(x)),
                ),
                (
                    side + "_roll",
                    slide,
                    "z",
                    (x, 0, 119),
                    (-720, 720),
                    0.065,
                    0.36,
                    11,
                    tuple(_roll(side, x)),
                ),
            )
        )
        sites.append(pin(side + "_contact", side + "_pad", "grasp roll feed", (-s, 0, 0)))
        sites.append(pin(side + "_index", side + "_index", "track"))
    poses = {}
    for key, (opening, turn, feed) in OPERATIONS.items():
        state = roller_positions(opening, turn=turn, feed=feed)
        poses[key] = {k: degrees(v) if k.endswith("_roll") else v * 1000 for k, v in state.items()}
    return end_effector(0.65, _drive(), links, sites, poses)
