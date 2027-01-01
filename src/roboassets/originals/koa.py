"""Koa. Wheel truing exercise with a known lateral error in the rim."""

from math import cos, pi, sin

import numpy as np

from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..surfaces import housing, revolved
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def ends(i):
    a = (i + 0.5) * pi / 14
    side = 1 if i % 2 else -1
    h = a + (0.28 if i % 4 < 2 else -0.28)
    return np.array((31 * cos(h), side * 29, 31 * sin(h))), np.array(
        (281 * cos(a), 2.81 * cos(a), 281 * sin(a))
    )


def shells(asset):
    meshes = {}
    for p in asset.parts:
        if p.name == "rim":
            s = p.size[0] / 600
            path = [
                (300, -7),
                (300, 7),
                (298, 9),
                (288, 9),
                (283, 6),
                (280, 3),
                (280, -3),
                (283, -6),
                (288, -9),
                (298, -9),
                (300, -7),
            ]
            v, f, n = revolved(tuple((r * s, h * s) for r, h in path), 144)
            mat = np.array([[1, 0.01, 0], [0, 0, -1], [0, 1, 0]])
            v = v @ mat
            n = n @ np.linalg.inv(mat.T)
            n /= np.linalg.norm(n, axis=1)[:, None]
            meshes[p.name] = (v, f, n, p.finish)
        if p.name.startswith("spoke_"):
            h, r = ends(int(p.name.split("_")[1]))
            axis = r - h
            axis /= np.linalg.norm(axis)
            u = np.cross([0, 1, 0], axis)
            u /= np.linalg.norm(u)
            rot = np.array([u, np.cross(axis, u), axis])
            s = p.size[0] / (abs(r[0] - h[0]) + 3)
            m = housing("box", (3 * s, 3 * s, np.linalg.norm(r - h) * s), "z", 0.42 * s)
            meshes[p.name] = (m.vertices @ rot, m.faces, m.vertex_normals @ rot, p.finish)
    return meshes


def build():
    d = Drawing()
    b = d.block
    iron = Finish((55, 64, 71), 0.46, 0.62, "brushed")
    silver = Finish((162, 168, 171), 0.27, 0.79, "brushed")
    blue = Finish((35, 106, 144), 0.3, 0.24)
    red = Finish((214, 80, 34), 0.33)
    b("base", iron, (-58, 0, 21), (407, 296, 26), 12, solid=True)
    for j, s in enumerate((-1, 1)):
        b(f"runner_{j}", RUBBER, (-58, 116 * s, 5), (389, 47, 10), 4.8, solid=True)
        b(f"tower_{j}", blue, (0, s * 108, 191), (55, 36, 322), 14, solid=True)
        b(f"foot_{j}", blue, (0, s * 108, 55), (106, 73, 58), 15, solid=True)
        b(f"bearing_{j}", iron, (0, s * 108, 350), (76, 48, 76), 11, axis="y", solid=True)
        b(f"cap_{j}", NICKEL, (0, s * 133, 350), (48, 14, 48), 4, axis="y")
        b(f"plug_{j}", BLACK, (0, s * 141, 350), (25, 5, 25), 2, axis="y")
        b(f"strip_{j}", iron, (0, s * 126, 208), (19, 4, 193), 1.9)
        b(f"axle_{j}", NICKEL, (0, s * 62, 350), (19, 56, 19), 3, axis="y", link="wheel")
        b(f"flange_{j}", silver, (0, s * 29, 350), (73, 7, 73), 2, axis="y", link="wheel", grams=65)
        b(f"pedestal_{j}", blue, (-174, s * 71, 75), (43, 41, 101), 11, solid=True)
        b(f"ring_{j}", iron, (-174, s * 71, 118), (46, 55, 46), 6, axis="y")
    b("hub", iron, (0, 0, 350), (37, 77, 37), 6, axis="y", link="wheel", grams=116)
    b("rim", silver, (0, 0, 350), (600, 24, 600), link="wheel")
    for j in range(28):
        h, r = ends(j)
        b(f"spoke_{j}", NICKEL, (h + r) / 2 + [0, 0, 350], abs(r - h) + 3, link="wheel")
        b(f"nipple_{j}", BRASS, r * 0.99 + [0, 0, 350], (3.8,), link="wheel")
    for j in range(72):
        a = j * pi / 36
        x, z = 290 * cos(a), 350 + 290 * sin(a)
        d.parts.append(
            Part(
                f"edge_{j}",
                metres((x, x * 0.01, z)),
                (0.014, 0.012, 0.014),
                silver,
                "wheel",
                0.006,
                visible=False,
            )
        )
    b("valve", BRASS, (0, 0, 613), (4, 46), 1, link="wheel", grams=7)
    b("marker", red, (0, 0, 617), (16, 15, 24), 4, link="wheel", grams=6)
    b("cap", BLACK, (0, 0, 591), (10, 11, 9), 2, link="wheel")
    joints = [
        Joint(
            "wheel", (0, 1, 0), 2 * pi, (0, 0, 0.617), (0, 0, 0.35), damping=0.012, resistance=0.015
        )
    ]
    sites = [Site("spin", "rim", ("turn",))]
    for key, s in (("near", -1), ("far", 1)):
        b(key + "_stem", NICKEL, (-174, s * 79, 118), (10, 62, 10), 2, axis="y", link=key)
        b(key + "_tip", red, (-174, s * 37, 118), (8, 22, 8), 2, axis="y", link=key, grams=8)
        b(
            key + "_wheel",
            BLACK,
            (-174, s * 128, 118),
            (37, 18, 37),
            6,
            axis="y",
            link=key,
            grams=27,
        )
        b(key + "_end", red, (-174, s * 137, 118), (19, 4, 19), 1.94, axis="y", link=key)
        b(
            key + "_thread",
            BRASS,
            (-174, s * 113, 118),
            (15, 17, 15),
            2,
            axis="y",
            link=key,
            grams=12,
        )
        joints.append(
            Joint(key, (0, -s, 0), 0.013, (-0.174, s * 0.130, 0.118), damping=1.8, resistance=1.7)
        )
        sites.append(Site(key, key + "_wheel", ("slide",)))
    b("badge", BLACK, (0, -130, 237), (38, 7, 26), 3.4)
    b("plaque", BLACK, (-74, -148, 21), (112, 7, 21), 3.4)
    return Asset(
        "koa_wheel_stand",
        d.parts,
        joints,
        sites=sites,
        markings=[
            Marking("name", "plaque", "KOA", style="key"),
            Marking("origin", "badge", "28", style="key"),
        ],
    )


design = Original(
    "koa_wheel_stand",
    build,
    family="workshop_tools",
    environment="workshop",
    interactions=("spin", "align", "measure", "slide", "turn"),
    materials=("steel", "brass", "rubber"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    shells=shells,
    coated_parts=("tower_0", "tower_1", "base"),
    notes="Koa truing stand. Turn a captive 28-spoke wheel past two independent probes. Studio gives the nominal front and back clearance at their centers, including a deliberate lateral offset. Native rim contacts are segmented. Probes are linear slides. No spoke tension or deformation.",
)
