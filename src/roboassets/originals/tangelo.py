"""Tangelo. Electric citrus reamer with ten spiral flutes and an anti-drip chute."""

from math import cos, pi, radians, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..surfaces import revolved
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    p = next(part for part in asset.parts if part.name == "cone")
    v, f, n = revolved(p.profile, 160)
    # Ten rounded ribs gradually twist along the taper and fade at either end.
    t = np.clip(v[:, 2] / p.size[1] + 0.5, 0, 1)
    theta = np.arctan2(v[:, 1], v[:, 0])
    envelope = np.sin(np.pi * t) ** 0.6
    scallop = (0.5 - 0.5 * np.cos(10 * theta + 3 * t)) ** 1.5
    v[:, :2] *= (1 - 0.22 * envelope * scallop)[:, None]
    a, b, c = v[f].transpose(1, 0, 2)
    cross = np.cross(b - a, c - a)
    cross /= np.linalg.norm(cross, axis=1, keepdims=True)
    normals = np.zeros_like(n)
    for indices in f.T:
        np.add.at(normals, indices, cross)
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    return {"cone": (v, f, normals, p.finish)}


def build():
    d = Drawing()
    b = d.block
    mango = Finish((227, 143, 24), 0.22)
    cream = Finish((237, 224, 198), 0.25)
    spruce = Finish((21, 63, 59), 0.27, 0.21)
    steel = Finish((134, 143, 147), 0.27, 0.86, "brushed")
    b("foot", RUBBER, (0, 0, 3), (86, 6), 2.6, solid=True)
    b("shoe", spruce, (0, 0, 15), (93, 19), 6, solid=True)
    d.turn(
        "housing",
        cream,
        0,
        0,
        [
            (0, 21),
            (89, 21),
            (90, 25),
            (85, 31),
            (74, 36),
            (69, 42),
            (67, 50),
            (66, 110),
            (72, 125),
            (76, 130),
            (76, 137),
            (0, 137),
        ],
    )
    b("motor", spruce, (0, 0, 79), (63, 110), 5, solid=True)
    b("seam", steel, (0, 0, 137), (79, 8), 2.9, solid=True)
    d.turn(
        "basin",
        spruce,
        0,
        0,
        [
            (0, 140),
            (79, 140),
            (83, 141),
            (91, 150),
            (95, 170),
            (95, 195),
            (92, 199),
            (87, 199),
            (85, 195),
            (85, 167),
            (80, 159),
            (66, 154),
            (0, 154),
        ],
    )
    b("drive", BLACK, (0, 0, 154), (68, 13), 3, solid=True)
    for j in range(20):
        theta = pi * j / 10
        d.parts.append(
            Part(
                f"basin_wall_{j}",
                metres((89 * cos(theta), 89 * sin(theta), 177)),
                metres((12, 12, 36)),
                spruce,
                visible=False,
            )
        )
    for i in range(7):
        r = 47 + 5.8 * i
        d.turn(
            f"strainer_{i}",
            steel,
            0,
            0,
            [(r, 179), (r + 3, 179), (r + 3, 185), (r + 2, 186), (r, 186), (r, 179)],
        )
    for i in range(4):
        x, y = 66 * cos(i * pi / 2), 66 * sin(i * pi / 2)
        b(
            f"support_{i}",
            steel,
            (x, y, 178),
            (46, 6, 6) if not i % 2 else (6, 46, 6),
            2.8,
            solid=True,
        )
    b("shaft", NICKEL, (0, 0, 171), (11, 19), 2, link="rotor", grams=41)
    b("plate", mango, (0, 0, 184), (42, 11), 4, link="rotor")
    d.round_contact("rotor", mango, (0, 0, 184), 42, 11, 2, 72)
    for i, x in enumerate((-55, 55)):
        b(f"sweeper_{i}", mango, (x, 0, 193), (48, 8, 9), 3.7, link="rotor", grams=17)
    path = [
        (0, 186),
        (36, 186),
        (38, 190),
        (36, 195),
        (33, 203),
        (30, 212),
        (26, 221),
        (22, 228),
        (17, 235),
        (12, 240),
        (7, 243),
        (3, 244),
        (0, 244),
    ]
    d.parts.append(Part.revolved("cone", [metres(q) for q in path], mango, "rotor"))
    for i, (z, r, h) in enumerate(
        [(194, 26, 10), (205, 21, 12), (217, 17, 12), (228, 13, 10), (237, 9, 8), (242, 4, 4)]
    ):
        d.parts.append(
            Part(
                f"taper_{i}",
                metres((0, 0, z)),
                metres((r * 2, r * 2, h)),
                mango,
                "rotor",
                0.016,
                visible=False,
            )
        )
    # The gutter tips upwards independently under the strainer.
    b("outlet", steel, (0, -98, 164), (37, 27, 23), 7, solid=True)
    b("pin", NICKEL, (0, -111, 164), (55, 10, 10), 1, axis="x")
    for i, x in enumerate((-23, 23)):
        b(f"cheek_{i}", spruce, (x, -133, 165), (6, 59, 22), 2.9, link="spout", grams=17)
    b("gutter", steel, (0, -138, 156), (44, 49, 6), 2.8, link="spout", grams=32)
    b("lip", mango, (0, -163, 155), (51, 10, 10), 4, link="spout", grams=10)
    b("insert", spruce, (0, -64, 75), (93, 19, 57), 9, solid=True)
    b("led", mango, (0, -74, 95), (66, 4, 6), 1.9)
    joints = [
        Joint(
            "rotor",
            (0, 0, 1),
            2 * pi,
            (0.071, 0, 0.193),
            (0, 0, 0.185),
            damping=0.008,
            resistance=0.017,
        ),
        Joint(
            "spout",
            (-1, 0, 0),
            radians(46),
            (0, -0.166, 0.155),
            (0, -0.111, 0.164),
            damping=0.018,
            resistance=0.036,
        ),
    ]
    sites = [Site("turn", "sweeper_1", ("turn",)), Site("pour", "lip", ("tilt",))]
    marks = []
    for key, x, mat, label in (("run", -21, mango, "RUN"), ("reverse", 21, cream, "REV")):
        b(key + "_cap", mat, (x, -87, 70), (37, 19, 29), 8, link=key, grams=17)
        b(key + "_bezel", BLACK, (x, -76, 70), (40, 9, 33), 4)
        marks.append(Marking(key + "_tag", key + "_cap", label, "front", (0.8, 0.56), style="key"))
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.0035,
                metres((x, -96, 70)),
                damping=0.65,
                resistance=0.12,
                spring=Spring(610, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
    return Asset("tangelo_citrus_juicer", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "tangelo_citrus_juicer",
    build,
    family="countertop_machines",
    environment="kitchen",
    interactions=("turn", "tilt", "press", "juice"),
    materials=("steel", "polymer", "rubber"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    fine_turning=True,
    coated_parts=("housing", "basin", "shoe"),
    shells=shells,
    notes="Tangelo citrus juicer. Run toggles the fluted reamer and sweeper. Reverse changes direction while stopped. Tip the spout up to park. Studio drives the rotor. Native joints move independently. Approximate cone contacts. No fruit or fluid simulation.",
)
