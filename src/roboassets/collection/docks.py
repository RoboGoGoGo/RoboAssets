"""Desktop stands, port replicators, portable hubs and storage enclosures."""

from math import cos, pi, sin

from .charge_stands import Face
from .housewares import rail
from .power import _socket


def _ports(m, face, kinds, positions, y=0, tongue="254e77"):
    # A and C are USB. Other openings are card readers, video, LAN and audio.
    for kind, x in zip(kinds, positions, strict=True):
        if kind in "AC":
            _socket(m, face, kind, x, y, tongue if kind == "A" else "414247")
        elif kind in "JPB":
            r = {"J": 2.3, "P": 4.2, "B": 5.4}[kind]
            face.disc(m, "steel", r + 0.75, 1.4, x=x, y=y)
            face.disc(m, "27282b" if kind != "B" else "space_gray", r, 1.3, x=x, y=y, z=0.55)
            face.disc(
                m,
                "0b0d11" if kind != "B" else "accee1",
                r * 0.72 if kind != "B" else 0.8,
                0.56,
                x=x,
                y=y,
                z=1.17,
            )
        else:
            w, h = {"S": (25, 2.5), "M": (13, 1.6), "H": (15, 5.5), "E": (16, 13), "D": (17, 5.6)}[
                kind
            ]
            face.plate(m, "iron", w + 1, h + 0.8, 1.15, 0.66, x=x, y=y)
            face.plate(m, "0a0a0c", w, h, 1, 0.54, x=x, y=y, z=0.47)
            if kind in "HD":
                face.plate(m, "414044", w - 4, 1.1, 0.62, 0.28, x=x, y=y, z=0.79)
            if kind == "E":
                for i in range(8):
                    face.plate(m, "b69761", 0.55, 3, 0.38, 0.18, x=x + i - 3.5, y=y - 4, z=1)


def _riser(m, v):
    # A continuous bent aluminium sheet, including the returns under both feet.
    half = v.width / 2
    h = v.height - 1

    def profile(radius):
        x = half - 12
        right = [(half - 34, 12 - radius)]
        for center, start in ((12, -pi / 2), (h - 12, 0)):
            for i in range(10):
                a = start + i * pi / 18
                right.append((x + radius * cos(a), center + radius * sin(a)))
        return right + [(-u, z) for u, z in reversed(right)]

    m.plate(v.coat, profile(12) + profile(7.8)[::-1], 0, v.depth, side=True, edge=0.7)
    for side in (-1, 1):
        m.box("rubber", side * (half - 22), 0, 0, 20, v.depth - 8, 2.4, 1)
    f = Face((0, -v.depth / 2 + 3, 27), 0)
    f.plate(m, v.accent, 206, 20, 56, 6, z=-28)
    _ports(m, f, "CAASMJ", [-70, -39, -9, 24, 51, 72])
    _ports(m, Face((0, f.center[1] + 56, 27), 180), "C", [0])


def _square(m, v):
    mini = v.variant == "mac_mini"
    h = v.height
    deck = Face((0, 0, 0), 90)
    deck.plate(m, "rubber", 117, 117, 3, 23, z=1.5)
    deck.plate(m, v.coat, 127, 127, h - 4, 23, z=h / 2)
    f = Face((0, -63.5, h / 2), 0)
    if mini:
        # Model the stand itself, leaving its circular seat clear.
        deck.plate(m, v.accent, 125, 125, 3, 22, z=h - 1.5)
        deck.disc(m, "222326", 53, 2.1, bore=47, z=h)
        for x in (-34, 34):
            for i in range(10):
                deck.plate(m, "0d0e10", 2, 20, 1, 0.75, x=x + i * 2.9 - 13, y=0, z=h)
        _ports(m, f, "SAAA", [-27, 1, 21, 41], tongue="33343a")
    else:
        deck.plate(m, v.coat, 126, 126, 3, 23, z=h - 1.5)
        m.printed(v.coat, (0, 0, h), (47, 11, 0.42), v.brand.upper())
        _ports(m, f, "B", [-43], 7)
        _ports(m, f, "JS", [-8, 22], 3)
        _ports(m, f, "M", [22], 9)
        _ports(m, f, "CA", [-8, 22], -8, tongue="282830")
        rear = Face((0, 63.5, h / 2), 180)
        rear.plate(m, "18191c", 76, 7, 1, 3, y=-17)
        _ports(m, rear, "PEAC", [34, 12, -9, -30], -4)
        _ports(m, rear, "CCCC", [-30, -10, 10, 30], 11)
        for side in (-1, 1):
            for row in range(11):
                m.box("74757a", side * 63.5, 0, 10 + 3.2 * row, 0.62, 82, 1.3, 0.3)


