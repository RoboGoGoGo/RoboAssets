"""Two opposing ribbed fins, represented by short rigid segments.

The shape is prescribed kinematically. The flexible blades in a physical
gripper would also deform under load, which these links do not simulate.
"""

from math import atan, cos, degrees, sin

from .. import construction as c
from ..construction import rod, row
from ..model import Finish
from .bodywork import panel
from .coupling import carbon, ceramic, end_effector
from .hardware import amber, cyan, pin, visor

_outer = c.Stock("rubber", Finish((36, 130, 118), 0.7), 0.8)
_inner = c.Stock("rubber", Finish((116, 211, 169), 0.79), 0.94)
_core = c.Stock("polymer", Finish((29, 60, 79), 0.44), 0.52)
_LENGTH = 24
_RADIUS = 62
_INSET = 10
_ROOT = 92
_SIDES = (("left", -1), ("right", 1))


def fin_positions(diameter):
    """Position all eight contact pads tangent to a sphere. Diameter in metres."""
    if not 0.060 <= diameter <= 0.120:
        raise ValueError("Expected a sphere between 60 and 120 mm in diameter")
    # Centers of the four pads form a regular circumscribed polygon. Start
    # three half-steps below the equator, then turn by one step per hinge.
    apothem = diameter * 500 + _INSET
    half = _LENGTH / 2
    bend = 2 * atan(half / apothem)
    start = -1.5 * bend
    radius = apothem * cos(start) + half * sin(start)
    q = {}
    for key, _ in _SIDES:
        q[key + "_slide"] = (_RADIUS - radius) / 1000
        q[key + "_root"] = start
        for i in (1, 2, 3):
            q[f"{key}_bend_{i}"] = bend
    return q


def _drive():
    yield rod(_core, "z", 13, 63, z=22)
    yield panel(ceramic, 165, 61, 32, 0, 0, 44, 14)
    yield panel(_core, 157, 65, 19, 0, 0, 48, 9)
    yield panel(visor, 64, 5, 16, 0, -31, 48, 2)
    yield panel(cyan, 41, 2, 4, -5, -34, 48, 0.9)
    yield rod(amber, "y", 3, 5, 22, -34, 45.5)
    yield panel(carbon, 154, 48, 7, 0, 0, 60.5, 3)
    yield from row(2, 26, rod(c.steel, "x", 151, 6, z=61), "y")
    for s in (-1, 1):
        yield from row(2, 38, rod(c.iron, "y", 5, 7, s * 50, -31, 44.5))


def _shoe(s):
    x = s * _RADIUS
    yield panel(_core, 28, 49, 15, x, 0, 74.5, 5)
    yield panel(_outer, 16, 40, 17, x, 0, 85, 5)
    yield from row(2, 14, rod(c.steel, "y", 3, 5, x, -24, 72))


def _section(s, i, pad):
    x = s * _RADIUS
    z = _ROOT + i * _LENGTH
    middle = z + _LENGTH / 2
    yield rod(_outer, "y", 38, 10, x, 0, z - 5)
    yield from row(2, 37, rod(ceramic, "y", 2, 5, x, 0, z - 2.5), "y")
    # A soft inner tread and a thinner spine are joined by alternating
    # diagonal ribs. Keep an open channel through the section.
    yield panel(_inner, 4, 37, 22, x - 8 * s, 0, middle, 1.9, pad)
    yield panel(_outer, 3, 33, 23, x + 8.5 * s, 0, middle, 1.4)
    yield panel(_outer, 14, 33, 4, x, 0, z + 2, 1.9)
    yield panel(_inner, 3, 31, 19, x, 0, middle, 1.4, pitch=s * (-1) ** i * 47)
    if i == 3:
        yield panel(_inner, 19, 36, 8, x, 0, z + 23, 3.9)


def adaptive():
    links, contacts = [], []
    for key, s in _SIDES:
        x = s * _RADIUS
        parent = key + "_slide"
        links.append(
            (
                parent,
                "base",
                "slide_-x" if s > 0 else "slide_x",
                (x, 0, 67),
                (0, 46),
                0.077,
                45,
                0.15,
                tuple(_shoe(s)),
            )
        )
        for i in range(4):
            name = key + (f"_bend_{i}" if i else "_root")
            patch = f"{key}_pad_{i + 1}"
            links.append(
                (
                    name,
                    parent,
                    "-y" if s > 0 else "y",
                    (x, 0, _ROOT + _LENGTH * i),
                    (-54, 26) if i == 0 else (0, 37),
                    0.014,
                    0.38,
                    2.9,
                    tuple(_section(s, i, patch)),
                )
            )
            contacts.append(pin(f"{key}_contact_{i + 1}", patch, "grasp conform", (-s, 0, 0)))
            parent = name
    poses = {"flare": {k + "_root": -21 for k, _ in _SIDES}}
    for title, d in (("small_fruit", 64), ("tomato", 80), ("melon", 120)):
        poses[title] = {
            k: v * 1000 if k.endswith("_slide") else degrees(v)
            for k, v in fin_positions(d / 1000).items()
        }
    poses["straight"] = {k + "_slide": 24 for k, _ in _SIDES}
    return end_effector(0.51, _drive(), links, contacts, poses)
