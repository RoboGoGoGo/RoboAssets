"""Portable power, audio, computing and camera equipment."""

from math import cos, pi, sin

from .housewares import rail, slab


def build(m, v):
    b, o, cy = m.box, m.oval, m.cylinder
    k, c = v.form, v.coat
    dark, metal, ink = "blackmetal", "steel", "screen"

    def camera(x, y, z, r):
        for i, (a, col) in enumerate(
            ((r, dark), (r * 0.82, metal), (r * 0.76, ink), (r * 0.52, "smoke"))
        ):
            cy(col, x, y - i * 1.6, z, a, 5, "y")
        o("7293ad", x + r * 0.2, y - 8, z + r * 0.17, r * 0.24, 2, r * 0.14)

    if k in ("stand", "puck", "charger", "laptop_stand", "wallet") or v.variant in (
        "fusion",
        "fusion_plus",
    ):
        from . import charge_stands

        charge_stands.build(m, v)
        return

    if k in ("plug", "bank", "tower", "chargeview", "carport"):
        from . import power

        return power.build(m, v)
    if k in ("hub", "corded", "nas", "ssd"):
        from . import docks

        return docks.build(m, v)
    if k == "interface":
        w, h = 195, 41
        b(c, 0, 0, h / 2, w, 72, h, 6)
        b(dark, 0, -36, h / 2, w - 4, 4, h - 4)
        for x in (-72, -39):
            camera(x, -38, h / 2, 14)
        for x in (0, 28, 65):
            cy(metal, x, -41, 20, 13 if x == 65 else 9, 13, "y")
            b(dark, x, -48, 25, 2, 2, 7)
        for j in range(5):
            b("mint", 44, -38, 11 + j * 4, 5, 2, 2)
    elif k in ("speaker", "lens"):
        if k == "speaker":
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
    elif k == "tripod":
        cy(dark, 0, 0, 221, 12, 183)
        for a in (0, 2 * pi / 3, -2 * pi / 3):
            x, y = cos(a), sin(a)
            rail(m, dark, 7, (0, 0, 209), (146 * x, 146 * y, 6))
            rail(m, "iron", 3, (0, 0, 155), (94 * x, 94 * y, 78))
            o("rubber", 146 * x, 146 * y, 6, 19, 19, 14)
        cy(c, 0, 0, 310, 26, 23)
        cy(metal, 0, 0, 324, 5, 9)
    elif k == "webcam":
        _webcam(m, v)
    elif k == "remote":
        _remote(m, v)
    elif k in ("b0_max", "extended_pad", "slim_pad"):
        from .keypads import build_keypad

        build_keypad(m, v)
    elif k in ("keyboard", "mixer"):
        mixer = k == "mixer"
        n = {
            "keyboard": 18 if "TKL" not in v.label else 15,
            "mixer": 14 if "24" in v.label else 11,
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
    elif k in ("mouse", "vertical_mouse"):
        from . import mice

        mice.build(m, v)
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


def _remote(m, v):
    from .charge_stands import Face

    long = v.variant == "rc20"
    w, d, h = v.width, v.depth, v.height
    face = Face((0, 0, h - 3), 90)
    face.plate(m, v.coat, w, d, h - 3, 2 if long else 7, z=-(h - 3) / 2)
    face.plate(m, "121214", w - 1, d - 1, 1.5, 2 if long else 6, z=0.2)
    y = 0 if long else 28

    def label(x, y, z, w, h, word, color="28282a"):
        m.printed(color, (x, y, z), (w, h, 0.65), word)

    if long:
        face.plate(m, "343539", w - 2, 24, 1.1, 1, y=67, z=1)
        label(0, 67, h - 1.5, 22, 7, "EDIFIER", "343539")
        for side, keys in (
            (-1, ("Power", "OPT", "PC", "MONITOR", "CLASSIC")),
            (1, ("MUTE", "COX", "AUX", "DYNAMIC", "VOCAL")),
        ):
            x = side * 11.5
            for row, word in enumerate(keys):
                pos = (49, 39, 32, 22, 15)[row]
                m.box("313135", x, pos, h - 1, 12, 5, 2.7, 1)
                label(x, pos, h + 0.35, 11, 4, word, "313135")
        m.box("38383d", 0, 39, h - 1, 8, 5, 2.5, 1)
    else:
        face.disc(m, "29292b", 5.7, 2.3, y=55, z=2)
        m.ring("df493a", 0, 55, h + 0.2, 3.1, 0.7, 2.55)
        m.box("df493a", 0, 58, h + 0.45, 0.68, 3, 0.5)
        for i, word in enumerate(("LINE 1", "LINE 2", "COAX", "OPT", "BT", "Mute")):
            x = 10.5 if i % 2 else -10.5
            pos = -(i // 2) * 16
            face.disc(m, "0a0b0d", 8, 1.9, x=x, y=pos, z=1.3)
            face.disc(m, "262628", 7.3, 1.9, x=x, y=pos, z=2.4)
            label(x, pos, h + 0.34, 11, 6, word, "262628")
        label(0, -54, h - 2, 24, 8, "EDIFIER", "121214")
    r = 15 if long else 19
    face.disc(m, "18181a", r, 2, y=y, z=1.6)
    face.disc(m, "353538" if long else "222224", r - 0.55, 1.9, y=y, z=2.1)
    face.disc(m, "151517", r * 0.48, 1.6, y=y, z=2.5)
    for dx, dy, word in [(0, 1, "+"), (0, -1, "-"), (-1, 0, "<<"), (1, 0, ">>"), (0, 0, ">||")]:
        label(
            dx * r * 0.7, y + dy * r * 0.7, h + 0.3, 6, 4, word, "28282a" if dx or dy else "151517"
        )


def _webcam(m, v):
    from .charge_stands import Face

    back = Face((0, 16, 15), -21)
    back.plate(m, "292931", 49, 31, 5, 4)
    back.plate(m, "rubber", 43, 27, 1.6, 3, z=2.6)
    m.box("34343b", 0, 4, 30, 51, 36, 5, 2)
    m.badge(v.accent, (0, -14, 28), (51, 5, 10), "UGREEN", 2)
    m.cylinder("iron", 0, 0, 34, 10, 8)
    front = Face((0, -10, 50), 0)
    front.plate(m, "3e414c", 104, 32, 22, 14, z=-11)
    front.plate(m, v.accent, 103, 31, 3, 14)
    front.plate(m, v.coat, 98, 28, 2, 13, z=1.4)
    for i in (-1, 1):
        front.disc(m, "101014", 1.1, 1, x=i * 34, z=2.5)
    for i, (r, mat) in enumerate(
        ((15, "blackmetal"), (13, "iron"), (11, "101114"), (8, "282b49"), (5, "44548e"))
    ):
        front.disc(m, mat, r, 4, z=2 + i * 1.8)
    front.disc(m, "9aa6cf", 1.6, 1, x=2, y=2, z=11)
    m.cylinder("black", 0, -10, 66, 3, 13, "x")
    lid = Face((0, -15, 79), -24)
    lid.disc(m, "19191e", 15, 3)
    lid.disc(m, "323236", 13, 1.5, z=1.4, bore=11)
