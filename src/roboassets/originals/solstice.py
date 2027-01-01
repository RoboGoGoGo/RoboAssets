"""Solstice. Wall thermostat with a turned annular selector around a fixed display."""

from math import cos, pi, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..surfaces import revolved
from .drawing import BLACK, Drawing, Original, metres


def shells(asset):
    ring = next(p for p in asset.parts if p.name == "ring")
    shape = [
        (42, -7),
        (48, -7),
        (49, -6),
        (50, -4),
        (50, 5),
        (49.5, 6.5),
        (48, 7),
        (43, 7),
        (42, 6),
        (41.6, 4),
        (41.6, -6),
        (42, -7),
    ]
    k = ring.size[0] / 100
    v, f, n = revolved(tuple((r * k, y * k) for r, y in shape), 144)
    mat = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
    return {"ring": (v @ mat, f, n @ mat, ring.finish)}


def build():
    d = Drawing()
    b = d.block
    ivory = Finish((231, 227, 213), 0.32)
    clay = Finish((206, 106, 60), 0.31)
    dark = Finish((48, 57, 66), 0.32)
    blue = Finish((72, 160, 198), 0.33)
    metal = Finish((172, 159, 138), 0.32, 0.68, "brushed")
    b("mount", dark, (0, 10, 59), (85, 9, 101), 4, solid=True)
    b("housing", ivory, (0, 0, 59), (119, 19, 118), 9.3, solid=True)
    b("rim", dark, (0, -9, 59), (104, 4, 104), 1.89, axis="y")
    for i, x in enumerate((-59, 59)):
        for j in range(11):
            b(f"vent_{i}_{j}", dark, (x, 0, 32 + 5.5 * j), (1.4, 6, 2), 0.67)
    b("ring", metal, (0, -18, 59), (100, 14, 100), 3, axis="y", link="dial")
    b("face", BLACK, (0, -17, 59), (82, 17, 82), 6, axis="y")
    for i in range(72):
        angle = i * pi / 36
        b(
            f"flute_{i}",
            metal,
            (49.8 * sin(angle), -18, 59 + 49.8 * cos(angle)),
            (1.58, 8, 1.58),
            0.76,
            axis="y",
            link="dial",
        )
    marks = []
    for i in range(13):
        a = (i - 6) * pi / 8
        tint = blue if i < 3 else clay if i > 9 else ivory
        r = 2.55 if i % 3 == 0 else 1.53
        b(f"dot_{i}", tint, (36 * sin(a), -25.6, 59 + 36 * cos(a)), (r, 0.8, r), 0.37, axis="y")
    b("screen", BLACK, (0, -25, 62), (50, 4, 21), 1.95)
    b("label", BLACK, (0, -25, 81), (35, 2, 9), 0.94)
    b("power", dark, (0, -27, 40), (28, 9, 14), 4.36, link="mode", grams=13)
    b("pilot", clay, (0, -26, 29), (13, 2, 3), 0.95)
    marks = [
        Marking("target", "screen", "21/16", style="display"),
        Marking("brand", "label", "SOLSTICE", style="key"),
        Marking("system", "power", "MODE", size=(0.83, 0.7), style="key"),
    ]
    for i in range(36):
        a = i * pi / 18
        d.parts.append(
            Part(
                f"pad_{i}",
                metres((46 * sin(a), -18, 59 + 46 * cos(a))),
                metres((5.8, 12, 5.8)),
                metal,
                "dial",
                0.002,
                visible=False,
            )
        )
    a = -3 * pi / 4
    x, z = 46 * sin(a), 59 + 46 * cos(a)
    b("index", clay, (x, -25, z), (6, 3, 6), 1.3, link="dial", axis="y", grams=2)
    return Asset(
        "solstice_room_thermostat",
        d.parts,
        [
            Joint(
                "dial",
                (0, 1, 0),
                1.5 * pi,
                metres((x, -26, z)),
                (0, -0.018, 0.059),
                damping=0.002,
                resistance=0.023,
            ),
            Joint(
                "mode",
                (0, 1, 0),
                0.003,
                (0, -0.031, 0.04),
                spring=Spring(391, rest=-0.001),
                resistance=0.13,
                damping=0.82,
            ),
        ],
        markings=marks,
        sites=[Site("adjust", "index", ("turn",)), Site("mode", "power", ("press",))],
    )


design = Original(
    "solstice_room_thermostat",
    build,
    "electronics",
    "home",
    ("adjust", "cool", "heat", "stop", "press", "turn"),
    ("steel", "polymer"),
    ("hinge", "slide"),
    "Solstice room thermostat. Rotate the ring to set a temperature and press Mode for automatic, heating, cooling or off. Studio moves the room reading toward the target at an illustrative rate. The backplate, scale and display are fixed. Segmented ring contacts. No HVAC hardware or air simulation.",
    mapped=True,
    coated_parts=("housing",),
    shells=shells,
)
