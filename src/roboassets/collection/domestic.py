"""Storage, personal care hardware and cleaning implements."""

from .housewares import corners, rail, rim, slab, tub, vessel
from .parts import orbit


def build(m, v):
    k, c, a, s = v.form, v.coat, v.accent, v.label
    b, cy = m.box, m.cylinder
    steel = "steel"
    if k == "shower":
        cy(steel, 0, 60, 960, 14, 1920)
        cy("chrome", 0, 60, 1470, 16, 850)
        for z in (9, 1911):
            slab(m, "rubber", z, 39, 18, y=60)
        for z in (445, 755, 1080, 1390)[: 3 if "8 FT" in s else 4]:
            cy(a, 0, 60, z + 12, 23, 60)
            tub(m, c, 0, -19, z, 260, 132, 49, 5)
            for x in range(-110, 111, 22):
                b("iron", x, -19, z + 5, 7, 81, 2)
    elif k in ("mirror", "tri"):
        slab(m, "rubber", 3, 81, 6)
        slab(m, c, 11, 84, 13, 5)
        cy(steel, 0, 17, 102, 10, 180)
        cy(a, 0, 16, 184, 21, 38, "y")
        if k == "mirror":
            cy(c, 0, -6, 190, 104, 20, "y")
            cy("mirror", 0, -16, 190, 98, 4, "y")
            m.ring("opal", 0, -18, 190, 100, 4, 93, "y")
            if "TRIO" in s or "10X" in s:
                cy(steel, 0, -20, 137, 34, 6, "y")
                cy("mirror", 0, -23, 137, 32, 3, "y")
        else:
            for x, w in ((0, 155), (-119, 78), (119, 78)):
                b(c, x, -6, 190, w, 18, 211, 7)
                b("mirror", x, -15, 190, w - 8, 4, 202)
                for i in (-1, 1):
                    b("opal", x + i * (w / 2 - 5), -17, 190, 3, 2, 199)
            if "DUAL" in s:
                cy("chrome", 111, -18, 133, 36, 6, "y")
                cy("mirror", 111, -21, 133, 33, 3, "y")
            for x in (-79, 79):
                cy(steel, x, -6, 190, 5, 193)
    elif k in ("soap", "dispenser"):
        square = any(word in s for word in ("SLIM", "RECTANGLE", "SQUARE", "EASYSTORE"))
        auto = any(word in s for word in ("SENSOR", "TOUCH-FREE"))
        for mat, z, h, r in (("rubber", 3, 6, 33), (c, 59, 108, 36), (a, 113, 5, 35)):
            slab(m, mat, z, r, h, 5, power=0.29 if square else 1)
        if auto:
            slab(m, steel, 130, 32, 31, 5)
            b(c, 0, -23, 141, 49, 95, 19, 9)
            cy("black", 0, -57, 131, 7, 7)
            cy("screen", 0, -32, 121, 4, 7, "y")
        else:
            cy(steel, 0, 0, 121, 17, 14)
            cy("chrome", 0, 0, 136, 7, 19)
            b(a, 0, -19, 147, 28, 76, 10, 4)
            cy(steel, 0, -51, 141, 4, 7)
    elif k == "brush" and (v.pack == "bath160" or "TOILET" in s):
        slab(m, "rubber", 3, 44, 6)
        vessel(m, c, [(42, 5), (48, 11), (52, 114), (51, 130)], gauge=5, base=13)
        m.oval(a, 0, 0, 66, 74, 65, 110)
        cy(steel, 0, 0, 192, 8, 172)
        m.grasp(cy(c, 0, 0, 315, 13, 113))
        slab(m, a, 372, 13, 5)
        if "LITE" not in s:
            slab(m, c, 130, 51, 7)
    elif k in ("bin", "pedal", "box"):
        power = (
            0.34
            if any(word in s for word in ("SLIM", "RECTANGULAR", "BOX", "FOLDING", "COMPOST"))
            else 0.78
        )
        slab(m, "rubber", 6, 94, 12, power=power)
        vessel(
            m,
            steel if "STEEL" in s else c,
            [(90, 10), (95, 17), (105, 242), (105, 259)],
            gauge=5,
            base=18,
            power=power,
        )
        if k != "bin":
            slab(m, "black", 258, 106, 9, power=power)
            slab(m, c, 270, 109, 17, 6, power=power)
            cy("iron", 0, 103, 264, 10, 75, "x")
            if k == "pedal":
                if "SENSOR" in s or "TOUCH" in s:
                    b("screen", 0, -99, 270, 70, 23, 8)
                else:
                    b("black", 0, -103, 17, 81, 61, 14, 6)
                    b(steel, 0, -115, 24, 76, 34, 5)
            else:
                rail(m, "ash", 6, (-99, 0, 238), (-135, 0, 360), (135, 0, 360), (99, 0, 238))
        else:
            slab(m, a, 12, 96, 9, power=power)
            if "TRASH" in s:
                m.ring(a, 0, 0, 259, 108, 12, 95)
    elif k == "hook":
        count = 2 if "DOUBLE" in s else 6 if "6 " in s else 5
        b(c, 0, 0, 64, 302, 19, 92, 8)
        for i in range(count):
            x = (i - (count - 1) / 2) * 245 / (count - 1)
            if "PICKET" in s:
                b("oak", x, -11, 69, 44, 15, 138, 5)
            rail(m, a, 6, (x, -7, 58), (x, -61, 40), (x, -62, 74))
            cy(c, x, -62, 75, 8, 9)
        for x in (-140, 140):
            cy(steel, x, -10, 97, 4, 3, "y")
    elif k == "towel":
        if "MAGNETIC" in s:
            b(c, 0, 0, 40, 250, 18, 80)
            rail(m, a, 9, (-104, 0, 40), (-104, -100, 40), (109, -100, 40))
        else:
            slab(m, c, 6, 85, 12)
            cy(c, 0, 0, 240, 10, 467)
            rail(m, a, 8, (0, 0, 443), (0, -84, 443), (127, -84, 443), (127, -84, 465))
            b("ash", 0, 0, 476, 172, 110, 11, 5)
    elif k == "block":
        b(c, 0, 0, 95, 160, 75, 190, 13)
        b("ash", 0, 0, 190, 155, 71, 13, 6)
        for y in (-24, -12, 0, 12, 24):
            b("black", 0, y, 196, 129, 4, 3)
        b("rubber", 0, 0, 3, 161, 76, 8)
    elif k in ("tray", "rack", "caddy", "tooth"):
        h = {"tray": 21, "rack": 44, "caddy": 112, "tooth": 131}[k]
        tub(m, c, 0, 0, 0, 269, 155, h, 6)
        if k == "rack":
            for x in range(-102, 51, 19):
                rail(m, steel, 3, (x, -57, 5), (x, -51, 134), (x, 52, 134), (x, 57, 5))
            tub(m, a, 91, 0, 5, 65, 125, 106, 5)
            b(a, 91, 0, 55, 58, 5, 99)
        elif k in ("caddy", "tooth") or "CUTLERY" in s:
            for x in (-55, 25, 82) if "LARGE" in s or "CUTLERY" in s else (-41,):
                b(a, x, 0, h / 2, 6, 146, h - 6)
            b(a, -85, 0, h / 2, 94, 6, h - 6)
        elif "CUT&CARVE" in s:
            b(a, 0, 0, 10, 236, 127, 12)
        else:
            for x in range(-110, 111, 20):
                b(a, x, 0, 7, 5, 124, 6)
        if "HANDLE" in s or "BELLWOOD" in s:
            rail(
                m,
                "ash",
                6,
                (-133, 0, h / 2),
                (-149, 0, h + 102),
                (149, 0, h + 102),
                (133, 0, h / 2),
            )
    elif k == "shelf":
        count = next(
            (
                n
                for token, n in (
                    ("5-TIER", 5),
                    ("4-TIER", 4),
                    ("FOUR", 4),
                    ("3-TIER", 3),
                    ("RISER", 1),
                    ("MONITOR", 1),
                )
                if token in s
            ),
            2,
        )
        for x, y in corners(306, 146):
            b(a, x, y, 78 * count, 13, 13, 156 * count, 4)
        for i in range(count):
            z = (i + 1) * 156 - 10 if count == 1 else 20 + i * (156 * count - 30) / (count - 1)
            b("ash" if "BELLWOOD" in s else c, 0, 0, z, 318, 158, 15, 6)
            if "SPICE" in s:
                b(a, 0, 77, z + 18, 301, 5, 27)
    elif k in ("drawer", "breadbox"):
        b(c, 0, 0, 100, 316, 213, 200, 9)
        count = 2 if "TWO" in s else 3 if "MOONA" in s else 1
        for i in range(count):
            z = (i + 0.5) * 190 / count + 5
            b("iron", 0, -106, z, 305, 7, 189 / count)
            b(c, 0, -111, z, 301, 8, 189 / count - 5, 4)
            y = z + 65 / count if k == "breadbox" else z
            rail(m, steel, 5, (-64, -114, y), (-64, -141, y), (64, -141, y), (64, -114, y))
            cy("ash" if "WOOD" in s else a, 0, -141, y, 8, 81, "x")
        for x, y in corners(264, 168):
            cy("rubber", x, y, -3, 11, 8)
        if "CUTTING" in s:
            b("maple", 0, 0, 206, 312, 207, 14)
    else:
        implements(m, v)


