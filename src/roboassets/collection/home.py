"""Household, grooming, cleaning and carry items with static textile surfaces."""

from math import cos, pi, sin

from .parts import orbit


def shoe(m, boot):
    mat = "leather" if boot else "navy"
    sole = "rubber" if boot else "white"
    for j in range(2):
        m.oval(sole, 0, 0, 14 + 12 * j, 289, 109, 34)
        m.oval(sole, -94, 0, 14 + 12 * j, 105, 93, 32)
    m.oval(mat, 33, 0, 51, 230, 108, 59, 2, 0.02)
    m.oval(mat, -57, 0, 72, 146, 104, 97, 2, 0.03, 0.3)
    h = 144 if boot else 105
    m.box(mat, -91, 0, h * 0.56, 100, 97, h * 0.88, 36)
    m.loop("hide", -91, 0, h, 82, 79, 9)
    m.oval("black", -91, 0, h - 3, 83, 74, 16)
    m.oval("mesh", -21, 0, 94, 92, 64, 54, tilt=-0.36)
    for i in range(6):
        x = -30 + 12 * i
        z = 110 - i * 6.65
        m.tube("canvas", 2, (x, -27, z - 11), (x + 6, 0, z + 3), (x + 12, 27, z - 13))
        for a in (-1, 1):
            m.oval("brass" if boot else "white", x, 26 * a, z - 18, 10, 12, 20)
    for i in range(11):
        m.box("rubber", -126 + 24 * i, 0, 2, 13, 67, 8, 3)


