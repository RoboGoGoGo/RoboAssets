"""Wall, desktop, battery and in-car charging devices, in millimetres."""

from math import cos, pi, sin

from .charge_stands import Face, usb
from .housewares import rail, slab


def _socket(m, face, kind, x, y, color="393a40"):
    w, h, r = (9, 3.6, 1.72) if kind == "C" else (14, 6, 1)
    face.plate(m, "iron", w + 1, h + 1, 1.5, r, x=x, y=y)
    face.plate(m, "090a0c", w, h, 0.85, r, x=x, y=y, z=0.59)
    face.plate(m, color, w - 3, 1 if kind == "C" else 2, 0.6, 0.35, x=x, y=y, z=1)


def desktop(m, v):
    b, cy = m.box, m.cylinder
    variant = v.variant
    if v.form == "chargeview":
        # The two desktop chargers share an inclinable open cradle.
        large = variant == "charge240"
        w = 149 if large else 113
        cy("rubber", 0, 0, 2, 39, 4)
        slab(m, "black", 5, 41, 6)
        # Two curved cheeks support the tilted housing, leaving a cable gap.
        angles = [i * pi / 36 for i in range(-14, 15)]
        for sign in (-1, 1):
            outline = [
                (sign * r * cos(t), r * sin(t))
                for r, arc in ((40, angles), (31, reversed(angles)))
                for t in arc
            ]
            m.plate("black", outline, 17, 23, edge=1.2)
            cy("iron", sign * 35, 0, 29, 8, 10, "x")
        f = Face((0, 0, 53), 12)
        f.plate(m, v.coat, w, 51, 97, 11)
        f.plate(m, "17171a", w - 5, 47, 3, 9, z=49)
        f.plate(m, "0c0d10", w - 10, 43, 2, 7, z=50.5)
        n = 6 if large else 4
        for i in range(n):
            _socket(m, Face(tuple(f.at(0, 0, 51.5)), 12), "C", 22 * (i - (n - 1) * 0.5), -14)
        f.plate(m, "141418", 23, 13, 3, 5, z=-48)
        for x in (-4, 4):
            f.disc(m, "050608", 4.6, 2, x=x, z=-49)
            f.disc(m, "steel", 1, 1, x=x, z=-50)
        # The display follows the tilt, including its LED power arc.
        curve = [
            f.at(18 * cos(t), -4 + 18 * sin(t), 51.52) for t in [i * pi / 28 for i in range(29)]
        ]
        rail(m, v.accent, 0.57, *curve)
        f.plate(
            m,
            "101214",
            26,
            11,
            0.6,
            1,
            y=4,
            z=51.55,
            legend=("display", "240 W" if large else "140 W"),
        )
    elif variant == "power300":
        b(v.coat, 0, 0, 76, 93, 104, 144, 11)
        m.badge("101116", (0, -52, 106), (83, 5, 73), "100%", 7)
        m.loop("73737a", 0, -54.5, 106, 54, 54, 0.6, "y")
        for x in (-22, 22):
            _socket(m, Face((0, -52, 47), 0), "A", x, 0, "9a65c7")
        for x in (-22, 0, 22):
            usb(m, -52, 31, x)
        b("51515e", 0, -52, 47, 11, 3, 14, 1)
        for sign in (-1, 1):
            cy("iron", sign * 47, 0, 119, 8, 6, "x")
            cy("steel", sign * 50, 0, 119, 5, 2, "x")
            rail(m, "rubber", 5, (sign * 48, 0, 118), (sign * 48, 64, 89), (sign * 21, 66, 88))
            b("rubber", sign * 32, 0, 4, 17, 81, 6, 3)
        b("rubber", 0, 66, 88, 62, 11, 11, 4)
    else:
        large = variant == "gan200"
        w, h = (35, 100) if large else (29, 74)
        z = 13 if large else 1
        f = Face((0, -47, z + h / 2), 0)
        f.plate(m, "space_gray" if large else "steel", w, h, 94, 10, z=-47)
        f.plate(m, "23252a", w - 2, h - 3, 4, 9)
        face = Face((0, -49, z + h / 2), 0)
        for i, kind in enumerate("CCCCCC" if large else "CCA"):
            _socket(
                m,
                face,
                kind,
                0,
                (2.5 - i) * 14 if large else 10 - 16 * i,
                "282931" if kind == "C" else "2864b8",
            )
        if large:
            # Curved support arch, with broad feet at both ends.
            for x in (-17, 17):
                rail(
                    m,
                    "black",
                    5,
                    (x, -48, 3),
                    (x, -24, 1),
                    (x, -11, 17),
                    (x, 10, 18),
                    (x, 25, 1),
                    (x, 48, 3),
                )
            for y in (-33, 33):
                b("black", 0, y, 6, 36, 24, 14, 4)
        else:
            b("3fcbf4", 0, -49, 61, 7, 1.2, 1)
        cy("iron", 0, 46, z + 14, 7, 5, "y")


