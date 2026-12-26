"""Ibis. Damped pendulum in a through-beam timing gate."""

from math import cos, radians, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..surfaces import revolved
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres

ANGLE = radians(32)
LENGTH = 308
PIVOT = 437


def shells(asset):
    p = next(p for p in asset.parts if p.name == "stem")
    half = p.size[1] * LENGTH / 12
    r = p.size[1] / 2
    v, f, n = revolved(((0, -half), (r, -half), (r, half), (0, half)), 32)
    a, b = cos(ANGLE), sin(ANGLE)
    mat = np.array([[a, 0, -b], [0, 1, 0], [b, 0, a]])
    return {"stem": (v @ mat, f, n @ mat, p.finish)}


def build():
    d = Drawing()
    b = d.block
    slate = Finish((45, 57, 69), 0.3, 0.37)
    wood = Finish((111, 65, 35), 0.31, 0, "oak_cross")
    red = Finish((191, 57, 42), 0.28)
    chalk = Finish((234, 224, 191), 0.26)
    for i, x in enumerate((-166, 166)):
        for j, y in enumerate((-85, 105)):
            b(f"foot_{i}_{j}", RUBBER, (x, y, 5), (19, 10), 2, solid=True)
    b("base", wood, (0, 6, 36), (402, 247, 53), 14, solid=True)
    b("liner", BRASS, (0, 6, 62), (389, 233, 4), 1.9)
    b("deck", slate, (0, 6, 67), (384, 227, 8), 3.9, solid=True)
    # Cantilever bearing behind the plane of swing.
    b("shoe", NICKEL, (0, 76, 84), (107, 80, 28), 10, solid=True)
    b("pillar", slate, (0, 78, 267), (54, 52, 353), 14, solid=True)
    b("stripe", BRASS, (0, 52, 256), (11, 2, 306), 0.93)
    b("head", slate, (0, 59, 437), (81, 94, 55), 18)
    b("mount", slate, (0, 72, 437), (76, 62, 49), 18, solid=True)
    b("shaft", NICKEL, (0, 0, 437), (35, 60, 35), 5, axis="y", link="swing", grams=41)
    b("bearing", BRASS, (0, -29, 437), (43, 14, 43), 5, axis="y", link="swing")
    b("screw", BLACK, (0, -36, 437), (22, 6, 22), 2.9, axis="y", link="swing")
    b("slot", NICKEL, (0, -39, 437), (14, 1, 3), 0.46, link="swing")
    x = -LENGTH * sin(ANGLE)
    rise = LENGTH * cos(ANGLE)
    z = PIVOT - rise
    b("stem", NICKEL, (x / 2, 0, PIVOT - rise / 2), (abs(x) + 6, 6, rise + 6), link="swing")
    for i in range(28):
        t = (i + 0.5) / 28
        d.parts.append(
            Part(
                f"stem_contact_{i}",
                metres((x * t, 0, PIVOT - rise * t)),
                (0.006, 0.006, 0.01),
                NICKEL,
                "swing",
                0.0008,
                visible=False,
            )
        )
    b("bob", BRASS, (x, 0, z), (33,), link="swing", grams=389)
    b("eye", red, (x, -31, z), (29, 7, 29), 3.4, axis="y", link="swing", grams=5)
    b("center", BRASS, (x, -35, z), (9, 2, 9), 0.9, axis="y", link="swing")
    for i, y in enumerate((-53, 49)):
        b(f"detector_{i}", BLACK, (0, y, 106), (31, 18, 74), 6, solid=True)
        b(f"window_{i}", red, (0, y + (-1 if i else 1) * 9, 129), (14, 3, 14), 1.35, axis="y")
    b("pulse", red, (0, -62, 129), (17, 4, 17), 1.9, axis="y")
    b("face", slate, (0, -118, 36), (304, 7, 42), 3.4)
    b("display", BLACK, (0, -122, 36), (159, 3, 33), 1.46)
    b("plaque", BRASS, (0, -88, 72), (86, 25, 3), 1.4)
    marks = [
        Marking("reading", "display", "0", style="display"),
        Marking("brand", "plaque", "IBIS", face="top", style="key"),
    ]
    joints = [
        Joint(
            "swing",
            (0, -1, 0),
            2 * ANGLE,
            metres((x, 0, z)),
            (0, 0, 0.437),
            damping=0.003,
            resistance=0.0002,
        )
    ]
    sites = [Site("pull", "bob", ("pull", "release"))]
    for key, px, color, text in (("run", -117, red, "GO"), ("clear", 117, chalk, "CLR")):
        b(key + "_rim", BRASS, (px, -123, 36), (36, 6, 36), 2.8, axis="y")
        b(key + "_cap", color, (px, -128, 36), (29, 13, 29), 4, axis="y", link=key, grams=12)
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.005,
                metres((px, -134, 36)),
                damping=0.6,
                resistance=0.06,
                spring=Spring(450, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
        marks.append(
            Marking(key + "_legend", key + "_cap", text, "front", (0.87, 0.46), style="key")
        )
    return Asset("ibis_gate_timer", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "ibis_gate_timer",
    build,
    family="electronics",
    environment="workplace",
    interactions=("pull", "press", "release", "measure", "stop"),
    materials=("wood", "steel", "brass"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    shells=shells,
    coated_parts=("deck", "head", "pillar", "face"),
    notes="Ibis gate timer. Drag the brass bob off center and release to count beam crossings. Stop freezes the swing and Clear resets the count. Studio estimates a damped pendulum. Native motion is gravity driven with no optical sensing.",
)