def _workstation(m, v):
    k, c, a = v.variant, v.coat, v.accent
    w, d, h = v.width, v.depth, v.height
    f = Face((0, -d / 2, h / 2), 0)
    rear = Face((0, d / 2, h / 2), 180)
    if k == "multimedia":
        f.plate(m, c, w, h, d, 16, z=-d / 2)
        f.plate(m, a, w - 38, h - 10, 1.5, 8)
        rear.plate(m, a, w - 14, h - 6, 1.5, 8)
        f = Face((0, -d / 2 - 0.75, h / 2), 0)
        rear = Face((0, d / 2 + 0.75, h / 2), 180)
        _ports(m, f, "SACJCB", [-57, -30, -6, 16, 35, 60])
        _ports(m, f, "M", [-57], 6)
        for y in (-5, 5):
            _ports(m, rear, "AAHH", [-66, -46, 16, 39], y)
        _ports(m, rear, "ECP", [-17, -34, 63])
    elif k == "displaylink":
        f.plate(m, c, w, h, d, 9, z=-d / 2)
        f.plate(m, a, w - 2, h - 4, 2, 7)
        _ports(m, Face((0, -d / 2 - 1, h / 2), 0), "JSAAAB", [-73, -51, -23, 0, 29, 72])
        _ports(m, rear, "CCCHHEP", [72, 50, 28, 0, -22, -47, -70])
        m.printed(c, (0, 0, h), (48, 12, 0.45), v.brand.upper())
    elif k == "quad":
        Face((0, 0, h / 2), 90).plate(m, c, w, d, h, 5)
        _ports(m, f, "B", [0], 54)
        _ports(m, f, "M", [-9], 6)
        _ports(m, f, "S", [-9], -7)
        for i, t in enumerate("CCA"):
            _ports(m, f, t, [11], -9 - i * 22)
        _ports(m, f, "J", [-10], -55)
        for i, t in enumerate("DDHHCP"):
            _ports(m, rear, t, [11], 58 - i * 23)
        for i, t in enumerate("AAAE"):
            _ports(m, rear, t, [-11], 58 - i * 27)
        for side in (-1, 1):
            m.box(a, side * w / 2, 41, 83, 1, 19, 141)
            for i in range(26):
                m.box(c, side * w / 2, 41, 19 + 5 * i, 2, 16, 2)
    else:
        copper = k == "max17"
        m.box(c, 0, 0, h / 2, w, d, h, 1.8 if copper else 4)
        if copper:
            _ports(m, f, "BMS", [-43, -13, 20], 11)
            _ports(m, f, "CCCJ", [-43, -14, 14, 40], -6)
            m.box(a, 0, 0, 1, w + 0.4, d, 2)
            for side in (-1, 1):
                for i in range(12):
                    y = -d / 2 + 12 + i * 9.6
                    rail(
                        m,
                        a,
                        1.6,
                        (side * w / 2, y, 1),
                        (side * w / 2, min(d / 2, y + 116), min(h - 3, 1 + (d / 2 - y) * 0.45)),
                    )
            _ports(m, rear, "CAAAHHEP", [-58, -43, -25, -7, 12, 30, 49, 63], -6)
            _ports(m, rear, "CCC", [-31, 0, 31], 9)
        else:
            _ports(m, f, "AAASMB", [-54, -34, -14, 12, 35, 52], -3)
            for i in range(37):
                f.plate(m, a, 2.6, 2, 1, 0.45, x=i * 3.2 - 58, y=9)
            _ports(m, rear, "CCEP", [-41, -15, 13, 40])
        m.printed(c, (0, 0, h), (43, 12, 0.4), v.brand)


def build(m, v):
    if v.variant == "riser":
        _riser(m, v)
    elif v.variant in ("mac_mini", "cubedock"):
        _square(m, v)
    elif v.variant in ("multimedia", "displaylink", "quad", "max10", "max17"):
        _workstation(m, v)
    elif v.form in ("nas", "ssd"):
        _storage(m, v)
    else:
        _portable(m, v)


def _cable(m, c, x, y, z, end_x, end_y, reach):
    jacket = "252529"
    rail(m, jacket, 2.3, (x, y - 1, z), (x, reach, z), (end_x, reach, z), (end_x, end_y + 8, z))
    m.box(jacket, end_x, end_y + 12, z, 6, 8, 6, 2)
    m.box(c, end_x, end_y, z, 12, 20, 6.4, 2)
    m.box("steel", end_x, end_y - 13, z, 8.6, 7, 3, 1.3)
    m.box("242329", end_x, end_y - 16.4, z, 6.6, 0.7, 1.5)


