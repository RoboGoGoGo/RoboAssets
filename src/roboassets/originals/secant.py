"""Secant hinged angle rule. The insides of both arms meet on the pivot axis."""

from math import pi

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    red = Finish((155, 43, 23), 0.28, 0.24)
    bronze = Finish((187, 124, 47), 0.29, 0.8, "brushed")
    stone = Finish((197, 194, 176), 0.46)
    iron = Finish((65, 73, 69), 0.3, 0.81, "brushed")
    b("shoe", RUBBER, (131, -23, 2.5), (274, 46, 5), 2.4, solid=True)
    b("stock", red, (131, -24, 12), (285, 48, 16), 7.5, solid=True)
    b("fence", iron, (142, -3, 20), (268, 6, 8), 1.7, solid=True)
    b("edge", NICKEL, (142, -1, 24), (268, 2, 1), 0.43)
    b("apron", bronze, (126, -48, 12), (244, 2, 4), 0.94)
    b("well", BLACK, (146, -27, 20), (230, 33, 4), 1.98)
    b("display", iron, (89, -27, 22), (104, 26, 2), 0.95)
    for i in range(6):
        b(f"grip_{i}", BLACK, (228 + 6 * i, -27, 22), (3, 25 - 2 * abs(i - 2.5), 4), 1.49)
    b("foot", RUBBER, (0, 0, 2), (21, 4), 1.9, solid=True)
    b("dial", red, (0, 0, 13), (30, 19), 4.4, solid=True)
    b("washer", bronze, (0, 0, 24), (27, 3), 1.45, solid=True)
    b("bearing", BLACK, (0, 0, 26), (22, 2), 0.91)
    b("hub", iron, (0, 0, 30), (23, 6), 2, link="angle", grams=62)
    b("straightedge", NICKEL, (145, 13, 30), (268, 26, 5), 1.4, link="angle", grams=114)
    b("stripe", iron, (131, 21, 32.5), (207, 8, 0.67), 0.31, link="angle")
    for i in range(6, 56):
        h = 9 if i % 10 == 0 else 7 if not i % 2 else 4
        b(f"tick_{i}", BLACK, (i * 5, 0.9 + h / 2, 32.56), (0.63, h, 0.39), 0.18, link="angle")
    marks = [Marking("reading", "display", "---", "top", (0.88, 0.8), style="display")]
    for i in range(1, 6):
        name = f"mark_{i}"
        b(name, stone, (50 * i, 13, 32.6), (16, 4.6, 0.5), 0.22, link="angle")
        marks.append(Marking(name + "_text", name, str(50 * i), "top", (0.88, 0.89), style="key"))
    b("tip", red, (264, 21, 35), (27, 10, 10), 4, link="angle", grams=11)
    b("stud", bronze, (264, 21, 41), (5, 3), 1.37, link="angle")
    b("cover", red, (0, 0, 34), (22, 5), 1.9, link="angle", grams=14)
    b("cap", bronze, (0, 0, 37), (14, 4), 1.65, link="angle")
    b("pin", iron, (0, 0, 39), (8, 2), 0.9)
    b("slot", BLACK, (0, 0, 40), (10, 1.5, 0.35), 0.15)
    joints = [
        Joint(
            "angle",
            (0, 0, 1),
            pi,
            (0.264, 0.021, 0.04),
            (0, 0, 0.030),
            damping=0.11,
            resistance=0.17,
        )
    ]
    sites = [Site("sweep", "tip", ("turn", "align"))]
    for key, x, mat, label in (("miter", 165, bronze, "MIT"), ("hold", 202, stone, "H")):
        b(key + "_key", mat, (x, -27, 28.3), (31, 23, 10), 4.3, link=key, grams=12)
        marks.append(Marking(key + "_text", key + "_key", label, "top", (0.8, 0.66), style="key"))
        joints.append(
            Joint(
                key,
                (0, 0, -1),
                0.003,
                metres((x, -27, 33.3)),
                spring=Spring(610, rest=-0.001),
                damping=0.54,
                resistance=0.1,
            )
        )
        sites.append(Site(key + "_press", key + "_key", ("press",)))
    return Asset("secant_angle_rule", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "secant_angle_rule",
    build,
    family="electronics",
    environment="workshop",
    interactions=("turn", "measure", "press", "align"),
    materials=("steel", "brass", "rubber"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    fine_turning=True,
    coated_parts=("stock", "dial", "tip"),
    notes="Secant angle rule. Swing the long straightedge about the common origin, then switch from included angle to the equal miter setting. Hold freezes the measured angle. The thumb stud moves with the blade. The pivot cap is fixed to its hub. No saw or cutting action.",
)
