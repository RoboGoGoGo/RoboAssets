"""Lupin. Two sprung toe leaves and a telescoping heel block."""

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, BRASS, NICKEL, Drawing, Original, metres

# Stations along the last. Horizontal radii, lower and upper surface heights.
TOE = [
    (-136, 2, 15, 21),
    (-135, 11, 12, 24),
    (-130, 23, 8, 28),
    (-119, 34, 5, 31),
    (-101, 42, 2, 34),
    (-78, 48, 0, 37),
    (-54, 50, 0, 41),
    (-34, 49, 0, 48),
    (-15, 45, 2, 59),
    (1, 40, 7, 68),
    (12, 36, 12, 71),
    (18, 34, 18, 70),
    (22, 31, 25, 67),
    (24, 26, 34, 61),
    (25, 21, 43, 53),
]
HEEL = [
    (76, 10, 30, 44),
    (77, 17, 23, 52),
    (80, 24, 14, 58),
    (88, 27, 6, 62),
    (101, 30, 2, 65),
    (113, 32, 0, 67),
    (123, 32, 0, 66),
    (132, 28, 2, 63),
    (139, 21, 6, 59),
    (144, 12, 12, 53),
    (145, 6, 19, 45),
]


def carve(rows, side):
    # A squarer sole transitions to a rounded vamp. The medial side
    # stays close to the split, while the outer shoulders taper away.
    vertices, faces = [], []
    count = 48
    for i, (x, w, lo, hi) in enumerate(rows):
        for j, a in enumerate(np.arange(count) * 2 * np.pi / count):
            u, v = np.cos(a), np.sin(a)
            if abs(u) < 1e-10:
                u = 0
            if abs(v) < 1e-10:
                v = 0
            if side:
                y = side * (
                    1 + (w - 1) * (0.5 + 0.5 * np.sign(u) * abs(u) ** (0.9 if u >= 0 else 0.21))
                )
                if side < 0:
                    y *= 0.952
            else:
                y = w * np.sign(u) * abs(u) ** 0.77
            z = lo + (hi - lo) * (0.5 + 0.5 * np.sign(v) * abs(v) ** (0.91 if v >= 0 else 0.46))
            vertices.append([x, y, z])
            if i:
                a0 = (i - 1) * count + j
                a1 = (i - 1) * count + (j + 1) % count
                faces.extend([(a0, a1, a0 + count), (a1, a1 + count, a0 + count)])
    for i in (0, len(rows) - 1):
        start = i * count
        center = len(vertices)
        vertices.append(np.mean(vertices[start : start + count], axis=0))
        for j in range(count):
            face = (center, start + j, start + (j + 1) % count)
            faces.append(face if i else face[::-1])
    v, f = np.array(vertices), np.array(faces)
    if side < 0:
        f = f[:, ::-1]
    n = np.zeros_like(v)
    a, b, c = v[f].transpose(1, 0, 2)
    normals = np.cross(b - a, c - a)
    for k in range(3):
        np.add.at(n, f[:, k], normals)
    n /= np.linalg.norm(n, axis=1)[:, None]
    return v, f, n


def shells(asset):
    out = {}
    for key, side in (("near", -1), ("far", 1), ("heel", 0)):
        p = next(v for v in asset.parts if v.name == key + "_wood")
        v, f, n = carve(TOE if side else HEEL, side)
        scale = p.size[0] / np.ptp(v[:, 0])
        out[p.name] = (v * scale - p.center, f, n, p.finish)
    return out


