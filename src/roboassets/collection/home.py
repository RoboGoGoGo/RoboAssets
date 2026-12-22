"""Household, grooming, cleaning and carry items with static textile surfaces."""

from math import cos, pi, sin

import numpy as np

from .footwear import shoe
from .forms import _join, _strip
from .parts import orbit


def _wall(side):
    return _strip(
        [
            [
                (side * 152 + x, y, z)
                for y, z in [(-97, 1), (107, 1), (107, 53), (62, 53), (-53, 21), (-97, 6)]
            ]
            for x in (-4, 4)
        ],
        ends=True,
    )


def _paper(tissue):
    rings = []
    for t in np.linspace(0, 1, 19):
        contour = []
        for side in (-1, 1):
            for u in np.linspace(side, -side, 49):
                if tissue:
                    x = (33 + 24 * t) * u + 8 * t * t
                    y = (6 + 10 * t) * sin(u * 10 + t) + t * 5 * cos(u * 3) + side * 0.35
                    z = 129 + (78 + 15 * cos(u * 4 + 0.4) + 7 * sin(u * 9)) * t
                else:
                    x = 61.5 + 14 * t * t + side * 0.45 + 3 * t * sin(5 * t + 3 * u)
                    y = 90 * t
                    z = 51 + u * 50.8 + t**8 * sin(u * 9) * 2
                contour.append((x, y, z))
        rings.append(contour)
    # Close each pleat separately so the cut edges follow the paper.
    v, f = _strip(rings)
    ends = []
    for row in (0, len(rings) - 1):
        indices = np.arange(98) + row * 98
        for j in range(48):
            a, b, c, d = indices[[j, j + 1, -1 - j, -2 - j]]
            for face in [(a, b, c), (b, d, c)]:
                ends.append(face if row else face[::-1])
    faces = np.vstack([f, ends])
    return v, faces


def _cap():
    a = np.arange(96) * np.pi / 48
    profile = [
        (94, 7),
        (96, 14),
        (94, 50),
        (88, 72),
        (73, 89),
        (52, 104),
        (26, 112),
        (2, 115),
        (2, 111),
        (26, 108),
        (50, 100),
        (70, 85),
        (84, 69),
        (90, 48),
        (92, 14),
        (91, 7),
    ]
    rings = []
    for r, z in profile:
        w = r * (1 - 0.026 * np.cos(3 * a) ** 14)
        rings.append(np.c_[w * np.cos(a), 1.06 * w * np.sin(a), np.full_like(w, z)])
    return _join([_strip(rings + [rings[0]])])


def _brim():
    rings = []
    for x in np.linspace(-90, 90, 45):
        u = (1 - (x / 91) ** 2) ** 0.5
        z = 3 + 18 * u
        rings.append(
            [(x, -45, z), (x, -63 - 116 * u, z), (x, -63 - 116 * u, z - 4), (x, -45, z - 4)]
        )
    return _strip(rings, ends=True)


