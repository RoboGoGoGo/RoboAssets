"""Interactive bases with fixed furnishings. Origin at front center on the floor, in mm."""

from .casework import Cabinet
from .living_cases import PULLS, WOODS
from .motion200 import Design
from .originals import bay

SIDES = (-1, 1)
# Bay widths and tier weights in bottom-to-top order.
BASES = (
    ("shoebox", 460, "drawer1 drawer1", 580, "pair1"),
    ("basket", 520, "open1 drawer1", 540, "drawer1 open1"),
    ("twin", 630, "pair1", 630, "pair1"),
    ("map", 545, "split1 drawer1", 415, "left1"),
    ("luggage", 720, "drawer1", 580, "drawer1"),
    ("parcel", 480, "drawer1", 660, "split1 open1"),
    ("hatch", 505, "left1", 414, "drawer1 drawer1"),
    ("display", 745, "open1 open1", 438, "right1"),
    ("bureau", 620, "drawer1 split1", 552, "drawer1 split1"),
    ("locker", 493, "left1", 531, "right1"),
)
PACKS = {}
FIXTURES = {}
OPTIONS = {}

for pack, group, setting, kind, depth, height, style, options in (
    (
        "hall100",
        "entryway_benches",
        "home",
        "hall_bench",
        438,
        408,
        "frame",
        "slat cubby mirror key_shelf pegboard captain half_panel rail hat_rack tavern",
    ),
    (
        "media100",
        "screen_consoles",
        "home",
        "media_unit",
        464,
        501,
        "flat",
        "soundbar cinema bookshelf display_wall surround stereo studio riser pedestal tower",
    ),
    (
        "potting100",
        "garden_stations",
        "garden",
        "potting_station",
        640,
        827,
        "counter",
        "lattice tray twin_planter tool_wall cold_frame arbor trough faucet shelf propagation",
    ),
    (
        "laundry100",
        "laundry_stations",
        "home",
        "laundry_unit",
        598,
        903,
        "flat",
        "hanging drying basket_ring double_bar airer shelf_sorter folding_table towel_rail linen_press hamper",
    ),
):
    names = []
    for i, (base, u, a, v, b) in enumerate(BASES):
        for j, option in enumerate(options.split()):
            name = f"{option}_{base}_{kind}"
            names.append(name)
            OPTIONS[name] = (kind, j)
            if kind == "media_unit":
                bays = (bay(u, a), bay(433, "open1 open1"), bay(v, b))
            elif kind == "laundry_unit":
                bays = (bay(u, a + " drawer1"), bay(v, b + " open1"))
            elif kind == "potting_station":
                bays = (bay(v, "drawer1 " + b), bay(u, a))
            else:
                bays = (bay(u, a), bay(v, b))
            spec = Design(
                sum(t.share for t in bays),
                depth,
                height,
                (46, 64, 78, 108, 53)[i % 5],
                WOODS[(i + 2 * (kind == "potting_station")) % 10],
                style,
                PULLS[(i + 3) % 10],
                bays,
            )
            FIXTURES[name] = (group, setting, spec)
    PACKS[pack] = tuple(names)


def hall(m, w, d, h, j):
    b = m.box
    c = m.cylinder
    mat = m.c
    fabric = ("flax", "denim", "sage", "plum", "canvas")[j % 5]
    b(fabric, 0, d / 2 - 21, h + 33, w - 15, d - 28, 68, 31)
    y = d - 15
    rise = (1140, 1280, 1340, 987, 950, 708, 1250, 1056, 1224, 805)[j]
    top = h + rise
    for s in SIDES:
        b(mat, s * (w / 2 - 24), y, h + rise / 2, 44, 48, rise + 2, 4)
    b(mat, 0, y, top, w, 56, 49, 5)
    if j in (0, 5, 9):
        for k in range(9):
            b(mat, (k - 4) * (w - 93) / 9, y, h + rise / 2, (w - 93) / 12, 19, rise, 4)
    if j in (2, 3, 4, 6):
        sw = w - 61 if j != 6 else w * 0.55
        x = 0 if j != 6 else (w - sw) / 2 - 30
        b(mat, x, y, h + rise / 2, sw, 31, rise, 3)
        if j == 2:
            b("mirror", 0, y - 21, h + rise * 0.55, w * 0.48, 14, rise * 0.74, 6)
    if j in (1, 4, 8):
        level = top - 231 if j != 4 else top - 469
        for z in (level, top + 20):
            b(mat, 0, d - 114, z, w + 27, 247, 22)
        if j != 4:
            for k in range(5):
                b(mat, (k - 2) * (w - 18) / 4, d - 110, (level + top) / 2, 17, 228, 249)
    if j in (3, 6, 9):
        b(mat, 0, y - 69, h + rise * 0.54, w, 171, 22)
    if j == 5:
        for s in SIDES:
            b(mat, s * (w / 2 - 23), 188, h + 137, 39, 365, 273, 6)
            b(mat, s * (w / 2 - 23), 188, h + 277, 65, 388, 28, 9)
    if j in (7, 8):
        c("brass", 0, y, top - 111, 14, w - 12, "x")
    if j in (0, 2, 3, 4, 6, 8, 9):
        n = 2 if j == 2 else 5
        z = top - 301 if j == 8 else top - 104
        b(mat, 0, y - 11, z, w, 42, 97)
        for k in range(n):
            x = (k - (n - 1) / 2) * w * 0.81 / (n - 1)
            c("brass", x, y - 63, z, 9, 78, "y")
            c("brass", x, y - 99, z + 8, 11, 29)
    if j == 4:
        for k in range(-3, 4):
            c("white_oak", k * w * 0.12, y - 52, top - 338, 17, 81, "y")


