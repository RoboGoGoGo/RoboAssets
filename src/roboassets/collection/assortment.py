"""Supplementary household forms. Local dimensions in mm before fitting."""

from math import cos, pi, sin

from .housewares import board, rail, rim, shell, slab, tub, vessel
from .parts import orbit

STEEL = "steel"
DARK = "powder"


def build(m, kind, c):
    def box(mat, x, y, z, w, d, h, b=2):
        return board(m, mat, x, y, z, w, d, h, b)

    cyl = m.cylinder
    if kind == "donut":
        m.loop(c, 0, 0, 51, 206, 206, 50, n=90)
        slab(m, c, 14, 99, 26, 8)
    elif kind in ("lampglass", "belljar"):
        slab(m, DARK, 14, 82, 27, 4)
        shell(
            m,
            "glass",
            [
                (76, 24),
                (78, 130),
                (72, 172),
                (59, 191),
                (29, 203),
                (8, 204),
                (8, 201),
                (26, 200),
                (57, 188),
                (69, 170),
                (75, 130),
                (73, 24),
            ],
            closed=True,
        )
        if kind == "lampglass":
            cyl(STEEL, 0, 0, 46, 26, 40)
            m.oval("opal", 0, 0, 96, 58, 58, 88)
        else:
            for i, (x, y) in enumerate(orbit(5, 43)):
                m.oval(("orange", "powder", "white")[i % 3], x, y, 57, 51, 51, 66)
    elif kind in ("twinlight", "dual", "archlight"):
        h = 1470 if kind != "dual" else 360
        slab(m, c, 12, 129 if h > 400 else 103, 24, 5)
        if kind == "archlight":
            rail(m, c, 10, (0, 0, 19), (0, 0, h - 70), (0, -500, h + 100), (0, -500, h - 32))
            shell(
                m,
                "flax",
                [(157, h - 210), (112, h), (108, h), (153, h - 210)],
                pos=(0, -500, 0),
                closed=True,
            )
            cyl(STEEL, 0, -500, h - 40, 22, 83)
            cyl(STEEL, 0, -500, h - 68, 5, 257, "x")
        else:
            cyl(c, 0, 0, h / 2, 10, h)
            for i, sign in enumerate([-1, 1]):
                z = h * (1 - 0.25 * i)
                rail(m, c, 7, (0, 0, z - 70), (sign * 115, 0, z - 70), (sign * 115, 0, z + 5))
                m.oval("opal", sign * 115, 0, z + 22, 147, 147, 147)
    elif kind == "matches":
        for sign in (-1, 0, 1):
            rail(m, "maple", 12, (sign * 112, 0, 0), (-sign * 112, 0, 480))
            m.oval(c, sign * 112, 0, 491, 46, 46, 91)
    elif kind == "ghost":
        m.oval("opal", 0, 0, 70, 112, 85, 135)
        for sign in (-1, 1):
            m.oval("opal", sign * 48, 0, 96, 33, 60, 43)
            m.oval(DARK, sign * 18, -39, 92, 9, 7, 11)
            m.oval("opal", sign * 29, 0, 30, 51, 72, 60)
    elif kind in ("drum", "shade", "globe", "shadecurve"):
        low = 198
        r = 145 if kind == "shade" else 198
        shell(
            m,
            c,
            [(low, 0), (r, 244), (r - 4, 244), (low - 4, 0)],
            closed=True,
            flutes=48 if kind == "shade" else 0,
            relief=0.015,
        )
        for level, radius in [(2, low), (242, r)]:
            rim(m, c, level, radius, 3)
        for x, y in orbit(3, r):
            rail(m, STEEL, 3, (0, 0, 168), (x, y, 242))
        cyl(STEEL, 0, 0, 167, 22, 29)
    elif kind == "star":
        for x, z in orbit(5, 194, pi / 2):
            rail(m, c, 18, (0, 0, 205), (x, 0, z + 205))
        m.oval(c, 0, 0, 205, 172, 62, 172)
    elif kind in ("taper", "candle", "snowman"):
        r = 9 if kind == "taper" else 38
        h = 217 if kind == "taper" else 108
        slab(m, c, h / 2, r, h, 3)
        cyl("iron", 0, 0, h + 4, 1.3, 10)
        if kind == "snowman":
            m.oval(c, 0, 0, 48, 120, 120, 112)
            slab(m, "moss", 108, 53, 30)
    elif kind in ("tea_light", "wax1", "wax2", "wax3", "covered1", "covered2", "covered3"):
        tea = kind == "tea_light"
        h = 38 if tea else 82
        vessel(m, STEEL if tea else "glass", [(40, 0), (42, 2), (44, h)], gauge=2, base=4)
        slab(m, c, (h - 6) / 2, 40, h - 12, 2)
        count = 1 if tea else int(kind[-1])
        for x, y in orbit(count, 17 if count > 1 else 0):
            cyl("stained_wood", x, y, h - 7, 1.1, 8)
        if kind.startswith("covered"):
            slab(m, "maple", h + 3, 45, 7, 2)
            slab(m, "cork", h - 1, 42, 2)
    elif kind == "umbrella":
        slab(m, DARK, 32, 325, 65, 12)
        cyl("iron", 0, 0, 1090, 26, 2180)
        shell(
            m,
            c,
            [(1240, 1840), (620, 2050), (30, 2210), (30, 2203), (620, 2043), (1240, 1833)],
            closed=True,
        )
        for x, y in orbit(8, 1239):
            rail(m, STEEL, 10, (0, 0, 2205), (x, y, 1837))
            rail(m, "iron", 8, (0, 0, 1500), (x * 0.5, y * 0.5, 2020))
        cyl(DARK, 0, 0, 2200, 43, 55)
    elif kind in (
        "disk",
        "roundmirror",
        "bar",
        "mirror",
        "panel",
        "pad",
        "ledge",
        "leg",
        "head",
        "ruler",
        "hoodfilter",
    ):
        if kind == "roundmirror":
            cyl(c, 0, 0, 302, 300, 26, "y", 84)
            cyl("mirror", 0, -13, 302, 291, 8, "y", 84)
        elif kind == "disk":
            slab(m, c, 15, 124, 28, 6)
            slab(m, DARK, 3, 113, 6)
            rim(m, c, 29, 113, 1.2)
        elif kind == "leg":
            cyl(c, 0, 0, 350, 21, 690)
            cyl(DARK, 0, 0, 8, 22, 15)
            box(c, 0, 0, 694, 95, 95, 5)
        elif kind in ("panel", "mirror", "head"):
            box(c, 0, 0, 425, 600, 29, 850, 4)
            box("mirror" if kind == "mirror" else c, 0, -14, 425, 563, 12, 809, 4)
            for x in (-252, 252):
                box(STEEL, x, 17, 782, 24, 6, 54)
        elif kind == "ledge":
            box(c, 0, 0, 15, 820, 240, 30, 3)
            for x in (-323, 323):
                box(STEEL, x, 109, 7, 33, 24, 10)
        elif kind == "bar":
            box(c, 0, 0, 23, 446, 30, 42, 6)
            box("opal", 0, -14, 23, 433, 6, 26)
            box(c, 0, 42, 33, 62, 78, 22)
        else:
            box(c, 0, 0, 5, 314, 205, 10, 4)
            box(c, 0, 0, 10, 303, 194, 2, 1)
            if kind in ("hoodfilter", "ruler"):
                for i in range(23):
                    box(STEEL, i * 13 - 143, 0, 11, 4, 185, 2)
    elif kind in ("cube", "stack", "house", "corner"):
        for k in range(3 if kind == "stack" else 1):
            for z in range(3 - k if kind == "stack" else 1):
                x = k * 349
                h = z * 349
                for sign in (-1, 1):
                    box(c, x + sign * 166, 0, h + 175, 18, 335, 350)
                    box(c, x, 0, h + 175 + sign * 166, 320, 335, 18)
                if kind != "corner":
                    box(c, x, 162, h + 175, 325, 9, 320)
        if kind == "house":
            for side in (-1, 1):
                rail(m, c, 15, (side * 170, 0, 345), (0, 0, 490))
        if kind == "corner":
            for z in (11, 533, 1050, 1560, 2120):
                box(c, 0, 0, z, 984, 521, 20)
                box(c, 230, -520, z, 524, 528, 20)
            for x, y in ((-478, 0), (478, 0), (230, -769)):
                box(c, x, y, 1064, 25 if y == 0 else 523, 515 if y == 0 else 25, 2120)
    elif kind in ("basin", "double"):
        for x in [-274, 274] if kind == "double" else [0]:
            vessel(
                m,
                c,
                [(194, 190), (215, 207), (278, 297)],
                pos=(x, 0, 0),
                power=0.34,
                aspect=0.79,
                gauge=12,
                base=208,
            )
            slab(m, STEEL, 209, 24, 6, x=x)
            cyl("white", x, 0, 97, 27, 193)
            cyl(STEEL, x, 0, 154, 39, 25)
        box(c, 0, 201, 272, 1102 if kind == "double" else 554, 75, 49)
    elif kind in ("bulb", "cup", "cone", "waste", "basket"):
        if kind == "bulb":
            vessel(
                m,
                c,
                [
                    (43, 0),
                    (59, 14),
                    (65, 41),
                    (58, 62),
                    (42, 72),
                    (61, 84),
                    (64, 103),
                    (53, 124),
                    (31, 132),
                    (29, 148),
                ],
                gauge=4,
            )
        elif kind == "cone":
            shell(m, c, [(9, 0), (11, 51), (75, 140), (71, 140), (7, 52), (6, 0)], closed=True)
        elif kind == "waste":
            for r, z, h in [(20, 67, 134), (26, 93, 27), (43, 128, 16), (57, 141, 12)]:
                slab(m, c, z, r, h)
        else:
            vessel(m, c, [(45, 0), (53, 5), (63, 147)], flutes=24, relief=0.03)
            rim(m, c, 146, 62, 3)
            if kind == "basket":
                for x in (-56, 56):
                    rail(m, c, 4, (x, -24, 137), (x, -18, 187), (x, 18, 187), (x, 24, 137))
    elif kind == "trough":
        vessel(m, c, [(200, 0), (234, 155)], aspect=0.37, power=0.33)
    elif kind == "dispenser":
        vessel(m, "glass", [(100, 40), (113, 55), (113, 284), (99, 310)], base=51)
        slab(m, c, 313, 101, 14)
        cyl(STEEL, 0, -127, 85, 14, 60, "y")
        cyl(DARK, 0, -145, 74, 10, 42)
        cyl(STEEL, 0, -145, 107, 9, 32)
    elif kind == "tower":
        cyl(STEEL, 0, 0, 172, 6, 340)
        for i in range(3):
            slab(m, c, 10 + i * 114, 151 - i * 30, 9, 4)
        m.loop(STEEL, 0, 0, 364, 43, 46, 4, "y")
    elif kind == "trivet":
        for x, y in orbit(8, 68):
            rail(m, c, 12, (-x, -y, 14), (x, y, 14))
    elif kind in ("tote", "hamper", "net"):
        tub(m, c, 0, 0, 0, 365, 210, 383, 6)
        for y in (-102, 102):
            rail(m, c, 8, (-90, y, 342), (-95, y, 548), (90, y, 548), (90, y, 342))
            box(c, 0, y, 369, 365, 10, 21)
    elif kind == "spindle":
        slab(m, c, 18, 159, 36)
        cyl(c, 0, 0, 207, 47, 355)
        slab(m, c, 394, 160, 46, 14)
    elif kind in ("nest", "stand", "divider", "rackseat"):
        for i in range(2):
            x = 320 * i
            h = 490 - 99 * i
            if kind == "nest":
                slab(m, c, h, 196, 34)
            else:
                box(c, x if i else 0, 0, h, 390, 330, 22)
            if kind == "nest" and i:
                from dataclasses import replace

                m.shapes[-1] = replace(m.shapes[-1], center=(x, 0, h))
            for a, b in orbit(3, 147):
                cyl(c, x + a, b, h / 2, 15, h)
        box(c, 160, 0, 222, 340, 45, 36)
    elif kind == "suspend":
        vessel(m, c, [(92, 0), (120, 188)])
        for x, y in orbit(3, 116):
            rail(m, "flax", 4, (x, y, 170), (0, 0, 760))
    elif kind == "cactus":
        cyl(c, 0, 0, 174, 34, 345)
        m.oval(c, 0, 0, 337, 67, 67, 71)
        for k in (-1, 1):
            rail(
                m,
                c,
                22,
                (0, 0, 180 + k * 38),
                (k * 130, 0, 195 + k * 38),
                (k * 130, 0, 295 + k * 38),
            )
    elif kind in ("hood", "burner"):
        if kind == "hood":
            box(c, 0, 0, 72, 760, 495, 144, 14)
            box(c, 0, 115, 369, 309, 255, 495, 4)
            for i in range(9):
                box("iron", 0, i * 40 - 166, 1, 714, 15, 6)
            for x in (-296, 296):
                cyl("opal", x, 0, 3, 35, 7)
        else:
            slab(m, DARK, 12, 120, 24)
            for r in (42, 63, 92, 106):
                rim(m, "iron", 24, r, 3)
    else:
        fittings(m, kind, c)


