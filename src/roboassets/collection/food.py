"""Shaped groceries with uneven skins, stems, baking marks and layered surfaces."""

from math import cos, sin

import numpy as np

from .forms import _join, _strip
from .parts import orbit


def _bagel():
    b = np.arange(36) * np.pi / 18
    rings = []
    for a in np.arange(96) * np.pi / 48:
        w = 22 + 1.65 * sin(3 * a) + 0.61 * sin(7 * a)
        r = 34 + 1.7 * cos(4 * a) + w * np.cos(b)
        z = w * np.sin(b) + 0.6 * np.sin(11 * a + b)
        rings.append(np.c_[r * cos(a), r * sin(a), np.maximum(z, 0.19 * z - 13)])
    return _join([_strip(np.asarray(rings + [rings[0]])[:, ::-1])])


def _roll():
    rings = []
    for a in np.linspace(0, 6.4 * np.pi, 180):
        r = 6 + a * 2.51
        h = 44 + 1.6 * sin(2 * a) - 0.28 * a
        rings.append(
            [
                ((r + w) * cos(a), (r + w) * sin(a), z)
                for w, z in [
                    (-7, 2),
                    (-8, 6),
                    (-8, h - 3),
                    (-6, h + 2),
                    (0, h + 4),
                    (6, h + 2),
                    (8, h - 3),
                    (8, 6),
                    (6, 1),
                    (1, 0),
                ]
            ]
        )
    return _strip(rings, ends=True)


def _bract(x, y, z, length, width):
    dx, dy = np.array([x, y]) / np.hypot(x, y)
    rings = []
    for q in np.linspace(0, 1, 12):
        w = width * (1 - 0.98 * q**1.65)
        d = -8 + q * 18 + q**5 * 6
        rings.append(
            [
                (
                    x + dx * (d + t - 3 * u * u) - dy * w * u,
                    y + dy * (d + t - 3 * u * u) + dx * w * u,
                    z + length * q,
                )
                for t in (1, -1)
                for u in np.linspace(-t, t, 9)
            ]
        )
    return _strip(rings, ends=True)


