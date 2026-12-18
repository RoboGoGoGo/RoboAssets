"""Spherical RRP manipulator with an indexing wrist and an internal gripper.

The wrist carries the same four independent slides as the standalone tool.
Coordinates use the center of the pad band as the bushing datum.
"""

from math import atan2, cos, degrees, hypot, pi, radians, sin

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from ..model import Finish
from .bodywork import panel, turned
from .bore import bore_positions
from .coupling import carbon, ceramic, copper
from .hardware import amber, cyan, cylinder, slate, visor
from .kinematics import robot
from .mounting import DOWN, attach

HEIGHT = 1180
REACH = 710
FACE = 97
PAD = 125
PICK_HEIGHT = 870
SEAT = 1090
_honey = c.Stock("steel", Finish((237, 153, 35), 0.34, 0.28), 0.48)
_iron = c.Stock("steel", Finish((65, 80, 95), 0.42, 0.43), 0.45)


def _foundation():
    yield turned(
        _iron,
        0,
        0,
        0,
        (
            (0, 0),
            (229, 0),
            (239, 9),
            (239, 32),
            (227, 39),
            (164, 39),
            (142, 144),
            (142, 190),
            (0, 190),
        ),
    )
    yield rod(carbon, "z", 18, 325, z=190)
    yield rod(c.steel, "z", 14, 314, z=208)
    yield rod(amber, "z", 5, 318, z=214)
    for i in range(10):
        x, y = 202 * cos(i * pi / 5), 202 * sin(i * pi / 5)
        yield rod(c.iron, "z", 8, 32, x, y, 39)
        yield rod(c.steel, "z", 9, 22, x, y, 47)
    yield panel(carbon, 102, 99, 117, 0, 135, 112, 15)
    yield from row(2, 47, rod(c.steel, "y", 13, 31, 0, 189, 86))


def _trunnion():
    yield rod(_honey, "z", 111, 326, z=222)
    yield rod(carbon, "z", 10, 331, z=294)
    yield turned(
        _honey,
        0,
        0,
        333,
        ((0, 0), (163, 0), (154, 52), (119, 112), (119, 431), (147, 476), (147, 502), (0, 502)),
    )
    yield panel(carbon, 127, 25, 297, 0, -103, 610, 12)
    yield from row(10, 19, panel(slate, 92, 19, 9, 0, -113, 645, 3), "z")
    yield panel(visor, 72, 33, 60, 0, -111, 503, 10)
    yield from row(3, 18, B(cyan, 13, 3, 13, 0, -128, 499))
    yield panel(_iron, 312, 210, 86, 0, 0, 863, 31)
    for s in (-1, 1):
        x = s * 132
        yield panel(_honey, 68, 192, 336, x, 0, 1017, 33)
        yield panel(carbon, 9, 104, 116, 167 * s, 0, 997, 4)
        yield from row(4, 21, B(slate, 6, 80, 8, s * 172, 0, 996), "z")
        yield rod(_honey, "x", 68, 206, x, 0, HEIGHT - 103)
        yield rod(_iron, "x", 34, 165, s * 178, 0, HEIGHT - 82.5)
        yield rod(carbon, "x", 31, 140, s * 202, 0, HEIGHT - 70)
        yield rod(copper, "x", 8, 130, s * 220, 0, HEIGHT - 65)
        yield rod(slate, "x", 10, 109, s * 226, 0, HEIGHT - 54.5)
        for i in range(6):
            a = i * pi / 3
            yield rod(c.steel, "x", 6, 12, s * 233, 43 * cos(a), HEIGHT - 6 + 43 * sin(a))
        yield rod(c.steel, "x", 10, 146, s * 93, 0, HEIGHT - 73)


def _barrel():
    # Four extrusions surround the ram. Keep the full travel clear.
    for s in (-1, 1):
        yield panel(_iron, 17, 652, 152, 79.5 * s, -88, HEIGHT, 8)
        yield panel(_honey, 165, 651, 29, 0, -88, HEIGHT + s * 77, 12)
        yield panel(ceramic, 133, 429, 8, 0, -49, HEIGHT + s * 94, 3)
        yield panel(carbon, 9, 187, 66, s * 92, -269, HEIGHT, 4)
        yield from row(8, 19, B(slate, 4, 7, 45, s * 97, -269, HEIGHT - 22.5), "y")
        yield panel(copper, 14, 30, 32, 56 * s, -403, HEIGHT, 4)
        yield panel(_iron, 17, 37, 105, 70 * s, -403, HEIGHT, 8)
        yield panel(_iron, 153, 38, 23, 0, -403, HEIGHT + s * 63.5, 10)
    yield panel(carbon, 157, 17, 155, 0, 237, HEIGHT, 6)
    yield panel(visor, 125, 14, 57, 0, 247, HEIGHT, 5)
    yield from row(3, 33, B(cyan, 23, 3, 14, 0, 254, HEIGHT - 7))
    yield rod(_iron, "z", 17, 60, 0, 169, HEIGHT + 98)
    yield rod(cyan, "z", 17, 55, 0, 169, HEIGHT + 115)
    yield cylinder("top", carbon, "z", 10, 56, 0, 169, HEIGHT + 132)


