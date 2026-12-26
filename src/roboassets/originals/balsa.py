"""Balsa. Two independent trouser clips and a swiveling hanging hook."""

from math import cos, pi, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def hook():
    # Smooth transition from vertical neck into a circular crown.
    t = np.linspace(0, 1, 24)[:, None]
    curve = (
        (1 - t) ** 3 * [0, 68]
        + 3 * t * (1 - t) ** 2 * [0, 100]
        + 3 * t * t * (1 - t) * [-27, 85]
        + t**3 * [-27, 113]
    )
    a = np.linspace(pi, -0.29, 64)
    return np.vstack(([0, 52], curve, np.column_stack((27 * np.cos(a), 113 + 27 * np.sin(a)))[1:]))


def shells(asset):
    p = next(v for v in asset.parts if v.name == "wire")
    points = hook()
    direction = np.gradient(points, axis=0)
    direction /= np.linalg.norm(direction, axis=1)[:, None]
    sides = 16
    vertices, normals, faces = [], [], []
    for i, ((x, z), (dx, dz)) in enumerate(zip(points, direction, strict=True)):
        for j in range(sides):
            a = 2 * pi * j / sides
            n = np.array([dz * cos(a), sin(a), -dx * cos(a)])
            vertices.append(np.array([x, 0, z - 96]) + n * 3.1)
            normals.append(n)
            if i:
                u = (i - 1) * sides + j
                v = (i - 1) * sides + (j + 1) % sides
                faces.extend(((u, v, u + sides), (v, v + sides, u + sides)))
    return {
        p.name: (
            np.array(vertices) * p.size[0] / 60.2,
            np.array(faces),
            np.array(normals),
            p.finish,
        )
    }


def build():
    d = Drawing()
    b = d.block
    beech = Finish((172, 119, 74), 0.44, 0, "oak_cross")
    brass = Finish((182, 131, 66), 0.24, 0.71, "brushed")
    sage = Finish((68, 100, 90), 0.43)
    b("rail", NICKEL, (0, 0, 38), (315, 9, 9), 2, axis="x", solid=True)
    b("body", beech, (0, 0, 38), (164, 21, 31), 9, solid=True)
    b("badge", sage, (0, -10, 38), (79, 4, 19), 1.95)
    b("collar", brass, (0, 0, 55), (10, 13), 2.71, solid=True)
    b("sleeve", sage, (0, 0, 68), (7, 11), 1.94, link="hook", grams=12)
    b("wire", NICKEL, (0, 0, 96), (60.2, 6.2, 94.2), link="hook")
    for i, (x, z) in enumerate(hook()[2::3]):
        d.parts.append(
            Part(
                f"wire_{i}",
                metres((x, 0, z)),
                (0.005, 0.005, 0.005),
                NICKEL,
                "hook",
                0.00058,
                visible=False,
            )
        )
    x, z = hook()[-1]
    b("tip", sage, (x, 0, z), (4.4,), link="hook", grams=2)
    joints = [
        Joint(
            "hook",
            (0, 0, 1),
            2 * pi,
            metres((x, 0, z)),
            (0, 0, 0.068),
            damping=0.002,
            resistance=0.004,
        )
    ]
    sites = [Site("align", "tip", ("turn",))]
    for name, s in (("left", -1), ("right", 1)):
        x = s * 123
        b(name + "_cap", brass, (s * 154, 0, 38), (11, 14, 14), 2, axis="x")
        b(name + "_block", beech, (x, 9, 20), (48, 12, 40), 5, solid=True)
        b(name + "_pad", RUBBER, (x, 2, 9), (45, 4, 16), 1.93, solid=True)
        b(name + "_leaf", beech, (x, -10, 15), (47, 12, 28), 5, link=name, grams=18)
        b(name + "_grip", RUBBER, (x, -2.5, 9), (45, 4, 15), 1.92, link=name, grams=4)
        b(name + "_strap", brass, (x, -12, 40), (34, 5, 34), 2.36, link=name, grams=4)
        b(name + "_push", sage, (x, -14, 60), (44, 10, 23), 4.91, link=name, grams=14)
        for k in range(4):
            b(name + f"_line_{k}", BLACK, (x, -19, 54 + 4 * k), (33, 1.4, 1.75), 0.69, link=name)
        for k, v in enumerate((-17, 17)):
            b(name + f"_ear_{k}", brass, (x + v, -6, 38), (5, 16, 12), 2, link=name)
        for k in range(7):
            b(name + f"_turn_{k}", NICKEL, (x - 9 + 3 * k, 0, 38), (2.44, 15, 15), 1.2, axis="x")
        joints.append(
            Joint(
                name,
                (-1, 0, 0),
                0.39,
                metres((x, -18, 60)),
                metres((x, 0, 38)),
                spring=Spring(0.21, rest=-0.05),
                damping=0.007,
                resistance=0.001,
            )
        )
        sites.append(Site(name + "_squeeze", name + "_push", ("press", "release"), (0, -1, 0)))
    return Asset(
        "balsa_trouser_hanger",
        d.parts,
        joints,
        sites=sites,
        markings=[Marking("name", "badge", "BALSA", style="key")],
    )


design = Original(
    "balsa_trouser_hanger",
    build,
    family="garment_care",
    environment="laundry",
    interactions=("press", "release", "turn"),
    materials=("wood", "steel", "rubber"),
    mechanisms=("hinge",),
    mapped=True,
    shells=shells,
    coated_parts=("body", "left_leaf", "right_leaf"),
    notes="Balsa trouser hanger. Squeeze either spring clip to lift the rubber jaw. The two clips work separately. Rotate the top hook. Studio holds each squeeze until released. The rail is fixed in the model frame. Hook contacts are segmented. No cloth or simulated fabric grip.",
)