def implements(m, v):
    k, c, a, s = v.form, v.coat, v.accent, v.label
    b, cy = m.box, m.cylinder
    if k == "umbrella":
        if "ROUND" in s:
            slab(m, c, 8, 92, 16)
            for x, y in orbit(6, 89):
                cy(c, x, y, 188, 5, 365)
            for z in (54, 350):
                rim(m, a, z, 89, 6)
        else:
            tub(m, c, 0, 0, 0, 181, 141, 31, 6)
            for x, y in corners(170, 130):
                cy(c, x, y, 187, 6, 366)
            for sign in (-1, 1):
                b(a, sign * 85, 0, 364, 11, 134, 12)
                b(a, 0, sign * 65, 364, 172, 11, 12)
            b(c, 0, 0, 364, 9, 132, 11)
    elif k in ("tissue", "case"):
        if "ROUND" in s or k == "case":
            slab(m, c, 61, 69, 122, 7)
            slab(m, "ash" if k == "tissue" else a, 124, 69, 9)
            if "STACKING" in s:
                for z in (30, 60, 90):
                    rim(m, a, z, 69, 2)
        else:
            b(c, 0, 0, 61, 232, 132, 122, 11)
            b(a, 0, 0, 124, 233, 133, 9, 4)
        if k == "tissue":
            m.oval("black", 0, 0, 128, 102, 31, 6)
            b("cotton", 0, 0, 142, 79, 5, 29)
    elif k == "ironing":
        slab(m, "cotton", 756, 568, 29, 14, aspect=0.32, power=0.7)
        slab(m, c, 742, 568, 14, 6, aspect=0.32, power=0.7)
        for sign in (-1, 1):
            for side in (-1, 1):
                y = (88 + sign * 16) * side
                rail(m, "steel", 13, (-sign * 361, y, 18), (sign * 375, y, 739))
            x = sign * 361
            cy(c, x, 0, 17, 16, 314, "y")
            for y in (-159, 159):
                cy("rubber", x, y, 17, 18, 42, "y")
        cy(a, 0, 0, 365, 21, 249, "y")
        rail(m, "steel", 8, (467, -112, 741), (798, -112, 741), (798, 112, 741), (467, 112, 741))
    elif k in ("squeegee", "mop"):
        b(c, 0, 0, 22, 329, 74, 29, 12)
        b("felt" if k == "mop" else "rubber", 0, 0, 8, 345, 90, 15, 7)
        cy(a, 0, 0, 45, 23, 77, "x")
        h = 1130 if k == "mop" else 217
        cy("steel", 0, 0, 52 + h / 2, 12, h)
        m.grasp(cy(c, 0, 0, 53 + h, 17, h * 0.3))
        if "SPRAY" in s:
            slab(m, a, 242, 31, 254, 14, y=37)
        m.loop(a, 0, 0, 64 + h * 1.15, 24, 34, 4, "y")
    elif k == "brush":
        palm = "PALM" in s or "RING" in s
        if "ROLLER" in s or "BOTTLE" in s:
            cy("cotton", 0, 0, 63, 32, 124)
            if "BOTTLE" in s:
                for z in range(7, 120, 9):
                    rim(m, a, z, 32, 4)
            cy("steel", 0, 0, 164, 5, 101)
            m.grasp(cy("ash", 0, 0, 261, 15, 116))
            return
        slab(m, c, 34, 45, 21, 9, aspect=1.33)
        for x in range(-32, 33, 8):
            for y in range(-48, 49, 12):
                if (x / 41) ** 2 + (y / 55) ** 2 < 1:
                    cy("flax", x, y, 14, 3.6, 28)
        if palm:
            if "RING" in s:
                m.loop("ash", 0, 0, 78, 79, 89, 10, "y")
            else:
                m.oval("ash", 0, 0, 53, 82, 96, 41)
        else:
            rail(m, a, 10, (0, 34, 34), (0, 61, 38), (0, 97, 82), (0, 139, 84))
            m.grasp(cy(c, 0, 186, 84, 15, 147, "y"))
            m.loop(a, 0, 271, 84, 23, 33, 4)
    elif k == "peel":
        b("steel", 0, 0, 11, 79, 19, 3)
        b("iron", 0, 0, 12, 67, 4, 2)
        rail(m, a, 5, (-40, -4, 11), (-40, 42, 11), (40, 42, 11), (40, -4, 11))
        b(c, 0, 112, 11, 26, 147, 21, 9)
        m.loop(a, 0, 192, 11, 18, 27, 4)
    elif k == "grater":
        b("steel", 0, 0, 93, 113, 89, 186, 10)
        for x in range(-40, 41, 16):
            for z in range(18, 171, 16):
                cy("iron", x, -45, z, 5, 3, "y")
                m.oval("chrome", x, -47, z + 3, 13, 7, 6)
        b("rubber", 0, 0, 4, 116, 92, 11)
        rail(m, c, 12, (-45, 0, 180), (-45, 0, 246), (45, 0, 246), (45, 0, 180))
    elif k == "utensil":
        if "TONGS" in s:
            for side in (-1, 1):
                rail(m, "steel", 6, (0, 0, 18), (42 * side, 183, 18))
                b(c, 42 * side, 201, 18, 16, 78, 34, 8)
            cy(a, 0, 0, 18, 13, 32)
        else:
            m.oval(c, 0, 0, 15, 84, 113, 28)
            rail(m, "steel", 8, (0, 39, 15), (0, 161, 32))
            m.grasp(cy(a, 0, 202, 32, 14, 117, "y"))
    elif k == "bottle":
        slab(m, "glass" if "GLASS" in s else "steel", 95, 36, 190, 9)
        slab(m, c, 81, 38, 147, 5)
        m.oval("glass", 0, 0, 180, 71, 71, 41)
        cy(a, 0, 0, 202, 22, 20)
        slab(m, "ash" if "GLASS" in s else a, 218, 25, 23, 4)
        if "SPORT" in s:
            m.loop(a, 0, 0, 240, 32, 36, 4, "y")
    elif k == "clock":
        cy(c, 0, 0, 153, 151, 8, "y")
        for x, z in orbit(12, 128):
            cy(a, x, -5, z + 153, 7, 6, "y")
        rail(m, "black", 4, (0, -8, 153), (-58, -8, 197))
        rail(m, "black", 3, (0, -14, 153), (94, -14, 214))
        cy("brass", 0, -10, 153, 8, 22, "y")
    elif k == "frame":
        b(c, 0, 0, 140, 207, 23, 280, 9)
        b("cotton", 0, -12, 140, 181, 3, 254)
        b("canvas", 0, -14, 140, 154, 3, 206)
        rail(m, a, 7, (0, 6, 174), (0, 79, 6))
    elif k == "tier":
        cy(a, 0, 0, 142, 8, 280)
        for i in range(2 if "2-TIER" in s else 3):
            slab(m, c, i * 132 + 9, 140 - i * 18, 13, 5)
            rim(m, a, i * 132 + 15, 136 - i * 18, 3)
        m.oval("brass", 0, 0, 284, 23, 23, 22)
    elif k == "basket":
        b(c, 0, 0, 38, 311, 211, 8)
        for x, y in corners(269, 173):
            cy("rubber", x, y, 19, 19, 14, "x")
        for sign in (-1, 1):
            for x in range(-150, 151, 25):
                cy(c, x, sign * 100, 123, 3, 171)
            for y in range(-75, 76, 25):
                cy(c, sign * 150, y, 123, 3, 171)
            for z in (91, 208):
                b(a, sign * 150, 0, z, 8, 205, 9)
                b(a, 0, sign * 100, z, 305, 8, 9)
    else:
        raise ValueError(k)