def media(m, w, d, h, j):
    b = m.box
    c = m.cylinder
    mat = m.c
    sw = w * [0.72, 0.87, 0.61, 0.73, 0.58, 0.62, 0.67, 0.69, 0.77, 0.56][j]
    sh = sw * 9 / 16
    y = d * 0.69
    lift = [145, 125, 106, 227, 158, 129, 237, 214, 187, 171][j]
    z = h + lift + sh / 2
    b("blackmetal", 0, y, z, sw, 39, sh, 10)
    b("screen", 0, y - 20, z, sw - 25, 5, sh - 26, 2)
    b("8ecabb", sw * 0.44, y - 19, z - sh / 2 + 8, 21, 8, 5)
    if j in (3, 6):
        b(mat, 0, d - 14, z, w, 38, sh + 113)
        b("blackmetal", 0, (d + y) / 2, z, 284, d - y, 149)
        for s in SIDES:
            b(mat, s * (w / 2 - 22), d - 19, (h + z) / 2, 42, 38, z - h + 4)
        b(mat, 0, d - 61, z + sh / 2 + 41, w, 151, 26)
    else:
        for side in SIDES if j not in (7, 8) else (0,):
            x = side * sw * 0.318
            b("iron", x, y, h + lift / 2, 37 if side else 102, 28, lift + 12)
            b("blackmetal", x, y - 13, h + 8, 95 if side else 367, 217, 18, 7)
    if j == 7:
        b(mat, 0, y - 26, h + 93, sw, 239, 21)
        for s in SIDES:
            b(mat, s * (sw / 2 - 21), y - 26, h + 45, 34, 237, 94)
    if j in (0, 1, 4, 6):
        b("mesh", 0, 67, h + 41, w * (0.52 if j == 4 else 0.69), 111, 84, 12)
        for x in (-1, 0, 1):
            c("iron", w * 0.201 * x, 11, h + 41, 25, 7, "y")
    if j in (2, 4, 5, 9):
        for s in SIDES:
            x = s * (w / 2 - 119)
            ht = 370 if j == 2 else 762 if j == 9 else 514
            b("blackmetal" if j == 4 else mat, x, d * 0.58, h + ht / 2, 195, 256, ht + 3, 9)
            for k in range(4 if j == 9 else 2):
                level = h + ht - 82 - 169 * k
                r = 45 if k == 0 else 73
                c("black", x, d * 0.58 - 129, level, r + 7, 9, "y")
                c("iron", x, d * 0.58 - 134, level, r, 11, "y")
                c("blackmetal", x, d * 0.58 - 141, level, r * 0.45, 10, "y")
    if j in (5, 8):
        m.badge("blackmetal", (0, 73, h + 44), (442, 148, 94), "STEREO    01")
        for s in SIDES:
            c("chrome", s * 174, -4, h + 44, 27, 25, "y")


