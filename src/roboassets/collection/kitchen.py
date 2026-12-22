"""Cutlery, hollow cookware and tableware. Origin of each vessel is its base."""

from math import cos, pi, sin

from .parts import orbit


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
            m.tube(
                s,
                [6, 8, 8, 6, 1],
                (sign * 22, -25, 0),
                (0, 0, sign * 2),
                (-sign * 6, 23, sign * 2),
                (-sign * 5, 67, sign * 2),
                (-sign * 2, 105, sign * 2),
            )
            m.box(s, -sign * 3, 46, sign * 2, 7, 84, 2)
        m.cylinder("chrome", 0, 0, 0, 8, 14)
        m.box(k, 0, 0, 7, 9, 1, 1)
        m.grasp(i)
    elif key == "swivel_peeler":
        m.mass = 82
        grip(104, 14)
        for x in (-7, 7):
            m.box(s, x, 40, 0, 8, 74, 1.6)
        for y in (3, 76):
            m.cylinder(s, 0, y, 0, 3, 24, "x")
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
        for i in range(8):
            a = i * pi / 8
            pts = [
                (cos(a) * sin(u) * 32, 1 + 153 * (0.5 - 0.5 * cos(u)), sin(a) * sin(u) * 32)
                for u in [2 * pi * j / 40 for j in range(40)]
            ]
            m.tube(s, 1.35, *pts, closed=True, sides=8)
    elif key == "soup_ladle":
        m.mass = 214
        grip(132)
        m.tube(s, 6, (0, 0, 0), (0, 123, 0), (0, 162, -36))
        m.turn(
            s,
            0,
            204,
            -82,
            [
                (0, 0),
                (17, 4),
                (31, 15),
                (43, 30),
                (47, 45),
                (45, 45),
                (41, 31),
                (30, 17),
                (16, 6),
                (0, 2),
            ],
        )
        m.loop(s, 0, 204, -37, 92, 92, 1.8)
    elif key == "silicone_spatula":
        m.mass = 115
        grip(133, 11)
        m.box("steel", 0, 29, 0, 16, 62, 7)
        m.box("c74232", 0, 99, 0, 57, 99, 11, 5)
        m.oval("c74232", 0, 142, 0, 57, 27, 10)
        m.box("aa3026", 0, 77, 5, 24, 50, 4)
    elif key == "serving_tongs":
        m.mass = 151
        m.cylinder(s, 0, 0, 0, 8, 18)
        for sign in (-1, 1):
            m.tube(s, 6, (0, 0, 0), (sign * 16, 92, 0), (sign * 33, 183, 0))
            m.tube(g, 8, (sign * 5, 30, 0), (sign * 20, 119, 0))
            m.oval(s, sign * 34, 195, 0, 12, 58, 33)
            for j in range(5):
                m.oval(s, sign * 30, 214, j * 6 - 12, 10, 18, 9)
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
            m.box(k, x, -r - 54, r, 12, 54, 4)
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
        m.tube(mat, 11, (r - 14, 0, h * 0.64), (r + 36, 0, h + 6))
        i = m.tube(
            k if mat != "iron" else mat,
            [13, 15, 13],
            (r + 21, 0, h + 3),
            (r + 84, 0, h + 17),
            (r + 154, 0, h + 25),
        )
        m.grasp(i, "y")
        m.loop(mat, r + 156, 0, h + 25, 32, 20, 5)
        if mat != "blackmetal":
            m.loop(mat, -r, 0, h - 5, 58, 90, 7)
        else:
            m.cylinder(s, 0, 0, 1, foot, 3)
    elif key in ("enameled_dutch_oven", "pressure_cooker"):
        pressure = key == "pressure_cooker"
        mat, h, r, m.mass = (s, 160, 112, 3080) if pressure else ("enamel", 118, 131, 5340)
        vessel(mat, r, h, r - 12, 6)
        for a in (-1, 1):
            m.loop(k if pressure else mat, a * r, 0, h - 20, 76, 84, 10)
        m.oval(mat, 0, 0, h + 5, r * 2.08, r * 2.08, 32)
        m.loop("iron", 0, 0, h, 2 * r, 2 * r, 2)
        m.cylinder(k if pressure else s, 0, 0, h + 29, 18, 23)
        m.cylinder(s, 0, 0, h + 41, 26, 8)
        if pressure:
            m.grasp(m.box(k, r + 59, 0, h + 3, 162, 36, 27, 10), "y")
            m.cylinder("brass", 0, -50, h + 23, 8, 27)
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
        m.tube(s, [13, 7], (-45, 0, 142), (-68, 0, 165))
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
                (12, 0),
                (15, 9),
                (10, 67),
                (27, 75),
                (27, 83),
                (20, 84),
                (24, 106),
                (15, 126),
                (3, 145),
                (0, 145),
            ],
        )
        for x, y in orbit(12, 23):
            m.tube(
                "maple", [3, 4, 1], (x * 0.89, y * 0.89, 84), (x, y, 106), (x * 0.22, y * 0.22, 141)
            )
    elif key == "chopping_block":
        m.mass = 2850
        for j in range(12):
            m.box(("maple", "wood", "maple", "oak")[j % 4], 0, j * 24, 18, 420, 24, 36, 1)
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
