"""Nimbus. Open-frame tipping bucket rain gauge trainer."""

from math import cos, pi, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres

ANGLE = pi * 32 / 180


def polygons():
    # The low lip falls below the floor as its compartment empties.
    for side, sign in (("west", -1), ("east", 1)):
        for part, path, y, w in [
            ("floor", [(0, -1), (18, -1), (18, 2), (0, 2)], 0, 34),
            ("ramp", [(17, -1), (54, 13), (54, 16), (17, 2)], 0, 34),
            ("front", [(0, -1), (18, -1), (54, 13), (54, 16), (0, 31)], -17, 2.5),
            ("back", [(0, -1), (18, -1), (54, 13), (54, 16), (0, 31)], 17, 2.5),
        ]:
            yield side + "_" + part, [(x * sign, z) for x, z in path], y, w
    yield "partition", [(-1.5, 1), (1.5, 1), (1.5, 32), (-1.5, 32)], 0, 34


def prism(path, y, w):
    points = np.array([(x, t, z) for t in (y - w / 2, y + w / 2) for x, z in path])
    c, s = cos(ANGLE), sin(ANGLE)
    return points @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) + [0, 0, 84]


def shells(asset):
    parts = {v.name: v for v in asset.parts}
    meshes = {}
    for name, path, y, w in polygons():
        p = parts[name]
        v = prism(path, y, w)
        v -= (v.min(axis=0) + v.max(axis=0)) / 2
        v *= np.array(p.size) / np.ptp(v, axis=0)
        n = len(path)
        triangles = []
        for i in range(1, n - 1):
            triangles.extend([(0, i, i + 1), (n, n + i, n + i + 1)])
        for i in range(n):
            j = (i + 1) % n
            triangles.extend([(i, j, j + n), (i, j + n, i + n)])
        faces = v[np.array(triangles)]
        a, b, c = faces.transpose(1, 0, 2)
        normals = np.cross(b - a, c - a)
        normals /= np.linalg.norm(normals, axis=1)[:, None]
        flip = np.sum((a - v.mean(axis=0)) * normals, axis=1) < 0
        faces[flip] = faces[flip, ::-1]
        normals[flip] *= -1
        meshes[name] = (
            faces.reshape(-1, 3),
            np.arange(faces.size // 3).reshape(-1, 3),
            np.repeat(normals, 3, axis=0),
            p.finish,
        )
    return meshes


def build():
    d = Drawing()
    b = d.block
    frost = Finish((212, 215, 212), 0.29)
    steel = Finish((89, 104, 116), 0.37, 0.71, "brushed")
    blue = Finish((25, 61, 87), 0.29, 0.18)
    amber = Finish((220, 137, 35), 0.32, 0.12)
    b("sole", RUBBER, (0, 0, 3), (174, 145, 6), 2.9, solid=True)
    b("deck", blue, (0, 0, 14), (187, 161, 18), 8, solid=True)
    b("drain", BLACK, (0, 0, 23), (151, 67, 3), 1.4, solid=True)
    for j, sign in enumerate((-1, 1)):
        for i in range(4):
            b(f"slot_{j}_{i}", steel, (sign * 54, -20 + i * 13, 25), (33, 5, 1.9), 0.9)
        b(f"mast_{j}", steel, (79 * sign, 0, 109), (6, 175), 2, solid=True)
        b(f"collar_{j}", blue, (79 * sign, 0, 32), (10, 21), 3, solid=True)
        b(f"stay_{j}", blue, (0, sign * 28, 54), (16, 11, 63), 5, solid=True)
        b(f"nut_{j}", NICKEL, (0, sign * 31, 84), (18, 13, 18), 2.5, axis="y")
    b("shaft", steel, (0, 0, 84), (11, 55, 11), 2, axis="y", link="bucket")
    d.parts.append(
        Part(
            "axle_contact",
            (0, 0, 0.084),
            (0.009, 0.044, 0.009),
            steel,
            "bucket",
            0.021,
            visible=False,
        )
    )
    for name, path, y, w in polygons():
        v = prism(path, y, w)
        b(name, amber, tuple((v.min(0) + v.max(0)) / 2), tuple(np.ptp(v, axis=0)), link="bucket")
    for j, sign in enumerate((-1, 1)):
        x, y, z = prism([(sign * 54, 14)], 0, 1)[0]
        b(f"edge_{j}", blue, (x, 0, z), (6, 42, 6), 1.5, axis="y", link="bucket", grams=7)
        for i in range(7):
            dx = 4 + 7 * i
            unit = prism([(sign * dx, max(0, dx - 18) * 0.38 + 1)], 0, 1)[0]
            d.parts.append(
                Part(
                    f"cell_{j}_{i}",
                    metres((unit[0], 0, unit[2])),
                    metres((5, 31, 3)),
                    amber,
                    "bucket",
                    0.0018,
                    visible=False,
                )
            )
    for i in range(6):
        x, _, z = prism([(0, 4 + 5 * i)], 0, 1)[0]
        d.parts.append(
            Part(
                f"wall_{i}",
                metres((x, 0, z)),
                metres((3, 32, 4)),
                amber,
                "bucket",
                0.002,
                visible=False,
            )
        )
    d.turn(
        "collector",
        frost,
        0,
        0,
        [
            (7, 150),
            (7, 163),
            (79, 197),
            (85, 201),
            (85, 231),
            (83, 233),
            (80, 233),
            (79, 231),
            (79, 204),
            (4, 166),
            (4, 150),
            (7, 150),
        ],
    )
    d.turn(
        "rim",
        blue,
        0,
        0,
        [(86, 221), (87, 222), (87, 229), (86, 230), (84, 230), (84, 221), (86, 221)],
    )
    for i in range(32):
        a = i * pi / 16
        d.parts.append(
            Part(
                f"rim_patch_{i}",
                metres((82 * cos(a), 82 * sin(a), 216)),
                metres((6, 6, 31)),
                frost,
                visible=False,
            )
        )
    b("console", blue, (0, -63, 40), (159, 38, 38), 8, solid=True)
    b("screen", BLACK, (-25, -83, 41), (85, 4, 23), 1.88)
    b("zero_cap", amber, (48, -92, 41), (44, 13, 24), 5, link="zero", grams=17)
    return Asset(
        "nimbus_rain_gauge",
        d.parts,
        [
            Joint(
                "bucket",
                (0, 1, 0),
                2 * ANGLE,
                next(p.center for p in d.parts if p.name == "edge_1"),
                (0, 0, 0.084),
                damping=0.003,
                resistance=0.008,
            ),
            Joint(
                "zero",
                (0, 1, 0),
                0.003,
                (0.048, -0.095, 0.041),
                spring=Spring(480, rest=-0.001),
                damping=0.64,
                resistance=0.15,
            ),
        ],
        sites=[Site("tip", "edge_1", ("tilt",)), Site("reset", "zero_cap", ("press",), (0, -1, 0))],
        markings=[
            Marking("count", "screen", "0 TIPS", style="display"),
            Marking("reset_tag", "zero_cap", "ZERO", "front", (0.85, 0.53), style="key"),
        ],
    )


design = Original(
    "nimbus_rain_gauge",
    build,
    family="electronics",
    environment="horticulture",
    interactions=("tilt", "count", "press"),
    materials=("polymer", "steel", "rubber"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    fine_turning=True,
    shells=shells,
    coated_parts=("deck", "console"),
    notes="Nimbus tipping bucket gauge. Alternate the twin cups through the full 64 degree arc to advance the Studio counter. Zero clears the total. Native hinge has stepped floor and divider contacts. Collector contacts cover the rim. Manually driven with no rainfall, water or calibrated depth model.",
)
