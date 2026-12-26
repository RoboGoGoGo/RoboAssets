"""Gull, a suspended spring balance with a digital indicator."""

from dataclasses import replace
from math import cos, pi, sin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import NICKEL, RUBBER, Drawing, Original, metres


def bend(size, side):
    """Semicircular rod with closed ends, in the local frame of its envelope."""
    import numpy as np

    width, depth, height = size
    r = depth / 2
    radius = width / 2 - r
    n = 32
    angle = np.linspace(0, pi, 49)[:, None]
    phi = np.arange(n) * 2 * pi / n
    c, s = np.cos(angle), np.sin(angle)
    nx = np.cos(phi) * c
    ny = np.broadcast_to(np.sin(phi), nx.shape)
    nz = side * np.cos(phi) * s
    normals = np.stack((nx, ny, nz), axis=-1).reshape(-1, 3)
    chain = np.column_stack(
        (radius * c[:, 0], np.zeros(len(c)), side * (radius * s[:, 0] - height / 2))
    )
    vertices = np.repeat(chain, n, axis=0) + r * normals
    i = np.arange(n * (len(angle) - 1))
    j = i + 1 - (i % n == n - 1) * n
    faces = np.vstack((np.column_stack((i, j, i + n)), np.column_stack((j, j + n, i + n))))
    # Independent end vertices keep the caps flat.
    for start in (0, len(vertices) - n):
        base = len(vertices)
        idx = base + np.arange(n)
        vertices = np.vstack(
            (vertices, vertices[start : start + n], vertices[start : start + n].mean(axis=0))
        )
        normals = np.vstack((normals, np.tile([0, 0, -side], (n + 1, 1))))
        caps = np.column_stack((idx, np.roll(idx, -1), np.full(n, base + n)))
        faces = np.vstack((faces, caps if start else caps[:, ::-1]))
    return vertices, faces if side == 1 else faces[:, ::-1].copy(), normals


def shells(asset):
    return {
        p.name: (*bend(p.size, 1 if p.name == "bail" else -1), p.finish)
        for p in asset.parts
        if p.name in ("bail", "crook") and p.visible
    }


def build():
    d = Drawing()
    b = d.block
    safety = Finish((225, 149, 36), 0.29, 0.14)
    black = Finish((38, 44, 46), 0.38, 0.21)
    steel = Finish((159, 170, 174), 0.26, 0.81, "brushed")
    blue = Finish((24, 106, 133), 0.32)
    b("case", safety, (0, 0, 206), (145, 66, 144), 18, solid=True)
    b("back", black, (0, 32, 206), (121, 8, 116), 3.8)
    b("belt", RUBBER, (0, 6, 206), (146, 5, 137), 2.4)
    b("face", black, (0, -33, 207), (122, 6, 114), 2.85)
    b("window", NICKEL, (0, -36, 228), (107, 2, 50), 0.9)
    b("display", Finish((20, 37, 35), 0.16), (0, -37.5, 228), (101, 2, 44), 0.95)
    b("bead", safety, (0, -36.5, 196), (94, 1.3, 3), 0.6)
    for sign in (-1, 1):
        suffix = "l" if sign < 0 else "r"
        for j, z in enumerate((164, 250)):
            b(f"bolt_{suffix}_{j}", NICKEL, (sign * 55, -36, z), (5, 2, 5), 0.8, axis="y")
        b("ear_" + suffix, black, (sign * 24, 0, 279), (26, 34, 20), 6, solid=True)
        b("leg_" + suffix, steel, (sign * 24, 0, 296), (14, 14, 21), axis="z", solid=True)
        b("pin_" + suffix, NICKEL, (sign * 24, -17, 279), (11, 2.8, 11), 1.3, axis="y")
    b("collar", black, (0, 0, 134), (50, 50, 17), 4, axis="z")
    b("seal", RUBBER, (0, 0, 125), (32, 32, 5), 2, axis="z")
    # The rod slides up into the housing. Empty hook mass is balanced by preload.
    b("shaft", NICKEL, (0, 0, 135), (14, 14, 62), axis="z", link="hook")
    b("nut", steel, (0, 0, 105), (24, 24, 13), 2.5, axis="z", link="hook", grams=30)
    b("neck", steel, (-11, 0, 99), (34, 12, 13), 5.8, link="hook", grams=22)
    b("long_leg", steel, (-22, 0, 81), (12, 12, 34), axis="z", link="hook", grams=31)
    b("tip", steel, (22, 0, 74), (12, 12, 20), axis="z", link="hook", grams=17)
    b("end", safety, (22, 0, 84), (6.1,), link="hook")
    for key, sign, z, r, t in (("bail", 1, 306.5, 24, 7), ("crook", -1, 64, 22, 6)):
        link = "fixed" if sign > 0 else "hook"
        b(key, steel, (0, 0, z + sign * (r + t) / 2), (2 * (r + t), 2 * t, r + t), link=link)
        for k in range(16):
            a = (k + 0.5) * pi / 16
            center = metres((r * cos(a), 0, z + sign * r * sin(a)))
            d.parts.append(
                Part(
                    f"{key}_contact_{k}",
                    center,
                    metres((t,)),
                    steel,
                    link,
                    0 if sign > 0 else 0.06 / 16,
                    visible=False,
                )
            )
    # 24 mm at 5 kg. Counteract the moving hook's 160 g of dead weight.
    stiffness = 5 * 9.81 / 0.024
    joints = [
        Joint(
            "hook",
            (0, 0, -1),
            0.024,
            (0.002, 0, 0.037),
            damping=32,
            resistance=0,
            spring=Spring(stiffness, rest=-0.160 * 9.81 / stiffness),
        )
    ]
    sites = [Site("load", "crook", ("pull", "release"), (0, 0, -1))]
    marks = [Marking("reading", "display", "0.00 kg", "front", (0.95, 0.88), style="display")]
    for i, (name, label, color) in enumerate(
        (
            ("power", "ON", safety),
            ("zero", "TARE", blue),
            ("units", "UNIT", blue),
            ("hold", "HOLD", safety),
        )
    ):
        x = -39 + i * 26
        cap = name + "_pad"
        b(cap, color, (x, -39, 174), (23, 6, 21), 2.8, link=name, grams=6)
        marks.append(Marking("mark_" + name, cap, label, "front", (0.91, 0.55), style="key"))
        sites.append(Site(name, cap, ("press", "release"), (0, -1, 0)))
        joints.append(
            Joint(
                name,
                (0, 1, 0),
                0.002,
                metres((x, -42, 174)),
                damping=0.52,
                resistance=0.015,
                spring=Spring(370, rest=-0.00025),
            )
        )

    # The drawing leaves room for travel under the hook. Catalog coordinates
    # instead start at the bottom of the unloaded crook. Suspend before use.
    def local(point):
        x, y, z = point
        return (x, y, z - 0.036)

    parts = [replace(p, center=local(p.center)) for p in d.parts]
    joints = [replace(j, handle=local(j.handle)) for j in joints]
    return Asset("gull_hanging_scale", parts, joints, markings=marks, sites=sites)


design = Original(
    "gull_hanging_scale",
    build,
    family="electronics",
    environment="workplace",
    interactions=("pull", "press", "weigh", "release"),
    materials=("steel", "rubber", "polymer"),
    mechanisms=("slide",),
    notes="Gull hanging scale. Power, tare, switch units and hold the displayed load. Pull the sprung hook down 24 mm for 5 kg. The upper bail is fixed. Allow at least 24 mm beneath the unloaded hook. Display uses simulated spring travel. No certified measurements.",
    mapped=True,
    shells=shells,
    coated_parts=("case",),
)
