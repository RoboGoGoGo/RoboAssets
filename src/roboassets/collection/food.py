"""Shaped groceries with uneven skins, stems, baking marks and layered surfaces."""

from math import cos, sin

import numpy as np

from .parts import orbit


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
        m.oval("bark", 0, 0, 0, 122, 119, 141, 3, 0.065)
        for x, y in orbit(3, 14):
            m.oval("iron", x, y, 66, 10, 10, 6)
    elif key == "dragon_fruit":
        m.mass = 360
        m.oval("ca2862", 0, 0, 0, 91, 86, 121, 6, 0.052)
        for j in range(4):
            for x, y in orbit(6, 42 - j * 2, j * 0.48):
                z = -44 + 26 * j
                m.tube(
                    "ca2862",
                    [6, 10, 1],
                    (0.68 * x, 0.68 * y, z),
                    (x, y, z + 10),
                    (1.18 * x, 1.18 * y, z + 40),
                )
                m.tube("rind", [4, 0.7], (1.1 * x, 1.1 * y, z + 31), (1.2 * x, 1.2 * y, z + 43))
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
            m.oval("flesh", x + 14, 39 * a, 6, 10, 9, 10)
    elif key == "croissant":
        m.mass = 78
        m.add("pastry", (0, 0, 0), (176, 107, 54), "produce", key)
    elif key == "baguette":
        m.mass = 320
        m.add("bread", (0, 0, 0), (530, 78, 77), "produce", key)
    elif key == "bagel":
        m.mass = 115
        m.loop("bread", 0, 0, 0, 70, 70, 22, n=48)
        for j in range(27):
            a = j * 2.4
            r = 35 + sin(14 * j) * 11
            m.oval("flesh", cos(a) * r, sin(a) * r, 21 - (r - 35) ** 2 / 43, 4, 2, 2)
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
        m.tube("crust", 12, *path)
        for x, y, z in path[::3]:
            m.oval("white", x, y, z + 11.5, 3, 4, 3)
    elif key == "cinnamon_roll":
        m.mass = 212
        m.cylinder("pastry", 0, 0, 21, 61, 42)
        for r, mat, z in [(9, "bread", 42), (3, "flesh", 49)]:
            m.tube(
                mat,
                r,
                *(
                    (i * 0.42 * cos(i * 0.155), i * 0.42 * sin(i * 0.155), z - i * 0.03)
                    for i in range(6, 138)
                ),
            )
    elif key == "cheese_wedge":
        m.mass = 228
        m.add("flesh", (0, 0, 0), (132, 78, 38), "wedge")
        m.add("ceramic", (0, 0, 19), (132, 78, 2), "wedge")
    elif key == "butter_stick":
        m.mass = 113
        m.box("efd877", 0, 0, 0, 123, 34, 33, 2)
        for x in range(-45, 56, 15):
            m.box("e7c661", x, 0, 16.4, 0.6, 30, 0.5)
    elif key == "beef_steak":
        m.mass = 347
        m.add("meat", (0, 0, 0), (175, 113, 34), "produce", key)
    elif key == "whole_chicken":
        m.mass = 1580
        m.oval("flesh", 0, 0, 0, 158, 203, 153, 3, 0.025)
        for a in (-1, 1):
            m.oval("flesh", 72 * a, -38, 0, 80, 106, 83)
            m.tube("flesh", [32, 23, 14], (74 * a, -48, 0), (51 * a, -114, 21), (26 * a, -144, 38))
            m.oval("flesh", 72 * a, 42, -15, 37, 99, 55)
    elif key == "whole_fish":
        m.mass = 534
        m.oval("fish", 0, 0, 0, 231, 109, 51, 2, 0.04)
        m.oval("fish", -102, 0, 0, 76, 86, 44)
        for a in (-1, 1):
            m.tube("fish", [9, 14, 3], (90, 0, 0), (129, 18 * a, 0), (162, 38 * a, 1))
            m.oval("gold", -116, 14, a * 19, 16, 16, 7)
            m.oval("screen", -116, 14, a * 22, 10, 10, 4)
        m.tube("fish", [4, 9, 1], (-44, 42, 0), (-8, 62, 0), (71, 42, 0))
