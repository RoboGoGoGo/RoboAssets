"""Tern. Guarded impulse strip, pivoting pressure beam and separate timer housing."""

from math import radians

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    jade = Finish((42, 107, 99), 0.29, 0.33)
    pearl = Finish((233, 228, 210), 0.23)
    gold = Finish((191, 133, 55), 0.39, 0.48, "brushed")
    cherry = Finish((176, 39, 28), 0.21)
    b("foot_left", RUBBER, (-146, 0, 4), (54, 101, 8), 3.8, solid=True)
    b("foot_right", RUBBER, (146, 0, 4), (54, 101, 8), 3.8, solid=True)
    b("sill", jade, (0, 0, 17), (383, 110, 19), 7, solid=True)
    b("rail", jade, (0, 13, 36), (367, 65, 29), 6, solid=True)
    b("wear_plate", NICKEL, (9, 13, 51), (303, 42, 3), 1.4, solid=True)
    b("heater", BLACK, (9, 13, 54), (290, 17, 3), 1, solid=True)
    b("ribbon", gold, (9, 13, 56), (280, 10, 1), 0.45, solid=True)
    b("terminal", pearl, (166, 13, 53), (16, 37, 6), 2.8, solid=True)
    for i, x in enumerate((-147, 166)):
        b(f"strap_{i}", NICKEL, (x, 13, 54), (15, 28, 5), 1.6)
        b(f"screw_{i}", BLACK, (x, 13, 57), (3.3, 1.4))
        b(f"slot_{i}", NICKEL, (x, 13, 57.7), (4.2, 0.85, 0.12))
    b("cabinet", pearl, (-105, -36, 36), (161, 40, 43), 7, solid=True)
    b("insert", BLACK, (-105, -56, 38), (146, 3, 31), 1.47)
    b("display", Finish((20, 36, 31), 0.12), (-118, -58, 38), (64, 1.7, 23), 0.8)
    b("indicator", cherry, (-162, -58, 38), (12, 3, 12), 1.4, axis="y")
    for i in range(9):
        b(f"slot_vent_{i}", BLACK, (-174 + 5 * i, -36, 57.7), (2, 20, 1), 0.47)
    b("label", jade, (39, -19.7, 38), (94, 1.9, 18), 0.94)
    marks = [
        Marking("name", "label", "TERN / 280", style="badge"),
        Marking("status", "display", "1.0 s", style="display"),
    ]
    # The pivot is supported from both sides. The near ear clears the control pod.
    for i, y in enumerate((-5, 31)):
        b(f"ear_{i}", jade, (-167, y, 64), (34, 8, 43), 3.9, solid=True)
        b(f"cheek_{i}", jade, (-167, y, 82), (34, 8, 34), 2, axis="y")
        b(f"plug_{i}", NICKEL, (-167, y, 82), (18, 13, 18), 2, axis="y")
    b("pin", BLACK, (-167, 13, 82), (12, 51, 12), 2, axis="y")
    b("journal", jade, (-167, 13, 82), (31, 24, 31), 3, axis="y", link="arm", grams=48)
    b("beam", jade, (10, 13, 82), (354, 24, 29), 6, link="arm", grams=323)
    b("reveal", NICKEL, (3, 0.95, 82), (268, 1, 3), 0.46, link="arm")
    b("spacer", NICKEL, (9, 13, 65), (288, 20, 6), 1, link="arm", grams=51)
    b("bar", RUBBER, (9, 13, 59.4), (283, 13, 5.6), 1.8, link="arm", grams=29)
    b("grip", BLACK, (177, 13, 94), (95, 46, 37), 12, link="arm", grams=111)
    b("inset", pearl, (177, 13, 111), (70, 28, 4), 1.95, link="arm")
    for i in range(8):
        b(f"rib_{i}", RUBBER, (152 + 7 * i, 13, 113.4), (2, 22, 1.6), 0.79, link="arm")
    joints = [
        Joint(
            "arm",
            (0, -1, 0),
            radians(48),
            (0.177, 0.013, 0.1125),
            (-0.167, 0.013, 0.082),
            damping=0.25,
            resistance=1.47,
        )
    ]
    sites = [Site("clamp", "grip", ("open", "close"), (0, 0, 1))]
    for x, key, color, label in ((-73, "time", pearl, "SEC"), (-50, "start", cherry, "GO")):
        b(key + "_bezel", NICKEL, (x, -58, 38), (21, 5, 21), 1, axis="y")
        b(key + "_cap", color, (x, -62, 38), (18, 7, 18), 2, axis="y", link=key, grams=5)
        marks.append(
            Marking(key + "_text", key + "_cap", label, "front", (0.65, 0.51), style="key")
        )
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.003,
                metres((x, -65.5, 38)),
                damping=0.5,
                resistance=0.05,
                spring=Spring(360, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
    return Asset("tern_impulse_sealer", d.parts, joints, markings=marks, sites=sites)


design = Original(
    "tern_impulse_sealer",
    build,
    family="electronics",
    environment="workplace",
    interactions=("open", "close", "press", "stop", "time"),
    materials=("steel", "rubber", "polymer"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    coated_parts=("sill", "rail", "beam", "cabinet"),
    notes="Tern impulse sealer. Lift the arm to load the bed. Choose a pulse duration, close and press Go. Lift or press Go again to interrupt. The timer simulates the pulse and cooldown. Fixed heating strip. No heat, film bonding or deformation.",
)