def _portable(m, v):
    k, c = v.variant, v.coat
    w, h = v.width, v.height
    if k == "combo":
        # Sloped desktop housing with a cylindrical cable channel.
        f = Face((0, -6, 17), 52)
        f.plate(m, c, 125, 46, 6, 4)
        m.cylinder("steel", 0, 14, 14, 14, 123, "x")
        m.box("rubber", 0, 0, 1, 112, 43, 2, 1)
        _ports(m, Face(tuple(f.at(z=3)), 52), "MSAAA", [-47, -22, 5, 26, 47])
        rail(
            m, "dedde1", 2.2, (60, 14, 14), (97, 12, 16), (105, -38, 5), (61, -43, 5), (10, -43, 5)
        )
        m.box(c, 3, -43, 5, 22, 11, 6, 2)
        m.box("steel", -11, -43, 5, 7, 8.6, 3, 1.2)
        return
    if k == "clamp":
        Face((0, 0, 8), 90).plate(m, c, w, 32, 16, 4)
        _ports(m, Face((0, -16, 8), 0), "SAAAC", [-40, -11, 10, 30, 47])
        for x in (-27, 27):
            m.box(v.accent, x, -7, 20, 23, 4, 11)
            m.box("rubber", x, 9, 20, 21, 5, 11)
        m.cylinder("iron", 0, 0, 20, 6, 12)
        _cable(m, c, -47, 14, 9, 48, 41, 82)
        return
    if k in ("snap", "surface", "pro_slim"):
        deck = Face((0, 0, h / 2), 90)
        deck.plate(m, c, w, 28, h, 6 if k != "pro_slim" else 2)
        f = Face((0, -14, h / 2), 0)
        if k == "snap":
            _ports(m, f, "CHASC", [-45, -27, -7, 17, 42], tongue="3e4145")
            _ports(m, f, "M", [17], -3.7)
            deck.plate(m, v.accent, w - 2, 27, 1.2, 5, z=h / 2)
        elif k == "surface":
            _ports(m, f, "CCAHS", [-46, -29, -11, 9, 35], tongue="303135")
            _ports(m, f, "M", [35], 3.8)
            m.box("rubber", 0, 13, h / 2, w - 4, 3, h + 1)
        else:
            _ports(m, f, "CHAASC", [-54, -33, -10, 10, 33, 54], tongue="303135")
            _ports(m, f, "M", [33], 3.4)
        for x in (-w / 2 + 17, -w / 2 + 32):
            m.box("steel", x, 17, h / 2, 9, 7, 3, 1.3)
            m.box("141518", x, 20.5, h / 2, 7, 0.5, 1.7)
        return
    d = {
        "power": 43,
        "multimedia_m1": 39,
        "ethernet": 32,
        "extend": 39,
        "office": 28,
        "revodok": 35,
    }[k]
    deck = Face((0, 0, h / 2), 90)
    if k in ("office", "ethernet", "multimedia_m1"):
        Face((0, 0, h / 2), 0).plate(m, c, w, h, d, min(h * 0.44, 9))
    else:
        deck.plate(m, c, w, d, h, 2 if k == "revodok" else 7)
    f = Face((0, -d / 2, h / 2), 0)
    if k == "power":
        _ports(m, f, "CCCC", [-35, -12, 12, 35])
    elif k == "ethernet":
        _ports(m, Face((0, 0, h), 90), "AAA", [-19, 2, 23])
        m.box(v.accent, w / 2, 0, h / 2, 2, d - 4, h - 2, 0.95)
        m.box("0e0e10", w / 2 + 1, 0, h / 2, 1, 16, 12)
    elif k == "office":
        _ports(m, f, "AAAC", [-38, -12, 14, 39])
        m.box("iron", w / 2, 2, h / 2, 1, 16, 6)
        m.box("101115", w / 2 + 0.5, 2, h / 2, 1, 14, 4)
    elif k == "multimedia_m1":
        _ports(m, f, "CHHAAS", [-56, -36, -14, 8, 29, 52], tongue="272830")
        _ports(m, f, "M", [52], -4)
    elif k == "extend":
        _ports(m, f, "CHH", [-29, 0, 29])
        for i in range(14):
            for j in range(4):
                m.cylinder("1c1c20", -45 + i * 7, -11 + j * 7, h, 0.74, 0.65)
        m.box("iron", 0, 0, h - 0.5, w - 16, 3, 1.4)
    elif k == "revodok":
        _ports(m, f, "CAACC", [-44, -22, 0, 23, 43])
        _ports(m, Face((0, d / 2, h / 2), 180), "SM", [-27, 0])
        for i in range(11):
            m.box("373843", 0, -14 + i * 2.8, h, w - 4, 0.8, 0.8, 0.32)
        m.box("202028", 41, 0, h, 5, 28, 1)
        m.box("iron", w / 2, 0, h / 2, 1, 15, 6)
        m.box("101115", w / 2 + 0.5, 0, h / 2, 1, 13, 4)
    if k not in ("extend", "revodok", "ethernet"):
        m.printed(c, (0, 0, h), (41, 11, 0.4), v.brand.upper())
    if k in ("office", "ethernet", "revodok"):
        # Cable exits the short end. The free plug rests next to the body.
        z = h / 2
        jacket = "e8e8e8" if k == "office" else "222126"
        reach = v.depth - d / 2 - 3
        end = w / 2 - 20 if k != "ethernet" else 4
        rail(
            m,
            jacket,
            2.5,
            (-w / 2 + 1, 0, z),
            (-w / 2 - 34, 0, z),
            (-w / 2 - 34, reach, z),
            (-17, reach, z),
            (end, reach, z),
        )
        m.box(c, end + 11, reach, z, 24, 11, 6, 2)
        m.box("steel", end + 26, reach, z, 7, 8, 3, 1)
        m.box("191920", end + 29, reach, z, 1, 6, 1.3)
    elif k == "extend":
        _cable(m, c, -w / 2 + 11, d / 2, h / 2, 2, d / 2 + 21, v.depth - d / 2 + 13)
    else:
        _cable(m, c, -w / 2 + 10, d / 2, h / 2, w / 2 - 9, d / 2 + 20, v.depth - d / 2 + 6)


