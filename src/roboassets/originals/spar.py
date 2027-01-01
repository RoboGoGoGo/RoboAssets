"""Spar. Two folding wings form the leads of a captive axial resistor."""

from math import pi

from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    iron = Finish((62, 79, 90), 0.33, 0.38)
    alum = Finish((151, 161, 165), 0.32, 0.71, "brushed")
    powder = Finish((50, 107, 116), 0.32, 0.06)
    ochre = Finish((227, 136, 41), 0.29)
    tan = Finish((206, 168, 121), 0.41)
    brown = Finish((99, 53, 31), 0.37)
    red = Finish((186, 53, 33), 0.37)
    b("sole", RUBBER, (0, 0, 2), (107, 65, 4), 1.9, solid=True)
    b("base", iron, (0, 0, 8), (114, 71, 11), 4, solid=True)
    b("bed", powder, (0, 0, 15), (106, 62, 8), 3.9, solid=True)
    b("column", alum, (0, 0, 32), (15, 32, 31), 3, solid=True)
    b("nest", iron, (0, 0, 48), (17, 11, 10), 2, solid=True)
    b("legend", iron, (0, -25, 19), (39, 9, 1.5), 0.72)
    for i, x in enumerate((-45, 45)):
        for j, y in enumerate((-23, 23)):
            b(f"stud_{i}_{j}", NICKEL, (x, y, 19), (7, 7, 3), 1.4, axis="z")
            b(f"slot_{i}_{j}", BLACK, (x, y, 20.48), (4.7, 1, 0.1))
    b("ceramic", tan, (0, 0, 56), (16, 6.5, 6.5), 2.8, axis="x", solid=True)
    for i, (x, c) in enumerate(((-5, brown), (-2.5, BLACK), (0, red), (4, BRASS))):
        b(f"stripe_{i}", c, (x, 0, 56), (1.4, 6.8, 6.8), 0.35, axis="x")
    b("through", NICKEL, (0, 0, 56), (26, 1.4, 1.4), 0.65, axis="x")
    arms = []
    sites = []
    for k, s in (("west", -1), ("east", 1)):
        b(k + "_elbow", NICKEL, (13 * s, 0, 56), (0.78,))
        for j, y in enumerate((-12, 12)):
            b(f"{k}_standard_{j}", powder, (13 * s, y, 38), (10, 8, 43), 3.8, solid=True)
            b(f"{k}_pin_{j}", BRASS, (13 * s, y, 56), (5, 13, 5), 1.4, axis="y")
            b(f"{k}_cheek_{j}", iron, (13 * s, y * 0.45, 56), (8, 4, 8), 1.85, axis="y", link=k)
            b(f"{k}_web_{j}", iron, (18 * s, y * 0.45, 53), (11, 4, 6), 1.9, link=k)
        b(k + "_wire", NICKEL, (26 * s, 0, 56), (26, 1.4, 1.4), 0.66, axis="x", link=k, grams=0.33)
        b(k + "_jaw", alum, (32 * s, 0, 52.7), (30, 14, 5), 1.2, link=k, grams=18)
        for j, y in enumerate((-2.8, 2.8)):
            b(f"{k}_lip_{j}", alum, (32 * s, y, 55.35), (25, 3.4, 1.6), 0.77, link=k)
        b(k + "_arm", iron, (48 * s, 0, 51), (16, 11, 7), 2.6, link=k, grams=9)
        b(k + "_grip", ochre, (58 * s, 0, 50), (18, 28, 9), 4, link=k, grams=11)
        for j in range(4):
            b(f"{k}_ridge_{j}", ochre, ((53.5 + 3 * j) * s, 0, 54.5), (1.3, 21, 1.3), 0.61, link=k)
        arms.append(
            Joint(
                k,
                (0, -s, 0),
                pi / 2,
                metres((s * 61, 0, 51)),
                metres((13 * s, 0, 56)),
                damping=0.002,
                resistance=0.033,
            )
        )
        sites.append(Site(k, k + "_grip", ("turn",)))
    for j, x in enumerate((-8, 8)):
        b(f"support_{j}", powder, (x, 22, 38), (4.5, 9, 42), 2.2, solid=True)
    b("pivot", iron, (0, 22, 59), (10, 8, 14), 3, link="clamp")
    b("axle", BRASS, (0, 22, 56), (24, 5, 5), 1.7, axis="x")
    b("bar", iron, (0, 11, 64), (8, 29, 6), 2.9, link="clamp", grams=12)
    b("jaw", RUBBER, (0, 0, 61.5), (9, 8, 4), 1.8, link="clamp")
    b("pad", ochre, (0, -6, 66), (13, 14, 7), 3.4, link="clamp", grams=5)
    arms.append(
        Joint(
            "clamp",
            (-1, 0, 0),
            pi * 0.42,
            (0, -0.009, 0.066),
            (0, 0.022, 0.056),
            damping=0.002,
            resistance=0.019,
        )
    )
    sites.append(Site("lift", "pad", ("open", "close")))
    return Asset(
        "spar_lead_former",
        d.parts,
        arms,
        sites=sites,
        markings=[Marking("label", "legend", "SPAR 26", "top", style="key")],
    )


design = Original(
    "spar_lead_former",
    build,
    "repair_tools",
    "workshop",
    ("bend", "clamp", "release", "close", "open", "turn"),
    ("steel", "brass", "rubber", "polymer"),
    ("hinge",),
    "Spar lead former. Close the keeper and raise either wing to fold the practice leads to 26 mm spacing. Studio blocks folding with the keeper open. Native joints are independent. Fixed sample body and hinge pins. Two rigid segments approximate the bends without plastic deformation.",
    mapped=True,
    coated_parts=("bed", "base"),
)
