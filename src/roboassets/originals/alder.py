"""Alder. Three fold-down coat hooks with quarter-round elbows."""

from math import cos, pi, radians, sin

from ..model import Asset, Finish, Joint, Part, Site
from .drawing import BLACK, BRASS, NICKEL, Drawing, Original, metres


def shells(asset):
    import numpy as np

    details = {}
    for p in asset.parts:
        if not p.name.endswith("_elbow"):
            continue
        # The first tangent continues up the shaft. The second points toward the wall.
        t = np.linspace(0, pi / 2, 25)
        r = p.size[0] / 2
        radius = p.size[1] - r
        center = np.column_stack(
            (
                np.zeros_like(t),
                p.size[1] / 2 - radius * np.cos(t),
                radius * np.sin(t) - p.size[2] / 2,
            )
        )
        n = 32
        a = 2 * pi * np.arange(n) / n
        normal = np.stack(
            (
                np.tile(np.cos(a), (len(t), 1)),
                -np.outer(np.cos(t), np.sin(a)),
                np.outer(np.sin(t), np.sin(a)),
            ),
            axis=-1,
        ).reshape(-1, 3)
        v = np.repeat(center, n, axis=0) + r * normal
        i = np.arange(n * (len(t) - 1))
        j = i - i % n + (i + 1) % n
        f = np.vstack((np.column_stack((i, i + n, j)), np.column_stack((j, i + n, j + n))))
        for k, axis in ((0, (0, 0, -1)), (-1, (0, 1, 0))):
            ring = np.arange(n) + len(v)
            rim = v[(k % len(t)) * n + np.arange(n)]
            v = np.vstack((v, rim, center[k]))
            normal = np.vstack((normal, np.tile(axis, (n + 1, 1))))
            cap = np.column_stack((ring, np.roll(ring, -1), np.full(n, len(v) - 1)))
            f = np.vstack((f, cap if k == 0 else cap[:, ::-1]))
        details[p.name] = (v, f, normal, p.finish)
    return details


def build():
    d = Drawing()
    b = d.block
    honey = Finish((176, 112, 54), 0.39, 0, "oak_cross")
    olive = Finish((43, 68, 60), 0.29, 0.38)
    walnut = Finish((104, 57, 27), 0.34, 0, "oak_cross")
    b("back", olive, (0, 17, 92), (538, 8, 168), 3.97, solid=True)
    b("rail", honey, (0, 7, 92), (551, 16, 182), 7.9, solid=True)
    b("edge", walnut, (0, 6, 5), (544, 15, 10), 4.7)
    for i, x in enumerate((-247, 247)):
        for j, z in enumerate((31, 153)):
            b(f"cup_{i}_{j}", BRASS, (x, -2, z), (16, 4, 16), 1.8, axis="y")
            b(f"head_{i}_{j}", BLACK, (x, -4, z), (9, 2, 9), 0.94, axis="y")
            b(f"slot_{i}_{j}", NICKEL, (x, -5, z), (6, 1, 1))
    joints = []
    sites = []
    for name, x in (("left", -172), ("middle", 0), ("right", 172)):
        b(name + "_seat", olive, (x, -3.5, 39), (88, 9, 57), 4.3, solid=True)
        for i, sign in enumerate((-1, 1)):
            xx = x + sign * 29
            b(f"{name}_lug_{i}", olive, (xx, -26, 38), (13, 48, 38), 6, solid=True)
            b(f"{name}_cheek_{i}", olive, (xx, -44, 38), (13, 37, 37), 3.6, axis="x", solid=True)
            b(f"{name}_stud_{i}", BRASS, (x + sign * 36, -44, 38), (6, 21, 21), 1.6, axis="x")
        b(name + "_axle", BLACK, (x, -44, 38), (65, 13, 13), 1, axis="x")
        b(name + "_knuckle", BRASS, (x, -44, 38), (42, 33, 33), 4, axis="x", link=name)
        d.round_contact(name, BRASS, (x, -44, 38), 16.5, 42, 0, 96)
        b(name + "_shaft", BRASS, (x, -44, 81), (8, 82), 0.6, link=name, grams=91)
        b(name + "_cuff", walnut, (x, -44, 82), (11, 40), 3, link=name, grams=15)
        b(name + "_elbow", BRASS, (x, -38, 135), (16, 28, 28), link=name)
        for j in range(5):
            t = (j + 0.5) * pi / 10
            d.parts.append(
                Part(
                    f"{name}_curve_{j}",
                    metres((x, -24 - 20 * cos(t), 121 + 20 * sin(t))),
                    metres((14, 12, 12)),
                    BRASS,
                    name,
                    0.006,
                    visible=False,
                )
            )
        b(name + "_neck", BRASS, (x, -21, 141), (16, 11, 16), 1, axis="y", link=name, grams=13)
        b(name + "_button", olive, (x, -14, 141), (29, 17, 29), 8, axis="y", link=name, grams=27)
        joints.append(
            Joint(
                name,
                (1, 0, 0),
                radians(83),
                metres((x, -55, 82)),
                metres((x, -44, 38)),
                damping=0.035,
                resistance=0.28,
            )
        )
        sites.append(Site(name + "_grab", name + "_cuff", ("lower", "raise", "hang"), (0, -1, 0)))
    return Asset("alder_hook_rail", d.parts, joints, sites=sites)


design = Original(
    "alder_hook_rail",
    build,
    family="entryway",
    environment="hallway",
    interactions=("lower", "raise", "hang"),
    materials=("wood", "brass", "steel"),
    mechanisms=("hinge",),
    mapped=True,
    fine_turning=True,
    coated_parts=("rail", "edge"),
    shells=shells,
    notes="Alder entry rail. Pivot any of the three hooks down by its wooden cuff. Fold it back against the empty rail to stow. The tips face up when deployed. Five contact blocks approximate each curved elbow. No garments or load rating.",
)
