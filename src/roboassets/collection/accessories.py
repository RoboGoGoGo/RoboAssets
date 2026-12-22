"""Utensil heads, hand tools, brushes and cleaning accessories."""

from math import cos, pi, sin

from .housewares import rail, rim, slab, tub, vessel
from .parts import orbit

steel = "steel"
black = "blackmetal"


def build(m, k, c):
    b = m.box
    cyl = m.cylinder
    if k == "tape":
        b(c, 0, 0, 41, 82, 37, 78, 17)
        cyl(black, 0, -18, 44, 29, 5, "y")
        cyl("steel", 0, -21, 44, 19, 4, "y")
        b(steel, -111, 0, 8, 159, 21, 3)
        b(black, -189, 0, 6, 4, 22, 11)
        for i in range(28):
            b(black, -184 + i * 5, 7, 9, 1, 7 if i % 5 == 0 else 4, 1)
    elif k == "corkscrew":
        m.loop(c, 0, 0, 146, 34, 21, 4, "y")
        cyl(c, 0, 0, 105, 5, 65)
        rail(
            m,
            "iron",
            1.4,
            *[(5 * cos(i * pi / 8), 5 * sin(i * pi / 8), 81 - i * 0.56) for i in range(127)],
        )
        cyl(c, 0, 0, 88, 12, 21)
        for sign in (-1, 1):
            rail(m, c, 4, (0, 0, 86), (sign * 19, 0, 83), (sign * 19, 0, 9), (0, 0, 10))
            rail(m, c, 5, (sign * 15, 0, 96), (sign * 31, 0, 86), (sign * 27, 0, 18))
            cyl("iron", sign * 18, 0, 88, 8, 12, "y")
        m.ring(c, 0, 0, 9, 22, 9, 12)
    elif k in ("hoop", "square_cutter"):
        if k == "hoop":
            m.ring(c, 0, 0, 21, 50, 41, 48)
            rim(m, c, 39, 50, 2)
        else:
            for x in (-43, 43):
                b(c, x, 0, 15, 2, 88, 30)
                b(c, 0, x, 15, 88, 2, 30)
    elif k in ("clip_grip", "pouch", "pin"):
        if k == "pin":
            for sign in (-1, 1):
                rail(m, c, 4, (0, -43, sign * 9), (0, 2, sign * 2), (0, 36, sign * 3))
            m.ring(steel, 0, 0, 0, 9, 12, 6, "x")
        else:
            b(c, 0, 0, 44, 90, 14, 81, 6)
            b(c, 0, 0, 84, 99, 21, 13)
            if k == "clip_grip":
                b(c, 0, 0, 98, 42, 15, 27, 7)
                cyl("iron", 0, -7, 101, 4, 3, "y")
    elif k in (
        "spoon",
        "measure",
        "scoop",
        "spatula",
        "brush",
        "masher",
        "grill_brush",
        "slotted",
        "sharpener",
        "shovel",
    ):
        metal = (
            c if c in (steel, "brass", "powder", "acacia", "maple", "walnut", "black") else "steel"
        )
        b(c, 0, -63, 13, 21, 152, 19, 8)
        cyl("iron", 0, -124, 22, 4, 2)
        if k in ("spoon", "measure", "scoop"):
            b(c, 0, 32, 14, 14, 58, 9, 4)
            vessel(
                m,
                c,
                [(11, 0), (21, 6), (27, 15), (29, 21)],
                pos=(0, 82, 0),
                aspect=1.32 if k == "spoon" else 1,
                power=0.47 if k == "scoop" else 1,
                gauge=2,
                base=3,
            )
        elif k == "masher":
            for s in (-1, 1):
                rail(m, steel, 3, (0, 2, 11), (s * 37, 56, 11), (s * 37, 138, 11))
            rail(m, steel, 3, *[(i * 9 - 36, 137, 13 * (-1) ** i) for i in range(9)])
        elif k in ("grill_brush", "brush"):
            wide = k == "grill_brush"
            if wide:
                for s in (-1, 1):
                    rail(m, steel, 4, (0, 0, 13), (s * 65, 121, 13), (s * 64, 138, 13))
                cyl(steel, 0, 132, 13, 6, 156, "x")
                for i in range(25):
                    cyl("iron", 6 * i - 72, 132, 13, 18, 4, "x")
            else:
                b(c, 0, 34, 13, 54, 56, 21, 6)
                for x in range(-24, 25, 4):
                    for z in (8, 17):
                        cyl(c, x, 91, z, 2.1, 74, "y")
        elif k == "sharpener":
            cyl(c, 0, 72, 13, 7, 140, "y")
            cyl(c, 0, 4, 13, 21, 9, "y")
        else:
            b(metal, 0, 38, 12, 13, 74, 8)
            m.plate(
                c if k == "shovel" else metal,
                [(-12, 54), (12, 54), (37, 81), (46, 147), (-46, 147), (-37, 81)],
                11,
                6,
            )
            if k == "slotted":
                for i in range(-3, 4):
                    b(black, i * 10, 109, 14, 4, 39, 1)
            if k == "shovel":
                m.loop(c, 0, -158, 13, 67, 54, 6)
                for x in (-33, 33):
                    b(c, x, 103, 19, 6, 73, 21)
    elif k == "whisk":
        b("maple", 0, -64, 0, 23, 139, 20, 8)
        cyl("umber", 0, -113, 10, 4, 2)
        cyl(c, 0, 7, 0, 12, 22, "y")
        for i in range(6):
            x, z = cos(i * pi / 6), sin(i * pi / 6)
            end = 161 - i * 3
            rail(
                m,
                c,
                2.2,
                (x * 7, 12, z * 7),
                (x * 36, 121, z * 36),
                (x * 26, end, z * 26),
                (-x * 26, end, -z * 26),
                (-x * 36, 121, -z * 36),
                (-x * 7, 12, -z * 7),
            )
    elif k in ("tongs", "bamboo_tongs", "grill_tongs"):
        if k == "bamboo_tongs":
            b(c, 0, 0, 200, 13, 16, 57, 3)
            for side in (-1, 1):
                b(c, side * 5, 0, 200, 6, 16, 57, 2)
                rail(m, c, 4, (side * 5, 0, 198), (side * 14, 0, 14))
                b(c, side * 14, 0, 24, 7, 14, 46, 3)
        else:
            rail(m, c, 3, (-21, 0, 35), (-4, 0, 306), (4, 0, 306), (21, 0, 35))
            for side in (-1, 1):
                m.oval(c, side * 21, 0, 33, 6, 25, 65)
                if k == "grill_tongs":
                    rail(m, black, 6, (side * 13, 0, 163), (side * 7, 0, 259))
            if k == "grill_tongs":
                m.loop(c, 0, 0, 317, 21, 29, 3, "y")
    elif k == "refill":
        m.ring("paperboard", 0, 0, 52, 17, 104, 15)
        m.ring(c, 0, 0, 52, 25, 103, 16)
    elif k == "mop":
        b(c, 0, 0, 11, 327, 135, 22, 10)
        b("white", 0, 0, 24, 301, 99, 15, 7)
        cyl("white", 0, 0, 42, 18, 63, "x")
        cyl(steel, 0, 0, 627, 11, 1163)
        cyl("white", 0, 0, 1176, 14, 162)
        cyl(c, 0, 0, 887, 14, 53)
    elif k == "opener":
        for x in (-12, 12):
            cyl(c, x, 0, 18, 9, 141, "y")
            b(c, x, 77, 18, 20, 33, 18)
        cyl("iron", 0, 69, 19, 12, 34)
        b("steel", 0, 69, 38, 11, 45, 6)
        cyl(steel, 0, 69, 48, 5, 21)
        for side in (-1, 1):
            m.oval(steel, side * 10, 69, 57, 24, 14, 7)
        cyl("iron", 17, 69, 18, 9, 6, "x")
        cyl(steel, 0, 91, 8, 13, 5)
    elif k in ("grater", "slicer"):
        b(c, 0, 0, 13, 94, 237, 18, 8)
        if k == "grater":
            b(steel, 0, -11, 22, 83, 188, 6, 2)
            for i in range(8):
                for j in range(5):
                    m.oval("iron", j * 14 - 28, i * 22 - 88, 25, 8, 12, 2)
        else:
            rail(m, steel, 6, (-40, 0, 23), (40, 39, 23))
            b(c, 0, 69, 34, 61, 43, 28, 11)
        m.loop(c, 0, 126, 12, 76, 42, 6)
    elif k == "shaker":
        vessel(m, c, [(32, 0), (35, 5), (47, 153)], base=4)
        slab(m, steel, 156, 47, 9)
        m.oval(steel, 0, 0, 159, 88, 88, 61)
        slab(m, c, 194, 22, 32, 4)
    elif k in ("broom_pan", "short_pan"):
        b(c, 0, 0, 5, 271, 182, 9)
        b(c, 0, 86, 33, 270, 14, 66)
        for x in (-129, 129):
            b(c, x, 0, 21, 14, 179, 41)
        if k == "broom_pan":
            cyl(steel, 0, 85, 447, 12, 872)
            cyl(c, 0, 85, 848, 16, 84)
        else:
            rail(m, c, 16, (0, 72, 28), (0, 144, 61), (0, 240, 62))
    elif k == "refill":
        m.ring(c, 0, 0, 52, 28, 104, 18)
        m.ring("paperboard", 0, 0, 52, 18.5, 105, 16)
    elif k in ("scrub", "scrub_round"):
        if k == "scrub":
            b("white", 0, 0, 9, 114, 52, 17, 8)
            for x in range(-45, 46, 10):
                for y in range(-17, 18, 8):
                    cyl(c, x, y, 25, 4, 25)
        else:
            cyl(c, 0, 0, 47, 12, 91)
            for z in range(13, 85, 14):
                for x, y in orbit(13, 42, z * 0.13):
                    rail(m, c, 6, (0, 0, z), (x, y, z + 5))
    elif k == "sloped_bin":
        tub(m, c, 0, 0, 0, 311, 208, 85, 14)
        tub(m, c, 0, 25, 142, 311, 161, 62, 14)
        for x in (-145, 145):
            b(c, x, 68, 131, 18, 67, 177)
    else:
        from . import playroom

        playroom.build(m, k, c)