def wall(m, v):
    k, c = v.variant, v.coat
    w, d, h = {
        "onthego": (38, 45, 38),
        "pd100": (33, 79, 70),
        "swift": (30, 47, 36),
        "aivyo": (38, 49, 44),
        "air": (42, 45, 34),
        "nexode65": (38, 62, 44),
        "comet": (47, 102, 17),
    }[k]
    f = Face((0, -d / 2, 0), 0)
    f.plate(m, c, w, h, d, min(h / 3, 8), z=-d / 2)
    f.plate(m, "111314" if k == "aivyo" else c, w - 2, h - 2, 1.5, min(h / 3, 7))
    ports = Face((0, -d / 2 - 0.75, 0), 0)
    if k == "nexode65":
        for i, t in enumerate("CCA"):
            _socket(m, ports, t, 0, 12 - 11 * i, "6c478c" if i == 2 else "26242b")
        for sign in (-1, 1):
            m.box("91bb75", sign * w / 2, 0, 0, 1, 53, 35)
            m.cylinder("d2e7a4", sign * w / 2, 6, 0, 12, 2, "x")
            m.cylinder("48844a", sign * (w / 2 + 1), 4, 4, 6, 1, "x")
    elif k == "comet":
        for x in (-10, 10):
            _socket(m, ports, "C", x, 0)
    elif k == "aivyo":
        m.badge("101318", (0, -d / 2 - 1, 6), (29, 1, 12), "45W")
        m.loop("508371", 0, -d / 2 - 1, -9, 8, 8, 0.55, "y")
        _socket(m, Face((0, -11, h / 2), 90), "C", 0, 0)
    else:
        position = {"swift": 9, "onthego": -6, "pd100": 25, "air": 9}[k]
        _socket(m, ports, "C", 0, position, v.accent)
        if k == "pd100":
            m.cylinder("6cbc99", 0, -d / 2 - 1, 17, 1, 1, "y")
            m.badge(c, (0, -d / 2 - 1, -24), (25, 1, 10), "100W")
            f.plate(m, "242427", 33, 70, 18, 8, z=8 - d)
        if k == "air":
            m.badge(c, (0, -d / 2 - 1, -9), (25, 1, 10), "45 W")
    if k in ("nexode65", "air"):
        m.box("37373c" if k == "air" else c, 0, d / 2 + 4, 0, 32, 12, 26, 6)
        for x in (-9, 9):
            m.cylinder("steel", x, d / 2 + 19, 0, 2.2, 22, "y")
    elif k == "comet":
        for x in (-6, 6):
            m.box("steel", x, 32, -16, 2, 7, 17)
    else:
        for x in (-6, 6):
            m.box("steel", x, d / 2 + 7, 0, 2, 18, 7)


def portable(m, v):
    k, c, a = v.variant, v.coat, v.accent
    if k in ("pd72", "mix"):
        m.cylinder("chrome", 0, 0, 4, 4, 8)
        m.cylinder("black", 0, 0, 26, 10, 44)
        for x in (-9, 9):
            m.oval("steel", x, 0, 23, 6, 7, 21)
        slab(m, a, 56, 17, 22, 3)
        slab(m, c, 67, 15, 2)
        for i, kind in enumerate("CA" if k == "pd72" else "CAC"):
            _socket(
                m,
                Face((0, 0, 68), 90),
                kind,
                0,
                5 - 10 * i if k == "pd72" else 8 - 8 * i,
                "e88547" if k == "mix" else "26272b",
            )
        return
    if k == "mini":
        m.box(c, 0, 0, 13, 60, 84, 26, 10)
        _socket(m, Face((0, -42, 13), 0), "A", 0, 0, "d38348")
        m.box("iron", 0, 0, 26, 12, 6, 1)
        usb(m, 42, 13)
        return
    w, d, h = {
        "spark": (67, 25, 104),
        "swivel": (63, 43, 120),
        "reel": (66, 27, 120),
        "sprint": (54, 49, 156),
    }[k]
    slab(m, c, h / 2, w / 2, h, 5, aspect=d / w, power=0.38)
    if k == "spark":
        m.badge("d6d7d7", (0, -d / 2, 57), (61, 4, 90), "100%", 1.9)
        m.cylinder("8ece84", 16, -d / 2 - 2, 82, 1, 1, "y")
    elif k == "sprint":
        m.badge("screen", (0, -d / 2, 129), (47, 4, 43), "140W")
        m.cylinder("steel", 0, -d / 2, 94, 6, 4, "y")
        for i in range(5):
            m.box(a, -14 + 7 * i, -d / 2 - 2, 116, 4, 1.4, 9 - i)
    elif k == "swivel":
        slab(m, "screen", 120, 28, 2, aspect=0.6, power=0.39)
        m.loop("82b55e", 8, 0, 121, 16, 16, 0.6)
        m.cylinder("steel", -18, 0, 121, 5, 2)
        rail(m, "3a3e49", 3, (-28, 0, 94), (-56, 0, 80), (-58, 0, 21), (-35, 0, 35), (-39, 0, 70))
        m.box("space_gray", -40, 0, 81, 10, 17, 25, 4)
        m.box("steel", -40, 0, 96, 5, 9, 9)
    elif k == "reel":
        m.badge("screen", (-22, -12, 97), (11, 3, 29), "86%")
        rail(m, c, 2, (18, 0, 118), (18, 0, 136), (7, 0, 136), (-9, 0, 136))
        m.box(a, -17, 0, 136, 18, 10, 6)
        m.box("steel", -29, 0, 136, 9, 8, 3)
    if k != "swivel":
        _socket(m, Face((0, 0, h), 90), "C", 0, 0)
    else:
        usb(m, -d / 2, 14)


def build(m, v):
    if v.form == "plug":
        wall(m, v)
    elif v.form in ("chargeview", "tower"):
        desktop(m, v)
    else:
        portable(m, v)
