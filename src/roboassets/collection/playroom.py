"""Representative toy pieces and small play sets."""

from math import cos, pi, sin

from .housewares import corners, rail, slab, tub, vessel
from .parts import orbit


def build(m, k, c):
    b = m.box
    cyl = m.cylinder
    ball = m.oval
    if k == "train":
        b("maple", 0, 0, 17, 112, 33, 16, 5)
        b(c, 23, 0, 38, 33, 33, 34, 6)
        cyl(c, -16, 0, 31, 14, 53, "x")
        cyl("enamel", -33, 0, 42, 7, 16)
        for x, y in corners(68, 37):
            cyl("black", x, y, 11, 12, 7, "y")
            cyl("steel", x, y, 11, 4, 9, "y")
    elif k in ("track", "curve"):
        if k == "track":
            b(c, 0, 0, 7, 222, 40, 14)
            for y in (-11, 11):
                b("wood", 0, y, 14, 222, 4, 2)
            cyl(c, 115, 0, 7, 8, 14)
        else:
            for j in range(26):
                a = j * pi / 50
                b(c, 148 * cos(a), 148 * sin(a), 7, 24, 24, 14, 6)
            for r in (141, 155):
                rail(
                    m,
                    "wood",
                    2,
                    *[(r * cos(j * pi / 50), r * sin(j * pi / 50), 14) for j in range(26)],
                )
    elif k == "blocks":
        for x, col in ((-28, "maple"), (28, "green")):
            b(col, x, 0, 19, 21, 32, 38)
        b(c, 0, 0, 46, 82, 32, 19)
        cyl("yellow", 0, 0, 68, 13, 27)
    elif k == "groceries":
        tub(m, c, 0, 0, 0, 222, 145, 96, 9)
        for x, y in corners(169, 114):
            rail(m, c, 8, (x, y, 84), (x, y, 178), (0, y, 178))
        for i, col in enumerate(("leaf", "enamel", "orange", "green", "plum", "yellow")):
            x = i % 3 * 65 - 65
            y = i // 3 * 60 - 30
            ball(col, x, y, 73, 70, 66, 125)
            ball("leaf", x + 9, y, 136, 31, 11, 11)
    elif k in ("pastry", "biscuit"):
        if k == "biscuit":
            for z, col in [(6, "crust"), (13, "umber"), (21, "pastry")]:
                slab(m, col, z, 31, 9, 4)
        else:
            m.loop("pastry", 0, 0, 13, 58, 58, 15, n=64)
            m.loop(c, 0, 0, 18, 58, 58, 14, n=64)
            for i, (x, y) in enumerate(orbit(24, 29)):
                ball(("white", "blush", "mint")[i % 3], x, y, 32, 6, 3, 2)
    elif k in ("sofa", "stool"):
        for x, y in corners(119, 61):
            cyl("maple", x, y, 17, 6, 34)
        b(c, 0, 0, 39, 141, 81, 24, 9)
        if k == "sofa":
            b(c, 0, 34, 68, 145, 21, 59, 10)
            for x in (-65, 65):
                b(c, x, 0, 53, 17, 88, 39, 8)
            for x in (-27, 27):
                b(c, x, -5, 55, 55, 62, 18, 8)
    elif k == "road":
        slab(m, c, 6, 90, 12, 3, aspect=0.63, power=0.36)
        for s in (-1, 1):
            for x in range(-60, 61, 20):
                b("white", x, s * 41, 12, 11, 2, 1)
        slab(m, "leaf", 12, 57, 2, aspect=0.46, power=0.31)
    elif k in ("puppet", "frog", "blanket"):
        if k == "blanket":
            m.add(c, (0, 0, 13), (321, 300, 26), "cushion", 2, 0.13)
        else:
            ball(c, 0, 0, 55, 43, 42, 107)
        h = 49 if k == "blanket" else 120
        ball(c, 0, 0, h, 74, 62, 65)
        for x in (-21, 21):
            ball(c, x, 0, h + 24, 23, 18, 24)
            ball("white", x, -23, h + 12, 13, 12, 15)
            ball("black", x, -29, h + 12, 8, 8, 9)
        ball("black", 0, -32, h - 3, 10, 9, 8)
        if k == "puppet":
            for x in (-23, 23):
                ball(c, x, 0, 76, 26, 21, 34)
    elif k == "stamp":
        slab(m, c, 15, 29, 29)
        cyl(c, 0, 0, 38, 11, 23)
        ball(c, 0, 0, 46, 41, 41, 21)
    elif k == "pail":
        vessel(m, c, [(63, 0), (68, 6), (91, 128)], power=0.55, aspect=0.81)
        rail(m, "white", 5, (-89, 0, 114), (-91, 0, 201), (0, 0, 249), (91, 0, 201), (89, 0, 114))
    elif k == "lens":
        cyl("glass", 0, 0, 5, 25, 5)
        m.ring(c, 0, 0, 5, 29, 10, 24)
        b("orange", 0, -47, 6, 21, 51, 11, 5)
    elif k == "cards":
        for i in range(7):
            b(c if i % 2 == 0 else "celadon", 0, 0, i * 2 + 1, 71, 96, 2, 0.9)
        b("azure", 0, 0, 14, 5, 42, 1)
        b("azure", -4, 18, 14, 12, 5, 1)
    elif k == "apple":
        ball(c, 0, 0, 51, 102, 97, 97, 5, 0.034)
        ball("green", 14, 0, 98, 47, 19, 17)
        cyl("wood", 0, 0, 101, 5, 19)
        for i in range(5):
            ball("leaf", 41 + i * 7, 0, 45 + i * i * 3, 29, 27, 31)
        for y in (-13, 13):
            ball("black", 72, y, 96, 6, 6, 7)
    elif k == "ball":
        for x, col in ((-24, "glove"), (0, c), (24, "denim")):
            ball(col, x, 0, 52, 58, 103 if not x else 92, 103 if not x else 92)
    elif k == "mobile":
        for i, col in enumerate(("azure", "yellow", "blush")):
            x = (i - 1) * 121
            z = 54 + i * 34
            ball(col, x, 0, z, 77, 77, 77)
            cyl("flax", x, 0, (z + 221) / 2, 3, 225 - z)
        cyl(c, 0, 0, 221, 6, 273, "x")
        cyl("flax", 0, 0, 271, 3, 107)
        m.loop(c, 0, 0, 341, 34, 34, 6, "y")
    elif k == "sandwich":
        for z, mat, h in (
            (11, c, 22),
            (25, "leaf", 9),
            (34, "enamel", 9),
            (45, "pastry", 14),
            (57, "moss", 11),
            (72, "cotton", 21),
        ):
            b(mat, 0, 0, z, 103, 96, h, 8)
    elif k == "divider":
        b(c, 0, 0, 183, 813, 21, 366, 8)
        for x in (-393, 393):
            b(c, x, -147, 183, 23, 312, 366, 8)
        for i in range(1, 6):
            b("fabric", i * 131 - 394, -10, 184, 9, 6, 356)
    elif k == "whale":
        ball(c, 0, 0, 36, 96, 72, 66)
        for y in (-21, 21):
            ball(c, 54, y / 2, 46, 49, 33, 17)
            ball("black", -34, y, 33, 8, 8, 8)
        ball("white", 0, 0, 17, 82, 64, 32)
    else:
        raise ValueError(k)
