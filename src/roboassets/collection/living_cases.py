"""Fitted work surfaces. Dimensions are measured from the front of the base in mm."""

from .casework import Cabinet
from .motion200 import Design
from .originals import bay

# Clear a knee space beside the pedestal on the desks. Other cabinets can
# take full-width fronts or a pair of independently partitioned compartments.
BASES = (
    ("folio", 405, "drawer3 drawer2 drawer1", "left3 drawer1"),
    ("cubicle", 460, "open2 right3", "drawer1 drawer1"),
    ("stationer", 485, "drawer1 drawer1 drawer1 drawer1", "open3 drawer1"),
    ("locker", 420, "left1", "right1"),
    ("journal", 540, "drawer2 open1 drawer1", "pair1"),
    ("bin", 430, "pullout3 drawer1", "open1 open1 open1"),
    ("shutter", 500, "left4 drawer1", "right3 open1"),
    ("archive", 470, "drawer1 drawer1", "drawer1 right2"),
    ("letter", 560, "drawer3 drawer2 split2", "split1 split1 open1"),
    ("valet", 445, "open1 drawer2 drawer1", "glazed1"),
)
WOODS = (
    "white_oak",
    "acacia",
    "384955",
    "stained_wood",
    "pine_board",
    "a25634",
    "black_walnut",
    "e7e6dc",
    "406356",
    "c9b394",
)
PULLS = ("bar", "dot", "gold", "silver", "knob", "slot", "disc", "wood", "edge", "bar")
PACKS = {}
FIXTURES = {}
OPTIONS = {}
for pack, group, setting, kind, options in (
    (
        "desks100",
        "writing_stations",
        "office",
        "writing_desk",
        "panel trestle privacy monitor document sorter gallery rack bridge cubby",
    ),
    (
        "washstands100",
        "mirror_vanities",
        "home",
        "washstand",
        "porthole framed triptych oval double_round ledge marquee twin arched apothecary",
    ),
    (
        "benches100",
        "tool_stations",
        "workshop",
        "workbench",
        "vice tool_rail double_bin shield center_shelf side_bin twin_shelf parts_wall split_rack trolley",
    ),
    (
        "counters100",
        "cafe_counters",
        "kitchen",
        "cafe_counter",
        "brass_rail pastry breakfast two_tier canteen barista display canopy kiosk buffet",
    ),
):
    names = []
    for i, (base, width, a, b) in enumerate(BASES):
        for j, option in enumerate(options.split()):
            name = f"{option}_{base}_{kind}"
            names.append(name)
            OPTIONS[name] = (kind, j)
            desk = kind == "writing_desk"
            sink = kind == "washstand"
            shop = kind == "workbench"
            other = [500, 600, 540, 680, 720, 440, 530, 620, 610, 570][i] + (150 if shop else 0)
            bays = (bay(width, a),) if desk else (bay(width, a), bay(other, b))
            style = (
                ("vessel" if j in (0, 2, 3, 4, 9) else "basinframe")
                if sink
                else "wheels"
                if shop
                else "counter"
                if not desk
                else "flat"
            )
            spec = Design(
                width if desk else width + other,
                (655 if desk else 535 if sink else 720 if shop else 635) + i * 4,
                716 if desk else 870 if sink else 892,
                89 if shop else 56,
                ("374050", "95352f", "455f73", "365558", "383942")[i % 5] if shop else WOODS[i],
                style,
                PULLS[i],
                bays,
            )
            FIXTURES[name] = (group, setting, spec)
    PACKS[pack] = tuple(names)


