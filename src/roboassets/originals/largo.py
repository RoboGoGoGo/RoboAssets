"""Largo. Upright two-reel transport with viewing slots and a counter."""

from math import cos, pi, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from ..surfaces import housing, revolved
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    result = {}
    # The outer lip and center clamp leave three windows down to the winding.
    for p in asset.parts:
        if p.name.endswith("_lip"):
            ring = [
                (86, -0.55),
                (85.5, -1.1),
                (74, -1.1),
                (73.5, -0.55),
                (73.5, 0.55),
                (74, 1.1),
                (85.5, 1.1),
                (86, 0.55),
                (86, -0.55),
            ]
            scale = p.size[0] / 172
            v, f, n = revolved(tuple((r * scale, y * scale) for r, y in reversed(ring)), 128)
            rot = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
        elif "_arm_" in p.name:
            a = int(p.name[-1]) * 2 * pi / 3
            rot = np.array([[cos(a), 0, -sin(a)], [0, 1, 0], [sin(a), 0, cos(a)]])
            mesh = housing("box", p.size, None, p.bevel)
            v, f, n = mesh.vertices, mesh.faces, mesh.vertex_normals
        else:
            continue
        result[p.name] = (v @ rot, f, n @ rot, p.finish)
    return result


def build():
    d = Drawing()
    b = d.block
    ash = Finish((119, 70, 43), 0.37, 0.03, "oak_cross")
    face = Finish((197, 190, 172), 0.35, 0.62, "brushed")
    alloy = Finish((160, 169, 173), 0.31, 0.81, "brushed")
    red = Finish((184, 50, 32), 0.31)
    blue = Finish((32, 49, 66), 0.36, 0.3)
    mint = Finish((97, 196, 161), 0.25)
    oxide = Finish((61, 39, 28), 0.63)
    joints = []
    sites = []
    marks = []
    b("cabinet", blue, (0, 0, 169), (388, 142, 316), 11, solid=True)
    b("panel", face, (0, -72, 201), (382, 6, 246), 2.8, solid=True)
    b("apron", BLACK, (0, -73, 47), (382, 8, 61), 3.5, solid=True)
    for j, x in enumerate((-201, 201)):
        b(f"cheek_{j}", ash, (x, 0, 169), (18, 155, 320), 7, solid=True)
        b(f"foot_{j}", RUBBER, (0.87 * x, 0, 6), (38, 138, 12), 5.5, solid=True)
        for i, z in enumerate((91, 309)):
            b(f"screw_{j}_{i}", NICKEL, (x * 0.888, -76, z), (7, 3, 7), 1.3, axis="y")
            b(f"slot_{j}_{i}", BLACK, (x * 0.888, -77.55, z), (4, 0.5, 1), 0.23)
    for i in range(26):
        b(f"air_{i}", BLACK, (10 * i - 125, 11, 327), (4, 74, 1.7), 0.8)
    for link, x in (("feed", -94), ("takeup", 94)):
        b(link + "_shaft", BLACK, (x, -80, 226), (65, 11, 65), 3, axis="y")
        b(link + "_back", blue, (x, -87, 226), (172, 2, 172), 0.85, axis="y", link=link)
        b(link + "_tape", oxide, (x, -92, 226), (127, 8, 127), 0.45, axis="y", link=link)
        for j, r in enumerate((53, 46, 39)):
            b(
                f"{link}_layer_{j}",
                Finish((63 + j * 4, 40 + j * 4, 29 + j * 3), 0.59),
                (x, -96 - 0.08 * j, 226),
                (r * 2, 0.14, r * 2),
                0.06,
                axis="y",
                link=link,
            )
        b(link + "_lip", alloy, (x, -98, 226), (172, 2.2, 172), link=link)
        for j in range(3):
            a = j * 2 * pi / 3
            b(
                f"{link}_arm_{j}",
                alloy,
                (x + 48 * sin(a), -98, 226 + 48 * cos(a)),
                (22, 2.1, 60),
                1,
                link=link,
            )
            b(
                f"{link}_bolt_{j}",
                BLACK,
                (x + 28 * sin(a), -99.5, 226 + 28 * cos(a)),
                (5, 1.6, 5),
                0.7,
                axis="y",
                link=link,
            )
        b(link + "_hub", alloy, (x, -98, 226), (64, 2.4, 64), 1, axis="y", link=link)
        b(link + "_lock", BLACK, (x, -103, 226), (38, 10, 38), 3, axis="y", link=link, grams=32)
        b(link + "_tab", NICKEL, (x, -110, 226), (26, 6, 8), 2.9, link=link, grams=12)
        b(link + "_index", red, (x, -99.5, 292), (10, 1.4, 13), 0.65, link=link)
        d.round_contact(link, alloy, (x, -92.5, 226), 86, 13, 1, 168)
        joints.append(
            Joint(
                link,
                (0, -1, 0),
                2 * pi,
                metres((x + 9, -110, 226)),
                metres((x, -92, 226)),
                damping=0.003,
                resistance=0.01,
            )
        )
        sites.append(Site(link + "_wind", link + "_tab", ("turn",), (0, -1, 0)))
    # Mid-roll tape path. Both flanges clear the guides when rotated.
    for j, side in enumerate((-1, 1)):
        x = 148.5 * side
        b(f"strand_{j}", oxide, (157.5 * side, -92, 169), (0.52, 7.6, 114), 0.21)
        for label, z, r in (("turn", 112, 9), ("idler", 116, 13)):
            u = x if label == "turn" else side * 91
            b(f"{label}_{j}", BLACK, (u, -87, z), (r * 2, 24, r * 2), 1, axis="y", solid=True)
            b(f"{label}_plate_{j}", NICKEL, (u, -100, z), (2 * r + 5, 3, 2 * r + 5), 1.4, axis="y")
            b(f"{label}_pin_{j}", blue, (u, -103, z), (9, 5, 9), 1.8, axis="y")
        b(f"shoe_{j}", blue, (side * 61, -88, 112), (27, 30, 36), 5, solid=True)
    b("span", oxide, (0, -92, 103), (297, 7.6, 0.52), 0.21)
    b("heads", BLACK, (0, -96, 111), (132, 26, 39), 6, solid=True)
    b("shield", blue, (0, -109, 111), (123, 6, 32), 2.8)
    b("trim", NICKEL, (0, -112, 101), (109, 1, 2), 0.48)
    marks.append(Marking("brand", "shield", "L A R G O", style="key"))
    b("counter", blue, (-106, -78, 47), (125, 7, 35), 3)
    b("display", BLACK, (-106, -82, 47), (113, 2.5, 28), 1)
    b("lamp", mint, (-28, -79, 48), (10, 6, 10), 2, axis="y")
    marks.append(Marking("state", "display", "000", "front", (0.91, 0.77), style="display"))
    for k, (key, title, material) in enumerate(
        (
            ("rewind", "REW", alloy),
            ("stop", "STOP", red),
            ("play", "PLAY", face),
            ("wind", "FWD", alloy),
        )
    ):
        x = 10 + 46 * k
        b(key + "_well", blue, (x, -79, 47), (46, 7, 39), 3)
        b(key + "_key", material, (x, -94, 47), (40, 21, 31), 4, link=key, grams=31)
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.005,
                metres((x, -104, 47)),
                damping=0.81,
                resistance=0.15,
                spring=Spring(450, rest=-0.001),
            )
        )
        sites.append(Site(key + "_push", key + "_key", ("press",), (0, -1, 0)))
        marks.append(
            Marking(key + "_text", key + "_key", title, "front", (0.88, 0.54), style="key")
        )
    return Asset("largo_reel_deck", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "largo_reel_deck",
    build,
    family="electronics",
    environment="workplace",
    interactions=("press", "turn", "play", "rewind"),
    materials=("steel", "wood", "polymer"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    fine_turning=True,
    shells=shells,
    coated_parts=("cabinet", "shield"),
    notes="Largo reel deck. Play, rewind, fast forward or stop a silent one-minute cueing exercise. Counter and coordinated reel motion run in Studio. Native reels turn independently. The winding radii, tape path, guides, head cover and clamps stay fixed. No tape deformation or audio.",
)
