"""Shaped groceries with uneven skins, stems, baking marks and layered surfaces."""

from math import cos, sin

from .parts import orbit


def build(m, key):
    leaf = "leaf"

    def stem(z, h, r):
        m.tube("bark", [r, r * 0.64, r * 0.55], (0, 0, z), (3, 0, z + 0.6 * h), (1, 2, z + h))

    if key == "banana":
        m.mass = 172
        m.tube(
            "yellow",
            [6, 14, 18, 20, 20, 19, 16, 9, 6],
            (-99, 0, 40),
            (-90, 1, 29),
            (-73, 1, 14),
            (-47, 0, 4),
            (-14, 0, 0),
            (21, 0, 6),
            (52, 1, 22),
            (75, 1, 45),
            (93, 1, 69),
            sides=20,
        )
        m.oval("bark", -99, 0, 41, 12, 14, 12)
        m.tube("rind", [7, 5, 6], (83, 0, 55), (92, 1, 68), (98, 3, 79))
        m.oval("bark", 98, 3, 80, 11, 10, 6)
    elif key == "pineapple":
        m.mass = 1410
        m.oval("rind", 0, 0, 82, 112, 112, 163, 7, 0.027)
        for j in range(9):
            z = 20 + 15.5 * j
            radius = 51 * (1 - ((z - 83) / 87) ** 2) ** 0.5
            for x, y in orbit(12, radius, j * 0.26):
                m.oval("b19537", x, y, z, 20, 20, 23, 4, 0.06)
                m.oval("bark", x * (1 + 9.4 / radius), y * (1 + 9.4 / radius), z, 6, 6, 6)
        for j in range(3):
            for x, y in orbit(7, 56 - 18 * j, j):
                m.tube(
                    leaf,
                    [6, 11, 1],
                    (0, 0, 146),
                    (x * 0.53, y * 0.53, 170 + 15 * j),
                    (x, y, 192 + 41 * j),
                )
    elif key == "mango":
        m.mass = 348
        m.oval("yellow", 0, 0, 0, 89, 76, 128, 2, 0.075, 0.28)
        m.oval("bark", 16, 0, 63, 11, 10, 6)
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
        m.tube("rind", [24, 23, 29], (0, 0, 0), (1, 0, 35), (0, 0, 67))
        for x, y in orbit(8, 50):
            m.tube(leaf, [10, 12, 9], (0, 0, 27), (x * 0.7, y * 0.7, 58), (x, y, 86))
            if not green:
                m.tube(
                    leaf,
                    [16, 15, 1],
                    (0.5 * x, 0.5 * y, 34),
                    (x * 1.48, y * 1.48, 58),
                    (x * 1.68, y * 1.68, 107),
                )
        for j, (r, z) in enumerate(((49, 87), (30, 112), (5, 121))):
            for x, y in orbit(9 - 3 * j, r, j):
                mat = "green" if green else "flesh"
                m.oval(mat, x, y, z, 47, 45, 43, 7, 0.13)
                for a, d in orbit(5, 17, j):
                    m.oval(mat, x + a, y + d, z + 12, 21, 21, 24, 4, 0.09)
    elif key in ("carrot", "cucumber", "sweet_potato"):
        r, w, mat, m.mass = {
            "carrot": (19, 188, "orange", 95),
            "cucumber": (22, 271, "green", 314),
            "sweet_potato": (39, 158, "tuber", 328),
        }[key]
        m.tube(
            mat,
            [3, 0.47 * r, 0.7 * r, 0.86 * r, r, 0.94 * r, 0.83 * r, 8]
            if key == "carrot"
            else [5, 0.71 * r, 0.96 * r, r, 0.97 * r, 0.88 * r, 0.7 * r, 7],
            *((i * w / 7, sin(i * 0.63) * 9, 2 * cos(i * 0.8)) for i in range(8)),
            sides=24,
        )
        m.oval("bark", w + 6, -8, 2, 9, 14, 13)
        if key == "carrot":
            for i in range(5):
                m.tube(leaf, [2, 0.8], (w, -8, 0), (w + 9 + 2 * i, -14 + 3 * i, 4))
    elif key == "bell_pepper":
        m.mass = 176
        m.oval("redskin", 0, 0, 0, 83, 85, 93, 4, 0.13)
        for x, y in orbit(4, 21):
            m.oval("redskin", x, y, 3, 42, 44, 92)
        m.tube(leaf, [12, 6, 4], (0, 0, 41), (3, 0, 56), (11, 0, 63))
    elif key == "sweet_corn":
        m.mass = 240
        m.cylinder("flesh", 0, 0, 92, 20, 184)
        for i in range(12):
            x, y = list(orbit(12, 19))[i]
            m.tube("yellow", 4, *((x, y, 5 + j * 6) for j in range(30)), sides=8)
        for j in range(27):
            m.loop("yellow", 0, 0, 4 + j * 6.7, 41, 41, 3.1, n=18)
        m.cylinder("rind", 0, 0, -6, 12, 17)
    elif key == "potato":
        m.mass = 285
        m.oval("tuber", 0, 0, 0, 114, 78, 69, 3, 0.06, 0.14)
        m.oval("bark", 7, 0, 34, 4, 3, 2.5)
    elif key == "pumpkin":
        m.mass = 2850
        m.oval("orange", 0, 0, 0, 208, 208, 162, 11, 0.044)
        for x, y in orbit(11, 64):
            m.oval("orange", x, y, 1, 80, 80, 161)
        stem(72, 52, 17)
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
        for i in range(-6, 7):
            r = 33 - 3.9 * abs(i)
            x = i * 12
            y = -i * i * 1.55
            m.oval("pastry" if i % 2 else "bread", x, y, 0, 32, 2 * r + 7, r * 1.56, 3, 0.04)
            m.loop("crust", x, y, 0, 2 * r + 5, r * 1.54, 1.6, "x")
    elif key == "baguette":
        m.mass = 320
        m.tube(
            "bread",
            [6, 28, 38, 39, 38, 30, 6],
            (-250, 0, 0),
            (-237, 0, 0),
            (-185, 0, 0),
            (0, 0, 0),
            (185, 0, 0),
            (235, 0, 0),
            (250, 0, 0),
            sides=32,
        )
        for i in range(-3, 4):
            m.tube(
                "pastry", [1, 9, 2], (60 * i - 23, -23, 27), (60 * i, 0, 36), (60 * i + 23, 19, 31)
            )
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
        m.oval("meat", 0, 0, 0, 167, 108, 36, 3, 0.16)
        m.oval("meat", -48, -18, 1, 87, 82, 34, 5, 0.07)
        m.tube("flesh", [5, 8, 6, 3], (-75, -41, 6), (-34, -56, 6), (12, -42, 7), (66, -28, 8))
        m.tube("flesh", [3, 4, 2], (-32, -38, 15), (-15, -5, 17), (-23, 23, 13))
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
