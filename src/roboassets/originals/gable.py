"""Gable. Barrel-roof rural mailbox with a folding front and a pickup flag."""

from math import pi

import numpy as np

from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, BRASS, NICKEL, Drawing, Original, metres


def arch(size, thickness=None):
    """Half barrel along Y. End plates have solid semicircular faces."""
    _, depth, r = size
    t = np.linspace(0, pi, 65)
    direction = np.column_stack((np.cos(t), np.zeros_like(t), np.sin(t)))
    y = np.array([0, 1, 0])
    low = np.array([0, 0, -r / 2])

    def arc(radius, end):
        return radius * direction + low + end * depth * y / 2

    vs, fs, ns = [], [], []

    def add(v, f, n):
        normal = np.broadcast_to(n, v.shape)
        a, b, c = v[f[0]]
        if np.cross(b - a, c - a) @ normal[0] < 0:
            f = f[:, ::-1]
        fs.append(f + sum(map(len, vs)))
        vs.append(v)
        ns.append(normal)

    def band(a, b, n):
        k = len(a)
        i = np.arange(k - 1)
        faces = np.vstack(
            (np.column_stack((i, i + 1, i + k)), np.column_stack((i + k, i + 1, i + k + 1)))
        )
        add(np.vstack((a, b)), faces, np.tile(np.broadcast_to(n, a.shape), (2, 1)))

    band(arc(r, -1), arc(r, 1), direction)
    if thickness is not None:
        inner = r - thickness
        band(arc(inner, -1), arc(inner, 1), -direction)
        for side in [-1, 1]:
            band(arc(r, side), arc(inner, side), side * y)
            j = 0 if side == 1 else -1
            band(
                np.array([arc(r, k)[j] for k in (-1, 1)]),
                np.array([arc(inner, k)[j] for k in (-1, 1)]),
                [0, 0, -1],
            )
    else:
        for side in [-1, 1]:
            points = np.vstack((arc(r, side), low + side * depth * y / 2))
            i = np.arange(len(t) - 1)
            add(points, np.column_stack((i, i + 1, np.full_like(i, len(t)))), side * y)
        band(arc(r, -1)[[0, -1]], arc(r, 1)[[0, -1]], [0, 0, -1])
    return np.vstack(vs), np.vstack(fs), np.vstack(ns)


def shells(asset):
    return {
        p.name: (*arch(p.size, 0.006 if p.name == "vault" else None), p.finish)
        for p in asset.parts
        if p.name in ("vault", "brow", "back_arch")
    }