def potting(m, w, d, h, j):
    b = m.box
    c = m.cylinder
    wood = "acacia"
    b("steel", 0, d / 2, h + 11, w + 26, d + 33, 26, 6)
    top = h + [805, 280, 469, 747, 471, 1127, 206, 367, 675, 719][j]
    for s in SIDES:
        b(wood, s * (w / 2 - 26), d - 22, (top + h) / 2, 49, 43, top - h + 2, 4)
    b(wood, 0, d - 22, top, w, 43, 48, 4)
    if j in (0, 3, 5, 8, 9):
        for k in range(1, 6):
            b(wood, 0, d - 21, h + (top - h) * k / 6, w, 25, 42, 4)
        if j in (0, 5):
            for k in range(-4, 5):
                b(wood, k * w * 0.096, d - 41, (top + h) / 2, 24, 25, top - h, 3)
        if j in (3, 8):
            for k in range(-3, 4):
                x = k * w * 0.12
                c("iron", x, d - 58, top - 11, 6, 59, "y")
                c("iron", x, d - 84, top - 4, 6, 20)
        if j == 5:
            for k in range(-3, 4):
                b(wood, k * w * 0.135, d - 149, top + 12, 53, 376, 44, 6)
    if j in (1, 2, 6):
        n = 2 if j == 2 else 1
        for k in range(n):
            x = (k - (n - 1) / 2) * w * 0.46
            span = w * 0.87 / n
            height = [0, 97, 188, 0, 0, 0, 145][j]
            color = "terracotta" if n == 2 else wood
            b(color, x, d - 224, h + 31, span, 292, 19)
            for s in SIDES:
                b(color, x + s * (span / 2 - 9), d - 224, h + 27 + height / 2, 18, 292, height)
                b(color, x, d - 224 + s * 138, h + 27 + height / 2, span, 16, height)
            if j != 1:
                b("bark", x, d - 224, h + height - 23, span - 29, 269, 67)
    if j in (4, 8, 9):
        for level in [top - 304, top] if j == 8 else [top]:
            b(wood, 0, d - 119, level, w, 251, 27)
        if j == 4:
            for s in SIDES:
                b("glass", s * (w / 2 - 30), d / 2, (h + top) / 2, 12, d - 61, top - h)
            b("glass", 0, d / 2, top, w - 43, d - 35, 14)
        else:
            for k in range(-2, 3):
                x = k * w * 0.163
                m.turn(
                    "terracotta",
                    x,
                    d - 152,
                    top + 9,
                    [
                        (0, 0),
                        (51, 0),
                        (72, 111),
                        (76, 112),
                        (76, 126),
                        (66, 126),
                        (45, 15),
                        (0, 15),
                    ],
                )
            if j == 9:
                b("opal", 0, d - 187, top - 21, w - 42, 45, 27)
    if j == 7:
        b("steel", 0, 236, h + 37, w * 0.67, 314, 41, 12)
        for s in SIDES:
            b("steel", s * w * 0.32, 236, h + 76, 33, 320, 87)
            b("steel", 0, 236 + s * 148, h + 76, w * 0.67, 26, 87)
        c("chrome", 0, 439, h + 183, 16, 353)
        c("chrome", 0, 368, h + 347, 14, 149, "y")
        c("chrome", 0, 296, h + 322, 15, 58)
        c("iron", 0, 236, h + 58, 32, 6)


def laundry(m, w, d, h, j):
    b = m.box
    c = m.cylinder
    mat = m.c
    b("stone", 0, d / 2 - 4, h + 16, w + 31, d + 51, 35, 7)
    ht = [892, 653, 394, 1040, 731, 913, 365, 520, 535, 462][j]
    z = h + ht
    x = w / 2 - 45
    for s in SIDES:
        c("steel", s * x, d - 57, h + ht / 2, 19, ht + 2)
        c("chrome", s * x, d - 57, h + 41, 34, 18)
    c("steel", 0, d - 57, z, 18, w - 63, "x")
    if j in (0, 3):
        for k in range(-3, 4):
            m.ring("gold", k * w * 0.115, d - 57, z, 26, 13, 17, "x")
        if j == 3:
            c("steel", 0, d - 57, z - 441, 16, w - 58, "x")
    if j in (1, 4, 7):
        depth = 448 if j == 1 else 281
        for s in SIDES:
            c("iron", s * x, d - 57 - depth / 2, z, 15, depth, "y")
        n = 7 if j == 1 else 3
        for k in range(1, n + 1):
            c("steel", 0, d - 57 - depth * k / n, z, 9, 2 * x, "x")
        if j == 4:
            b(mat, 0, d - 131, z - 247, w, 281, 19)
            for k in range(3):
                c("steel", 0, d - 57, z - 319 - k * 76, 8, w - 68, "x")
        if j == 7:
            for k in range(-1, 2):
                b(
                    ["flax", "sage", "navy"][k + 1],
                    k * w * 0.27,
                    d - 57 - depth - 9,
                    z - 175,
                    w * 0.22,
                    22,
                    367,
                    8,
                )
    if j in (5, 6):
        b(mat, 0, d - 159, z, w, 312, 25, 6)
        n = 3 if j == 5 else 1
        for k in range(n):
            b(mat, 0, d - 134, z - 261 * k, w, 261, 21)
        if j == 5:
            for k in SIDES:
                b(mat, k * w / 6, d - 137, z - 263, 17, 258, 529)
    if j in (2, 9):
        n = 2 if j == 2 else 3
        width = (w - 106) / n
        for k in range(n):
            ox = width * (k - (n - 1) / 2)
            b("canvas" if j == 9 else "sage", ox, d / 2, h + 193, width - 19, 363, 327, 39)
            b("iron", ox, d / 2, h + 358, width - 9, 371, 22, 11)
            b("mesh", ox, d / 2, h + 367, width - 39, 344, 11)
    if j == 8:
        b("white", 0, d / 2, h + 75, w * 0.63, 372, 91, 36)
        b("iron", 0, d / 2, h + 119, w * 0.59, 324, 25)
        b("white", 0, d / 2, h + 154, w * 0.61, 338, 68, 32)
        c("chrome", 0, d / 2, h + 230, 21, 108)
        c("steel", 0, d / 2, h + 276, 16, 368, "x")


def fixture(name):
    m = Cabinet(FIXTURES[name][2])
    kind, j = OPTIONS[name]
    builder = {
        "hall_bench": hall,
        "media_unit": media,
        "potting_station": potting,
        "laundry_unit": laundry,
    }[kind]
    builder(m, m.spec.width, m.d, m.spec.height, j)
    return m
