"""Shoal. Swing float valve for an aquarium top-off line."""

from math import pi

import numpy as np

from ..model import Asset, Finish, Joint, Marking, Site
from ..surfaces import revolved
from .drawing import BRASS, NICKEL, RUBBER, Drawing, Original


def shells(asset):
    meshes = {}
    for p in asset.parts:
        if p.name.startswith("cup_"):
            path = [
                (0, -10),
                (10, -10),
                (11, -7),
                (13, -3),
                (22, 5),
                (26, 7),
                (27, 9),
                (26, 10),
                (21, 9),
                (17, 7),
                (10, 2),
                (0, 1),
            ]
            mat = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])
        elif p.name == "float":
            path = [
                (0, -33),
                (12, -33),
                (20, -31),
                (26, -27),
                (30, -20),
                (32, -11),
                (32, 11),
                (30, 20),
                (26, 27),
                (20, 31),
                (12, 33),
                (0, 33),
            ]
            mat = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]])
        else:
            continue
        scale = p.size[1] / (2 * max(r for r, z in path)) if p.name == "float" else p.size[0] / 54
        v, f, n = revolved(tuple((r * scale, z * scale) for r, z in path), 88)
        meshes[p.name] = (v @ mat, f, n @ mat, p.finish)
    return meshes


def build():
    d = Drawing()
    b = d.block
    slate = Finish((57, 71, 85), 0.37, 0.16)
    cream = Finish((224, 224, 210), 0.32)
    signal = Finish((224, 92, 34), 0.24)
    yellow = Finish((248, 188, 64), 0.28)
    b("rail", slate, (-69, 34, 64), (38, 15, 127), 6, solid=True)
    for i, z in enumerate((27, 100)):
        b(f"cup_{i}", RUBBER, (-69, 48, z), (54, 20, 54), 2, axis="y", solid=True)
        b(f"nut_{i}", NICKEL, (-69, 26, z), (12, 6, 12), 2, axis="y")
        b(f"slot_{i}", slate, (-69, 22.95, z), (8, 1, 1.6), 0.47)
    b("foot", cream, (-69, 18, 74), (46, 30, 38), 9, solid=True)
    b("valve_case", cream, (-69, 0, 74), (45, 45, 41), 11, solid=True)
    b("face", slate, (-69, -22, 74), (41, 7, 17), 3)
    d.turn(
        "tail",
        BRASS,
        -69,
        0,
        [
            (0, 91),
            (16, 91),
            (16, 96),
            (11, 99),
            (11, 109),
            (8, 111),
            (8, 135),
            (5.5, 135),
            (5.5, 114),
            (0, 114),
        ],
    )
    for j in range(3):
        z = 111 + j * 8
        d.turn(
            f"ridge_{j}",
            BRASS,
            -69,
            0,
            [(7, z), (10, z), (10, z + 2), (8, z + 7), (7, z + 7), (7, z)],
        )
    b("inlet", slate, (-69, 0, 102), (26, 26, 11), 3, axis="z", solid=True)
    d.turn(
        "outlet",
        slate,
        -69,
        0,
        [(0, 52), (6, 52), (6, 34), (9, 34), (12, 48), (13, 50), (13, 55), (0, 55)],
    )
    d.turn("port", NICKEL, -69, 0, [(8, 36), (10, 36), (10, 40), (8, 40), (8, 36)])
    for i, y in enumerate((-12, 12)):
        b(f"ear_{i}", cream, (-39, y, 75), (29, 9, 25), 4, solid=True)
    b("pin", BRASS, (-31, 0, 75), (11, 37, 11), 3, axis="y")
    b("stub", slate, (-31, 0, 75), (18, 13, 18), 3, axis="y", link="valve", grams=9)
    b("arm", NICKEL, (6, 0, 75), (74, 7, 7), 2.9, axis="x", link="valve", grams=19)
    b("socket", cream, (38, 0, 75), (20, 17, 17), 5, axis="x", link="valve", grams=11)
    b("float", signal, (74, 0, 75), (66, 64, 64), 12, axis="x", link="valve", grams=41)
    b("equator", yellow, (74, 0, 75), (6, 66, 66), 2.95, axis="x", link="valve")
    b("plug", slate, (107, 0, 75), (4, 17, 17), 1.9, axis="x", link="valve")
    b("screw", NICKEL, (109, 0, 75), (3, 10, 10), 1.45, axis="x", link="valve")
    return Asset(
        "shoal_float_valve",
        d.parts,
        [
            Joint(
                "valve",
                (0, 1, 0),
                pi / 10.5,
                (0.074, 0, 0.104),
                (-0.031, 0, 0.075),
                damping=0.012,
                resistance=0.091,
            )
        ],
        markings=[Marking("brand", "face", "SHOAL", size=(0.88, 0.59), style="key")],
        sites=[Site("level", "float", ("turn", "lower", "raise"))],
    )


design = Original(
    "shoal_float_valve",
    build,
    "flow_controls",
    "home",
    ("fill", "lower", "raise", "turn"),
    ("steel", "polymer", "rubber", "brass"),
    ("hinge",),
    "Shoal float valve. Lower the float to simulate a falling tank level. Studio raises it during refill. Python L2 moves water between tanks in proportion to the opening, without automatic buoyancy. The rail and suction cups stay fixed. No fluid mesh or tubing.",
    behavior="water",
    mapped=True,
    coated_parts=("float", "valve_case", "rail"),
    shells=shells,
)