def build():
    d = Drawing()
    b = d.block
    cedar = Finish((170, 105, 64), 0.46, 0, "oak_cross")
    maple = Finish((192, 139, 89), 0.49, 0, "oak_cross")
    b("bridge", BRASS, (49, 0, 38), (55, 24, 29), 11, solid=True)
    b("knuckle", NICKEL, (29, 0, 39), (21, 29, 29), 6, axis="x")
    b("plate", BLACK, (51, 0, 52), (36, 16, 3), 1.49)
    for j, x in enumerate((-92, -39)):
        b(f"guide_{j}", BRASS, (x, 0, 19), (9, 62, 9), 2, axis="y")
        for k in range(6):
            b(f"coil_{j}_{k}", NICKEL, (x, -6 + 2.4 * k, 19), (12, 1.76, 12), 0.85, axis="y")
    b("web", NICKEL, (-38, 0, 19), (111, 1.61, 9), 0.73, solid=True)
    b("toe_joint", BRASS, (15, 0, 30), (16, 1.58, 26), 0.77, solid=True)
    joints = []
    sites = []
    for name, s in (("near", -1), ("far", 1)):
        b(
            name + "_wood",
            cedar,
            (-55.5, 25.5 if s > 0 else -24.276, 35.5),
            (161, 49 if s > 0 else 46.648, 71),
            link=name,
        )
        for j, (x, w, h, z) in enumerate(
            (
                (-114, 23, 18, 18),
                (-84, 34, 23, 18),
                (-50, 38, 29, 19),
                (-21, 32, 33, 23),
                (4, 24, 34, 36),
            )
        ):
            d.parts.append(
                Part(
                    name + f"_form_{j}",
                    metres((x, s * (w / 2 + 2), z)),
                    metres((23, w, h)),
                    cedar,
                    name,
                    0.021,
                    visible=False,
                )
            )
        b(name + "_pull", BRASS, (-6, 16 * s, 60), (7, 12), 2, link=name, grams=8)
        b(name + "_knob", BRASS, (-6, 16 * s, 68), (10, 9), 4.41, link=name, grams=15)
        b(name + "_stud", BLACK, (-6, 16 * s, 72), (4, 2), 0.97, link=name)
        joints.append(
            Joint(
                name,
                (0, s, 0),
                0.008,
                metres((-6, 16 * s, 68)),
                spring=Spring(102),
                damping=1.2,
                resistance=0.15,
            )
        )
        sites.append(Site(name + "_grasp", name + "_knob", ("pull", "push")))
    for j, y in enumerate((-6, 6)):
        b(f"slider_{j}", NICKEL, (80, y, 38), (97, 9, 9), 2, axis="x", link="heel")
        b(f"bush_{j}", BRASS, (72, y, 38), (11, 11.8, 11.8), 2, axis="x")
    b("heel_wood", maple, (110.5, 0, 33.5), (69, 64, 67), link="heel")
    for j, (x, w, h) in enumerate(((91, 42, 33), (111, 52, 47), (130, 39, 39))):
        d.parts.append(
            Part(
                f"block_{j}",
                metres((x, 0, 33)),
                metres((16, w, h)),
                maple,
                "heel",
                0.053,
                visible=False,
            )
        )
    b("stem", BRASS, (112, 0, 69), (8, 19), 3, link="heel", grams=21)
    b("handle", BRASS, (112, 0, 88), (16,), link="heel", grams=68)
    joints.append(
        Joint(
            "heel",
            (1, 0, 0),
            0.035,
            (0.112, 0, 0.091),
            spring=Spring(114),
            damping=2.6,
            resistance=0.27,
        )
    )
    sites.append(Site("length", "handle", ("pull", "push")))
    return Asset(
        "lupin_shoe_tree",
        d.parts,
        joints,
        sites=sites,
        markings=[Marking("name", "plate", "LUPIN", "top", style="key")],
    )


design = Original(
    "lupin_shoe_tree",
    build,
    family="garment_care",
    environment="laundry",
    interactions=("extend", "spread", "release", "pull", "push"),
    materials=("wood", "brass", "steel"),
    mechanisms=("slide",),
    mapped=True,
    shells=shells,
    notes="Lupin shoe tree. Spread either toe leaf and pull the heel along two rails. The central spine stays fixed. Studio holds the selected extension. Native contacts approximate the carved forms with box contacts. Springs act on each slide. No shoe or material deformation.",
)
