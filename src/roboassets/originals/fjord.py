"""Fjord. Powered parking hoop with an arched amber guard."""

from math import cos, pi, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    p = next(v for v in asset.parts if v.name == "bow")
    # Sweep the tube from the right upright to the left, joining at the collars.
    steps, sides = 80, 24
    a, t = np.meshgrid(
        np.linspace(0, pi, steps + 1), np.arange(sides) * 2 * pi / sides, indexing="ij"
    )
    axis = np.column_stack((np.cos(a.ravel()), np.zeros(a.size), np.sin(a.ravel())))
    normals = axis * np.cos(t.ravel())[:, None]
    normals[:, 1] = np.sin(t.ravel())
    points = axis * 186 + normals * 18 - [0, 0, 84]
    grid = np.arange(a.size).reshape(a.shape)
    i, j = grid[:-1], np.roll(grid[:-1], -1, axis=1)
    faces = np.stack((i, j, i + sides, j, j + sides, i + sides), axis=-1).reshape(-1, 3)
    return {"bow": (points * p.size[0] / 408, faces, normals, p.finish)}


def build():
    d = Drawing()
    b = d.block
    orange = Finish((225, 139, 26), 0.32, 0.21)
    navy = Finish((43, 65, 81), 0.36, 0.42)
    pale = Finish((229, 222, 199), 0.38)
    blue = Finish((42, 94, 151), 0.31)
    iron = Finish((106, 113, 118), 0.3, 0.64, "brushed")
    red = Finish((195, 57, 34), 0.3)
    b("pad", RUBBER, (0, 0, 4), (525, 224, 8), 3.92, solid=True)
    b("plate", iron, (0, 0, 15), (544, 237, 16), 7.95, solid=True)
    b("case", navy, (0, 0, 64), (285, 208, 90), 33, solid=True)
    b("panel", BLACK, (0, -98, 65), (242, 24, 67), 10, solid=True)
    b("lamp", orange, (0, 6, 112), (156, 47, 16), 7.9)
    for j, s in enumerate((-1, 1)):
        b(f"chock_{j}", navy, (s * 231, 0, 58), (45, 116, 78), 16, solid=True)
        b(f"hub_{j}", BLACK, (s * 231, 0, 72), (52, 83, 83), 9, axis="x", solid=True)
        b(f"cap_{j}", NICKEL, (s * 258, 0, 72), (9, 48, 48), 3.8, axis="x")
        b(f"stem_{j}", NICKEL, (s * 178, 0, 72), (77, 27, 27), 4, axis="x", link="hoop")
        b(f"boss_{j}", orange, (s * 182, 0, 72), (39, 65, 65), 7, axis="x", link="hoop", grams=234)
        b(f"leg_{j}", orange, (s * 186, 0, 184), (18, 226), 2, link="hoop", grams=415)
        b(f"joint_{j}", orange, (s * 186, 0, 293), (19.5, 19), 3, link="hoop")
        for k, y in enumerate((-87, 87)):
            b(f"washer_{j}_{k}", BLACK, (s * 230, y, 24), (14, 3), 1.45)
            b(f"bolt_{j}_{k}", NICKEL, (s * 230, y, 29), (9, 10), 2.8, solid=True)
        for k, z in enumerate((150, 232)):
            b(f"tape_{j}_{k}", pale, (186 * s, 0, z), (18.5, 34), 1.12, link="hoop")
    b("bow", orange, (0, 0, 378), (408, 36, 240), link="hoop")
    for j in range(24):
        a = (j + 0.5) * pi / 24
        d.parts.append(
            Part(
                f"bend_{j}",
                metres((186 * cos(a), 0, 294 + 186 * sin(a))),
                (0.024, 0.030, 0.024),
                orange,
                "hoop",
                0.042,
                visible=False,
            )
        )
    b("cross", orange, (0, 0, 295), (373, 26, 26), 4, axis="x", link="hoop", grams=567)
    b("sign", pale, (0, -16, 295), (161, 12, 162), 5.95, link="hoop", grams=360)
    for i, x in enumerate((-56, 56)):
        b(f"back_{i}", iron, (x, 0, 295), (22, 34, 37), 7, link="hoop")
        for j, z in enumerate((270, 320)):
            b(f"tab_{i}_{j}", iron, (x, -6, z), (22, 11, 26), 4.91, link="hoop")
            b(f"rivet_{i}_{j}", NICKEL, (x, 0, z), (13, 6, 13), 2.9, axis="y", link="hoop")
    b("square", blue, (0, -22, 295), (149, 5, 150), 2.44, link="hoop")
    b("badge", BLACK, (0, -25, 300), (97, 3, 110), 1.47, link="hoop")
    b("screen", BLACK, (0, -111, 64), (94, 4, 37), 1.92)
    marks = [
        Marking("park", "badge", "P", "front", (0.96, 0.98), style="key"),
        Marking("display", "screen", "FJORD", style="display"),
    ]
    joints = [
        Joint(
            "hoop", (1, 0, 0), pi / 2, (0.012, 0, 0.48), (0, 0, 0.072), damping=1.4, resistance=4.7
        )
    ]
    sites = [Site("fold", "bow", ("lift", "lower"))]
    for key, x, fill, title in (("drive", -81, orange, "MOVE"), ("halt", 81, red, "STOP")):
        b(key + "_rim", iron, (x, -111, 64), (61, 9, 47), 4.35)
        b(key + "_key", fill, (x, -119, 64), (54, 15, 38), 7.3, link=key, grams=38)
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.005,
                metres((x, -125, 64)),
                spring=Spring(475, rest=-0.001),
                damping=0.91,
                resistance=0.25,
            )
        )
        sites.append(Site(key + "_push", key + "_key", ("press",), (0, -1, 0)))
        marks.append(
            Marking(key + "_label", key + "_key", title, "front", (0.84, 0.63), style="key")
        )
    return Asset("fjord_parking_hoop", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "fjord_parking_hoop",
    build,
    family="electronics",
    environment="transport",
    interactions=("press", "lower", "raise", "stop", "lift"),
    materials=("rubber", "steel", "polymer"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    shells=shells,
    fine_turning=True,
    coated_parts=("case", "plate", "bow"),
    notes="Fjord parking hoop. Move lowers or raises the arched barrier over three seconds. Stop holds its current angle. Move again to reverse. Studio lights the amber lens during motion. Independent native hinges and keys. Segmented bend contacts. No vehicles, obstacles or outdoor safety logic.",
)
