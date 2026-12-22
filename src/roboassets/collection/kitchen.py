"""Cutlery, hollow cookware and tableware. Origin of each vessel is its base."""

from math import cos, pi, sin

import numpy as np

from .forms import _strip
from .parts import orbit


def _reamer():
    angle = np.arange(120) * pi / 60
    rings = []
    for z, r, depth in [
        (76, 27, 0),
        (81, 27, 0),
        (83, 25, 0),
        (84, 20, 0),
        (89, 22, 4),
        (101, 25, 6),
        (111, 23, 6),
        (125, 17, 5),
        (137, 9, 3),
        (144, 3, 0.7),
        (145, 1, 0),
    ]:
        radius = r - depth * (0.5 + 0.5 * np.cos(12 * angle + 0.029 * z)) ** 0.6
        rings.append(np.c_[radius * np.cos(angle), radius * np.sin(angle), np.full_like(angle, z)])
    return _strip(rings, ends=True)


def _tong(sign):
    rings = []
    for y, w in [
        (161, 4),
        (172, 9),
        (180, 14),
        (188, 16),
        (195, 17),
        (203, 17),
        (211, 16),
        (218, 13),
        (222, 9),
        (224, 4),
    ]:
        x = 32 + 4 * sin((y - 161) * pi / 63)
        rings.append(
            [
                (
                    sign * (x - 5 * t * t + offset),
                    y + (1.2 * cos(5 * t * pi) if y == 224 else 0),
                    t * w,
                )
                for offset in (1, -1)
                for t in np.linspace(-offset, offset, 21)
            ]
        )
    p, f = _strip(rings, ends=True)
    return p, f[:, ::-sign]


def _scraper():
    rings = []
    angle = np.arange(32) * pi / 16

    def flat(a):
        return np.sign(a) * np.abs(a) ** 0.57

    for y, left, right, h in [
        (50, -12, 11, 4),
        (53, -17, 17, 5),
        (61, -23, 21, 6),
        (82, -26, 25, 6),
        (126, -28, 28, 4),
        (142, -28, 28, 2),
        (150, -27, 26, 1.1),
        (154, -24, 20, 0.72),
        (155, -20, 14, 0.52),
    ]:
        u = flat(np.cos(angle))
        rings.append(
            np.c_[
                (left + right + (right - left) * u) / 2,
                np.full_like(u, y),
                -flat(np.sin(angle)) * h * (1 - 0.64 * u**4),
            ]
        )
    return _strip(rings, ends=True)


