"""Orion. Tabletop hand cycle with opposed cranks and a drag slide."""

from math import pi

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from ..surfaces import revolved
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    p = next(v for v in asset.parts if v.name == "pod")
    section = [
        (0, -82),
        (66, -82),
        (87, -80),
        (105, -76),
        (118, -66),
        (126, -53),
        (130, -41),
        (131, -27),
        (131, 27),
        (130, 41),
        (126, 53),
        (118, 66),
        (105, 76),
        (87, 80),
        (66, 82),
        (0, 82),
    ]
    v, f, n = revolved(tuple((r / 1000, x / 1000) for r, x in section), 104)
    stretch = np.array(p.size) / [0.164, 0.262, 0.262]
    normals = n[:, [2, 0, 1]] / stretch
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    return {"pod": (v[:, [2, 0, 1]] * stretch, f, normals, p.finish)}


def build():
    d = Drawing()
    b = d.block
    cream = Finish((209, 208, 191), 0.3)
    petrol = Finish((34, 61, 79), 0.35, 0.13)
    red = Finish((198, 66, 47), 0.34)
    silver = Finish((155, 166, 174), 0.34, 0.76, "brushed")
    lime = Finish((166, 192, 75), 0.27)
    for j, y in enumerate((-137, 149)):
        b(f"rail_{j}", silver, (0, y, 22), (329, 31, 31), 7, axis="x", solid=True)
        for i, x in enumerate((-150, 150)):
            b(f"shoe_{j}_{i}", RUBBER, (x, y, 21), (51, 55, 42), 13, solid=True)
            b(f"plug_{j}_{i}", petrol, (x * 1.16, y, 22), (7, 32, 32), 3, axis="x")
        b(f"bridge_{j}", petrol, (0, y, 37), (138, 45, 40), 17, solid=True)
    b("foot", petrol, (0, 6, 55), (132, 292, 55), 25, solid=True)
    b("pod", cream, (0, 12, 169), (164, 292, 262), 22)
    b("core", cream, (0, 12, 169), (148, 174, 144), 28, solid=True)
    b("base", cream, (0, 12, 96), (127, 171, 73), 27, solid=True)
    # Side plates leave a gap to both crank arms.
    for i, s in enumerate((-1, 1)):
        b(f"band_{i}", silver, (s * 79, 12, 169), (11, 168, 168), 4.9, axis="x")
        b(f"disc_{i}", petrol, (s * 84, 12, 169), (12, 156, 156), 5.8, axis="x")
        b(f"bezel_{i}", red, (s * 89, 12, 169), (6, 85, 85), 2.7, axis="x")
        b(f"cap_{i}", BLACK, (s * 92, 12, 169), (7, 60, 60), 3, axis="x")
        b(f"axis_{i}", NICKEL, (s * 99, 12, 169), (23, 32, 32), 3, axis="x", link="crank")
        b(
            f"arm_{i}",
            silver,
            (s * 109, 12 - s * 47, 169),
            (22, 123, 32),
            10,
            link="crank",
            grams=224,
        )
        b(f"inlay_{i}", petrol, (s * 120, 12 - s * 47, 169), (4, 59, 12), 1.9, link="crank")
        b(f"bolt_{i}", BLACK, (s * 121, 12, 169), (7, 19, 19), 3, axis="x", link="crank")
        b(f"stud_{i}", NICKEL, (s * 124, 12, 169), (4, 10, 10), 1.9, axis="x", link="crank")
        y = 12 - s * 94
        b(f"pin_{i}", NICKEL, (s * 125, y, 169), (26, 21, 21), 6, axis="x", link="crank", grams=33)
        b(
            f"grip_{i}",
            RUBBER,
            (s * 182, y, 169),
            (107, 37, 37),
            13,
            axis="x",
            link="crank",
            grams=135,
        )
        for k in range(8):
            b(
                f"tread_{i}_{k}",
                BLACK,
                (s * (146 + k * 10), y, 169),
                (4, 39, 39),
                1.9,
                axis="x",
                link="crank",
            )
        for k, x in enumerate((135, 231)):
            b(
                f"guard_{i}_{k}",
                red,
                (s * x, y, 169),
                (8, 44, 44),
                3.9,
                axis="x",
                link="crank",
                grams=13,
            )
    b("console", petrol, (0, -132, 127), (177, 85, 102), 27, solid=True)
    b("face", BLACK, (0, -171, 130), (153, 17, 69), 8)
    b("screen", BLACK, (-23, -179, 138), (88, 6, 34), 2.9)
    b("label", petrol, (-27, -179, 112), (75, 7, 16), 3.4)
    b("lamp", lime, (18, -180, 112), (10, 6, 11), 2.9)
    b("track", BLACK, (0, 12, 293), (28, 131, 26), 9)
    b("groove", silver, (0, 12, 306), (11, 105, 4), 1.9)
    b("slider", red, (0, -33, 315), (45, 22, 14), 6, link="drag", grams=49)
    for i in range(3):
        b(f"line_{i}", BLACK, (0, -38 + i * 5, 322), (32, 2, 2), 0.9, link="drag")
    marks = [
        Marking("brand", "label", "ORION", style="key"),
        Marking("digits", "screen", "0 REV", style="display"),
    ]
    joints = [
        Joint(
            "crank",
            (-1, 0, 0),
            2 * pi,
            (0.183, -0.082, 0.169),
            (0, 0.012, 0.169),
            damping=0.054,
            resistance=0.32,
        ),
        Joint("drag", (0, 1, 0), 0.09, (0, -0.033, 0.32), resistance=1.6, damping=2),
    ]
    sites = [Site("drive", "grip_1", ("turn",)), Site("adjust", "slider", ("slide",))]
    for key, title, z, tone in [("mode", "RPM", 145, cream), ("brake", "STOP", 116, red)]:
        b(key + "_key", tone, (49, -185, z), (40, 16, 23), 7, link=key, grams=27)
        marks.append(Marking(key + "_text", key + "_key", title, size=(0.8, 0.6), style="key"))
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.005,
                metres((49, -192, z)),
                spring=Spring(721, rest=-0.001),
                damping=1.2,
                resistance=0.2,
            )
        )
        sites.append(Site(key, key + "_key", ("press",), (0, -1, 0)))
    return Asset("orion_hand_cycle", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "orion_hand_cycle",
    build,
    "electronics",
    "home",
    ("turn", "measure", "brake", "adjust", "press", "slide"),
    ("steel", "rubber", "polymer"),
    ("hinge", "slide"),
    "Orion hand cycle. Push either handle to add speed, set drag and switch between total turns and cadence. Brake stops the rotor. Studio models coasting. Native crank resistance is constant. Opposed grips are fixed to the cranks. Partial shell contacts. No body or exercise effort simulation.",
    mapped=True,
    shells=shells,
    coated_parts=("console", "foot", "face"),
)
