"""Sepia. Print rocker with a moulded, rolled-rim developing tray."""

from math import pi

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    p = next(v for v in asset.parts if v.name == "tray")
    # Offset a rounded rectangle along the section through the pan.
    rings = []
    for x, r, z in [
        (139, 16, -34),
        (143, 20, -33),
        (147, 24, -29),
        (149, 26, -24),
        (159, 36, 21),
        (161, 38, 24),
        (169, 46, 25),
        (171, 48, 27),
        (171, 48, 31),
        (169, 46, 34),
        (158, 35, 34),
        (154, 31, 32),
        (152, 29, 29),
        (141, 18, -19),
        (139, 16, -23),
        (135, 12, -25),
        (130, 7, -25),
    ]:
        corners = []
        for j, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for t in np.linspace(j * pi / 2, (j + 1) * pi / 2, 15):
                corners.append([a * (x - r) + r * np.cos(t), b * (x - r - 39) + r * np.sin(t), z])
        rings.extend(corners)
    v = np.array(rings + [[0, 0, -34], [0, 0, -25]]) * p.size[0] / 342
    f = []
    for i in range(60):
        j = (i + 1) % 60
        end = len(rings) - 60
        f.extend(((len(rings), j, i), (len(rings) + 1, end + i, end + j)))
        for offset in range(0, end, 60):
            f.extend(
                (
                    (offset + i, offset + j, offset + i + 60),
                    (offset + j, offset + j + 60, offset + i + 60),
                )
            )
    f = np.array(f)
    a, b, c = v[f].transpose(1, 0, 2)
    face = np.cross(b - a, c - a)
    face /= np.linalg.norm(face, axis=1)[:, None]
    n = np.zeros_like(v)
    for ids in f.T:
        np.add.at(n, ids, face)
    n /= np.linalg.norm(n, axis=1)[:, None]
    return {"tray": (v, f, n, p.finish)}


def build():
    d = Drawing()
    b = d.block
    navy = Finish((37, 56, 76), 0.33, 0.2)
    gray = Finish((112, 135, 145), 0.4, 0.35, "brushed")
    poppy = Finish((201, 73, 43), 0.27)
    salmon = Finish((221, 97, 59), 0.31)
    lemon = Finish((248, 185, 60), 0.29)
    pale = Finish((203, 215, 202), 0.31)
    for i, x in enumerate((-190, 190)):
        b(f"pad_{i}", RUBBER, (x, -10, 8), (49, 267, 16), 7, solid=True)
        b(f"runner_{i}", navy, (x, -10, 30), (54, 273, 35), 15, solid=True)
        b(f"cheek_{i}", gray, (x, 0, 76), (33, 114, 111), 16, solid=True)
        b(f"hub_{i}", navy, (x, 0, 124), (33, 102, 102), 8, axis="x")
        b(f"bearing_{i}", BLACK, (x * 1.093, 0, 124), (14, 66, 66), 6, axis="x")
        b(f"pivot_{i}", NICKEL, (x * 0.99, 0, 124), (62, 26, 26), 5, axis="x", link="tip")
        b(f"dot_{i}", poppy, (x * 1.15, 0, 124), (6, 21, 21), 2.5, axis="x", link="tip")
        b(f"indicator_{i}", pale, (x * 1.167, -4, 124), (2, 11, 3), 0.9, link="tip")
        b(f"ear_{i}", navy, (x * 0.849, 0, 107), (13, 64, 61), 6, link="tip", grams=87)
    b("beam", gray, (0, 96, 32), (380, 32, 24), 6, solid=True)
    b("control", navy, (0, -131, 32), (399, 65, 46), 14, solid=True)
    b("face", BLACK, (2, -163, 32), (352, 9, 40), 4)
    b("badge", navy, (-122, -168, 32), (89, 7, 23), 3)
    b("counter", BLACK, (-27, -168, 32), (80, 6, 25), 2.7)
    b("pilot", lemon, (22, -171, 32), (8, 4, 22), 1.9)
    # Axis at tray mid-height. The front falls toward the console.
    b("saddle", gray, (0, 0, 83), (333, 63, 14), 6, link="tip", grams=267)
    b("tray", poppy, (0, 0, 124), (342, 264, 68), 9, link="tip")
    d.parts.append(
        Part(
            "front_lip",
            metres((0, -123, 154)),
            metres((233, 15, 6)),
            poppy,
            "tip",
            0.033,
            visible=False,
        )
    )
    for j in range(8):
        b(f"ridge_{j}", salmon, (-112 + j * 32, 0, 101), (12, 175, 7), 3.4, link="tip", grams=9)
    for j, (pos, size, mass) in enumerate(
        [
            ((0, 0, 94.5), (272, 195, 9), 265),
            *(((s * 146, 0, 122), (8, 180, 52), 64) for s in (-1, 1)),
            *(((0, s * 106, 122), (244, 8, 52), 73) for s in (-1, 1)),
        ]
    ):
        d.parts.append(
            Part(f"shell_{j}", metres(pos), metres(size), poppy, "tip", mass / 1000, visible=False)
        )
    marks = [
        Marking("model", "badge", "SEPIA", style="key"),
        Marking("remaining", "counter", "4X", style="display"),
    ]
    joints = [
        Joint(
            "tip",
            (1, 0, 0),
            pi / 15,
            (0, -0.128, 0.154),
            (0, 0, 0.124),
            resistance=0.32,
            damping=0.19,
        )
    ]
    sites = [Site("rock", "tray", ("tilt",))]
    for name, title, x, tone in [("strokes", "SET", 69, pale), ("drive", "ROCK", 140, lemon)]:
        b(name + "_key", tone, (x, -175, 32), (59, 17, 26), 8, link=name, grams=26)
        marks.append(Marking(name + "_label", name + "_key", title, size=(0.82, 0.62), style="key"))
        joints.append(
            Joint(
                name,
                (0, 1, 0),
                0.005,
                metres((x, -182, 32)),
                spring=Spring(680, rest=-0.001),
                resistance=0.35,
                damping=1,
            )
        )
        sites.append(Site(name, name + "_key", ("press",), (0, -1, 0)))
    return Asset("sepia_print_rocker", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "sepia_print_rocker",
    build,
    "electronics",
    "studio",
    ("rock", "tilt", "stop", "set", "press"),
    ("steel", "polymer", "rubber"),
    ("hinge", "slide"),
    "Sepia print rocker. Select four, eight or twelve strokes. Start, pause or resume the motor and manually tip the ribbed tray. Studio returns the pan to level at completion. Fixed supports and retained pan with approximate wall contacts. No liquid, paper or development simulation.",
    mapped=True,
    coated_parts=("control", "runner_0", "runner_1"),
    shells=shells,
)
