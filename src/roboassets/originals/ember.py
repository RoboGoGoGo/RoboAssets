"""Ember. Split-core clamp instrument with a movable left jaw."""

from math import cos, pi, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    result = {}
    for name, side in (("moving", -1), ("fixed_core", 1)):
        p = next(v for v in asset.parts if v.name == name)
        scale = p.size[1] / 70
        # Sweep a 14 by 24 mm rounded section. Flat ends close across a narrow gap.
        section = []
        for i, (u, z) in enumerate(((4, 9), (-4, 9), (-4, -9), (4, -9))):
            for a in np.linspace(i * pi / 2, (i + 1) * pi / 2, 6):
                section.append((28 + u + 3 * cos(a), z + 3 * sin(a), cos(a), sin(a)))
        vertices, normals, triangles = [], [], []
        steps = 72
        width = len(section)
        for j in range(steps + 1):
            a = (j / steps - 0.5) * pi + (pi if side < 0 else 0)
            for k, (r, z, u, v) in enumerate(section):
                vertices.append((r * cos(a) - side * 17.5, r * sin(a), z))
                normals.append((u * cos(a), u * sin(a), v))
                if j:
                    x = (j - 1) * width + k
                    y = (j - 1) * width + (k + 1) % width
                    triangles.extend([(x, x + width, y), (y, x + width, y + width)])
        for j, s in ((0, -1), (steps, 1)):
            start = len(vertices)
            c = j * width
            vertices.extend(vertices[c : c + width])
            normals.extend([(-side, 0, 0)] * width)
            for k in range(1, width - 1):
                tri = (start, start + k, start + k + 1)
                triangles.append(tri if s < 0 else tri[::-1])
        result[name] = (
            np.array(vertices) * scale,
            np.array(triangles),
            np.array(normals),
            p.finish,
        )
    return result


def build():
    d = Drawing()
    b = d.block
    blue = Finish((46, 68, 81), 0.32)
    orange = Finish((224, 92, 31), 0.35)
    slate = Finish((66, 79, 86), 0.39, 0.19)
    lcd = Finish((163, 180, 157), 0.48)
    b("back", RUBBER, (0, -40, 4), (63, 132, 8), 3.96, solid=True)
    b("case", blue, (0, -41, 17), (66, 134, 27), 12, solid=True)
    b("fascia", slate, (0, -41, 29), (55, 117, 6), 2.96, solid=True)
    for i, s in enumerate((-1, 1)):
        b(f"grip_{i}", RUBBER, (s * 31, -55, 16), (6, 67, 21), 2.93)
        for j in range(9):
            b(f"grip_{i}_{j}", BLACK, (s * 33, -79 + j * 6, 16), (4, 3, 16), 1.45)
    b("bridge", blue, (0, 27, 14), (53, 24, 27), 9)
    b("boss", slate, (-12, 32, 15), (11, 30), 3)
    b("axle", NICKEL, (-12, 32, 30), (6, 2), 0.96)
    b("slot", BLACK, (-12, 32, 31), (8, 1, 1), 0.43)
    for i, s in enumerate((-1, 1)):
        key = "gate" if i == 0 else "fixed"
        b("moving" if i == 0 else "fixed_core", orange, (17.95 * s, 70, 15), (35, 70, 24), link=key)
        for j in range(16):
            a = (j + 0.5) * pi / 16
            x, y = s * (0.45 + 28 * sin(a)), 70 - 28 * cos(a)
            d.parts.append(
                Part(
                    f"core_{i}_{j}",
                    metres((x, y, 15)),
                    (0.0055, 0.0055, 0.022),
                    orange,
                    key,
                    0.002 if i == 0 else 0,
                    visible=False,
                )
            )
        b(f"pole_{i}", slate, (s * 2.7, 98, 15), (4.8, 13, 23), 1.6, link=key)
    b("tab", orange, (-32, 53, 15), (22, 14, 23), 6, link="gate", grams=14)
    b("trigger", BLACK, (-43, 52, 15), (6, 22, 26), 2.94, link="gate", grams=6)
    for j in range(4):
        b(f"tread_{j}", RUBBER, (-46, 46 + 4 * j, 15), (2, 2, 20), 0.92, link="gate")
    b("rim", BLACK, (0, -78, 32), (52, 36, 6), 2.95)
    b("lcd", lcd, (0, -78, 35), (47, 24, 1.5), 0.69)
    b("badge", BLACK, (0, -14, 32), (36, 11, 1), 0.45)
    marks = [
        Marking("digits", "lcd", "OFF", "top", style="display"),
        Marking("brand", "badge", "EMBER", "top", style="key"),
    ]
    b("selector", BLACK, (0, -39, 33), (17, 2), 0.96)
    b("rotor", slate, (0, -39, 38), (12, 7), 2, link="dial", grams=21)
    b("lever", BLACK, (0, -39, 43), (8, 23, 8), 3.8, link="dial", grams=4)
    b("pointer", orange, (0, -32, 46.7), (3, 6, 1.4), 0.65, link="dial")
    for j, (x, y, title) in enumerate(((0, -23, "OFF"), (20, -39, "A"), (0, -55, "Hz"))):
        b(f"setting_{j}", BLACK, (x, y, 34), (10 if j == 1 else 16, 6, 1), 0.47)
        marks.append(Marking(f"key_{j}", f"setting_{j}", title, "top", style="key"))
    b("rim_key", BLACK, (0, 5, 31), (34, 18, 2), 0.93)
    b("hold_key", orange, (0, 5, 35), (29, 14, 5), 2.36, link="hold", grams=7)
    marks.append(Marking("hold_text", "hold_key", "HOLD", "top", style="key"))
    return Asset(
        "ember_clamp_meter",
        d.parts,
        [
            Joint(
                "gate",
                (0, 0, 1),
                0.46,
                (-0.043, 0.052, 0.015),
                (-0.012, 0.032, 0.015),
                spring=Spring(0.54),
                damping=0.018,
                resistance=0.002,
            ),
            Joint(
                "dial",
                (0, 0, -1),
                pi,
                (0, -0.031, 0.043),
                (0, -0.039, 0.039),
                damping=0.015,
                resistance=0.01,
            ),
            Joint(
                "hold",
                (0, 0, -1),
                0.0012,
                (0, 0.005, 0.037),
                spring=Spring(480, rest=-0.0005),
                damping=0.4,
                resistance=0.06,
            ),
        ],
        sites=[
            Site("open", "trigger", ("turn", "release")),
            Site("select", "lever", ("turn",)),
            Site("freeze", "hold_key", ("press",)),
        ],
        markings=marks,
    )


design = Original(
    "ember_clamp_meter",
    build,
    family="electronics",
    environment="workshop",
    interactions=("open", "close", "measure", "hold", "press", "release", "turn"),
    materials=("rubber", "polymer", "steel"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    shells=shells,
    coated_parts=("case", "fixed_core", "moving"),
    notes="Ember clamp meter. Open the sprung jaw, set current or frequency and close to display a practice reading. Hold latches a reading until released or the dial moves. Segmented core contacts. No real circuit, cable or calibration.",
)