def build(m, key):
    k, w, s = "black", "white", "steel"
    if key == "steam_iron":
        m.mass = 1520
        outline = [
            (-94, -42),
            (-86, -53),
            (-21, -58),
            (35, -53),
            (82, -38),
            (116, -18),
            (134, -3),
            (134, 3),
            (116, 18),
            (82, 38),
            (35, 53),
            (-21, 58),
            (-86, 53),
            (-94, 42),
        ]
        for z, h, mat in [(4, 8, "chrome"), (12, 9, s), (26, 20, k)]:
            m.plate(mat, outline, z, h, edge=2.3)
        for a in (-1, 1):
            for x, y in [(-65, 39), (-31, 44), (0, 44), (32, 40), (58, 34), (81, 24), (101, 14)]:
                m.cylinder(k, x, a * y, 0, 2.8, 1, sides=14)
        m.plate(
            "345779",
            [(-85, -43), (21, -44), (76, -31), (111, 0), (76, 31), (21, 44), (-85, 43)],
            46,
            27,
            edge=6,
        )
        m.box(k, -39, 0, 61, 119, 78, 66, 24)
        m.grasp(
            m.hose(k, 15, (-91, 0, 63), (-83, 0, 133), (12, 0, 142), (61, 0, 123), (87, 0, 50)), "y"
        )
        m.cylinder(s, 16, 0, 95, 25, 16)
        for j in range(5):
            m.box(s, -47 + 12 * j, -39, 76, 5, 4, 17)
    elif key == "hair_dryer":
        m.mass = 510
        m.grasp(m.tube(k, [19, 19, 25], (-28, 0, -133), (-26, 0, -61), (-4, 0, 0)), "y")
        m.turn(
            k, -82, 0, 0, [(0, 0), (38, 0), (48, 18), (46, 67), (32, 137), (30, 168), (0, 168)], "x"
        )
        m.cylinder("mesh", -82, 0, 0, 39, 7, "x")
        m.cylinder(s, 82, 0, 0, 32, 7, "x")
        m.ring("iron", 91, 0, 0, 30, 15, 25, "x")
        m.ring(k, 100, 0, 0, 27, 7, 25, "x")
        m.cylinder("mesh", 87, 0, 0, 24, 2, "x")
        for r in (16, 28, 38):
            m.loop(k, -86, 0, 0, 2 * r, 2 * r, 1.5, "x")
        m.box("ae2832", -7, 0, -72, 12, 17, 33)
        m.hose(
            "rubber",
            4,
            (-28, 0, -127),
            (-29, 0, -161),
            (-54, 1, -179),
            (-146, 0, -181),
            (-206, 0, -154),
            (-207, 0, -91),
            (-168, 0, -81),
        )
        m.box(k, -157, 0, -81, 35, 24, 22, 7)
        for a in (-1, 1):
            m.box(s, -130, a * 6, -81, 21, 1.7, 7)
    elif key == "electric_shaver":
        m.mass = 184
        m.tube(k, [21, 27, 21, 28], (0, 0, 0), (0, 0, 34), (0, 2, 99), (0, 7, 127))
        m.cylinder(s, 0, -24, 69, 9, 5, "y")
        for x, y in orbit(3, 18, pi / 2):
            m.cylinder("iron", x, y + 4, 140, 20, 25)
            m.ring(s, x, y + 4, 154, 16, 6, 8)
            m.cylinder("mesh", x, y + 4, 156, 9, 5)
            m.ring("mesh", x, y + 4, 157, 14.8, 0.8, 10)
            m.ring(s, x, y + 4, 158, 13, 0.7, 12)
        for z in range(38, 56, 6):
            m.box("6bbda7", 0, -26, z, 8, 2, 2)
    elif key == "electric_toothbrush":
        m.mass = 121
        m.turn(w, 0, 0, 0, [(0, 0), (12, 0), (15, 12), (12, 122), (10, 146), (0, 146)])
        m.cylinder("254c95", 0, -12, 94, 7, 4, "y")
        m.cylinder(s, 0, 0, 145, 10, 4)
        m.tube(w, [8, 5, 5], (0, 0, 145), (0, 0, 185), (0, 0, 210))
        m.cylinder(w, 0, 0, 209, 9, 8, "y")
        for x, z in orbit(12, 6):
            m.cylinder("4c9fa6" if x > 0 else w, x, -9, z + 209, 1.56, 13, "y", 10)
        for x, z in orbit(6, 2.5):
            m.cylinder("254c95", x, -8, 209 + z, 1.12, 11, "y", 10)
        m.ring("254c95", 0, 0, 8, 14.6, 3, 13)
        for z in (68, 74, 80):
            m.cylinder("254c95", 0, -13, z, 1.3, 1.5, "y", 12)
    elif key == "hairbrush":
        m.mass = 151
        m.oval(k, 0, 0, 0, 83, 126, 26)
        m.oval("hide", 0, 0, 9, 77, 118, 18)
        m.grasp(m.tube(k, [14, 10, 15], (0, -166, 0), (0, -99, 0), (0, -52, 0)))
        for x in range(-3, 4):
            for y in range(-5, 6):
                if (x / 3.6) ** 2 + (y / 5.6) ** 2 < 1:
                    h = 37 - 5 * ((x / 3.6) ** 2 + (y / 5.6) ** 2)
                    m.tube(s, [1.3, 0.79], (x * 10, y * 10, 10), (x * 11, y * 11, h), sides=8)
                    m.oval("b64c67", x * 11, y * 11, h, 3.5, 3.5, 3.5)
    elif key in ("spray_cleaner", "detergent_jug"):
        if key == "spray_cleaner":
            m.mass = 873
            m.turn(
                "53b6a0",
                0,
                0,
                0,
                [(0, 0), (39, 0), (46, 13), (45, 102), (38, 136), (23, 171), (19, 203), (0, 203)],
            )
            m.cylinder(w, 0, 0, 210, 21, 27)
            m.box(w, 6, 0, 235, 104, 34, 35, 11)
            m.cylinder(k, -48, 0, 236, 12, 15, "x")
            m.tube("8c9592", 6, (-30, 0, 226), (-37, 0, 201), (-49, 0, 179))
            m.badge(w, (0, -45, 69), (46, 3, 54), "MIST")
            m.ring(w, 0, 0, 208, 22, 19, 20, sides=128, teeth=32)
            m.cylinder(s, -56, 0, 236, 6, 3, "x")
            m.cylinder(k, -58, 0, 236, 2, 2, "x")
        else:
            m.mass = 2620
            m.grasp(
                m.hose(
                    "ed521b",
                    17,
                    (54, 0, 72),
                    (109, 0, 106),
                    (119, 0, 206),
                    (88, 0, 247),
                    (39, 0, 229),
                ),
                "y",
            )
            m.oval("ed521b", 0, 0, 138, 168, 131, 267)
            m.box("ed521b", 0, 0, 97, 151, 117, 179, 52)
            m.cylinder("1a4786", -16, 0, 270, 37, 54)
            m.cylinder("fce343", 0, -65, 118, 54, 6, "y")
            m.cylinder("214890", 0, -69, 118, 38, 4, "y")
            m.badge("214890", (0, -71, 118), (61, 1, 25), "WASH")
            m.ring("1a4786", -16, 0, 273, 38, 36, 36, sides=144, teeth=36)
            m.cylinder("fce343", -16, 0, 250, 39, 4)
    elif key == "toilet_brush":
        m.mass = 246
        m.turn(k, 0, 0, 0, [(0, 0), (48, 0), (56, 116), (52, 116), (44, 6), (0, 6)])
        m.cylinder("mesh", 0, 0, 69, 39, 115)
        for j in range(3):
            for x, y in orbit(27, 49, j * 0.1):
                m.tube(
                    "mesh",
                    [2.8, 2.2],
                    (0.48 * x, 0.48 * y, 88 + 8 * j),
                    (x, y, 116 + 10 * j),
                    sides=6,
                )
        m.ring(s, 0, 0, 115, 57, 6, 52)
        m.grasp(m.cylinder(k, 0, 0, 242, 9, 256))
        m.cylinder("iron", 0, 0, 364, 14, 55)
    elif key == "dustpan":
        m.mass = 314
        m.box(k, 0, 0, 2, 314, 215, 6)
        for a in (-1, 1):
            m.sculpt(k, _wall, a)
        m.box(k, 0, 102, 22, 306, 12, 47)
        m.box("rubber", 0, -109, 2, 313, 16, 4)
        m.grasp(m.hose(k, 15, (0, 94, 34), (0, 151, 65), (0, 231, 75)))
        m.loop(k, 0, 249, 74, 32, 41, 6)
    elif key == "floor_mop":
        m.mass = 710
        m.grasp(m.cylinder("b82b24", 0, 0, 729, 12, 1210))
        m.cylinder("rubber", 0, 0, 1342, 16, 128)
        m.cylinder("b82b24", 0, 0, 133, 40, 68)
        for j, (x, y) in enumerate(orbit(42, 89)):
            length = 1.18 + 0.31 * sin(j * 13)
            m.hose(
                "canvas",
                8,
                (x * 0.32, y * 0.32, 107),
                (x * 0.68, y * 0.69, 59),
                (x, y, 14),
                (x * length - 9 * cos(j), y * length + 14 * sin(j), 8),
                steps=2,
                sides=8,
            )
    elif key == "laundry_basket":
        m.mass = 794
        mat = "86b4be"
        m.box(mat, 0, 0, 7, 435, 321, 13)
        for z in (18, 83, 150, 219, 281):
            for a in (-1, 1):
                m.box(mat, 0, a * 160, z, 441, 12, 14)
                m.box(mat, a * 215, 0, z, 14, 331, 15)
        for a in (-1, 1):
            m.box("rubber", a * 215, 0, 317, 24, 83, 24, 11)
            for j in range(-7, 8):
                m.box(mat, j * 30, 160 * a, 147, 11, 11, 271)
            for j in range(-5, 6):
                m.box(mat, a * 214, j * 30, 147, 11, 11, 271)
            m.hose(
                mat,
                11,
                (a * 215, -75, 282),
                (a * 215, -55, 320),
                (a * 215, 55, 320),
                (a * 215, 75, 282),
            )
    elif key == "clothes_hanger":
        m.mass = 116
        for a in (-1, 1):
            m.plate(
                "maple",
                [
                    (a * x, z)
                    for x, z in [
                        (0, 68),
                        (155, 13),
                        (198, -7),
                        (208, -6),
                        (209, 5),
                        (168, 32),
                        (145, 43),
                        (138, 39),
                        (132, 48),
                        (22, 100),
                        (0, 102),
                    ]
                ],
                0,
                26,
                side=True,
                edge=2.5,
            )
        m.cylinder("maple", 0, 0, 0, 7, 403, "x")
        m.hose(
            s,
            3,
            (0, 0, 93),
            (0, 0, 129),
            (-24, 0, 138),
            (-24, 0, 161),
            (0, 0, 177),
            (24, 0, 165),
            (27, 0, 143),
        )
    elif key == "folded_towel":
        m.mass = 464
        m.add("navy", (0, 0, 41), (352, 277, 82), "towel")
    elif key == "toilet_paper":
        m.mass = 195
        m.ring("canvas", 0, 0, 51, 22, 102, 19)
        m.ring(w, 0, 0, 51, 62, 102, 21)
        for x in range(25, 61, 5):
            m.loop("canvas", 0, 0, 102, x * 2, x * 2, 0.23)
        m.sculpt(w, _paper, False)
    elif key == "tissue_box":
        m.mass = 210
        m.box("7bb3bc", 0, 0, 66, 119, 119, 132, 5)
        m.oval("iron", 0, 0, 132, 95, 41, 6)
        m.sculpt(w, _paper, True)
        m.badge("518c95", (0, -59.5, 57), (76, 1, 27), "SOFT")
    elif key in ("wall_clock", "alarm_clock"):
        desk = key == "alarm_clock"
        rad = 54 if desk else 190
        m.mass = 289 if desk else 1150
        m.cylinder(k, 0, 0, 0, rad, 44, "y")
        m.cylinder(w, 0, -22, 0, rad * 0.92, 4, "y")
        for i, (x, z) in enumerate(orbit(60, rad * 0.85)):
            major = i % 5 == 0
            scale = 0.9 if major else 0.955
            m.tube(
                k,
                rad * (0.013 if major else 0.005),
                (x, -25, z),
                (scale * x, -25, scale * z),
                sides=8,
            )
        for i, (x, z) in enumerate([(-0.42, 0.31), (0.63, 0.33), (0.12, -0.67)]):
            dx, dz = -z * (0.045 if i == 0 else 0.017), x * (0.045 if i == 0 else 0.017)
            m.plate(
                "af291c" if z < 0 else k,
                [
                    (rad * u, rad * v)
                    for u, v in [
                        (-0.2 * x + dx, -0.2 * z + dz),
                        (-0.2 * x - dx, -0.2 * z - dz),
                        (x - dx, z - dz),
                        (x + dx, z + dz),
                    ]
                ],
                -27 - i * 2,
                1.8,
                side=True,
            )
        m.ring(k, 0, -26, 0, rad, 11, 0.92 * rad, "y", 96)
        m.cylinder("brass", 0, -28, 0, rad * 0.055, 13, "y")
        if desk:
            for a in (-1, 1):
                m.oval(k, 31 * a, 0, 56, 45, 43, 30)
                m.tube(s, 4, (20 * a, 0, -40), (33 * a, 0, -69))
            m.loop(s, 0, 0, 65, 32, 45, 3, "y")
    elif key == "picture_frame":
        m.mass = 511
        m.box(k, 0, 0, 0, 231, 29, 284)
        m.box("canvas", 0, -13, 0, 208, 5, 260)
        m.box("748c88", 0, -16, 0, 167, 2, 214)
        m.cylinder("eccf99", 36, -18, 48, 24, 2, "y")
        m.plate(
            "527575",
            [(-83, -105), (-83, -6), (-40, 45), (21, -10), (46, 11), (83, -30), (83, -105)],
            -18,
            1,
            side=True,
        )
        m.plate(
            "345451",
            [(-83, -105), (-83, -36), (-35, -58), (32, -28), (83, -17), (83, -105)],
            -19,
            1,
            side=True,
        )
        m.box("oak", 0, 15, 0, 206, 4, 259)
        m.loop(s, 0, 20, 98, 39, 28, 2, "y")
        for z in (-104, 104):
            for x in (-99, 99):
                m.box(k, x, 18, z, 20, 3, 8)
    elif key == "tabletop_mirror":
        m.mass = 530
        m.cylinder(s, 0, 0, 7, 67, 12)
        m.cylinder(s, 0, 0, 86, 7, 151)
        m.loop(s, 0, 0, 231, 193, 193, 6, "y")
        m.cylinder("mirror", 0, 0, 231, 94, 11, "y")
        for a in (-1, 1):
            m.cylinder(s, a * 103, 0, 231, 9, 24, "x")
            m.cylinder(k, a * 116, 0, 231, 7, 5, "x")
            m.hose(s, 4, (0, 0, 117), (a * 105, 0, 162), (a * 105, 0, 231))
    elif key == "scented_candle":
        m.mass = 275
        m.ring("glass", 0, 0, 40, 38, 80, 34)
        m.cylinder("ceramic", 0, 0, 34, 34, 68)
        m.tube("bark", 1, (0, 0, 67), (1, 0, 79))
    elif key == "backpack":
        m.mass = 520
        m.grasp(m.add("navy", (0, 0, 211), (313, 164, 420), "cushion", 1, 0.87))
        m.box("navy", 0, -86, 129, 263, 92, 171, 43)
        m.box("hide", 0, -122, 191, 226, 8, 12)
        m.badge("canvas", (0, -82, 305), (96, 11, 47), "TRAIL")
        for a in (-1, 1):
            m.hose(
                "hide",
                4,
                (148 * a, -24, 81),
                (148 * a, -24, 397),
                (111 * a, -24, 412),
                (0, -24, 412),
            )
            m.hose(
                "mesh",
                19,
                (56 * a, 67, 382),
                (107 * a, 151, 316),
                (120 * a, 169, 152),
                (112 * a, 58, 43),
            )
        m.loop(k, 0, 0, 413, 111, 86, 9, "y")
        m.box(s, -100, -131, 174, 11, 5, 34)
    elif key == "baseball_cap":
        m.mass = 104
        m.sculpt("navy", _cap)
        m.sculpt("navy", _brim)
        m.loop("mesh", 0, 0, 13, 172, 175, 5)
        m.oval("fabric", 0, 0, 117, 17, 17, 8)
        for x, y in orbit(6, 60):
            m.oval(k, x, y, 99, 6, 6, 5)
    elif key == "running_shoe":
        m.mass = 278
        shoe(m, "runner")
    elif key == "umbrella":
        m.mass = 447
        m.cylinder(s, 0, 0, 385, 4.4, 769)
        m.tube(
            "mesh", [7, 47, 36, 13], (0, 0, 112), (0, 0, 172), (0, 0, 429), (0, 0, 734), sides=24
        )
        m.cylinder(k, 0, 0, 324, 43, 39)
        for x, y in orbit(10, 1):
            m.tube(
                "mesh",
                [3, 10, 7, 3],
                (17 * x, 17 * y, 134),
                (44 * x, 44 * y, 191),
                (36 * x, 36 * y, 442),
                (10 * x, 10 * y, 727),
            )
        m.cylinder(s, 0, 0, 120, 14, 35)
        m.hose(k, 12, (0, 0, 120), (0, 0, 35), (16, 0, 11), (43, 0, 11), (56, 0, 33), (56, 0, 55))
        m.cylinder(k, 0, 0, 748, 9, 51)
    elif key == "sunglasses":
        m.mass = 39
        for a in (-1, 1):
            m.add(k, (33 * a, 0, 0), (60, 8, 46), "eyewear", a, False)
            m.add("smoke", (33 * a, 0, 0), (52.5, 4, 40.5), "eyewear", a, True)
            m.cylinder(s, 62 * a, 3, 13, 2.1, 9)
            m.tube(k, 3.6, (62 * a, 0, 14), (68 * a, 5, 13), (68 * a, 102, 8), (62 * a, 136, -7))
            m.oval(s, a * 59, -3, 9, 6, 3, 3)
        m.tube(k, 3.8, *[(x, 0, 12 - 0.046 * x * x) for x in range(-10, 11, 2)], sides=20)