def build():
    d = Drawing()
    b = d.block
    bottle = Finish((24, 79, 68), 0.29, 0.37)
    leaf = Finish((45, 105, 89), 0.28, 0.2)
    red = Finish((214, 52, 38), 0.24, 0.3)
    b("mount", BLACK, (0, 0, 11), (171, 327, 22), 5, solid=True)
    b("floor", bottle, (0, 0, 28), (202, 424, 13), 3, solid=True)
    for i in range(9):
        b(f"runner_{i}", leaf, (-80 + 20 * i, -4, 35), (9, 401, 3), 1.4, solid=True)
    for i, x in enumerate((-98, 98)):
        b(f"wall_{i}", bottle, (x, 0, 97), (6, 424, 134), 1, solid=True)
        b(f"seal_{i}", BLACK, (x * 0.966, -213.7, 101), (10, 4, 129), 1, solid=True)
        b(f"hem_{i}", NICKEL, (x, 0, 33), (9, 425, 6), 2)
        for j, z in enumerate((67, 79, 91)):
            b(f"press_{i}_{j}", leaf, (x * 1.025, 0, z), (4, 353, 6), 1.9)
    b("vault", bottle, (0, 0, 214.5), (202, 426, 101))
    b("back", bottle, (0, 209, 99), (191, 6, 130), 1, solid=True)
    b("back_arch", bottle, (0, 209, 211.5), (190, 6, 95))
    b("door", leaf, (0, -220, 100), (188, 8, 128), 3, link="door", grams=486)
    b("brow", leaf, (0, -220, 211), (188, 8, 94), link="door")
    # Use chord contacts rather than enclosing the cavity in a single box.
    for i in range(19):
        x = (i - 9) * 10
        top = (95**2 - x * x) ** 0.5
        d.parts.append(
            Part(
                f"roof_{i}", metres((x, 0, 167 + top)), metres((10, 424, 6)), bottle, visible=False
            )
        )
        for name, h, y, r, link in (("front", 8, -220, 94, "door"), ("rear", 6, 209, 95, "fixed")):
            height = (r * r - (abs(x) + 4.5) ** 2) ** 0.5 if abs(x) + 4.5 < r else 5
            d.parts.append(
                Part(
                    f"{name}_{i}",
                    metres((x, y, 164 + height / 2)),
                    metres((9, h, height)),
                    leaf,
                    link,
                    0.00024 * height if link == "door" else 0,
                    visible=False,
                )
            )
    b("pivot", NICKEL, (0, -223, 36), (206, 12, 12), 2, axis="x")
    for i, x in enumerate((-82, 82)):
        b(f"bracket_{i}", bottle, (x, -215, 31), (20, 29, 11), 3, solid=True)
        b(f"strap_{i}", BRASS, (x, -224, 48), (15, 4, 29), 1.9, link="door", grams=11)
        b(f"stud_{i}", NICKEL, (x, -227, 55), (7, 3, 7), 1.4, axis="y", link="door")
    b("plate", BRASS, (0, -225, 121), (118, 3, 47), 1.42, link="door", grams=64)
    b("number", BLACK, (0, -227, 121), (110, 2, 40), 0.95, link="door")
    b("grip", BRASS, (0, -244, 201), (122, 13, 13), 3, axis="x", link="door", grams=72)
    for i, x in enumerate((-50, 50)):
        b(f"standoff_{i}", BRASS, (x, -233, 201), (11, 23, 11), 1, axis="y", link="door", grams=9)
    b("boss", BLACK, (105, -59, 125), (11, 54, 54), 3, axis="x", solid=True)
    b("axle", BRASS, (113, -59, 125), (9, 35, 35), 3, axis="x")
    b("signal", red, (114, 40, 125), (6, 209, 19), 2.85, link="flag", grams=75)
    b("pennant", red, (114, 121, 151), (6, 62, 69), 2.8, link="flag", grams=44)
    b("cap", NICKEL, (119, -59, 125), (4, 15, 15), 1.8, axis="x")
    return Asset(
        "gable_roadside_mailbox",
        d.parts,
        (
            Joint(
                "door",
                (1, 0, 0),
                pi / 2,
                (0, -0.244, 0.201),
                (0, -0.223, 0.036),
                damping=0.17,
                resistance=1.4,
            ),
            Joint(
                "flag",
                (1, 0, 0),
                pi / 2,
                (0.117, 0.121, 0.151),
                (0.114, -0.059, 0.125),
                damping=0.026,
                resistance=0.21,
            ),
        ),
        markings=(Marking("route", "number", "No. 412", style="badge"),),
        sites=(
            Site("open", "grip", ("pull", "close"), (0, -1, 0)),
            Site("pickup", "pennant", ("raise", "lower"), (1, 0, 0)),
        ),
    )


design = Original(
    "gable_roadside_mailbox",
    build,
    family="streetscape",
    environment="outdoor",
    interactions=("pull", "close", "place", "raise", "lower"),
    materials=("steel", "brass"),
    mechanisms=("hinge",),
    mapped=True,
    shells=shells,
    coated_parts=("door", "brow", "vault", "back", "back_arch", "wall_0", "wall_1", "pennant"),
    notes="Gable roadside mailbox. Fold the front down as a loading shelf. Raise the side flag for pickup. The arched roof uses chord contacts. Mount and feet stay fixed. No mail or pickup detection.",
)
