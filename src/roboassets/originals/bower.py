"""Bower. Vertical inspection head with three calibration targets on a moving stage."""

from math import cos, pi, sin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original


def build():
    d = Drawing()
    b = d.block
    oxide = Finish((40, 86, 96), 0.27, 0.38)
    bone = Finish((222, 217, 198), 0.36)
    cobalt = Finish((22, 57, 109), 0.15, 0.21)
    coral = Finish((203, 68, 35), 0.32)
    aqua = Finish((136, 207, 204), 0.17)
    lens = Finish((33, 64, 73), 0.076, 0.55)
    b("foot", RUBBER, (0, 0, 3), (147, 196, 6), 2.9, solid=True)
    b("base", bone, (0, 0, 19), (164, 210, 26), 12, solid=True)
    b("ledge", oxide, (0, 66, 37), (113, 64, 12), 5, solid=True)
    b("column", oxide, (0, 69, 151), (53, 46, 224), 12, solid=True)
    b("dovetail", BLACK, (0, 44, 171), (32, 6, 172), 2.7)
    for sign in [-1, 1]:
        b("guide_" + str(sign + 1), NICKEL, (12 * sign, 40, 171), (6, 6, 171), axis="z")
    b("stop", NICKEL, (0, 69, 262), (48, 42, 5), 2.4)
    b("cap", BLACK, (0, 69, 265), (40, 34, 3), 1.45)
    b("arm", bone, (0, 1, 203), (47, 82, 36), 7, link="focus", grams=128)
    b("saddle", oxide, (0, 34, 203), (60, 12, 63), 5, link="focus", grams=88)
    b("thumb", coral, (34, 34, 203), (19, 14, 32), 5, link="focus", grams=12)
    for i in range(5):
        b(f"rib_{i}", RUBBER, (40, 34, 193 + 5 * i), (6, 15, 1.7), 0.81, link="focus")

    # The objective is a stack of coaxial stepped sleeves on one carriage.
    def sleeve(name, finish, r, z0, z1, edge, grams=0):
        b(name, finish, (0, -25, (z0 + z1) / 2), (r, z1 - z0), edge, link="focus", grams=grams)

    sleeve("hood", RUBBER, 32, 179, 241, 5, 156)
    sleeve("barrel", oxide, 31, 137, 185, 2.6, 103)
    sleeve("upper_ring", NICKEL, 32.4, 182, 187, 1)
    sleeve("nose", NICKEL, 22, 113, 138, 2, 56)
    sleeve("iris", BLACK, 17, 102, 114, 1, 28)
    sleeve("lip", NICKEL, 18, 103, 106, 1)
    sleeve("glass", lens, 12, 101, 102.2, 0.45)
    sleeve("halo", bone, 28, 115, 121, 2)
    sleeve("diffuser", Finish((246, 241, 213), 0.16), 27.7, 113, 116, 1)
    sleeve("eyetube", NICKEL, 18, 240, 295, 2, 81)
    sleeve("collar", BLACK, 24, 244, 255, 2)
    sleeve("upper", BLACK, 22, 284, 303, 3, 26)
    sleeve("band", coral, 22.4, 288, 291, 0.9)
    sleeve("eyecup", RUBBER, 25, 299, 313, 4, 14)
    sleeve("inset", BLACK, 20, 312, 313.5, 0.6)
    sleeve("eyepiece", lens, 14, 313, 314, 0.45)
    b("maker", oxide, (0, -55.8, 160), (27, 2.8, 13), 1, link="focus")
    b("bed", BLACK, (0, -25, 38), (138, 64, 12), 4, solid=True)
    for i, y in enumerate((-52, 2)):
        b(f"way_{i}", NICKEL, (0, y, 46), (134, 5, 5), 2.1, solid=True)
    b("stage", oxide, (-35, -25, 46.6), (126, 48, 5), 2.3, link="scan", grams=73)
    b("glass_slide", aqua, (-35, -25, 50), (113, 37, 2), 0.92, link="scan", grams=16)
    b("tab", coral, (-99, -25, 49), (11, 44, 12), 3, link="scan", grams=6)
    for i in range(6):
        b(f"tab_groove_{i}", BLACK, (-99, -40 + 6 * i, 55), (8, 1, 0.5), 0.22, link="scan")
    for i, x in enumerate((0, -35, -70)):
        b(f"target_{i}", bone, (x, -25, 51.12), (13, 0.28), link="scan")
    for i in range(7):
        x = -9 + 3 * i
        b(
            f"grating_{i}",
            cobalt,
            (x, -25, 51.3),
            (1, 1.65 * (144 - x * x) ** 0.5, 0.17),
            link="scan",
        )
    for i in range(10):
        a = pi * i / 5
        b(
            f"spot_{i}",
            coral,
            (-35 + 9 * cos(a), -25 + 9 * sin(a), 51.32),
            (1.45, 0.16),
            link="scan",
        )
    b("cross_a", BLACK, (-70, -25, 51.35), (21, 2, 0.2), link="scan")
    b("cross_b", BLACK, (-70, -25, 51.34), (2, 21, 0.2), link="scan")
    b("panel", oxide, (0, -86, 32), (133, 32, 3), 1.4)
    b("display", BLACK, (0, -105, 19), (104, 2, 16), 0.91)
    marks = [
        Marking("brand", "maker", "BOWER", style="badge"),
        Marking("value", "display", "OFF", style="display"),
    ]
    joints = [
        Joint("focus", (0, 0, -1), 0.044, (0.04, 0.034, 0.203), damping=7, resistance=9),
        Joint("scan", (1, 0, 0), 0.07, (-0.099, -0.025, 0.05), damping=1.6, resistance=0.85),
    ]
    sites = [
        Site("position", "tab", ("slide",), (0, 0, 1)),
        Site("adjust", "thumb", ("slide",), (1, 0, 0)),
    ]
    for key, x, color, label in (("power", -40, coral, "ON"), ("capture", 40, bone, "HOLD")):
        b(key + "_bezel", NICKEL, (x, -86, 34), (12, 3), 1)
        b(key + "_cap", color, (x, -86, 37), (10, 6), 2, link=key, grams=6)
        marks.append(Marking(key + "_word", key + "_cap", label, "top", (0.67, 0.5), style="key"))
        joints.append(
            Joint(
                key,
                (0, 0, -1),
                0.003,
                (x / 1000, -0.086, 0.04),
                damping=0.7,
                resistance=0.04,
                spring=Spring(410, rest=-0.0005),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, 0, 1)))
    return Asset("bower_inspection_scope", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "bower_inspection_scope",
    build,
    family="electronics",
    environment="workplace",
    interactions=("press", "slide", "focus", "inspect"),
    materials=("steel", "polymer", "glass"),
    mechanisms=("slide",),
    mapped=True,
    coated_parts=("base", "column", "arm", "ledge", "barrel", "stage"),
    notes="Bower inspection scope. Slide the calibration strip and lower the optical head. Power enables simulated target and focus feedback, Hold freezes the reading. Targets travel as one carrier. The eyepiece is fixed to the barrel. No optical image formation.",
)
