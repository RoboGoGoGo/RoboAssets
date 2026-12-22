"""Portable power, audio, computing and camera equipment."""

from math import cos, pi, sin

from .housewares import rail, slab


def build(m, v):
    b, o, cy = m.box, m.oval, m.cylinder
    k, c = v.form, v.coat
    dark, metal, ink = "blackmetal", "steel", "screen"

    def ports(n, y, z, p=17):
        for i in range(n):
            x = (i - (n - 1) / 2) * p
            b(metal, x, y, z, 13, 4, 6, 2)
            b(ink, x, y - 2, z, 11, 3, 4, 1)
            b("3579af", x, y - 3, z, 8, 2, 1)

    def camera(x, y, z, r):
        for i, (a, col) in enumerate(
            ((r, dark), (r * 0.82, metal), (r * 0.76, ink), (r * 0.52, "smoke"))
        ):
            cy(col, x, y - i * 1.6, z, a, 5, "y")
        o("7293ad", x + r * 0.2, y - 8, z + r * 0.17, r * 0.24, 2, r * 0.14)

    if k in ("hub", "corded", "plug", "bank", "tower", "nas", "interface"):
        if k == "nas":
            b(dark, 0, 0, 80, 181, 161, 160, 7)
            n = 5 if "5 BAY" in v.label else 2 if "2 BAY" in v.label else 4
            for i in range(n):
                x = (i - (n - 1) * 0.5) * 156 / n
                b(c, x, -81, 83, 153 / n - 2, 8, 135, 3)
                b("iron", x, -86, 128, 116 / n, 4, 13)
                cy("mint", x, -85, 36, 2, 3, "y")
            for j in range(13):
                b("iron", 90, -61 + 10 * j, 85, 3, 4, 112)
        elif k in ("tower", "bank", "plug"):
            plug = k == "plug"
            h = 63 if plug else 137
            d = 62 if k != "bank" else 31
            b(c, 0, 0, h / 2, 72, d, h, 11)
            b(dark, 0, -d / 2, h / 2, 66, 5, h - 7, 2)
            n = 2 if plug else 4
            if "3-PORT" in v.label:
                n = 3
            for i in range(n):
                z = h * 0.75 - i * h * 0.55 / n
                b(metal, 0, -d / 2 - 3, z, 22, 3, 9, 1)
                b(ink, 0, -d / 2 - 4, z, 18, 4, 5)
                b(v.accent, 0, -d / 2 - 6, z, 13, 2, 2)
            if plug:
                for x in (-13, 13):
                    b(metal, x, d / 2 + 13, 27, 4, 29, 12)
            else:
                m.badge(ink, (0, -d / 2 - 3, 18), (37, 3, 17), "88%")
        else:
            w = 195 if k == "interface" else 131
            h = 41 if k == "interface" else 22
            b(c, 0, 0, h / 2, w, 72, h, 6)
            b(dark, 0, -36, h / 2, w - 4, 4, h - 4)
            if k == "interface":
                for x in (-72, -39):
                    camera(x, -38, h / 2, 14)
                for x in (0, 28, 65):
                    cy(metal, x, -41, 20, 13 if x == 65 else 9, 13, "y")
                    b(dark, x, -48, 25, 2, 2, 7)
                for j in range(5):
                    b("mint", 44, -38, 11 + j * 4, 5, 2, 2)
            else:
                ports(4 if "4-" in v.label else 5, -38, 11, 22)
                m.printed(c, (0, 0, 22), (54, 14, 1), v.brand)
                if k == "corded":
                    rail(
                        m,
                        "rubber",
                        (3.5),
                        (42, 34, 11),
                        (41, 91, 11),
                        (-42, 91, 11),
                        (-43, 32, 11),
                        (-43, -12, 11),
                    )
                    b(c, -43, -17, 11, 23, 24, 12, 4)
                    b(metal, -43, -34, 11, 12, 15, 5)
    elif k in ("puck", "carport", "speaker", "lens"):
        if k == "carport":
            cy(metal, 0, 0, 23, 9, 46)
            cy(dark, 0, 0, 53, 16, 26)
            b("iron", 0, 0, 66, 15, 6, 2)
            for x in (-9, 9):
                o(metal, x, 0, 17, 6, 5, 19)
        elif k == "puck":
            slab(m, c, 8, 46, 16)
            cy("white", 0, 0, 16, 39, 2)
            m.ring("d4d4d4", 0, 0, 17, 33, 1, 32)
            b(dark, 0, -46, 8, 11, 2, 4)
        elif k == "speaker":
            cy("mesh", 0, 0, 87, 44, 163)
            for z in (6, 166):
                slab(m, c, z, 46, 12, 4)
            m.ring(v.accent, 0, 0, 172, 42, 3, 32)
            b(dark, 0, -43, 85, 19, 6, 111)
            for i in range(4):
                cy(c, 0, -47, 47 + i * 24, 6, 4, "y")
        else:
            cy("iron", 0, 0, 51, 39, 101)
            for z, r, h, mat in (
                (5, 41, 10, metal),
                (17, 43, 17, dark),
                (44, 44, 32, "rubber"),
                (72, 42, 21, dark),
                (93, 44, 19, "rubber"),
            ):
                cy(mat, 0, 0, z, r, h)
            for i in range(52):
                a = 2 * pi * i / 52
                cy("iron", 44 * cos(a), 44 * sin(a), 44, 1.1, 31)
            m.ring(dark, 0, 0, 103, 44, 6, 36)
            o("smoke", 0, 0, 102, 72, 72, 9)
            m.badge(dark, (0, -42, 73), (44, 3, 12), v.label[:10])
    elif k in ("stand", "charger", "tripod"):
        if k == "tripod":
            cy(dark, 0, 0, 221, 12, 183)
            for a in (0, 2 * pi / 3, -2 * pi / 3):
                x, y = cos(a), sin(a)
                rail(m, dark, 7, (0, 0, 209), (146 * x, 146 * y, 6))
                rail(m, "iron", 3, (0, 0, 155), (94 * x, 94 * y, 78))
                o("rubber", 146 * x, 146 * y, 6, 19, 19, 14)
            cy(c, 0, 0, 310, 26, 23)
            cy(metal, 0, 0, 324, 5, 9)
        else:
            slab(m, c, 7, 58, 14, 4, aspect=0.86, power=0.49)
            cy(metal, 0, 21, 63, 8, 113)
            if k == "charger":
                cy(dark, 0, 11, 117, 39, 16, "y")
                cy(c, 0, 2, 117, 34, 4, "y")
                cy("iron", 0, -17, 15, 24, 4)
                if "3-IN" in v.label:
                    b(c, 36, 21, 93, 69, 23, 8, 3)
                    cy(dark, 69, 21, 98, 18, 7)
            else:
                b(c, 0, 9, 96, 82, 14, 109, 6)
                b("rubber", 0, 2, 103, 67, 4, 72)
                for x in (-31, 31):
                    b(c, x, -8, 45, 19, 37, 9)
                    b(c, x, -26, 50, 19, 7, 15)
    elif k in ("chargeview", "webcam"):
        b(dark, 0, 20, 6, 77, 52, 12, 5)
        b(dark, 0, 26, 27, 30, 20, 44, 8)
        b(c, 0, 0, 51, 124, 45, 55, 19)
        b(ink, 0, -22, 51, 110, 6, 44)
        if k == "webcam":
            camera(0, -26, 51, 21)
        else:
            m.badge(ink, (0, -26, 51), (53, 3, 28), "100%")
            ports(4, 23, 53)
    elif k in ("b0_max", "extended_pad", "slim_pad"):
        from .keypads import build_keypad

        build_keypad(m, v)
    elif k in ("keyboard", "remote", "mixer"):
        mixer = k == "mixer"
        n = {
            "keyboard": 18 if "TKL" not in v.label else 15,
            "mixer": 14 if "24" in v.label else 11,
            "remote": 3,
        }[k]
        rows = 6 if k == "keyboard" else 10
        w, d = n * 18 + 12, rows * 18 + 9
        b(c, 0, 0, 7, w, d, 14, 6)
        key = "white" if sum(bytes.fromhex(c)) > 565 else "iron"
        if mixer and "MONITOR STATION" in v.label:
            cy("black", 0, -34, 17, 37, 8)
            cy("steel", 0, -34, 28, 32, 17)
            b(ink, 0, -14, 37, 3, 17, 2)
            for x in (-80, -56, 56, 80):
                cy("iron", x, -33, 24, 10, 21)
                for y in (9, 30, 51, 72):
                    b(v.accent if y == 30 else "white", x, y, 16, 16, 11, 6)
            b(ink, 0, 48, 15, 72, 61, 4)
            for i in range(11):
                b("mint", i * 6 - 30, 48, 17, 3, 45, 2)
        elif mixer:
            for i in range(n):
                x = (i - (n - 1) / 2) * 18
                b(ink, x, -42, 14, 4, 73, 2)
                b("white", x, -69 + (i * 23) % 53, 18, 13, 9, 8)
                for j, col in enumerate((v.accent, "iron", "steel")):
                    cy(col, x, 8 + j * 18, 19, 6, 12)
            b(ink, 0, 69, 15, w - 24, 34, 4)
            for i in range(n):
                b("448eb2", (i - (n - 1) / 2) * 18, 69, 17, 9, 15 + i % 4 * 4, 1)
        else:
            for i in range(n):
                for j in range(rows):
                    space = k == "keyboard" and j == 0 and 3 <= i <= 8
                    if space and i != 3:
                        continue
                    x = (i - (n - 1) / 2) * 18 + (45 if space else 0)
                    y = (j - (rows - 1) / 2) * 18
                    b(key, x, y, 17, 106 if space else 16, 16, 8, 3)
                    if not space:
                        b("a2a6aa", x - 2, y + 2, 21, 4, 1.4, 0.6)
    elif k == "mouse":
        b(dark, 0, 0, 8, 61, 102, 16, 7)
        o(c, 0, 0, 18, 73, 124, 45)
        for x in (-15, 15):
            o(c, x, 26, 26, 29, 59, 22)
        cy("rubber", 0, 32, 36, 8, 9, "x")
        b(dark, 0, 42, 35, 1, 27, 2)
        cy(v.accent, 0, 9, 40, 3, 3)
    elif k in ("headset", "phones"):
        m.tube(c, 9, *[(84 * cos(i * pi / 24), 0, 92 + 89 * sin(i * pi / 24)) for i in range(25)])
        for x in (-84, 84):
            b(metal, x, 0, 81, 13, 22, 48, 6)
            o(c, x, 0, 47, 41, 78, 93)
            o("hide", x * 0.8, 0, 45, 29, 85, 95)
            cy(dark, x * 1.21, 0, 49, 31, 12, "x")
            cy(c, x * 1.27, 0, 49, 24, 5, "x")
        if k == "headset":
            rail(m, dark, 3, (97, -6, 40), (103, -94, 23), (37, -112, 12))
            o("mesh", 38, -111, 13, 31, 18, 17)
    elif k == "game":
        arcade = "ARCADE" in v.label
        b(c, 0, 10, 17, 153, 76, 34, 16)
        if not arcade:
            for x in (-57, 57):
                o(c, x, -7, 17, 47, 91, 42)
        for x, y in ((-31, 23), (26, -6)):
            cy(dark, x, y, 36, 12, 8)
            cy("rubber", x, y, 41, 10, 4)
        for i, col in enumerate(("enamel", "azure", "green", "yellow")):
            a = i * pi / 2
            cy(col, 54 + 11 * cos(a), 24 + 11 * sin(a), 36, 4, 7)
        b(dark, -51, -2, 36, 21, 7, 6)
        b(dark, -51, -2, 36, 7, 21, 6)
        if arcade:
            cy(metal, 0, 0, 56, 4, 49)
            o(dark, 0, 0, 80, 28, 28, 28)
    elif k in ("studio", "amp"):
        b(c, 0, 0, 145, 178, 186, 290, 9)
        b(dark, 0, -93, 145, 167, 8, 278)
        if k == "studio":
            sub = "SUB" in v.label
            for z, r in [(142, 76)] if sub else [(99, 69), (222, 40)]:
                cy("iron", 0, -98, z, r, 9, "y")
                m.loop("rubber", 0, -104, z, r * 1.74, r * 1.74, r * 0.09, "y")
                cy("mesh", 0, -104, z, r * 0.77, 6, "y")
                o(dark, 0, -109, z, r * 0.81, 19, r * 0.81)
            b(ink, 0, -99, 16, 105, 5, 11)
        else:
            b("mesh", 0, -98, 137, 155, 9, 227)
            for x in range(-56, 57, 28):
                cy(metal, x, -101, 268, 10, 13, "y")
    elif k == "mic":
        slab(m, dark, 6, 69, 12)
        cy(dark, 0, 0, 52, 7, 93)
        cy(c, 0, 0, 137, 36, 103)
        cy("mesh", 0, 0, 208, 35, 58)
        o("mesh", 0, 0, 232, 70, 70, 31)
        for z in (94, 181, 232):
            cy(dark, 0, 0, z, 37, 6)
        cy(metal, 0, -36, 131, 13, 9, "y")
    elif k == "screen":
        b(dark, 0, 0, 9, 213, 194, 18, 6)
        b(c, 0, 25, 131, 46, 46, 251, 10)
        b(dark, 0, 0, 249, 609, 32, 342, 8)
        b(ink, 0, -16, 252, 597, 5, 322)
        m.badge(dark, (0, -17, 85), (43, 3, 10), "OMEN")
        b("mint", 278, -17, 85, 6, 3, 2)
    elif k == "light":
        b(c, 0, 0, 62, 116, 72, 110, 14)
        b("opal", 0, -36, 62, 103, 7, 94)
        for i in range(7):
            b(dark, 58, i * 7 - 22, 69, 3, 4, 52)
        cy(dark, 0, 0, 8, 21, 16)
    else:
        raise ValueError(k)