def build(m, key):
    leaf = "leaf"

    def stem(z, h, r):
        m.tube("bark", [r, r * 0.64, r * 0.55], (0, 0, z), (3, 0, z + 0.6 * h), (1, 2, z + h))

    def leaves(z, reach, width, length, count, phase):
        from .forms import blade

        for j, (x, y) in enumerate(orbit(count, reach, phase)):
            mat = ("437634", "597735", "718943")[j % 3]
            args = (x, y, width, length * (1 + 0.11 * sin(j * 7)))
            vertices, _ = blade(*args)
            center = 0.5 * (vertices.min(axis=0) + vertices.max(axis=0))
            m.add(mat, center + [0, 0, z], np.ptp(vertices, axis=0), "blade", *args)

    if key == "banana":
        m.mass = 172
        m.add("yellow", (0, 0, 30), (209, 47, 92), "produce", key)
    elif key == "pineapple":
        m.mass = 1410
        m.add("rind", (0, 0, 82), (125, 125, 164), "produce", key)
        for j in range(4):
            leaves(145, 61 - 16 * j, 17 - 2 * j, 52 + 22 * j, 9 - j, j * 0.47)
    elif key == "mango":
        m.mass = 348
        m.add("yellow", (0, 0, 0), (89, 76, 128), "produce", key)
        m.oval("bark", 4, 4, 63, 11, 10, 6)
    elif key == "coconut":
        m.mass = 749
        m.add("bark", (0, 0, 0), (122, 119, 141), "produce", key)
        for x, y in orbit(3, 14):
            m.oval("38211b", x, y, 69, 11, 12, 4)
            m.loop("bark", x, y, 69, 12, 13, 1.2)
    elif key == "dragon_fruit":
        m.mass = 360
        m.add("ca2862", (0, 0, 0), (91, 86, 121), "produce", key)
        for j, (z, r) in enumerate([(-48, 31), (-31, 39), (-12, 43), (11, 41), (32, 31), (47, 18)]):
            for i, (x, y) in enumerate(orbit(7, r, j * 0.47)):
                length = 30 + 4 * sin(i * 8) + j
                m.sculpt("de305f", _bract, x, y, z, length, 15 - j)
                m.tube(
                    "rind",
                    [2.1, 0.4],
                    (x * (1 + 11 / r), y * (1 + 11 / r), z + 0.93 * length),
                    (x * (1 + 19 / r), y * (1 + 19 / r), z + length + 6),
                )
    elif key in ("broccoli", "cauliflower"):
        green = key == "broccoli"
        m.mass = 316 if green else 780
        mat = "green" if green else "flesh"
        base = 0 if green else -18
        m.turn(
            "8caa58", 0, 0, base, [(0, 0), (20, 0), (21, 1), (18, 22), (17, 35), (12, 67), (0, 72)]
        )
        m.cylinder("c1d687", 0, 0, base, 17, 1)
        for j, (radius, z, count) in enumerate([(49, 85, 9), (28, 109, 6), (3, 119, 1)]):
            for i, (x, y) in enumerate(orbit(count, radius, j * 0.61)):
                z0 = z + 5 * sin(i * 8.1 + j)
                m.tube(
                    "8caa58",
                    [10, 8, 6],
                    (0, 0, base + 25 + j * 10),
                    (0.63 * x, 0.63 * y, z0 - 33),
                    (x, y, z0),
                )
                width = 47 + 6 * cos(3 * i + j)
                m.add(mat, (x, y, z0), (width, 48, 46 + 5 * sin(i * 4)), "produce", key)
        if not green:
            leaves(14, 83, 31, 94, 9, 0.17)
    elif key in ("carrot", "cucumber", "sweet_potato"):
        size, mat, m.mass = {
            "carrot": ((195, 42, 38), "orange", 95),
            "cucumber": ((286, 51, 45), "green", 314),
            "sweet_potato": ((174, 82, 78), "tuber", 328),
        }[key]
        m.add(mat, (0, 0, 0), size, "produce", key)
        if key == "carrot":
            m.oval("rind", 97, -3, 0, 5, 13, 12)
            for i in range(5):
                m.tube(leaf, [2, 0.8], (97, -3, 0), (103 + i * 2, -9 + 3 * i, 4))
        elif key == "cucumber":
            m.oval("rind", 143, -9, 0, 6, 9, 8)
    elif key == "bell_pepper":
        m.mass = 176
        m.add("redskin", (0, 0, 0), (84, 86, 93), "produce", key)
        m.tube(leaf, [12, 9, 6, 5, 4], (0, 0, 36), (0, 0, 41), (1, 0, 49), (5, 0, 56), (11, 0, 63))
    elif key == "sweet_corn":
        m.mass = 240
        m.add("yellow", (0, 0, 92), (49, 49, 184), "produce", key)
        m.cylinder("rind", 0, 0, -6, 12, 17)
        m.cylinder("flesh", 0, 0, -14.5, 9, 1)
    elif key == "potato":
        m.mass = 285
        m.add("tuber", (0, 0, 0), (114, 78, 69), "produce", key)
    elif key == "pumpkin":
        m.mass = 2850
        m.add("orange", (0, 0, 0), (208, 208, 162), "produce", key)
        stem(64, 56, 17)
    elif key == "ginger":
        m.mass = 96
        m.tube(
            "tuber",
            [9, 18, 15, 19, 9],
            (-60, 0, 0),
            (-38, -4, 0),
            (-12, 7, 2),
            (21, 6, 1),
            (59, -6, 0),
        )
        for x, a in [(-35, 1), (-6, -1), (33, 1)]:
            m.tube("tuber", [13, 11, 8], (x, 0, 0), (x + 3, 25 * a, 2), (x + 14, 38 * a, 6))
            m.oval("tuber", x + 4, 24 * a, 2, 25, 24, 22, 5, 0.04)
            m.oval("flesh", x + 14, 39 * a, 6, 10, 9, 10)
            m.oval("tuber", x - 4, 20 * a, 11, 11, 12, 10)
            for i in range(3):
                m.loop("a57647", x + 1, 12 * a + i * 3 * a, 1, 23.5, 22, 0.52, "y")
        for x in (-59, 58):
            m.cylinder("flesh", x, 0 if x < 0 else -6, 0, 8, 3, "x")
    elif key == "croissant":
        m.mass = 78
        m.add("pastry", (0, 0, 0), (176, 107, 54), "produce", key)
    elif key == "baguette":
        m.mass = 320
        m.add("bread", (0, 0, 0), (530, 78, 77), "produce", key)
    elif key == "bagel":
        m.mass = 115
        m.sculpt("bread", _bagel)
        for j in range(58):
            a = j * 2.4
            w = 22 + 1.65 * sin(3 * a) + 0.61 * sin(7 * a)
            b = 1.56 + 0.69 * sin(14 * j)
            r = 34 + 1.7 * cos(4 * a) + w * cos(b)
            z = w * sin(b) + 0.6 * sin(11 * a + b)
            dx, dy = 1.96 * cos(j), 1.96 * sin(j)
            x, y = r * cos(a), r * sin(a)
            m.tube(
                "flesh",
                [0.28, 1, 0.32],
                (x - dx, y - dy, z),
                (x, y, z + 0.38),
                (x + dx, y + dy, z),
                sides=7,
            )
    elif key == "pretzel":
        m.mass = 133
        path = [
            (-49, 22, 6),
            (-39, 3, 7),
            (5, -15, 9),
            (36, -47, 1),
            (62, -42, 0),
            (77, -18, 0),
            (70, 9, 0),
            (49, 26, 0),
            (0, 44, 0),
            (-49, 26, 0),
            (-70, 9, 0),
            (-77, -18, 0),
            (-62, -42, 0),
            (-36, -47, 0),
            (-8, -24, -4),
            (12, -5, -6),
            (48, 22, 6),
        ]
        for _ in range(2):
            path = [
                tuple(x * f + y * (1 - f) for x, y in zip(a, b, strict=True))
                for a, b in zip(path, path[1:], strict=False)
                for f in (0.75, 0.25)
            ]
        widths = [
            12 + 1.25 * sin(i * 0.27) - 2 * np.exp(-((x / 24) ** 2))
            for i, (x, y, z) in enumerate(path)
        ]
        m.tube("crust", widths, *path, sides=24)
        for j, (x, y, z) in enumerate(path):
            if j % 3 != 1:
                m.cylinder(
                    "white",
                    x + 5 * sin(j),
                    y + 5 * cos(j * 5),
                    z + widths[j] - 1,
                    1.2 + 0.52 * sin(j * 14),
                    2,
                    sides=5,
                )
    elif key == "cinnamon_roll":
        m.mass = 212
        m.sculpt("pastry", _roll)
        for w, z, mat, r in [(7, 43, "crust", 1.3), (-2, 48, "flesh", 2.1)]:
            m.tube(
                mat,
                [r * (1 + 0.25 * sin(i * 0.38)) for i in range(160)],
                *[
                    (
                        (6 + a * 2.51 + w) * cos(a),
                        (6 + a * 2.51 + w) * sin(a),
                        z + 1.6 * sin(2 * a) - 0.28 * a,
                    )
                    for a in np.linspace(0, 6.4 * np.pi, 160)
                ],
            )
    elif key == "cheese_wedge":
        m.mass = 228
        m.add("flesh", (0, 0, 0), (132, 78, 38), "wedge")
        for sign in (-1, 1):
            m.add("f4ebce", (0, 0, sign * 19), (132, 78, 2), "wedge")
        arc = np.linspace(-0.3, 0.3, 25)
        m.plate(
            "f4ebce",
            [
                (r * cos(a) - 66, r * sin(a))
                for r in (133, 130)
                for a in (arc if r == 133 else arc[::-1])
            ],
            0,
            39,
            edge=0.34,
        )
    elif key == "butter_stick":
        m.mass = 113
        for i in range(8):
            m.box("f5df86", (i - 3.5) * 15.375, 0, 0, 15.375, 34, 33, 0.77)
        m.plate(
            "f5eedf",
            [(-76, -26), (68, -27), (74, -14), (73, 21), (-67, 27), (-75, 19)],
            -16.6,
            0.42,
        )
        for x in range(-46, 50, 15):
            m.box("b25c46", x, -22, -16.35, 0.55, 7, 0.1)
    elif key == "beef_steak":
        m.mass = 347
        m.add("meat", (0, 0, 0), (175, 113, 34), "produce", key)
    elif key == "whole_chicken":
        m.mass = 1580
        m.oval("poultry", 0, 3, 0, 158, 204, 151, 2, 0.075)
        m.oval("955344", 0, -93, -7, 67, 25, 49)
        m.loop("poultry", 0, -96, -7, 68, 50, 7, "y")
        for a in (-1, 1):
            m.oval("poultry", 70 * a, -36, 0, 83, 109, 87)
            m.tube(
                "poultry",
                [28, 31, 30, 22, 15, 13, 14],
                *[
                    (a * x, y, z)
                    for x, y, z in [
                        (72, -44, 3),
                        (70, -65, 5),
                        (62, -84, 10),
                        (49, -108, 18),
                        (35, -126, 26),
                        (29, -138, 29),
                        (27, -142, 30),
                    ]
                ],
                sides=28,
            )
            m.oval("flesh", 26 * a, -141, 30, 31, 23, 29)
            m.oval("poultry", 72 * a, 42, -15, 41, 99, 56)
            m.hose("poultry", 12, (74 * a, 70, -20), (97 * a, 60, -3), (84 * a, 11, 6))
    elif key == "whole_fish":
        m.mass = 534
        m.add("fish", (-7, 0, 0), (264, 109, 51), "produce", key)
        m.plate(
            "fish",
            [(88, 0), (121, 23), (163, 44), (145, 6), (145, -6), (158, -40), (117, -20)],
            0,
            5,
            edge=1.1,
        )
        m.plate("fish", [(-55, 34), (-22, 77), (6, 62), (57, 43), (72, 28), (49, 20)], 0, 3)
        m.plate("fish", [(14, -26), (41, -62), (47, -53), (76, -32), (80, -16)], 0, 3)
        m.plate("fish", [(-48, -20), (-17, -68), (-12, -53), (-5, -23)], 0, 3)
        for a in (-1, 1):
            m.oval("gold", -108, 11, a * 19, 16, 16, 7)
            m.oval("screen", -108, 11, a * 22, 10, 10, 4)
            m.hose(
                "fish",
                1.5,
                (-77, 36, 14 * a),
                (-65, 16, 26 * a),
                (-66, -16, 25 * a),
                (-82, -42, 11 * a),
            )
            m.plate("fish", [(-67, 2), (-48, 4), (-11, -15), (-39, -16)], 24 * a, 2)
        m.hose(
            "screen",
            1.2,
            (-117, -12, 15),
            (-136, -7, 7),
            (-140, -6, 0),
            (-136, -7, -7),
            (-117, -12, -15),
        )