def fittings(m, kind, c):
    def box(mat, x, y, z, w, d, h, b=2):
        board(m, mat, x, y, z, w, d, h, b)

    cyl = m.cylinder
    if kind in ("bookend", "bracket", "armrest"):
        w, h = (115, 142) if kind == "bookend" else (31, 195)
        box(c, 0, 0, 5, w, 182, 10)
        box(c, 0, 86, h / 2, w, 12, h)
        if kind == "armrest":
            box(c, 0, 15, h, 60, 240, 28, 12)
        elif kind == "bracket":
            rail(m, c, 9, (0, -73, 7), (0, 83, 170))
            for z in (42, 162):
                cyl(STEEL, 0, 81, z, 5, 6, "y")
        else:
            for x in (-37, 37):
                box(DARK, x, 0, 0, 12, 152, 3)
    elif kind in ("usb1", "usb2", "usb3"):
        ports = int(kind[-1])
        width = 19 * ports + 18
        box(c, 0, 0, 36, width, 28, 41, 6)
        box(c, 0, 0, 18, width - 1, 27, 6, 2)
        for x in (-6.35, 6.35):
            box(STEEL, x, 0, 9, 1.6, 6.4, 19, 0.5)
            cyl("iron", x, 0, 5, 1.4, 2, "x")
        for i in range(ports):
            x = (i - (ports - 1) / 2) * 19
            box("iron", x, 0, 56, 13, 6, 2, 1)
            box(DARK, x, 0, 57, 11, 5, 1, 0.4)
            box(STEEL, x, 0, 57.5, 8, 1, 1, 0.4)
    elif kind == "driver":
        cyl(c, 0, -18, 22, 22, 115, "y")
        cyl("rubber", 0, -68, 22, 22.5, 12, "y")
        cyl("orange", 0, 38, 22, 22, 10, "y")
        cyl("rubber", 0, 50, 22, 17, 19, "y")
        cyl(STEEL, 0, 67, 22, 8, 22, "y", 6)
        cyl("iron", 0, 81, 22, 4, 14, "y", 6)
        box("orange", 0, 2, 43, 17, 33, 6)
        for y in range(-57, -15, 6):
            cyl("rubber", 0, y, 22, 22.3, 2, "y")
    elif kind in ("ballast", "sandbag"):
        if kind == "ballast":
            box(DARK, 0, 0, 13, 600, 600, 26, 12)
            for x in (-155, 155):
                for y in (-155, 155):
                    box(c, x, y, 60, 281, 281, 84, 41)
                    box(c, x, y, 60, 284, 284, 7, 3)
            cyl("iron", 0, 0, 101, 33, 186)
            cyl(STEEL, 33, 0, 161, 8, 36, "x")
        else:
            box(c, 0, 0, 47, 282, 282, 94, 46)
            box(c, 0, 0, 47, 288, 288, 7, 3)
            cyl("iron", 80, 0, 94, 17, 8)
    elif kind == "sensor":
        box(c, 0, 0, 13, 53, 71, 26, 11)
        m.oval("opal", 0, 7, 22, 41, 41, 30)
        cyl("iron", 0, -23, 26, 2, 2)
    elif kind == "cell":
        for z, r, h, mat in [
            (24, 7, 48, c),
            (46, 7.1, 3, DARK),
            (48, 6, 1, STEEL),
            (49.5, 2.5, 2, STEEL),
            (1, 7.1, 2, STEEL),
        ]:
            cyl(mat, 0, 0, z, r, h)
    elif kind == "charger":
        box(c, 0, 0, 10, 86, 85, 20, 6)
        for i in range(4):
            x = 18 * i - 27
            cyl("e8e2d7", x, 0, 20, 7, 49, "y")
            for y in (-28, 28):
                box(STEEL, x, y, 17, 12, 6, 11)
            box("moss", x, -35, 20, 6, 2, 2)
    elif kind in ("powerstrip", "socket"):
        count = 4 if kind == "powerstrip" else 1
        box(c, 0, 0, 18, 55 * count, 51, 36, 8)
        for i in range(count):
            x = (i - (count - 1) / 2) * 52
            cyl(c, x, 0, 36, 19, 3)
            for a in (-6, 6):
                box(DARK, x + a, 4, 37, 2, 8, 2, 0.8)
            cyl(DARK, x, -8, 37, 2.4, 2)
        if count == 1:
            for x in (-6, 6):
                box(STEEL, x, 0, -8, 2, 6, 19, 0.6)
        else:
            rail(m, c, 5, (107, 0, 16), (151, 0, 16), (205, 24, 15))
    elif kind in ("switch", "contact"):
        box(c, 0, 0, 9, 41, 70, 18, 7)
        if kind == "contact":
            box(c, 26, 0, 8, 15, 47, 16, 6)
        else:
            for y in (-14, 14):
                cyl(c, 0, y, 18, 12, 3)
        cyl("moss", 0, -30, 18, 1.4, 1)
    elif kind == "cable":
        points = [(52 * cos(t * 0.12), 52 * sin(t * 0.12), 3 + t * 0.089) for t in range(210)]
        rail(m, c, 2.2, *points)
        for x, y, z in (points[0], points[-1]):
            box(c, x, y, z, 12, 24, 7, 2)
            box(STEEL, x, y - 15, z, 9, 9, 3, 1)
    elif kind in ("knife", "fork", "thermometer"):
        box(c, 0, -43, 5, 15, 116, 9, 4)
        if kind == "knife":
            m.plate(STEEL, [(-12, 9), (12, 9), (12, 60), (7, 81), (-10, 110)], 5, 3)
        elif kind == "thermometer":
            cyl(STEEL, 0, 66, 5, 2, 112, "y")
            box("screen", 0, -57, 10, 13, 31, 2)
        else:
            box(STEEL, 0, 29, 5, 10, 39, 5)
            box(STEEL, 0, 52, 5, 23, 19, 4)
            for x in (-10, -3.3, 3.3, 10):
                box(STEEL, x, 78, 5, 3, 39, 3, 1)
    elif kind in ("clip", "level"):
        box(c, 0, 0, 6, 130, 16, 11, 4)
        if kind == "clip":
            box(c, 0, 0, 16, 130, 16, 8, 3)
            cyl(STEEL, -53, 0, 11, 6, 18, "y")
        else:
            box("screen", 0, 0, 11, 35, 12, 2)
            cyl("celadon", 0, 0, 12, 5, 26, "x")
    elif kind in ("breadbox", "toolbox", "knifeblock"):
        if kind == "knifeblock":
            box(c, 0, 0, 111, 147, 85, 220, 7)
            for i in range(6):
                box(DARK, -55 + i * 22, 0, 221, 5, 55, 2)
            box("rubber", 0, 0, 4, 145, 83, 8)
        else:
            tub(m, c, 0, 0, 0, 302, 187, 134, 5)
            box(c, 0, 0, 138, 306, 193, 25, 9)
            rail(m, STEEL, 6, (-44, 0, 144), (-44, 0, 173), (44, 0, 173), (44, 0, 144))
    elif kind == "cutter":
        shell(m, c, [(46, 0), (46, 23), (44, 23), (44, 0)], flutes=6, relief=0.19, closed=True)
        shell(m, c, [(47, 21), (47, 24), (43, 24), (43, 21)], flutes=6, relief=0.19, closed=True)
    elif kind == "potty":
        vessel(m, c, [(145, 0), (112, 85), (127, 143)], aspect=1.18, gauge=11)
        m.loop(c, 0, 0, 143, 227, 263, 21)
        m.oval(c, 0, 137, 146, 168, 50, 156)
    elif kind == "glove":
        m.oval(c, 0, 0, 13, 104, 181, 26)
        for i in range(4):
            m.oval(c, i * 24 - 36, 90, 13, 23, 99 - abs(i - 1) * 11, 21)
        m.oval(c, -53, 25, 14, 34, 76, 28)
        box(c, 0, -103, 13, 119, 88, 25, 12)
        box(c, 0, -146, 13, 123, 9, 29, 4)
    elif kind == "toy":
        for z, d in [(64, 99), (142, 95)]:
            m.oval(c, 0, 0, z, d, 80, 96)
        for x in (-38, 38):
            m.oval(c, x, 0, 177, 33, 25, 33)
            m.oval(c, x, -27, 28, 52, 68, 55)
            m.oval(c, x * 1.5, 0, 81, 42, 43, 78)
            m.oval(DARK, x * 0.46, -37, 150, 9, 9, 9)
        m.oval("flax", 0, -41, 128, 44, 21, 31)
        m.oval(DARK, 0, -51, 134, 17, 12, 12)
    elif kind == "burger":
        for i, mat in enumerate(["bread", "leaf", "meat", "enamel", "bread"]):
            slab(m, mat, 8 + i * 13, 45 if i != 1 else 48, 15, 6)
        m.oval("bread", 0, 0, 62, 86, 86, 25)
    elif kind == "pegboard":
        box(c, 0, 0, 202, 641, 12, 404)
        for i in range(16):
            for j in range(9):
                box("iron", 40 * i - 300, -6, 40 * j + 41, 8, 2, 19)
    elif kind == "tunnel":
        shell(
            m,
            c,
            [(251, -510), (251, 510), (244, 510), (244, -510)],
            axis=(1, 0, 0),
            closed=True,
            pos=(0, 0, 254),
        )
        for i in range(-3, 4):
            m.loop("flax", i * 168, 0, 254, 504, 504, 5, "x")
    elif kind == "tent":
        shell(m, c, [(490, 700), (39, 1180), (38, 1171), (484, 697)], closed=True)
        for z in (16, 700):
            rim(m, "navy", z, 485, 14)
        for i in range(12):
            t = i * pi / 6
            cyl("flax", 485 * cos(t), 485 * sin(t), 358, 11, 690)
        for i in range(-3, 9):
            a = i * pi / 6
            if sin(a) < -0.48:
                continue
            for j in range(7):
                t = a + (j - 3) * pi / 42
                cyl(c, 484 * cos(t), 484 * sin(t), 358, 19, 690)
    elif kind in ("gym", "goal"):
        for x in (-364, 364):
            for y in (-261, 261):
                rail(m, c, 22, (x, y, 22), (x, 0, 610))
        cyl(c, 0, 0, 610, 23, 768, "x")
        if kind == "gym":
            for i, mat in enumerate(("enamel", "moss", "azure")):
                cyl("flax", (i - 1) * 167, 0, 503, 5, 209)
                m.oval(mat, (i - 1) * 167, 0, 389, 99, 66, 99)
        else:
            for x in range(-360, 361, 60):
                rail(m, "flax", 4, (x, 0, 610), (x, 261, 22))
            cyl(c, 0, 261, 22, 22, 768, "x")
    elif kind in ("hammock", "sling", "frame"):
        if kind != "sling":
            cyl(DARK, 0, 0, 39, 25, 1400, "x")
            for x in (-700, 700):
                rail(m, DARK, 25, (x, 0, 39), (x * 13 / 7, 0, 995))
            for x in (-700, 700):
                cyl(DARK, x, 0, 35, 35, 973, "y")
        if kind != "frame":
            for i in range(-9, 10):
                rail(
                    m,
                    c,
                    27,
                    *(
                        (x, i * 48 * (1 - (x / 1300) ** 2), 385 + 607 * (x / 1300) ** 2)
                        for x in range(-1300, 1301, 100)
                    ),
                )
    else:
        raise ValueError(kind)
