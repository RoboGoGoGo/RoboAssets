"""Reference-specific profiles and assemblies, fitted to the product envelope in ikea.fit."""

from math import cos, pi, sin

from .housewares import corners, rail, rim, shell, slab
from .parts import orbit

metal = "steel"
dark = "blackmetal"


def build(m, kind, c):
    box = m.box
    cyl = m.cylinder
    ball = m.oval
    if kind == "solklint":
        slab(m, "brass", 47, 62, 94, 5)
        for z in (6, 88):
            rim(m, "gold", z, 61, 1.4)
        cyl("brass", 0, 0, 101, 34, 19)
        ball("opal", 0, 0, 150, 63, 63, 105)
        shell(
            m,
            "glass",
            [
                (32, 95),
                (51, 102),
                (68, 127),
                (73, 154),
                (73, 208),
                (67, 246),
                (55, 262),
                (28, 271),
                (4, 272),
                (4, 269),
                (27, 268),
                (53, 259),
                (64, 244),
                (70, 208),
                (70, 154),
                (65, 128),
                (47, 104),
                (31, 99),
            ],
            closed=True,
            flutes=31,
            relief=0.026,
        )
    elif kind == "pink_globe":
        slab(m, "white", 16, 78, 32, 6)
        ball(c, 0, 0, 125, 254, 254, 226)
        for x, y in orbit(6, 111):
            ball("opal", x, y, 122, 38, 38, 104)
    elif kind in ("tripod", "column", "bands", "drum_floor"):
        low, high, base = {
            "tripod": (178, 67, 289),
            "column": (101, 101, 200),
            "bands": (89, 89, 9),
            "drum_floor": (254, 254, 1350),
        }[kind]
        height = 1600 if kind == "drum_floor" else 1350
        if kind == "drum_floor":
            box("brass", 0, 0, 11, 300, 300, 22, 4)
            cyl("brass", 0, 0, 701, 11, 1380)
            cyl("brass", 0, 0, 1478, 9, 294)
        else:
            for x, y in orbit(3, low * 0.9):
                rail(
                    m,
                    "maple" if kind == "tripod" else dark,
                    10,
                    (1.38 * x, 1.38 * y, 6),
                    (x, y, base + 15),
                    (x * 0.65, y * 0.65, base + 76),
                )
                rail(m, metal, 4, (x, y, base + 3), (0, 0, base + 14))
        shell(
            m,
            c,
            [(low, base), (high, height), (high - 4, height), (low - 4, base)],
            closed=True,
            flutes=48 if kind == "tripod" else 0,
            relief=0.015,
        )
        for z, r in [(base + 5, low), (height - 5, high)]:
            rim(m, c, z, r, 6)
        if kind == "bands":
            for z in (451, 898):
                slab(m, metal, z, 90, 9)
        for x, y in orbit(3, low):
            rail(m, metal, 3, (x, y, base + 6), (0, 0, base + 32))
        cyl("opal", 0, 0, base + 47, 33, 78)
    elif kind == "portable":
        slab(m, "brass", 10, 64, 20, 3)
        rail(m, c, 5, (23, 0, 18), (23, 0, 218), (23, 0, 262), (-59, 0, 262), (-59, 0, 211))
        rail(m, c, 3, (23, 0, 143), (23, 0, 230), (85, 0, 230), (85, 0, 163))
        cyl(c, -59, 0, 215, 13, 18)
        ball("opal", -59, 0, 183, 76, 76, 79)
    elif kind in ("ceiling", "flush", "spot"):
        slab(m, c, 85, 101, 28, 7)
        if kind == "spot":
            cyl(c, 0, 0, 44, 75, 78)
            cyl(dark, 0, 0, 5, 64, 11)
            cyl("opal", 0, 0, 1, 54, 9)
        else:
            slab(m, c, 49, 180, 52, 12)
            slab(m, "opal", 24, 173, 33, 15)
            if kind == "ceiling":
                ball("opal", 0, 0, 24, 354, 354, 49)
    elif kind in ("petals", "twisted", "dome", "lantern", "cloud"):
        if kind != "twisted":
            profile = [(201, 0), (199, 28), (178, 74), (134, 112), (74, 138), (20, 147)]
            if kind != "dome":
                profile = [
                    (33, 0),
                    (91, 12),
                    (157, 49),
                    (189, 107),
                    (198, 185),
                    (182, 264),
                    (129, 323),
                    (31, 353),
                ]
            flutes = {"cloud": 41, "lantern": 10, "dome": 0, "petals": 7}[kind]
            shell(
                m,
                c,
                profile + [(r - 4, z) for r, z in reversed(profile)],
                closed=True,
                flutes=flutes,
                relief=0.093 if kind == "petals" else 0.028,
                twist=0.002 if kind == "cloud" else 0,
            )
            for x, y in orbit(3, profile[-1][0]):
                rail(m, metal, 2, (0, 0, profile[-1][1]), (x, y, profile[-1][1]))
            if kind == "dome":
                for i in range(8):
                    t = i / 8
                    rim(m, c, 147 * t, 201 * (1 - t * t) ** 0.5, 8)
        else:
            for i in range(62):
                t = 2 * pi * i / 62
                rail(
                    m,
                    c,
                    5,
                    (0, 0, 95),
                    (320 * cos(t), 157 * sin(t), 165 + 42 * cos(t)),
                    (310 * cos(t), 158 * sin(t), 95 - 56 * cos(t)),
                    (0, 0, 90),
                )
        cyl(metal, 0, 0, 95 if kind == "twisted" else profile[-1][1], 17, 13)
    elif kind in ("wing", "skirt", "skirt_foot", "club", "roundback", "sleeper"):
        wide = kind == "wing"
        if kind == "skirt_foot":
            box(c, 0, -630, 151, 650, 480, 302, 36)
            m.add(c, (0, -630, 350), (662, 491, 150), "cushion", 2, 0.14)
            kind = "skirt"
        if kind == "skirt":
            box(c, 0, 0, 145, 820, 790, 280, 34)
            for x in (-370, 370):
                box(c, x, 0, 280, 109, 795, 543, 39)
        else:
            for x, y in corners(683, 645):
                cyl("oak", x, y, 90, 28, 180)
        box(c, 0, 0, 218, 793, 754, 148, 66)
        m.add(c, (0, -40, 351), (657 if kind != "sleeper" else 791, 705, 180), "cushion", 2, 0.12)
        h = 920 if wide else 801
        box(c, 0, 327, h * 0.63, 796, 161, h * 0.78, 78)
        m.add(c, (0, 242, h * 0.69), (675, 159, h * 0.57), "cushion", 1, 0.44)
        if kind != "sleeper":
            for x in (-354, 354):
                box(c, x, -45, 430, 135, 686, 345, 63)
                if wide:
                    ball(c, x, 206, 774, 118, 289, 348)
                else:
                    cyl(c, x, 0, 565, 93, 775, "y")
        if wide:
            for x in (-170, 0, 170):
                cyl(c, x, 163, 715, 12, 20, "y")
    elif kind in ("lounge_frame", "sled", "woven_bench"):
        w = 1060 if kind == "woven_bench" else 510
        z = 445 if kind != "lounge_frame" else 358
        for x in (-w / 2, w / 2):
            rail(
                m,
                dark if kind == "sled" else "maple",
                12 if kind == "sled" else 20,
                (x, 206, z),
                (x, 252, 15),
                (x, -227, 15),
                (x, -203, z),
                (x, 205, z),
            )
            if kind != "sled":
                rail(
                    m,
                    "maple",
                    18,
                    (x, -206, z - 15),
                    (x, -206, z + 198),
                    (x, 199, z + 198),
                    (x, 207, z),
                )
        box(c, 0, 0, z, w + 24, 502, 66, 32)
        if kind == "woven_bench":
            for i in range(41):
                x = i * 25 - 500
                rail(
                    m,
                    c,
                    9,
                    (x, -236, z - 15),
                    (x, -242, z + 40),
                    (x, 246, z + 40),
                    (x, 263, z + 376),
                    (x, 188, z + 370),
                    (x, 199, z),
                )
            cyl(c, 0, 205, z + 341, 14, w, "x")
        else:
            m.add(c, (0, 0, z + 34), (w, 473, 92), "cushion", 2, 0.22)
            m.add(c, (0, 192, z + 225), (w + 34, 125, 439), "cushion", 1, 0.88)
            if kind == "sled":
                for x in (-w / 2, w / 2):
                    box(c, x, 52, z + 130, 68, 352, 246, 33)
            else:
                cyl(c, 0, 154, z + 414, 67, w, "x")
    elif kind == "three_leg":
        slab(m, c, 430, 180, 29, 9)
        for x, y in orbit(3, 148):
            rail(m, c, 18, (x * 1.32, y * 1.32, 10), (x, y, 416), (x * 0.62, y * 0.62, 425))
    elif kind == "ratchet":
        slab(m, c, 17, 151, 33, 9)
        slab(m, c, 428, 151, 37, 11)
        box(c, 0, 0, 227, 68, 80, 397, 6)
        for i in range(8):
            box(c, 31, 0, 101 + i * 34, 24, 76, 19, 4)
        box("255299", 31, -43, 276, 157, 21, 58, 9)
        cyl(metal, -19, -53, 276, 12, 11, "y")
    elif kind in ("sonhult", "elliptic", "outdoor_nest", "loop_table"):
        for small in (False, True):
            x = 391 if small else 0
            h = 360 if small else 435
            w = 617 if small else 552
            d = 395 if small else 529
            if kind in ("elliptic", "loop_table"):
                slab(
                    m,
                    dark if small else c,
                    h,
                    w / 2,
                    30,
                    6,
                    x=x,
                    aspect=0.65,
                    power=0.56 if kind == "loop_table" else 1,
                )
            else:
                mat = c
                if small and kind == "sonhult":
                    mat = "eabd30" if c == "maple" else dark
                box(mat, x, 0, h, w, d, 31, 14)
                if kind == "outdoor_nest":
                    for k in range(8):
                        box(dark, x, (k - 3.5) * d / 8, h + 16, w, 4, 2)
            if kind == "loop_table":
                for y in (-88, 88):
                    rail(
                        m, c, 8, (x - 190, y, h), (x - 190, y, 7), (x + 200, y, 7), (x + 200, y, h)
                    )
            else:
                for a, b in corners(w * 0.73, d * 0.43 if kind == "elliptic" else d * 0.78):
                    cyl(
                        c if kind == "elliptic" and not small else dark,
                        x + a,
                        b,
                        h / 2,
                        31 if kind == "elliptic" else 14,
                        h,
                    )
    else:
        from . import ikea_tableware

        ikea_tableware.build(m, kind, c)
