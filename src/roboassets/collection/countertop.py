"""Countertop silhouettes, vessels, door seals, handles and controls."""

from .housewares import corners, rail, rim, slab, vessel


def build(m, v):
    b, cyl, ball = m.box, m.cylinder, m.oval
    k, c = v.form, v.coat
    steel, dark, window = "steel", "blackmetal", "smoke"

    def dial(x, y, z, r=13):
        cyl(dark, x, y, z, r + 2, 8, "y")
        cyl(steel, x, y - 4, z, r, 13, "y")
        b("black", x, y - 11, z + r * 0.54, 2, 2, r * 0.66)

    def badge(y, z, w=53):
        m.badge("screen", (0, y, z), (w, 4, 13), v.brand.upper(), 1)

    def control(x, y, z, w=86):
        b("screen", x, y, z, w, 7, 30, 3)
        m.badge("screen", (x, y - 4, z), (w * 0.48, 3, 19), "12:00")
        for side in (-1, 1):
            cyl("iron", x + side * w * 0.37, y - 4, z, 6, 2, "y")

    def lid(r, z):
        slab(m, dark, z + 3, r + 1, 10)
        rim(m, steel, z + 7, r - 2, 1.6)
        slab(m, dark, z + 14, r * 0.23, 15)

    def grip(x, z, h):
        rail(m, dark, 8, (x, 0, z), (x + 48, 0, z + 6), (x + 58, 0, z + h - 6), (x, 0, z + h))

    if k in ("oven", "pizza", "micro"):
        if k == "pizza" and "PRESS" in v.label:
            k = "waffle"
        else:
            micro = k == "micro"
            french = "FRENCH" in v.label or "MAX" in v.label
            h = 152 if k == "pizza" else 243
            for x, y in corners(322, 218):
                b("rubber", x, y, 10, 32, 38, 20, 6)
            b(c, 0, 0, 12 + h / 2, 385, 286, h, 13)
            b(dark, 0, -143, 12 + h / 2, 378, 10, h - 7)
            w = 302 if micro else 368
            x = -32 if micro else 0
            z = 15 + (h - (10 if micro else 51)) / 2
            n = 2 if french else 1
            for i in range(n):
                xp = x + (i - 0.5 * (n - 1)) * w / n
                b(steel if c == "steel" else dark, xp, -151, z, w / n - 4, 9, z * 2 - 28, 4)
                b(window, xp, -156, z, w / n - 25, 4, z * 2 - 59)
                if french or micro:
                    xx = xp + (1 if i == 0 else -1) * (w / n / 2 - 23)
                    rail(
                        m,
                        steel,
                        6,
                        (xx, -153, 33),
                        (xx, -187, 34),
                        (xx, -187, 2 * z - 34),
                        (xx, -153, 2 * z - 34),
                    )
                else:
                    rail(
                        m,
                        steel,
                        8,
                        (-152, -154, 2 * z - 29),
                        (-152, -190, 2 * z - 29),
                        (152, -190, 2 * z - 29),
                        (152, -154, 2 * z - 29),
                    )
            if micro:
                control(151, -151, h - 30, 60)
                for i in range(4):
                    for j in range(3):
                        b("iron", 131 + j * 20, -150, 78 + i * 23, 15, 6, 14)
                b(c, 151, -151, 37, 61, 14, 34, 5)
            else:
                control(0, -151, h - 17, 132)
                for side in (-1, 1):
                    dial(122 * side, -151, h - 17, 16)
            for j in range(10):
                b("iron", 192, 55 + j * 7, h * 0.47, 3, 3, h * 0.48)
            badge(-158, 23)
            return
    if k in ("air", "dual", "bread", "ice", "grill", "fryer"):
        count = 2 if k == "dual" else 1
        w = 308 if count == 2 else 216
        h = 251
        b(dark, 0, 0, 15, w - 14, 242, 30, 12)
        b(c, 0, 0, 138, w, 252, 249, 37)
        if k in ("air", "dual"):
            b(dark, 0, -122, 105, w - 30, 15, 158, 7)
            for i in range(count):
                x = (i - (count - 1) * 0.5) * (w - 24) / count
                span = (w - 24) / count - 4
                b(c, x, -131, 105, span, 26, 155, 12)
                if "VIEW" in v.label or "WINDOW" in v.label or count > 1:
                    b(window, x, -144, 97, span - 20, 6, 96)
                b(dark, x, -157, 151, 32, 43, 38, 9)
                b(dark, x, -176, 110, 27, 32, 124, 12)
                b(steel, x, -192, 111, 13, 3, 107)
            if "DIGITAL" in v.label or count == 2 or v.grams > 3800:
                control(0, -127, 218, 149)
            else:
                dial(0, -127, 222, 24)
            badge(-146, 175)
        else:
            b(dark, 0, 0, 259, w - 9, 250, 18, 8)
            b(window, 0, -22, 268, w - 27, 169, 6, 3)
            if k in ("grill", "fryer"):
                b(steel, 0, -156, 187, 32, 87, 29, 11)
                b(dark, 0, -217, 187, 32, 96, 30, 10)
                dial(0, -125, 97, 21)
            else:
                for j in range(12):
                    b("iron", 108, -49 + 8 * j, 96, 3, 4, 129)
                control(0, -127, 210)
            badge(-127, 159)
    elif k in ("pressure", "rice", "eggs", "pop"):
        dome = k in ("eggs", "pop")
        r = 105
        h = 60 if dome else 179
        slab(m, dark, 9, 95, 18)
        slab(m, c, (h + 11) / 2, r, h - 11, 12)
        rim(m, steel, h - 2, 103, 3)
        for s in (-1, 1):
            b(dark, s * 109, 0, h - 19, 47, 62, 18, 8)
        if dome:
            m.turn(
                "glass",
                0,
                0,
                h,
                [(0, 0), (104, 0), (100, 48), (93, 74), (76, 95), (46, 107), (0, 110)],
            )
            cyl(dark, 0, 0, h + 114, 18, 12)
            if k == "pop":
                for x in (-41, 0, 41):
                    ball("pastry", x, -17, h + 11, 56, 79, 32)
            else:
                for x, y in corners(78, 78):
                    ball("white", x, y, h + 27, 53, 53, 72)
                if "16" in v.label:
                    rim(m, steel, h + 54, 98, 3)
            dial(0, -103, 37)
        elif k == "pressure":
            slab(m, dark, h + 14, r + 2, 33, 11)
            rail(m, dark, 11, (-73, 0, h + 23), (-71, 0, h + 57), (71, 0, h + 57), (73, 0, h + 23))
            cyl(steel, 0, 49, h + 33, 12, 13)
            b(dark, 0, -99, 97, 118, 26, 137, 13)
            control(0, -112, 120, 98)
            dial(0, -113, 69, 19)
            for x in (-38, 38):
                for i in range(3):
                    b("iron", x, -113, 49 + i * 20, 21, 6, 12)
            badge(-113, 151)
        else:
            slab(m, "glass", h + 4, 104, 11)
            cyl(dark, 0, 0, h + 15, 23, 23)
            b(c, 0, -104, 91, 58, 27, 81, 13)
            b(dark, 0, -122, 81, 23, 19, 36, 8)
            badge(-118, 116, 45)
    elif k in ("waffle", "griddle"):
        roundtop = k == "waffle" and any(
            a in v.label for a in ("MINI", "DOG", "CUPCAKE", "POCKET", "EXPRESS")
        )
        if roundtop:
            slab(m, dark, 15, 98, 30, 6)
            slab(m, c, 43, 99, 28, 12)
            b(dark, 0, 89, 27, 64, 37, 37, 8)
            cyl("enamel", 0, 39, 57, 8, 3)
            b(c, 0, -96, 45, 79, 34, 17, 8)
        else:
            for x, y in corners(228, 144):
                b(dark, x, y, 15, 28, 24, 30, 6)
            b(c, 0, 0, 35, 285, 193, 39, 16)
            b(dark, 0, 0, 56, 279, 186, 16, 8)
            if k == "waffle":
                b(c, 0, 0, 79, 285, 191, 37, 17)
                b(dark, 0, 88, 57, 171, 32, 51, 9)
                rail(m, dark, 9, (-106, 9, 93), (-106, -125, 102), (106, -125, 102), (106, 9, 93))
                for x, col in ((-15, "enamel"), (15, "green")):
                    cyl(col, x, 31, 97, 6, 3)
            else:
                for i in range(22):
                    b("iron", i * 12 - 126, 0, 64, 4, 158, 4)
                dial(91, -95, 35)
            badge(-97, 35)
    elif k == "toast":
        b(dark, 0, 0, 10, 224, 152, 20, 9)
        b(c, 0, 0, 83, 237, 164, 146, 31)
        b(steel, 0, 0, 154, 209, 134, 9, 4)
        for y in (-32, 32):
            b(dark, 0, y, 159, 173, 32, 5, 2)
            for j in (-1, 1):
                b(steel, 0, y + 11 * j, 162, 163, 2, 2)
        b(dark, 118, 0, 83, 4, 9, 92)
        b(steel, 127, 0, 102, 23, 35, 15, 6)
        dial(71, -81, 59, 19)
        badge(-82, 104)
    elif k in ("kettle", "gooseneck", "frother"):
        goose = k == "gooseneck"
        glass = "GLASS" in v.label or c.startswith("9")
        slab(m, dark, 10, 85, 20)
        r = 71 if goose else 79
        m.turn(
            "glass" if glass else c,
            0,
            0,
            14,
            [(0, 0), (75, 0), (81, 11), (81, 41), (r, 122), (49 if goose else 69, 160), (0, 160)],
        )
        slab(m, steel, 28, 82, 22)
        lid(52 if goose else 69, 173)
        grip(r - 8, 46, 111)
        if goose:
            rail(m, c, 8, (-72, 0, 49), (-113, 0, 47), (-119, 0, 162), (-160, 0, 173))
        elif k != "frother":
            rail(m, steel, 15, (-61, 0, 138), (-98, 0, 173))
        if not goose:
            for j in range(4):
                b("iron", 0, -r + 1, 60 + j * 19, 12, 8, 2)
    elif k in ("blender", "processor", "juice", "bullet", "mill"):
        slab(m, c, 49, 69, 98, 12)
        slab(m, dark, 6, 66, 12)
        dial(0, -67, 47, 17)
        if k == "mill":
            b(c, 0, 19, 137, 103, 91, 124, 16)
            b(dark, 0, -36, 161, 57, 54, 36, 7)
            cyl(steel, 0, -57, 133, 15, 37)
            slab(m, window, 237, 71, 91, 12)
            lid(73, 281)
        else:
            r = 67 if k != "bullet" else 54
            m.turn("glass", 0, 0, 94, [(0, 0), (52, 0), (51, 26), (r, 151), (r, 164), (0, 164)])
            lid(r, 256)
            cyl(steel, 0, 0, 110, 11, 37)
            for i in range(5):
                b("white", 0, -52 - i * 2, 131 + 21 * i, 15, 16, 2)
            if k == "blender":
                grip(59, 127, 108)
            if k == "juice":
                b(steel, 0, -69, 121, 27, 42, 18, 5)
    elif k == "stand":
        b(c, 0, 0, 14, 206, 302, 28, 13)
        b(c, 0, 96, 157, 117, 97, 295, 47)
        b(c, 0, 0, 273, 127, 323, 91, 42)
        b(steel, 0, 0, 266, 129, 324, 13, 6)
        vessel(m, steel, [(54, 20), (66, 37), (97, 86), (102, 183)], pos=(0, -42, 0), base=30)
        rim(m, steel, 182, 102, 3, 0, -42)
        cyl(steel, 0, -51, 220, 16, 38)
        for x in (-1, 1):
            rail(m, steel, 4, (0, -51, 218), (x * 68, -51, 144), (0, -51, 105))
        badge(-162, 288)
    elif k in ("stick", "mixer"):
        if k == "stick":
            slab(m, c, 221, 29, 172, 12)
            cyl(steel, 0, 0, 78, 9, 153)
            slab(m, steel, 14, 38, 28, 9)
            dial(0, -26, 242, 10)
        else:
            b(c, 0, 0, 142, 88, 180, 77, 30)
            rail(m, c, 13, (0, -55, 171), (0, -59, 223), (0, 68, 214), (0, 65, 171))
            for x in (-19, 19):
                cyl(steel, x, -39, 77, 4, 91)
                m.loop(steel, x, -39, 31, 29, 57, 3, "y")
            badge(-90, 143)
    elif k in ("espresso", "drip", "pod"):
        b(dark, 0, 0, 16, 212, 238, 32, 10)
        b(c, 0, 61, 159, 209, 111, 304, 17)
        b(c, 0, 0, 260, 218, 227, 96, 17)
        b(steel, 0, -55, 31, 191, 119, 12)
        for i in range(-8, 9):
            b("iron", i * 10, -61, 37, 4, 95, 2)
        control(0, -114, 269, 103)
        if k == "espresso":
            for x in (-79, 79):
                dial(x, -114, 269, 18)
            cyl(steel, 0, -53, 202, 34, 32)
            cyl(dark, 0, -122, 195, 10, 152, "y")
            for x in (-14, 14):
                cyl(steel, x, -57, 181, 6, 26)
            rail(m, steel, 5, (71, -43, 218), (92, -43, 172), (91, -83, 71))
        elif k == "drip":
            slab(m, "glass", 109, 69, 145, 12, y=-51)
            slab(m, dark, 180, 70, 14, y=-51)
            rail(m, dark, 9, (63, -51, 174), (107, -51, 164), (107, -51, 61), (62, -51, 61))
        else:
            cyl(dark, 0, -62, 203, 42, 31)
            cyl(steel, 0, -62, 185, 9, 18)
        badge(-115, 234)
    else:
        raise ValueError(k)
