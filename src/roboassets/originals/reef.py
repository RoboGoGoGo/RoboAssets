"""Reef. Peristaltic dosing pump with three rollers behind a service shield."""

from math import cos, pi, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from ..refrigerators import GLASS
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    p = next(v for v in asset.parts if v.name == "tube")
    # Straight tails join a semicircle tangent to both vertical legs.
    v = []
    for t in np.linspace(0, pi, 73):
        for a in np.arange(20) * pi / 10:
            r = 46 + 5 * cos(a)
            v.append((r * cos(t), 5 * sin(a), r * sin(t) - 25.5))
    faces = []
    for i in range(72):
        for j in range(20):
            lo = i * 20 + j
            hi = i * 20 + (j + 1) % 20
            faces.extend(((lo, hi, lo + 20), (hi, hi + 20, lo + 20)))
    for k in range(1, 19):
        faces.extend(((0, k + 1, k), (1440, 1440 + k, 1441 + k)))
    f = np.array(faces)
    v = np.array(v) * p.size[0] / 102
    a, b, c = v[f].transpose(1, 0, 2)
    normals = np.zeros_like(v)
    for ids in f.T:
        np.add.at(normals, ids, np.cross(b - a, c - a))
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    return {"tube": (v, f, normals, p.finish)}


def build():
    d = Drawing()
    b = d.block
    shell = Finish((70, 93, 117), 0.32, 0.2)
    mint = Finish((93, 192, 177), 0.34)
    cream = Finish((231, 219, 188), 0.39)
    dark = Finish((36, 44, 54), 0.35)
    amber = Finish((233, 142, 50), 0.29)
    for i, x in enumerate((-76, 76)):
        b(f"foot_{i}", RUBBER, (x, 4, 6), (26, 78, 12), 5.9, solid=True)
    b("body", shell, (0, 4, 82), (202, 94, 146), 17, solid=True)
    b("spine", dark, (0, 47, 81), (169, 13, 111), 6)
    for j in range(11):
        b(f"vent_{j}", shell, (-64 + j * 12.8, 53, 81), (6, 6, 104), 2.8)
    b("power", BLACK, (93, 0, 42), (19, 27, 20), 7)
    b("jack", NICKEL, (103, 0, 42), (3, 12, 12), 1.39, axis="x")
    b("hole", BLACK, (105, 0, 42), (3, 9, 9), 1.33, axis="x")
    b("backplate", dark, (-34, -43, 87), (121, 12, 117), 5)
    b("shoe", shell, (-34, -49, 87), (110, 6, 110), 2.75, axis="y")
    b("tube", cream, (-34, -62, 112.5), (102, 10, 51), 1)
    for i, x in enumerate((-80, 12)):
        b(f"tail_{i}", cream, (x, -62, 58), (10, 10, 58), 2, axis="z")
        b(f"coupler_{i}", dark, (x, -53, 32), (24, 37, 23), 8, solid=True)
        b(f"ferrule_{i}", mint, (x, -62, 23), (16, 16, 13), 4, axis="z")
        d.turn(
            f"outlet_{i}",
            cream,
            x,
            -62,
            [(3, 4), (5, 4), (7, 12), (5, 13), (5, 19), (3, 19), (3, 4)],
        )
    b("rotor", dark, (-34, -55, 87), (76, 5, 76), 2, axis="y", link="rotor")
    d.round_contact("rotor", dark, (-34, -55, 87), 38, 5, 1, 49)
    for i in range(3):
        t = 2 * pi * i / 3
        x = -34 + 31 * sin(t)
        z = 87 + 31 * cos(t)
        b(f"roller_{i}", mint, (x, -63, z), (20, 15, 20), 3, axis="y", link="rotor", grams=13)
        b(f"pin_{i}", NICKEL, (x, -71, z), (8, 3, 8), 1.4, axis="y", link="rotor")
    b("boss", NICKEL, (-34, -64, 87), (29, 19, 29), 5, axis="y", link="rotor", grams=28)
    b("witness", amber, (-34, -74, 94), (4, 3, 11), 1.4, link="rotor")
    b("window", GLASS, (-35, -82, 88), (121, 6, 114), 2.8, link="guard", grams=112)
    for j, z in enumerate((32, 144)):
        b(f"rim_{j}", mint, (-34, -82, z), (129, 10, 8), 3.95, link="guard", grams=12)
        b(f"stay_{j}", shell, (-96, -56, z), (16, 40, 23), 7, solid=True)
        b(f"collar_{j}", dark, (-96, -76, z), (13, 13, 19), 4, axis="z")
        b(f"bearing_{j}", NICKEL, (-96, -82, z), (11, 11, 25), 4, axis="z")
    b("hinge", dark, (-96, -82, 88), (12, 12, 87), 4, axis="z", link="guard")
    b("frame", mint, (24, -82, 88), (11, 11, 113), 4, link="guard", grams=15)
    b("grip", amber, (24, -90, 88), (15, 17, 43), 6, link="guard", grams=11)
    b("console", dark, (64, -51, 85), (60, 34, 127), 13, solid=True)
    b("plaque", dark, (64, -68, 133), (39, 3, 13), 1.46)
    b("screen", BLACK, (64, -68, 110), (49, 5, 25), 2.46)
    b("status", mint, (64, -69, 89), (21, 4, 4), 1.96)
    marks = [
        Marking("brand", "plaque", "REEF", style="key"),
        Marking("amount", "screen", "5 mL", style="display"),
    ]
    joints = [
        Joint(
            "guard",
            (0, 0, -1),
            0.56 * pi,
            (0.024, -0.096, 0.088),
            (-0.096, -0.082, 0.088),
            damping=0.012,
            resistance=0.067,
        ),
        Joint(
            "rotor",
            (0, -1, 0),
            2 * pi,
            (-0.034, -0.069, 0.118),
            (-0.034, -0.062, 0.087),
            resistance=0.045,
            damping=0.003,
        ),
    ]
    sites = [Site("lift", "grip", ("open", "close")), Site("turn", "roller_0", ("turn",))]
    for key, z, title, tint in (("volume", 70, "ML", cream), ("run", 42, "DOSE", amber)):
        b(key + "_key", tint, (64, -70, z), (41, 14, 22), 6.8, link=key, grams=11)
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.004,
                metres((64, -77, z)),
                spring=Spring(512, rest=-0.001),
                damping=0.88,
                resistance=0.31,
            )
        )
        sites.append(Site(key, key + "_key", ("press",)))
        marks.append(Marking(key + "_text", key + "_key", title, size=(0.8, 0.6), style="key"))
    return Asset("reef_dosing_pump", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "reef_dosing_pump",
    build,
    "electronics",
    "home",
    ("dose", "stop", "adjust", "inspect", "close", "open", "press", "turn"),
    ("polymer", "steel", "glass", "rubber"),
    ("hinge", "slide"),
    "Reef aquarium dosing pump. Select the demonstration amount, close the shield and dose. Opening the shield stops the rotor. Manual indexing is available with it open. The tube stays rigid and rollers travel with the carrier. No liquid transfer, tube compression or independent roller spin.",
    mapped=True,
    coated_parts=("body", "rotor", "frame"),
    shells=shells,
)