def _ram():
    y = -REACH
    yield rod(c.steel, "y", 673, 97, 0, -279.5, HEIGHT - 48.5)
    yield B(_iron, 98, 644, 12, 0, -279, HEIGHT - 6)
    yield B(carbon, 39, 643, 5, 0, -267, HEIGHT + 43)
    for i in range(16):
        yield B(copper, 32 if i % 5 == 0 else 20, 3, 3, 0, -591 + i * 10, HEIGHT + 48)
    yield panel(_iron, 152, 54, 137, 0, y + 101, HEIGHT, 24)
    for s in (-1, 1):
        yield panel(_honey, 26, 116, 69, s * 60, y + 47, HEIGHT, 11)
        yield rod(_honey, "x", 26, 90, s * 60, y, HEIGHT - 45)
        yield rod(slate, "x", 19, 66, s * 80, y, HEIGHT - 33)
        yield rod(copper, "x", 8, 54, s * 92, y, HEIGHT - 27)
        yield rod(carbon, "x", 6, 38, s * 98, y, HEIGHT - 19)


def _neck():
    yield rod(_iron, "x", 94, 83, 0, -REACH, HEIGHT - 41.5)
    yield rod(_iron, "z", 34, 78, 0, -REACH, HEIGHT - 66)
    yield rod(copper, "z", 7, 83, 0, -REACH, HEIGHT - 63)


def _stance(azimuth, distance, z, pitch, grip=True):
    # Convert the desired point in the bore to a wrist pivot. A positive
    # elevation raises the ram, so add it back at the compensating wrist.
    length = FACE + PAD
    forward = distance + length * sin(radians(pitch))
    dz = z + length * cos(radians(pitch)) - HEIGHT
    elevation = degrees(atan2(dz, forward))
    state = {
        "azimuth": azimuth,
        "elevation": elevation,
        "extension": hypot(forward, dz) - REACH,
        "wrist_pitch": pitch + elevation,
    }
    if grip:
        state.update({k: 1000 * v for k, v in bore_positions(0.036).items()})
    return state


def polar(hand, *, standard):
    tool = attach(hand, "wrist_roll", (0, -REACH, HEIGHT - FACE), DOWN)
    wrist = (
        rod(carbon, "z", 19, 85, 0, -REACH, HEIGHT - 85),
        rod(cyan, "z", 4, 86, 0, -REACH, HEIGHT - 83),
        rod(c.steel, "z", 12, 82, 0, -REACH, HEIGHT - FACE),
        *tool.base,
    )
    links = (
        ("azimuth", "base", "z", (0, 0, 222), (-163, 163), 53, 384, 1.6, tuple(_trunnion())),
        ("elevation", "azimuth", "-x", (0, 0, HEIGHT), (-24, 31), 18, 290, 1.5, tuple(_barrel())),
        (
            "extension",
            "elevation",
            "slide_-y",
            (0, -REACH, HEIGHT),
            (-110, 216),
            7.2,
            395,
            0.9,
            tuple(_ram()),
        ),
        (
            "wrist_pitch",
            "extension",
            "x",
            (0, -REACH, HEIGHT),
            (-109, 18),
            1.4,
            59,
            2.8,
            tuple(_neck()),
        ),
        (
            "wrist_roll",
            "wrist_pitch",
            "-z",
            (0, -REACH, HEIGHT - 66),
            (-180, 180),
            0.49 + tool.base_mass,
            17,
            3.7,
            wrist,
        ),
        *tool.links,
    )
    return robot(
        "robot_arms",
        "assembly",
        42,
        tuple(_foundation()),
        links,
        tool.sites,
        {
            "insert": _stance(0, REACH, PICK_HEIGHT, 0, False),
            "grasp": _stance(0, REACH, PICK_HEIGHT, 0),
            "lift": _stance(0, REACH, 1060, 0),
            "swing": _stance(-45, 831, 1180, -44),
            "line_up": _stance(-90, 903, HEIGHT, -90),
            "seat": _stance(-90, SEAT, HEIGHT, -90),
            "release": _stance(-90, SEAT, HEIGHT, -90, False),
            "inspect": {**_stance(42, 923, 1236, -26), "wrist_roll": 75},
        }
        if standard
        else {
            "reach": {"azimuth": -38, "extension": 152, "elevation": -12, "wrist_pitch": -12},
            "present": {"azimuth": 31, "wrist_pitch": -86, "wrist_roll": 65},
        },
    )