def _storage(m, v):
    k, c, a = v.variant, v.coat, v.accent
    w, d, h = v.width, v.depth, v.height
    f = Face((0, -d / 2, h / 2), 0)
    rear = Face((0, d / 2, h / 2), 180)
    if k == "nvme":
        f.plate(m, a, w - 9, h - 6, d, 6, z=-d / 2)
        for sign in (-1, 1):
            for i in range(19):
                m.box("858796", sign * (w / 2 - 2.5), -54 + i * 6, h / 2, 5, 3.2, h - 3, 1.45)
        f.plate(m, c, w, h, 6, 6)
        rear.plate(m, c, w, h, 6, 6)
        m.badge(c, (0, -d / 2 - 3, h - 13), (34, 1, 10), v.brand)
        m.box("11131a", 0, -d / 2 - 3, 17, 6, 1, 1.5)
        _ports(m, Face((0, d / 2 + 3, h / 2), 180), "C", [0], 28)
        return
    raid = k == "raid"
    f.plate(m, c if not raid else "606372", w, h, d, 8, z=-d / 2)
    f.plate(m, "7b8088" if raid else a, w - 5, h - 5, 4, 6)
    f.plate(m, "191a1d", w - 10, h - 10, 4, 4, z=2)
    if raid:
        for i in range(5):
            z = 26 + 32 * i
            m.box(a, -7, -d / 2 - 5, z, 97, 6, 29, 2)
            m.box("iron", 44, -d / 2 - 5, z, 10, 5, 25)
            m.cylinder("728998", 55, -d / 2 - 4, z, 1, 1, "y")
    else:
        bays = 4 if k == "dxp4800" else 2
        pitch = (w - 19) / bays
        for i in range(bays):
            x = (i - (bays - 1) / 2) * pitch
            m.box("262625", x, -d / 2 - 5, 99, pitch - 2, 5, 138, 3)
            m.badge(c, (x, -d / 2 - 8, 113), (pitch - 4, 3, 105), f"{i + 1:02d}")
            m.box("292829", x, -d / 2 - 8, 45, pitch - 4, 4, 28, 2)
            m.cylinder("141415", x, -d / 2 - 10, 45, 5, 1.4, "y")
            m.box("494748", x, -d / 2 - 11, 45, 1.2, 1, 6)
        for i in range(bays + 2):
            m.cylinder("aecfe2", -w / 2 + 33 + i * 7, -d / 2 - 4, 17, 0.8, 1, "y")
        ports = Face((0, -d / 2 - 4, 17), 0)
        _ports(m, ports, "B", [-w / 2 + 19])
        if bays == 4:
            _ports(m, ports, "SCA", [13, 39, 62])
        else:
            _ports(m, ports, "CA", [15, 34])
    for side in (-1, 1):
        m.box("rubber", side * (w / 2 - 15), 0, 1, 17, d - 25, 5)
    fan = min(w * 0.4, 58)
    rear.disc(m, "17181a", fan, 2, y=-18)
    for i in range(1, 8):
        r = fan * i / 8
        rear.disc(m, "39393a", r, 2, bore=r - 1.7, y=-18, z=1)
    rear.disc(m, "262629", fan / 3, 4, y=-18)
    for i in range(4):
        t = pi * (i + 0.5) / 2
        rail(m, "iron", 1.4, rear.at(y=-18, z=1.5), rear.at(fan * cos(t), fan * sin(t) - 18, 1.5))
    if raid:
        _ports(m, rear, "PC", [-20, 14], 61)
    else:
        _ports(m, rear, "EAAP", [-33, -11, 10, 33], 61)