def build(m, key):
    k, w, s = "black", "white", "steel"
    if key == "steam_iron":
        m.mass = 1520
        for z, mat in [(4, "chrome"), (14, s), (27, k)]:
            m.tube(
                mat,
                [46, 58, 48, 30, 4],
                (-77, 0, z),
                (-21, 0, z),
                (54, 0, z),
                (93, 0, z),
                (133, 0, z),
                sides=18,
            )
        m.box(k, -39, 0, 61, 119, 78, 66, 24)
        m.grasp(
            m.tube(k, 15, (-91, 0, 63), (-83, 0, 133), (12, 0, 142), (61, 0, 123), (87, 0, 50)), "y"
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
        m.cylinder("iron", 91, 0, 0, 30, 15, "x")
        m.cylinder(k, 100, 0, 0, 25, 3, "x")
        m.box("ae2832", -7, 0, -72, 12, 17, 33)
        m.tube("rubber", 4, (-28, 0, -127), (-29, 0, -161), (-54, 1, -179))
    elif key == "electric_shaver":
        m.mass = 184
        m.tube(k, [21, 27, 21, 28], (0, 0, 0), (0, 0, 34), (0, 2, 99), (0, 7, 127))
        m.cylinder(s, 0, -24, 69, 9, 5, "y")
        for x, y in orbit(3, 18, pi / 2):
            m.cylinder("iron", x, y + 4, 140, 20, 25)
            m.ring(s, x, y + 4, 154, 16, 6, 8)
            m.cylinder("mesh", x, y + 4, 156, 9, 5)
    elif key == "electric_toothbrush":
        m.mass = 121
        m.turn(w, 0, 0, 0, [(0, 0), (12, 0), (15, 12), (12, 122), (10, 146), (0, 146)])
        m.cylinder("254c95", 0, -12, 94, 7, 4, "y")
        m.cylinder(s, 0, 0, 145, 10, 4)
        m.tube(w, [8, 5, 5], (0, 0, 145), (0, 0, 185), (0, 0, 210))
        m.cylinder(w, 0, 0, 209, 9, 8, "y")
        for x, z in orbit(12, 6):
            m.cylinder("4c9fa6" if x > 0 else w, x, -9, z + 209, 1.56, 13, "y", 10)
    elif key == "hairbrush":
        m.mass = 151
        m.box(k, 0, 0, 0, 81, 122, 21, 10)
        m.oval("hide", 0, 0, 9, 77, 118, 18)
        m.grasp(m.tube(k, [14, 10, 15], (0, -166, 0), (0, -99, 0), (0, -52, 0)))
        for x in range(-3, 4):
            for y in range(-5, 6):
                if (x / 3.6) ** 2 + (y / 5.6) ** 2 < 1:
                    m.cylinder(s, x * 10, y * 10, 24, 1.15, 25, sides=8)
                    m.oval("b64c67", x * 10, y * 10, 37, 4, 4, 4)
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
            m.box(w, 0, -45, 69, 44, 3, 54)
        else:
            m.mass = 2620
            m.grasp(
                m.tube(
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
    elif key == "toilet_brush":
        m.mass = 246
        m.turn(k, 0, 0, 0, [(0, 0), (48, 0), (56, 116), (52, 116), (44, 6), (0, 6)])
        m.cylinder("mesh", 0, 0, 71, 46, 131)
        m.grasp(m.cylinder(k, 0, 0, 242, 9, 256))
        m.cylinder("iron", 0, 0, 364, 14, 55)
    elif key == "dustpan":
        m.mass = 314
        m.box(k, 0, 0, 2, 314, 215, 6)
        for a in (-1, 1):
            m.box(k, a * 152, 7, 23, 9, 197, 45)
        m.box(k, 0, 102, 22, 306, 12, 47)
        m.box("rubber", 0, -109, 2, 313, 16, 4)
        m.grasp(m.tube(k, 15, (0, 94, 34), (0, 151, 65), (0, 246, 75)))
        m.loop(k, 0, 249, 74, 32, 41, 6)
    elif key == "floor_mop":
        m.mass = 710
        m.grasp(m.cylinder("b82b24", 0, 0, 729, 12, 1210))
        m.cylinder("rubber", 0, 0, 1342, 16, 128)
        m.cylinder("b82b24", 0, 0, 133, 40, 68)
        for x, y in orbit(30, 89):
            m.tube(
                "canvas",
                8,
                (x * 0.32, y * 0.32, 107),
                (x * 0.68, y * 0.69, 59),
                (x, y, 14),
                (x * 1.29, y * 1.29, 8),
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
            for j in range(-7, 8):
                m.box(mat, j * 30, 160 * a, 147, 11, 11, 271)
            for j in range(-5, 6):
                m.box(mat, a * 214, j * 30, 147, 11, 11, 271)
            m.tube(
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
            m.tube("maple", [16, 14, 9], (0, 0, 87), (130 * a, 0, 42), (205 * a, 0, 0))
        m.cylinder("maple", 0, 0, 0, 7, 403, "x")
        m.tube(
            s,
            3,
            (0, 0, 89),
            (0, 0, 134),
            *((-27 * cos(j * 0.22), 0, 139 + 27 * sin(j * 0.22)) for j in range(19)),
        )
    elif key == "folded_towel":
        m.mass = 464
        for j in range(4):
            m.box("navy", j % 2 * 6, 0, 12 + j * 21, 352, 277, 24, 11)
            m.box("mesh", 139, 0, 24 + j * 21, 24, 271, 2)
            for x in (118, 162):
                m.box("fabric", x, 0, 24 + j * 21, 4, 267, 2)
    elif key == "toilet_paper":
        m.mass = 195
        m.ring("canvas", 0, 0, 51, 22, 102, 19)
        m.ring(w, 0, 0, 51, 62, 102, 21)
        for x in range(25, 61, 5):
            m.loop("canvas", 0, 0, 102, x * 2, x * 2, 0.23)
        m.box(w, 60, 44, 51, 3, 99, 102)
    elif key == "tissue_box":
        m.mass = 210
        m.box("7bb3bc", 0, 0, 66, 119, 119, 132, 5)
        m.oval("iron", 0, 0, 132, 95, 41, 6)
        for i in range(-2, 3):
            m.oval(w, i * 11, 0, 156, 34, 14, 81, tilt=i * 0.43)
    elif key in ("wall_clock", "alarm_clock"):
        desk = key == "alarm_clock"
        rad = 54 if desk else 190
        m.mass = 289 if desk else 1150
        m.cylinder(k, 0, 0, 0, rad, 44, "y")
        m.cylinder(w, 0, -22, 0, rad * 0.92, 4, "y")
        for x, z in orbit(12, rad * 0.82):
            m.tube(k, rad * 0.019, (x, -25, z), (0.91 * x, -25, 0.91 * z))
        for x, z in [(-0.42, 0.31), (0.63, 0.33), (0.12, -0.67)]:
            m.tube("af291c" if z < 0 else k, rad * 0.021, (0, -29, 0), (x * rad, -29, z * rad))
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
        m.oval("345451", 0, -18, -72, 166, 4, 65)
    elif key == "tabletop_mirror":
        m.mass = 530
        m.cylinder(s, 0, 0, 7, 67, 12)
        m.cylinder(s, 0, 0, 86, 7, 151)
        m.loop(s, 0, 0, 231, 193, 193, 6, "y")
        m.cylinder("mirror", 0, 0, 231, 94, 11, "y")
        for a in (-1, 1):
            m.tube(s, 4, (0, 0, 117), (a * 105, 0, 162), (a * 105, 0, 231))
    elif key == "scented_candle":
        m.mass = 275
        m.ring("glass", 0, 0, 40, 38, 80, 34)
        m.cylinder("ceramic", 0, 0, 34, 34, 68)
        m.tube("bark", 1, (0, 0, 67), (1, 0, 79))
    elif key == "backpack":
        m.mass = 520
        m.grasp(m.box("navy", 0, 0, 211, 313, 164, 420, 78))
        m.box("navy", 0, -86, 129, 263, 92, 171, 43)
        m.box("hide", 0, -122, 191, 226, 8, 12)
        m.box("canvas", 0, -86, 305, 96, 11, 47)
        for a in (-1, 1):
            m.tube(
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
        m.oval("navy", 0, 0, 54, 191, 197, 126, 6, 0.019)
        m.oval("navy", 0, -118, 14, 181, 130, 14)
        m.loop("mesh", 0, 0, 13, 172, 175, 5)
        m.oval("fabric", 0, 0, 117, 17, 17, 8)
        for x, y in orbit(6, 60):
            m.oval(k, x, y, 102, 6, 6, 5)
    elif key == "running_shoe":
        m.mass = 278
        shoe(m, False)
    elif key == "umbrella":
        m.mass = 447
        m.cylinder(s, 0, 0, 385, 4.4, 769)
        m.tube(
            "mesh", [7, 47, 36, 13], (0, 0, 112), (0, 0, 172), (0, 0, 429), (0, 0, 734), sides=24
        )
        m.cylinder(k, 0, 0, 324, 43, 39)
        m.tube(k, 12, (0, 0, 120), (0, 0, 35), (16, 0, 11), (43, 0, 11), (56, 0, 33), (56, 0, 55))
        m.cylinder(k, 0, 0, 748, 9, 51)
    elif key == "sunglasses":
        m.mass = 39
        for a in (-1, 1):
            m.loop(k, 34 * a, 0, 0, 41, 57, 3.8, "y")
            m.oval("192d27", 34 * a, 0, 0, 56, 5, 41)
            m.tube(k, 3.6, (62 * a, 0, 14), (68 * a, 5, 13), (68 * a, 102, 8), (62 * a, 136, -7))
            m.oval(s, a * 59, -3, 9, 6, 3, 3)
        m.tube(k, 3.5, (-9, 0, 7), (0, 0, 11), (9, 0, 7))
