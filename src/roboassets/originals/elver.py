"""Elver. Bench extractor with a cross-flow drum and lift-out filter cassette."""

from math import cos, pi, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..surfaces import housing
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres

COUNT = 18


def angle(i):
    return 2 * pi * i / COUNT


def shells(asset):
    meshes = {}
    for p in asset.parts:
        if not p.name.startswith("scoop_"):
            continue
        a = angle(int(p.name.split("_")[1])) + 0.54
        mat = np.array([[1, 0, 0], [0, cos(a), sin(a)], [0, -sin(a), cos(a)]])
        m = housing("box", p.size, None, p.bevel)
        meshes[p.name] = (m.vertices @ mat, m.faces, m.vertex_normals @ mat, p.finish)
    return meshes


def build():
    d = Drawing()
    b = d.block
    zinc = Finish((61, 72, 79), 0.32, 0.52, "brushed")
    frost = Finish((186, 195, 184), 0.31, 0.26)
    gold = Finish((228, 162, 42), 0.28)
    paper = Finish((150, 144, 126), 0.84)
    for i, x in enumerate((-120, 120)):
        b(f"runner_{i}", RUBBER, (x, 8, 4), (27, 163, 8), 3.94, solid=True)
    b("pan", zinc, (0, 9, 16), (328, 159, 17), 8.32, solid=True)
    b("lip", BLACK, (0, -70, 24), (315, 14, 11), 5.34, solid=True)
    b("lid", frost, (0, -10, 147), (328, 121, 17), 8.32, solid=True)
    for j, x in enumerate((-149, 111)):
        w = 30 if j == 0 else 106
        b(f"case_{j}", frost, (x, -8, 82), (w, 123, 149), 13, solid=True)
        b(f"rail_{j}", zinc, (x, 68, 80), (w, 39, 137), 10, solid=True)
        for k in range(3):
            b(f"vent_{j}_{k}", BLACK, (x, 68, 148), (w - 16, 3, 2), 0.97)
    for j in range(4):
        x = -128 + j * 60
        b(f"disc_{j}", zinc, (x, -6, 81), (6, 100, 100), 2.65, axis="x", link="drum")
    b("arbor", NICKEL, (-38, -6, 81), (201, 15, 15), 2, axis="x", link="drum")
    b("hub", BLACK, (-38, -6, 81), (185, 26, 26), 4, axis="x", link="drum", grams=220)
    for j in range(COUNT):
        a = angle(j)
        y, z = -6 + 42 * cos(a), 81 + 42 * sin(a)
        b(f"scoop_{j}", gold if j == 12 else NICKEL, (-38, y, z), (181, 15, 3), 1.44, link="drum")
        for k, h in enumerate((-4, 4)):
            y1 = y + h * cos(a + 0.54)
            z1 = z + h * sin(a + 0.54)
            d.parts.append(
                Part(
                    f"blade_{j}_{k}",
                    metres((-38, y1, z1)),
                    (0.179, 0.003, 0.003),
                    zinc,
                    "drum",
                    0.004,
                    visible=False,
                )
            )
    for j in range(8):
        b(f"bar_{j}", BLACK, (-38, -64, 34 + 14 * j), (198, 5, 5), 2, axis="x", solid=True)
    for j in range(6):
        b(f"guard_{j}", BLACK, (-114 + 30 * j, -68, 81), (4, 4, 119), 1.84, axis="z", solid=True)
    b("bottom", zinc, (-38, 65, 32), (188, 21, 12), 5, link="filter", grams=38)
    b("core", paper, (-38, 65, 90), (170, 13, 107), 3, link="filter", grams=98)
    for j in range(27):
        b(f"pleat_{j}", paper, (-116 + j * 6, 72, 90), (5, 10, 106), 2.45, link="filter")
    for j, x in enumerate((-126, 50)):
        b(f"side_{j}", zinc, (x, 65, 90), (12, 23, 131), 5, link="filter", grams=26)
        b(f"mount_{j}", gold, (x * 0.5 - 19, 65, 168), (14, 16, 30), 6, link="filter", grams=12)
    b("top", zinc, (-38, 65, 152), (188, 24, 14), 6, link="filter", grams=47)
    b("lift", gold, (-38, 65, 181), (101, 17, 15), 7, link="filter", grams=32)
    b("panel", zinc, (110, -68, 81), (89, 12, 121), 5.97)
    b("label", BLACK, (110, -74, 128), (72, 4, 17), 1.93)
    b("screen", BLACK, (110, -74, 100), (73, 4, 26), 1.92)
    b("light", gold, (110, -74, 78), (42, 4, 6), 1.91)
    marks = [
        Marking("name", "label", "ELVER", style="key"),
        Marking("read", "screen", "OFF", style="display"),
    ]
    joints = [
        Joint("filter", (0, 0, 1), 0.096, (-0.038, 0.065, 0.181), damping=2.2, resistance=3.2),
        Joint(
            "drum",
            (1, 0, 0),
            2 * pi,
            (-0.038, -0.006, 0.09),
            (-0.038, -0.006, 0.081),
            damping=0.007,
            resistance=0.009,
        ),
    ]
    sites = [Site("change", "lift", ("lift", "lower")), Site("turn", "hub", ("turn",))]
    for x, key, title, mat in ((90, "run", "RUN", gold), (130, "rate", "SPD", frost)):
        b(key + "_seat", BLACK, (x, -75, 51), (39, 7, 35), 3.4)
        b(key + "_button", mat, (x, -82, 51), (32, 12, 27), 5.92, link=key, grams=18)
        marks.append(
            Marking(key + "_mark", key + "_button", title, "front", (0.85, 0.58), style="key")
        )
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.003,
                metres((x, -87, 51)),
                spring=Spring(480, rest=-0.001),
                damping=0.71,
                resistance=0.07,
            )
        )
        sites.append(Site(key, key + "_button", ("press",), (0, -1, 0)))
    return Asset("elver_bench_extractor", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "elver_bench_extractor",
    build,
    family="electronics",
    environment="workshop",
    interactions=("start", "stop", "lift", "turn", "lower", "press"),
    materials=("steel", "polymer", "paper"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    shells=shells,
    coated_parts=("lid", "case_0", "case_1"),
    notes="Elver bench extractor. Start or stop a cross-flow drum at three illustrative speeds. Lift the rear filter to shut off motion. Reseat to enable start. Native joints are independent. Contacts approximate the vanes. No particle capture, airflow or protection rating.",
)