def build(m, key):
    s, k, g = "steel", "black", "rubber"

    def grip(end, r=12):
        m.grasp(m.cylinder(g, 0, -end / 2, 0, r, end, "y"), "x")
        m.cylinder(s, 0, -3, 0, r + 0.4, 7, "y")
        m.loop(k, 0, -end - 9, 0, 16, 23, 3)
        for i in range(5):
            m.cylinder(k, 0, -16 - i * 4, 0, r + 0.35, 1.5, "y")

    def handle(r, h, mat, thick):
        points = []
        for i in range(41):
            u = i * pi / 40
            points.append(
                (r * 0.95 + 36 * sin(u) ** 0.78, 0, h * (0.54 + 0.34 * cos(u)) + 3 * sin(2 * u))
            )
        m.grasp(m.tube(mat, thick, *points, sides=24), "y")

    def vessel(mat, r, h, foot, wall):
        return m.turn(
            mat,
            0,
            0,
            0,
            [
                (0, 0),
                (foot - 2, 0),
                (foot, 2),
                (foot + 1, h * 0.13),
                (r - 1, h - 3),
                (r, h - 1),
                (r - 1, h),
                (r - wall, h),
                (r - wall - 1, h - 4),
                (foot - wall, h * 0.12),
                (foot - wall - 2, wall),
                (0, wall),
            ],
        )

    def spout(mat, r, h):
        m.tube(
            mat,
            [18, 16, 12, 10],
            (-r * 0.8, 0, h * 0.48),
            (-r - 21, 0, h * 0.56),
            (-r - 39, 0, h * 0.83),
            (-r - 56, 0, h * 0.94),
        )
        m.oval("iron", -r - 57, 0, h * 0.95, 15, 18, 7)

    if key == "kitchen_shears":
        m.mass = 154
        for sign in (-1, 1):
            i = m.loop(k, sign * 23, -57, 0, 39, 71, 6)
            m.loop(g, sign * 23, -57, 0, 31, 61, 3)
            outline = [
                (26, -26),
                (16, -30),
                (-8, -5),
                (-11, 2),
                (-10, 47),
                (-7, 78),
                (-2, 102),
                (0, 105),
                (1, 19),
                (6, 9),
                (9, -3),
            ]
            m.plate(s, [(sign * x, y) for x, y in outline], sign * 1.25, 2.48, edge=0.47)
            m.plate(
                k,
                [(sign * x, y) for x, y in [(30, -26), (18, -31), (3, -10), (11, -6)]],
                sign * 1.25,
                8,
                edge=1.4,
            )
        m.cylinder(k, 0, 0, 0, 9, 6)
        m.cylinder("chrome", 0, 0, 0, 8, 14)
        m.box(k, 0, 0, 7, 9, 1, 1)
        m.grasp(i)
    elif key == "swivel_peeler":
        m.mass = 82
        grip(104, 14)
        for a in (-1, 1):
            m.plate(
                s,
                [
                    (a * x, y)
                    for x, y in [
                        (2.1, 10),
                        (4, 4),
                        (10, 4),
                        (11, 12),
                        (11, 68),
                        (9, 76),
                        (3, 76),
                        (2.1, 70),
                    ]
                ],
                0,
                1.25,
            )
            m.plate(
                "chrome",
                [(a * x, y) for x, y in [(2, 11), (3.6, 7), (4, 7), (4, 72), (3, 72), (2, 69)]],
                0.65,
                0.38,
                edge=0.08,
            )
        for y in (4, 76):
            m.cylinder(s, 0, y, 0, 2.7, 24, "x")
            m.cylinder(k, 0, y, 0, 3.2, 8, "y")
        m.loop(k, 0, 84, 0, 11, 14, 2)
    elif key == "garlic_press":
        m.mass = 285
        for sign in (-1, 1):
            m.grasp(
                m.tube(
                    g, [9, 12, 9], (0, -155, sign * 27), (0, -101, sign * 22), (0, -40, sign * 13)
                )
            )
            m.tube(s, 8, (0, -47, sign * 14), (0, -12, sign * 16), (0, 14, 0))
        size = (30, 30, 2)
        holes = [(i * 6, j * 6) for j in range(-2, 3) for i in range(-2, 3)]
        m.add(s, (0, -8, -14), size, "drilled", size, 5, 5, holes, 1.45, 0.26)
        for a in (-1, 1):
            m.box(s, a * 16, -8, -4, 3, 36, 22, 0.8)
            m.box(s, 0, -8 + a * 16, -4, 31, 3, 22, 0.8)
        m.box(s, 0, -8, 5, 28, 28, 4, 1)
        m.cylinder(s, 0, 14, 0, 7, 42, "x")
    elif key == "balloon_whisk":
        m.mass = 110
        grip(118, 13)
        m.turn(s, 0, 0, 0, [(0, -8), (13, -8), (13, 2), (12, 4), (10, 5), (0, 5)], "y")
        for i in range(8):
            a = i * pi / 8
            pts = []
            for u in np.linspace(0, 2 * pi, 65):
                r = 8 * cos(u / 2) + 27 * sin(u) * (1 - 0.38 * cos(u))
                pts.append((cos(a) * r, 3 + (150 - i * 1.45) * (0.5 - 0.5 * cos(u)), sin(a) * r))
            m.tube(s, 1.12, *pts, sides=10)
    elif key == "soup_ladle":
        m.mass = 214
        grip(132)
        m.hose(s, 5, (0, 0, 0), (0, 114, 0), (0, 132, -4), (0, 159, -38))
        m.plate(s, [(-5, 107), (5, 107), (10, 126), (-10, 126)], 0, 4, edge=1)
        angle = np.linspace(0, pi / 2, 25)
        m.turn(
            s,
            0,
            204,
            -82,
            [(47 * sin(t), 45 * (1 - cos(t))) for t in angle]
            + [(45 * sin(t), 45 - 43 * cos(t)) for t in angle[::-1]],
            sides=80,
        )
        m.loop(s, 0, 204, -37, 92, 92, 1.8)
    elif key == "silicone_spatula":
        m.mass = 115
        grip(133, 11)
        m.box("steel", 0, 29, 0, 16, 62, 7)
        m.sculpt("c74232", _scraper)
    elif key == "serving_tongs":
        m.mass = 151
        m.cylinder(s, 0, 0, 0, 8, 18)
        for sign in (-1, 1):
            m.tube(s, 6, (0, 0, 0), (sign * 16, 92, 0), (sign * 33, 183, 0))
            m.tube(g, 8, (sign * 5, 30, 0), (sign * 20, 119, 0))
            # Turn the scalloped jaws into the closing plane.
            m.sculpt(s, _tong, sign)
        m.cylinder(k, 0, 0, 0, 5, 19)
        m.tube(
            s, 1, *[(6 * cos(t), 6 * sin(t), -5 + t * 0.41) for t in np.linspace(0, 8 * pi, 121)]
        )
        m.box(k, 0, -10, 0, 7, 16, 5)
        m.loop(k, 0, -12, 0, 19, 22, 3)
    elif key == "measuring_spoons":
        m.mass = 102
        m.box(k, 60, -88, 10, 141, 13, 19, 5)
        for j, r in enumerate((19, 14, 10, 8)):
            x = 40 * j
            m.turn(
                s,
                x,
                0,
                0,
                [(0, 0), (0.6 * r, 0.16 * r), (r, r), (r - 1, r), (r * 0.52, 0.22 * r), (0, 1)],
            )
            m.box(s, x, -r - 42, r - 1, 14, 88, 2)
            m.printed(k, (x, -r - 54, r), (13, 54, 4), ("1 TB", "1 T", "1/2", "1/4")[j])
            m.plate(
                s,
                [
                    (x - 6, -r - 14),
                    (x + 6, -r - 14),
                    (x + min(11, r * 0.78), -r * 0.7),
                    (x - min(11, r * 0.78), -r * 0.7),
                ],
                r - 1,
                2.2,
            )
            m.loop(s, x, -r - 91, r, 11, 13, 2)
    elif key in ("cast_iron_skillet", "steel_wok", "frying_pan"):
        r, h, foot, mat, m.mass = {
            "cast_iron_skillet": (130, 52, 104, "iron", 2450),
            "steel_wok": (155, 94, 64, s, 1380),
            "frying_pan": (142, 47, 107, "blackmetal", 860),
        }[key]
        m.turn(
            mat,
            0,
            0,
            0,
            [
                (0, 0),
                (foot, 0),
                (foot + 7, 4),
                (0.83 * r, 0.42 * h),
                (r, h - 5),
                (r, h),
                (r - 4, h),
                (r - 6, h - 6),
                (0.83 * r - 4, 0.42 * h),
                (foot, 6),
                (0, 6),
            ],
        )
        m.loop(mat, 0, 0, h, 2 * r, 2 * r, 2)
        for a in (-1, 1):
            m.oval(mat, r - 6, 13 * a, h * 0.66, 18, 24, 22)
            if mat != "iron":
                m.cylinder(s, r - 7, 13 * a, h * 0.66, 4.6, 23, "x")
                m.oval(s, r - 18, 13 * a, h * 0.66, 4, 10, 10)
        m.tube(mat, 11, (r - 14, 0, h * 0.64), (r + 36, 0, h + 6))
        i = m.tube(
            k if mat != "iron" else mat,
            [13, 15, 13],
            (r + 21, 0, h + 3),
            (r + 84, 0, h + 17),
            (r + 141, 0, h + 25),
        )
        m.grasp(i, "y")
        m.loop(mat, r + 155, 0, h + 25, 32, 20, 5)
        if mat == "iron":
            m.plate(mat, [(r - 8, -24), (r + 44, -13), (r + 44, 13), (r - 8, 24)], h + 2, 9, edge=2)
        else:
            m.cylinder(s, r + 32, 0, h + 6, 14, 11, "x")
            if mat == "blackmetal":
                for rr in (43, 64, 84, 99):
                    m.ring(s, 0, 0, -0.65, rr, 1, rr - 2)
        if mat != "blackmetal":
            m.loop(mat, -r, 0, h - 5, 58, 90, 7)
        else:
            m.cylinder(s, 0, 0, 1, foot, 3)
    elif key in ("enameled_dutch_oven", "pressure_cooker"):
        pressure = key == "pressure_cooker"
        mat, h, r, m.mass = (s, 160, 112, 3080) if pressure else ("enamel", 118, 131, 5340)
        vessel(mat, r, h, r - 12, 6)
        for a in (-1, 1):
            if not pressure or a == -1:
                for y in (-35, 35):
                    m.box(k if pressure else mat, a * (r + 4), y, h - 20, 39, 24, 21, 8)
                m.hose(
                    k if pressure else mat,
                    10,
                    (a * (r + 4), -36, h - 20),
                    (a * (r + 40), -36, h - 17),
                    (a * (r + 42), 36, h - 17),
                    (a * (r + 4), 36, h - 20),
                    sides=20,
                )
        m.ring(mat, 0, 0, h + 2, r + 5, 6, r - 4, sides=96)
        m.ring(s, 0, 0, h + 21, 23, 3, 15)
        m.oval(mat, 0, 0, h + 5, r * 2.08, r * 2.08, 32)
        m.loop("iron", 0, 0, h, 2 * r, 2 * r, 2)
        m.cylinder(k if pressure else s, 0, 0, h + 29, 18, 23)
        m.cylinder(s, 0, 0, h + 41, 26, 8)
        if pressure:
            m.grasp(m.box(k, r + 59, 0, h + 3, 162, 36, 27, 10), "y")
            m.cylinder("brass", 0, -50, h + 23, 8, 27)
            m.cylinder(k, 0, -50, h + 38, 13, 17)
            m.cylinder("brass", 0, -50, h + 47, 4, 2)
            m.box(k, r + 48, 0, h - 21, 143, 32, 18, 7)
            m.box("b02a1b", r + 38, 0, h + 18, 26, 21, 6, 2)
            m.ring(s, 0, 0, h - 6, r + 3, 9, r - 4, sides=96)
        else:
            for r2 in (65, 86, 104):
                m.loop(
                    mat, 0, 0, h + 5 + 16 * (1 - (r2 / (r * 1.04)) ** 2) ** 0.5, r2 * 2, r2 * 2, 2
                )
    elif key in ("electric_kettle", "ceramic_teapot", "french_press"):
        coffee = key == "french_press"
        h, r, mat, m.mass = {
            "electric_kettle": (212, 90, s, 1090),
            "ceramic_teapot": (125, 90, "ceramic", 855),
            "french_press": (189, 49, "glass", 530),
        }[key]
        if coffee:
            m.pour(mat, r, h, 47, 2.5)
            for x, y in orbit(4, 48.9, pi / 4):
                m.cylinder("chrome", x, y, 78, 2.3, 161)
                m.cylinder("chrome", x, y, -2, 3.4, 5)
            for z in (12, 150):
                m.ring("chrome", 0, 0, z, 50, 12, 47.1, sides=80)
            m.cylinder(s, 0, 0, 139, 2.45, 206)
            m.oval(k, 0, 0, 244, 28, 28, 26)
            m.cylinder("chrome", 0, 0, 205, 6, 9)
            m.cylinder("mesh", 0, 0, 38, 43.7, 1.6)
            for z in (36, 40):
                m.ring("chrome", 0, 0, z, 44, 1.8, 39.5)
                m.cylinder(s, 0, 0, z, 8, 4)
            for x, y in orbit(8, 42):
                m.tube(s, 1.2, (0, 0, 41), (x, y, 41))
            m.loop("chrome", 0, 0, 38, 88, 88, 1.6, n=96)
            for z in (39, 163):
                m.box(k, 50, 0, z, 14, 18, 14, 3)
        else:
            m.turn(
                mat,
                0,
                0,
                0,
                [
                    (0, 0),
                    (0.7 * r, 0),
                    (0.96 * r, h * 0.2),
                    (r, h * 0.5),
                    (0.94 * r, h * 0.74),
                    (0.68 * r, h),
                    (0, h),
                ],
            )
            spout(mat, r, h)
            m.cylinder(k if mat == s else mat, 0, 0, 5, 0.84 * r, 14)
            m.oval(k if mat == s else mat, 0, 0, h + 19, 36, 36, 30)
        m.oval(
            s if coffee else mat,
            0,
            0,
            h,
            r * 2.05 if coffee else r * 1.5,
            r * 2 if coffee else r * 1.5,
            24,
        )
        handle(r, h, mat if mat == "ceramic" else k, 9)
    elif key == "moka_pot":
        m.mass = 500
        m.turn(
            s,
            0,
            0,
            0,
            [(0, 0), (53, 0), (54, 6), (38, 76), (37, 84), (44, 90), (55, 164), (0, 164)],
            sides=8,
        )
        m.cylinder(k, 0, 0, 81, 39, 5)
        m.cylinder(s, 0, 0, 166, 55, 5, sides=8)
        m.cylinder(k, 0, 0, 177, 10, 18, sides=8)
        m.grasp(
            m.tube(k, 8, (47, 0, 155), (74, 0, 153), (89, 0, 133), (83, 0, 86), (71, 0, 70)), "y"
        )
        m.plate(s, [(-49, 141), (-70, 165), (-68, 168), (-46, 162)], 0, 19, edge=1, side=True)
        m.plate(k, [(-68, -7), (-50, -8), (-50, 8), (-68, 7)], 165, 1)
        m.cylinder(s, 53, 0, 167, 5, 25, "y")
        m.box(s, 63, 0, 169, 25, 16, 4)
        m.box(s, 50, 0, 154, 16, 22, 21)
        m.cylinder(k, 0, -56, 49, 2, 2, "y")
        m.cylinder("brass", 0, -48, 49, 6, 15, "y")
    elif key == "colander":
        m.mass = 390
        m.add(s, (0, 0, 50), (233, 233, 100), "strainer")
        m.loop("chrome", 0, 0, 100, 234, 234, 2.1, n=128)
        m.turn(
            s,
            0,
            0,
            -11,
            [
                (66, 0),
                (68, 0),
                (68, 1.4),
                (67, 2.4),
                (61, 10),
                (59, 12),
                (57.5, 12),
                (57.5, 10),
                (66, 0),
            ],
            sides=96,
        )
        for a in (-1, 1):
            m.tube(
                "chrome",
                3.4,
                *[
                    (
                        a * (112 + 41 * sin(i * pi / 32)),
                        30 * cos(i * pi / 32),
                        89 + 10 * sin(i * pi / 32),
                    )
                    for i in range(33)
                ],
                sides=20,
            )
            for y in (-30, 30):
                m.cylinder(s, 112 * a, y, 89, 6, 4, "x")
    elif key == "citrus_juicer":
        m.mass = 81
        m.turn(
            "maple",
            0,
            0,
            0,
            [
                (0, 0),
                (11, 0),
                (13, 1),
                (15, 6),
                (15, 12),
                (10, 53),
                (11, 64),
                (15, 70),
                (25, 74),
                (27, 76),
                (0, 76),
            ],
        )
        m.sculpt("maple", _reamer)
    elif key == "chopping_block":
        m.mass = 2850
        y = -12
        for mat, width in zip(
            (
                "maple",
                "wood",
                "maple",
                "oak",
                "wood",
                "maple",
                "oak",
                "maple",
                "wood",
                "maple",
                "oak",
                "wood",
            ),
            (24, 19, 28, 23, 27, 26, 21, 25, 20, 29, 22, 24),
            strict=True,
        ):
            m.box(mat, 0, y + width / 2, 18, 420, width, 36, 0.38)
            y += width
        for x in (-170, 170):
            m.box("walnut", x, 132, 35.65, 5, 287, 1, 0.3)
        for x in (-170, 170):
            for y in (16, 248):
                m.cylinder(g, x, y, -2, 13, 5)
    elif key in ("milk_pitcher", "measuring_jug", "ceramic_mug"):
        mat, r, h, m.mass = {
            "milk_pitcher": (s, 43, 112, 237),
            "measuring_jug": ("glass", 62, 115, 567),
            "ceramic_mug": ("ceramic", 44, 96, 325),
        }[key]
        if key == "ceramic_mug":
            vessel(mat, r, h, r - 9, 3)
        else:
            m.pour(mat, r, h, r - 9, 3)
        handle(r, h, mat, 6)
        if key == "measuring_jug":
            # Thin curved ink layer follows the tapered wall from z=4 to 89.7.
            m.turn(
                "graduations",
                0,
                0,
                0,
                [(53.26, 4), (59.26, 89.7), (59.12, 89.7), (53.12, 4), (53.26, 4)],
                sides=128,
            )
        if key == "ceramic_mug":
            m.cylinder("ceramic", 0, 0, 0, 30, 5)
