"""Linden adjustable book rest. A central opening relieves the book spine."""

from math import radians

from ..model import Asset, Finish, Joint, Site
from .drawing import BLACK, BRASS, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    ash = Finish((185, 133, 79), 0.42, 0, "oak_cross")
    end = Finish((174, 115, 61), 0.4, 0, "oak")
    teal = Finish((30, 75, 75), 0.26, 0.38)
    felt = Finish((36, 57, 53), 0.91)
    b("footboard", ash, (0, -15, 16), (344, 105, 22), 7, solid=True)
    b("ledge", teal, (0, -34, 29), (342, 57, 6), 2.8, solid=True)
    b("liner", felt, (0, -33, 32.8), (306, 37, 1.6), 0.7, solid=True)
    b("heel", ash, (0, 94, 13), (296, 24, 16), 7, solid=True)
    b("bridge", ash, (0, 0, 66), (119, 16, 51), 6, link="tilt", grams=64)
    b("header", ash, (0, 0, 238), (120, 16, 35), 6, link="tilt", grams=51)
    b("inlay", teal, (0, -8.2, 238), (60, 1, 8), 0.45, link="tilt")
    b("stripe", BRASS, (0, -8.8, 238), (48, 0.4, 1.5), 0.15, link="tilt")
    joints = [
        Joint(
            "tilt",
            (-1, 0, 0),
            radians(48),
            (0, 0, 0.2555),
            (0, 0, 0.048),
            damping=0.47,
            resistance=0.92,
        )
    ]
    sites = [Site("incline", "header", ("tilt", "raise"), (0, 0, 1))]
    for side, sign in (("left", -1), ("right", 1)):
        x = sign * 109
        b(side + "_runner", teal, (x, 55, 12), (30, 111, 13), 5.8, solid=True)
        for i, y in enumerate((-50, 94)):
            b(f"{side}_pad_{i}", RUBBER, (x, y, 2.5), (9, 5), solid=True)
        b(side + "_wing", end, (sign * 100, 0, 147), (98, 18, 218), 8, link="tilt", grams=202)
        for i, u in enumerate((71, 131)):
            b(f"{side}_felt_{i}", felt, (sign * u, -9, 150), (13, 2, 175), 0.95, link="tilt")
        b(side + "_ear", teal, (sign * 160, 0, 43), (16, 35, 42), 7, solid=True)
        b(side + "_joint", BRASS, (sign * 159, 0, 48), (22, 21, 21), 2.3, axis="x")
        b(side + "_bolt", BLACK, (sign * 170, 0, 48), (3, 11, 11), 1.25, axis="x")
        # The page stops fold outward, away from the gutter.
        b(side + "_seat", BRASS, (x, -53, 40), (18, 14, 24), 5.3, solid=True)
        b(side + "_eye", teal, (x, -66, 46), (18, 10, 18), 2.6, axis="y", link=side, grams=8)
        b(side + "_screw", BRASS, (x, -62, 46), (9, 22, 9), 0.95, axis="y")
        b(side + "_wire", BRASS, (x, -66, 78), (5, 5, 64), 0.8, axis="z", link=side, grams=11)
        b(side + "_sleeve", teal, (x, -65, 109), (10, 11, 30), 4.7, link=side, grams=6)
        b(side + "_tip", RUBBER, (x, -57, 115), (9, 8, 16), 3.9, link=side, grams=3)
        joints.append(
            Joint(
                side,
                (0, sign, 0),
                radians(90),
                metres((x, -70, 111)),
                metres((x, -66, 46)),
                damping=0.008,
                resistance=0.035,
            )
        )
        sites.append(Site(side, side + "_sleeve", ("fold", "raise"), (0, -1, 0)))
    return Asset("linden_reading_stand", d.parts, joints, sites=sites)


design = Original(
    "linden_reading_stand",
    build,
    family="workplace",
    environment="workplace",
    interactions=("tilt", "fold", "raise", "place"),
    materials=("wood", "brass", "rubber"),
    mechanisms=("hinge",),
    notes="Linden reading stand. Tilt the split backrest and fold either page keeper outward. Fixed shelf, feet, friction pivots and pads. Pages and elastic bending are omitted.",
    mapped=True,
)