def fixture(name):
    m = Cabinet(FIXTURES[name][2])
    kind, j = OPTIONS[name]
    w, h, d = m.spec.width, m.spec.height, m.d
    c = m.c
    b = m.box
    metal = "blackmetal"
    if kind == "writing_desk":
        span = 835 + 28 * j
        end = w / 2 + span
        b(c, span / 2, d / 2 - 10, h + 15, w + span + 36, d + 56, 32, 6)
        if j in (0, 2, 5, 9):
            b(c, end - 14, d / 2, h / 2, 28, d, h, 3)
        else:
            for y in [36, d - 36]:
                b(metal, end - 26, y, h / 2, 38, 38, h, 4)
            b(metal, end - 26, d / 2, 22, 38, d - 34, 32, 4)
        if j == 1:
            for start, stop in [(36, d - 36), (d - 36, 36)]:
                m.tube("steel", 10, (end - 40, start, 24), (end - 40, stop, h - 6))
        if j == 2:
            b(c, w / 2 + span / 2, d - 25, h - 178, span - 16, 22, 368)
        if j >= 3:
            x = span / 2
            sw = w + span - 72 if j in (5, 6, 8) else (span - 90 if j == 3 else w - 20)
            if j in (4, 7, 9):
                x = 0
            ht = [135, 325, 260, 175, 475, 485, 345][j - 3]
            for s in (-1, 1):
                b(c, x + s * (sw / 2 - 9), d - 121, h + 30 + ht / 2, 18, 240, ht)
            b(c, x, d - 121, h + 30 + ht, sw, 240, 18)
            if j in (4, 5, 7, 9):
                for k in range(1, (5 if j in (4, 7) else 2)):
                    b(c, x, d - 121, h + 30 + ht * k / (5 if j in (4, 7) else 2), sw - 20, 238, 12)
            if j in (5, 6, 9):
                for s in (-1, 0, 1):
                    b(c, x + s * sw / 4, d - 121, h + 30 + ht / 2, 14, 218, ht - 2)
            if j in (6, 8):
                b(c, x, d - 10, h + 30 + ht / 2, sw, 18, ht)
        m.cylinder(metal, w / 2 + 90, d - 144, h + 31, 29, 4)
        m.cylinder("iron", w / 2 + 90, d - 144, h + 33, 21, 3)
    elif kind == "washstand":
        # Continuous rear splash and uprights connect the mirror to the basin.
        z = h + 490
        mat = "gold" if j in (1, 4, 6) else "steel" if j in (2, 7) else c
        b("stone", 0, d + 4, h - 10, w + 10, 14, 265, 4)
        for s in (-1, 1):
            b(mat, s * w * 0.19, d + 4, h + 165, 23, 17, 344)
        if j in (0, 3, 4, 8):
            for x in [-w * 0.245, w * 0.245] if j == 4 else [0]:
                r = w * 0.217 if j == 4 else 213 if j == 3 else 293
                if j in (8, 3):
                    b(mat, x, d, z - 114, 2 * r, 38, 234)
                    b("mirror", x, d - 20, z - 114, 2 * r - 26, 8, 210)
                for dz in [0, -229] if j == 3 else [0]:
                    m.cylinder(mat, x, d, z + dz, r, 38, "y", 64)
                    m.cylinder("mirror", x, d - 20, z + dz, r - 12, 8, "y", 64)
        else:
            n = 3 if j == 2 else 2 if j == 7 else 1
            sw = (w - 132) / n
            b(mat, 0, d + 15, z, w - 132, 23, 575)
            for k in range(n):
                x = (k - (n - 1) / 2) * sw
                b(mat, x, d, z, sw - 4, 30, 585, 9)
                b("mirror", x, d - 16, z, sw - 31, 9, 556, 4)
            if j == 6:
                for s in (-1, 1):
                    for k in range(-2, 3):
                        m.oval("opal", s * (w / 2 - 84), d - 38, z + k * 103, 49, 58, 49)
            if j == 9:
                for s in (-1, 1):
                    b(c, s * (w / 2 - 70), d - 63, z, 19, 142, 595)
                for k in (-1, 0, 1):
                    b(c, 0, d - 66, z + 278 * k, w - 125, 146, 16)
            if j == 5:
                b(c, 0, d - 64, z - 274, w - 125, 164, 22)
    elif kind == "workbench":
        b("acacia", 0, d / 2, h + 20, w + 46, d + 42, 43, 6)
        for y in (40, d - 40):
            b("steel", w / 2 + 31, y, h - 95, 72, 20, 24)
        b(metal, w / 2 + 64, d / 2, h - 95, 28, d - 50, 28, 10)
        if j in (0, 9):
            x = w / 2 - 155
            b("iron", x, 113, h + 54, 200, 200, 29, 10)
            b("iron", x, 103, h + 93, 120, 265, 65, 14)
            for y in (-13, 144):
                b("iron", x, y, h + 141, 170, 47, 90, 8)
                b("steel", x, y + (-22 if y > 0 else 22), h + 169, 170, 9, 35)
            m.cylinder("chrome", x, -52, h + 98, 19, 72, "y")
            m.cylinder("steel", x, -74, h + 98, 8, 175)
            if j == 0:
                return m
        rise = (0, 280, 345, 440, 470, 515, 600, 690, 785, 570)[j]
        b("iron", 0, d - 12, h + 40 + rise / 2, w, 26, rise)
        for s in (-1, 1):
            b(metal, s * (w / 2 - 19), d - 24, h + 40 + rise / 2, 38, 45, rise)
        if j in (1, 3, 5, 7, 9):
            for k in range(9):
                x = (k - 4) * w * 0.101
                m.cylinder("steel", x, d - 64, h + rise - 18, 7, 87, "y")
                m.cylinder("steel", x, d - 105, h + rise - 12, 7, 21)
        if j in (4, 5, 6, 8, 9):
            for k in range(2 if j in (6, 8) else 1):
                b(metal, 0, d - 114, h + rise + 38 - 240 * k, w, 227, 23)
        if j in (2, 5, 7, 8):
            n = 2 if j in (2, 5) else 5
            for row in range(2 if j == 7 else 1):
                for k in range(n):
                    x = (k - (n - 1) / 2) * (w - 120) / n
                    z = h + 111 + row * 190
                    dx = (w - 134) / n - 8
                    b("dc922d", x, d - 127, z, dx, 214, 13)
                    for s in (-1, 1):
                        b("dc922d", x + s * (dx / 2 - 5), d - 127, z + 49, 10, 214, 99)
                    b("dc922d", x, d - 228, z + 23, dx, 14, 51)
    else:
        b("stone", 0, d / 2 - 7, h + 20, w + 42, d + 58, 43, 8)
        if j in (0, 2, 3, 5, 9):
            for s in (-1, 1):
                m.cylinder("brass", s * (w / 2 - 27), d - 31, h + 85, 11, 99)
            m.cylinder("brass", 0, d - 31, h + 130, 13, w - 34, "x")
        if j:
            ht = (0, 305, 198, 382, 485, 547, 486, 877, 973, 655)[j]
            sw = w * (0.61 if j in (1, 5) else 0.94)
            x = (w - sw) * 0.46 if j in (1, 5) else 0
            y = d - (215 if j in (2, 3, 5, 9) else 163)
            for s in (-1, 1):
                for off in (-110, 110):
                    m.cylinder(
                        "brass" if j % 2 else metal,
                        x + s * (sw / 2 - 24),
                        y + off,
                        h + 40 + ht / 2,
                        12,
                        ht + 2,
                    )
            for k in range(1, (3 if j in (3, 4, 6, 9) else 2)):
                b("glass" if j in (1, 4, 6) else c, x, y, h + 40 + ht / k, sw, 291, 24, 5)
            if j in (1, 4, 6, 8):
                b("glass", x, y + 119, h + 40 + ht / 2, sw - 34, 9, ht)
            if j == 6:
                # Enclose the display case on three sides and fit price rails.
                for side in (-1, 1):
                    b("glass", x + side * (sw / 2 - 14), y, h + 40 + ht / 2, 9, 246, ht)
                for level in (ht, ht / 2):
                    b("blackmetal", x, y - 145, h + 40 + level, sw, 14, 36)
            if j in (7, 8):
                b(c, x, y, h + 65 + ht, sw + 81, 540, 48, 14)
                b("enamel" if j == 8 else "denim", x, y - 252, h + 26 + ht, sw + 72, 26, 104)
            if j == 5:
                for k in range(-2, 3):
                    m.cylinder("chrome", x + k * sw * 0.17, y, h + 539, 7, 87)
            if j == 9:
                b("brass", x, y - 145, h + ht + 48, sw, 14, 55)
    return m
