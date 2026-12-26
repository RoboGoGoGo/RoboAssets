"""Operate 2000. Working bench instruments with fitted storage, in mm.

Each end tool has ten constructions. Each also fits ten different bases.
All moving pieces, including controls, belong to native joint links.
"""

from math import cos, pi, sin

from .casework import Cabinet
from .living_cases import PULLS, WOODS
from .motion200 import Design
from .originals import bay

# A compact tool chest, not a full height cabinet. Keep each slide accessible
# at the front while leaving the top clear throughout the tool stroke.
BASES = (
    ("single", 470, 108, "drawer1", ""),
    ("split", 556, 143, "split1", ""),
    ("stack", 488, 201, "drawer1 drawer1", ""),
    ("left_bin", 603, 164, "open1", "drawer1"),
    ("right_bin", 644, 195, "drawer1 drawer1", "open1"),
    ("pigeonhole", 546, 229, "drawer1", "open1 open1"),
    ("triple", 581, 221, "split1 drawer1", ""),
    ("card_file", 637, 255, "drawer1 drawer1 drawer1", "drawer1"),
    ("folio", 531, 189, "open1 drawer1", ""),
    ("quad", 612, 222, "split1 split1", ""),
)
PACKS = {}
FIXTURES = {}
BUILDERS = {}
DESIGNS = {}
PAINT = (
    "fjord",
    "enamel",
    "azure",
    "mint",
    "bisque",
    "powder",
    "moss",
    "terracotta",
    "opal",
    "blackmetal",
)


class RotaryBase(Design):
    mechanisms = ("hinge", "slide")
    interactions = ("turn", "pull", "open", "close", "place")


class LinearBase(Design):
    mechanisms = ("slide",)
    interactions = ("slide", "pull", "open", "close", "place")


def family(pack, group, setting, tool, options, *, rotate=False):
    def register(builder):
        ids = []
        for i, (base, w, h, left, right) in enumerate(BASES):
            bays = (bay(3, left), bay(2, right)) if right else (bay(1, left),)
            spec = (RotaryBase if rotate else LinearBase)(
                w, 460, h, 9, WOODS[i], "flat", PULLS[i], bays
            )
            for j, option in enumerate(options.split()):
                name = f"{option}_{base}_{tool}"
                if name in FIXTURES:
                    raise ValueError(name)
                ids.append(name)
                FIXTURES[name] = (group, setting, spec)
                BUILDERS[name] = (builder, j)
        if pack in PACKS or len(ids) != 100:
            raise ValueError(pack)
        PACKS[pack] = tuple(ids)
        return builder

    return register


def recipe(name):
    builder, j = BUILDERS[name]
    m = Cabinet(FIXTURES[name][2])
    builder(m, m.d / 2, m.spec.height, j, PAINT[j])
    return m


def circle(count, r):
    for k in range(count):
        angle = 2 * pi * k / count
        yield r * cos(angle), r * sin(angle)


def pedestal(m, y, h, paint):
    c = m.cylinder
    c("rubber", 0, y, h + 6, 164, 12)
    c(paint, 0, y, h + 36, 151, 51)
    c("steel", 0, y, h + 65, 110, 10)
    for x, v in circle(8, 131):
        c("chrome", x, y + v, h + 63, 6, 5, sides=8)
    m.link = "turntable"
    c("iron", 0, y, h + 77, 164, 14)
    c("brass", 0, y - 149, h + 84, 6, 4)
    m.joint((0, y - 158, h + 77), (0, 0, 1), 2 * pi, (0, y, h + 77))
    # Include the workpiece in the same rotating link.
    m.link = "turntable"
    return h + 84


@family(
    "throwing100",
    "pottery_wheels",
    "shop",
    "pottery_wheel",
    "bottle amphora bowl planter urn carafe crock fluted_vase basin bud_vase",
    rotate=True,
)
def throwing(m, y, h, j, paint):
    z = pedestal(m, y, h, paint)
    # Turned profiles specify the foot, shoulder, lip, then the inside wall.
    outline = (
        [(67, 0), (76, 88), (72, 173), (32, 217), (32, 307), (41, 315)],
        [(47, 0), (100, 91), (111, 156), (51, 231), (64, 258)],
        [(69, 0), (115, 24), (139, 81), (143, 99)],
        [(85, 0), (119, 162), (132, 165), (132, 193)],
        [(81, 0), (109, 77), (88, 146), (62, 159), (82, 177)],
        [(89, 0), (95, 41), (47, 174), (56, 222), (81, 281)],
        [(98, 0), (114, 21), (114, 127), (107, 150), (116, 166)],
        [(64, 0), (85, 39), (59, 142), (95, 259), (83, 290)],
        [(101, 0), (142, 53), (146, 69), (152, 78)],
        [(55, 0), (72, 69), (70, 99), (20, 158), (22, 246)],
    )[j]
    m.turn(
        "terracotta",
        0,
        y,
        z,
        [
            (0, 0),
            *outline,
            *[(r - 9, t) for r, t in outline[:0:-1]],
            (outline[0][0] - 9, 12),
            (0, 12),
        ],
        sides=64,
    )
    if j == 5:
        m.tube(
            "terracotta", 11, (90, y, z + 40), (131, y, z + 63), (118, y, z + 178), (54, y, z + 214)
        )
    r, t = outline[-1]
    m.ring("clay_brown", 0, y, z + t - 2, r + 2, 8, r - 8)
    # A keyed leather bat pin gives an unambiguous reference for wheel angle.
    m.cylinder("leather", 155, y, z + 4, 7, 11)


@family(
    "turnbins100",
    "parts_carousels",
    "shop",
    "parts_carousel",
    "three_cup four_cup hex_cup triangle_tiers square_tiers five_cup hex_tiers tall_trio tall_quad twin_cup",
    rotate=True,
)
def carousel(m, y, h, j, paint):
    z = pedestal(m, y, h, paint)
    n = (3, 4, 6, 3, 4, 5, 6, 3, 4, 2)[j]
    tiers = 2 if j in (3, 4, 6) else 1
    height = 157 if j in (7, 8) else 82
    m.cylinder("steel", 0, y, z + tiers * 76, 13, tiers * 152)
    for k in range(tiers):
        u = z + 145 * k
        m.cylinder("ash", 0, y, u + 5, 162, 12)
        for x, v in circle(n, 99):
            r = min(58, int(96 * sin(pi / n)))
            m.cylinder(paint, x, y + v, u + 13, r, 7)
            m.ring(paint, x, y + v, u + height / 2 + 15, r, height, r - 5)
            m.ring("steel", x, y + v, u + height + 15, r + 1.5, 5, r - 5)
    m.oval("walnut", 0, y, z + tiers * 152, 56, 56, 36)


@family(
    "winders100",
    "yarn_swifts",
    "home",
    "yarn_swift",
    "cross star tripod radial crown twin_cross twin_star octagon tall_star double_hex",
    rotate=True,
)
def winder(m, y, h, j, paint):
    z = pedestal(m, y, h, paint)
    n = (4, 5, 3, 6, 7, 4, 5, 8, 5, 6)[j]
    tiers = 2 if j in (5, 6, 9) else 1
    rise = 245 if j == 8 else 146
    c = m.cylinder
    c("maple", 0, y, z + rise * tiers / 2, 21, rise * tiers)
    for t in range(tiers):
        level = z + 24 + t * rise
        c("walnut", 0, y, level, 46, 34)
        for x, v in circle(n, 151):
            m.tube("ash", 10, (0, y, level), (x, y + v, level))
            c("maple", x, y + v, level + 53, 9, 123)
            c("brass", x, y + v, level + 110, 12, 12)
        for k in range(4):
            m.tube(
                ("plum", "denim", "sage")[j % 3],
                6,
                *[(x, y + v, level + 21 + 11 * k) for x, v in circle(n, 160)],
                closed=True,
            )
    c("brass", 0, y, z + rise * tiers, 25, 18)


@family(
    "rotors100",
    "orbital_sculptures",
    "office",
    "orbit_mobile",
    "triad cross pentagon hexagon tall_triad tall_cross dual_triad dual_cross dual_pentagon dual_hexagon",
    rotate=True,
)
def rotor(m, y, h, j, paint):
    z = pedestal(m, y, h, paint)
    n = 3 + j % 4 if j < 6 else j - 3
    tiers = 1 + (j >= 6)
    ht = (258 if j < 4 else 406) if tiers == 1 else 356
    m.cylinder("chrome", 0, y, z + ht / 2, 10, ht)
    m.cylinder("powder", 0, y, z + 49, 27, 100)
    for t in range(tiers):
        level = z + ht - 18 - t * 151
        m.cylinder(paint, 0, y, level, 35, 49)
        for x, v in circle(n, 133):
            m.tube("steel", 6, (0, y, level), (x, y + v, level))
            m.oval(paint, x, y + v, level, 66, 66, 68)
            m.cylinder("brass", x, y + v, level + 33, 10, 7)


def axle(m, y, h, paint, action):
    """Split bearing supports and through axle, with the journal inside the bearing."""
    b, c = m.box, m.cylinder
    z = h + 251
    for s in (-1, 1):
        x = s * 156
        b("iron", x, y, h + 9, 66, 257, 18)
        b(paint, x, y, h + 132, 26, 72, 244, 10)
        c("powder", x, y, z, 47, 36, "x")
        for v in (-101, 101):
            c("steel", x, y + v, h + 20, 9, 9, sides=6)
        for v in (-86, 86):
            m.tube("iron", 11, (x, y + v, h + 16), (x, y, h + 174))
    m.link = action
    # Only the exposed shaft has a contact surface.
    c("steel", 0, y, z, 17, 275, "x")
    m.trim.add(c("chrome", 157, y, z, 14, 52, "x"))
    b("iron", 188, y, z + 50, 17, 28, 126, 7)
    c("brass", 189, y, z, 18, 21, "x")
    c("walnut", 218, y, z + 99, 15, 51, "x")
    m.joint((230, y, z + 99), (1, 0, 0), 2 * pi, (0, y, z))
    m.link = action
    return z


@family(
    "winches100",
    "cord_reels",
    "shop",
    "cord_winch",
    "braid twin_braid triple_braid shuttle twin_shuttle heavy_rope twin_rope three_rope four_rope bare",
    rotate=True,
)
def winch(m, y, h, j, paint):
    z = axle(m, y, h, paint, "wind_cord")
    c = m.cylinder
    n = (1, 2, 3, 1, 2, 1, 2, 3, 4, 1)[j]
    r = 75 if j in (3, 4) else 127
    c("maple", 0, y, z, 39, 251, "x")
    for i in range(n + 1):
        c(paint, -124 + i * 248 / n, y, z, r, 11, "x")
    if j != 9:
        pitch = 12 if j < 5 else 21
        for i in range(n):
            x = -124 + (i + 0.5) * 248 / n
            turns = int((248 / n - 12) / pitch)
            c("canvas", x, y, z, r - 35, turns * pitch, "x")
            for k in range(turns):
                u = x + (k - (turns - 1) * 0.5) * pitch
                m.ring("flax", u, y, z, r - 29, pitch * 0.96, r - 37, "x", sides=28)


@family(
    "tumblers100",
    "tumbling_drums",
    "shop",
    "barrel_tumbler",
    "hex octagon round square pentagon twin_hex twin_octagon twin_round triple_round triple_hex",
    rotate=True,
)
def tumbler(m, y, h, j, paint):
    z = axle(m, y, h, paint, "tumble")
    n = 1 + (j >= 5) + (j >= 8)
    sides = (6, 8, 48, 4, 5, 6, 8, 48, 48, 6)[j]
    for i in range(n):
        x = (i - (n - 1) / 2) * 252 / n
        w = 244 / n - 7
        m.cylinder(paint, x, y, z, 128, w, "x", sides=sides)
        for s in (-1, 1):
            m.cylinder("iron", x + s * (w / 2 - 8), y, z, 134, 11, "x", sides=sides)
        m.box("brass", x, y - 123, z, w - 31, 18, 29, 4)
        # Fasteners follow the flats of each drum. Round drums use a
        # twelve-bolt end flange instead of the polygon corner pattern.
        for v, t in circle(min(12, sides), 80):
            m.cylinder("steel", x + w / 2, y + v, z + t, 7, 10, "x", sides=6)


@family(
    "polishers100",
    "buffing_arbors",
    "shop",
    "buffing_arbor",
    "felt_pair sisal_stack twin_flap felt_drum three_pad tandem_pads five_pad narrow_cone stepped cone_pair",
    rotate=True,
)
def polish(m, y, h, j, paint):
    z = axle(m, y, h, paint, "buff")
    layouts = (
        [(-92, 131, 37), (92, 131, 37)],
        [(0, 112, 60), (-80, 100, 40), (80, 100, 40)],
        [(-69, 99, 90), (69, 99, 90)],
        [(0, 135, 207)],
        [(-101, 130, 24), (0, 130, 24), (101, 130, 24)],
        [(-101, 85, 24), (-65, 85, 24), (65, 136, 24), (101, 136, 24)],
        [(k * 51, 102, 29) for k in range(-2, 3)],
        [(k * 28, 94 - 13 * k, 29) for k in range(-3, 4)],
        [(-81, 130, 63), (0, 96, 63), (81, 61, 63)],
        [(s * (26 + k * 26), 128 - 21 * k, 27) for s in (-1, 1) for k in range(4)],
    )
    for x, r, w in layouts[j]:
        m.cylinder("canvas" if x <= 0 else "denim", x, y, z, r, w, "x")
        for s in (-1, 1):
            m.cylinder("iron", x + s * w / 2, y, z, r * 0.3, 7, "x")
        m.cylinder("flax", x, y, z, r + 2, w * 0.26, "x")


@family(
    "flywheels100",
    "flywheel_stands",
    "office",
    "flywheel",
    "trident four_spoke five_spoke six_spoke eight_spoke twin_trident twin_cross twin_star twin_six twin_eight",
    rotate=True,
)
def wheel(m, y, h, j, paint):
    z = axle(m, y, h, paint, "spin_rim")
    for x in [-79, 79] if j >= 5 else [0]:
        m.cylinder("brass", x, y, z, 39, 81, "x")
        m.ring(paint, x, y, z, 156, 47, 127, "x")
        m.ring("steel", x, y, z, 159, 21, 152, "x")
        for a, v in circle((3, 4, 5, 6, 8)[j % 5], 137):
            m.tube(paint, 12, (x, y, z), (x, y + a, z + v))


@family(
    "paddles100",
    "paddle_drums",
    "office",
    "paddle_wheel",
    "four_fin five_fin six_fin eight_fin ten_fin split_four split_five split_six split_eight split_ten",
    rotate=True,
)
def paddle(m, y, h, j, paint):
    z = axle(m, y, h, paint, "drive_paddles")
    m.cylinder("walnut", 0, y, z, 38, 238, "x")
    for x in [-69, 69] if j >= 5 else [0]:
        w = 95 if j >= 5 else 221
        for a, v in circle((4, 5, 6, 8, 10)[j % 5], 145):
            for s in (-1, 1):
                p = x + s * w * 0.39
                m.tube("iron", 7, (p, y, z), (p, y + a, z + v))
            m.cylinder("ash", x, y + a, z + v, 24, w, "x", sides=6)


@family(
    "pinwheels100",
    "pinwheel_stands",
    "home",
    "pinwheel",
    "three_leaf four_leaf five_leaf six_leaf eight_leaf three_tip four_tip five_tip six_tip eight_tip",
    rotate=True,
)
def pinwheel(m, y, h, j, paint):
    c = m.cylinder
    z = h + 286
    c("iron", 0, y, h + 12, 152, 24)
    c(paint, 0, y, h + 35, 119, 25)
    c("chrome", 0, y, h + 156, 17, 252)
    c("iron", 0, y, z, 52, 163, "y")
    m.link = "spin_vanes"
    c("brass", 0, y - 102, z, 39, 41, "y")
    c("powder", 0, y - 127, z, 18, 12, "y")
    for x, v in circle((3, 4, 5, 6, 8)[j % 5], 158):
        m.tube("chrome", 8, (0, y - 101, z), (x, y - 101, z + v))
        if j < 5:
            m.oval(paint, x * 0.81, y - 101, z + v * 0.81, 85, 33, 85)
        else:
            c("iron", x, y - 117, z + v, 7, 10, "y")
            m.ring(paint, x * 0.83, y - 101, z + v * 0.83, 45, 28, 32, "y")
        c("brass", x, y - 101, z + v, 11, 29, "y")
    m.joint((158, y - 115, z), (0, 1, 0), 2 * pi, (0, y - 101, z))


def press(m, y, h, paint, action, columns, stroke, die):
    """Front-loading bed and an independent vertical ram. The die stops on the bed."""
    b, c = m.box, m.cylinder
    b("iron", 0, y, h + 9, 420, 343, 18, 6)
    m.link = "load_bed"
    b("steel", 0, y, h + 27, 296, 244, 18, 5)
    b("blackmetal", 0, y - 129, h + 27, 129, 22, 18, 6)
    m.joint((0, y - 139, h + 27), (0, -1, 0), 0.19)
    high = h + 36 + stroke + die
    cross = high + 64
    if columns == 1:
        b(paint, 0, y + 148, (cross + h) / 2, 124, 46, cross - h, 12)
        b(paint, 0, y + 48, cross, 124, 246, 58, 13)
    else:
        for x in (-180, 180):
            for v in [-104, 104] if columns == 4 else [0]:
                c("chrome", x, y + v, (cross + h + 18) / 2, 16, cross - h - 18)
                c(paint, x, y + v, h + 45, 25, 55)
                c("brass", x, y + v, cross + 31, 16, 16, sides=6)
        b(paint, 0, y, cross, 415, 266 if columns == 4 else 94, 56, 11)
    c("iron", 0, y, cross, 42, 79)
    m.link = action
    # Rod slides through the hollow central bearing.
    m.trim.add(c("steel", 0, y, high + (stroke + 138) / 2, 19, stroke + 152))
    top = high + stroke + 138
    c(paint, 0, y, top, 34, 44)
    c("walnut", 0, y, top, 15, 216, "x")
    m.joint((102, y, top), (0, 0, -1), stroke / 1000)
    m.link = action
    return h + 36 + stroke


@family(
    "stamps100",
    "block_printers",
    "shop",
    "block_printer",
    "square postcard portrait landscape ticket twin_card four_label triple_tag round_seal twin_seal",
)
def stamp(m, y, h, j, paint):
    b = m.box
    z = press(m, y, h, paint, "print_block", 1, 92, 60)
    cols, rows, w, d = (
        (1, 1, 139, 139),
        (1, 1, 197, 142),
        (1, 1, 92, 208),
        (1, 1, 261, 107),
        (1, 1, 224, 55),
        (2, 1, 107, 161),
        (2, 2, 104, 74),
        (3, 1, 67, 132),
        (1, 1, 159, 159),
        (2, 1, 114, 114),
    )[j]
    b("walnut", 0, y, z + 43, w * cols + 14 * cols, d * rows + 14 * rows, 34, 7)
    for a in range(cols):
        for v in range(rows):
            x = (a - (cols - 1) / 2) * (w + 13)
            u = y + (v - (rows - 1) / 2) * (d + 13)
            for mat, level, t in (("brass", 19, 18), ("rubber", 6, 12)):
                if j < 8:
                    b(mat, x, u, z + level, w, d, t)
                else:
                    m.cylinder(mat, x, u, z + level, w / 2, t)


@family(
    "presses100",
    "binding_presses",
    "shop",
    "book_press",
    "pocket quarto ledger album folio twin_pocket twin_ledger triple_notebook miniature wide_album",
)
def binding(m, y, h, j, paint):
    b = m.box
    z = press(m, y, h, paint, "compress_pages", 4, 155, 54)
    n = (1, 1, 1, 1, 1, 2, 2, 3, 1, 1)[j]
    w = (114, 176, 217, 196, 273, 253, 278, 263, 95, 287)[j]
    d = (158, 211, 152, 196, 222, 155, 222, 142, 88, 97)[j]
    b("iron", 0, y, z + 43, w, d, 22, 4)
    for k in range(n):
        x = w * ((k + 0.5) / n - 0.5)
        b("oak", x, y, z + 17, w / n - 5, d, 33, 5)
        b("leather", x, y, z + 2, w / n - 6, d - 1, 4)
        for s in (-1, 1):
            m.cylinder("brass", x, y + s * (d / 2 - 16), z + 54, 7, 9, sides=8)


@family(
    "punches100",
    "hole_punches",
    "office",
    "hole_punch",
    "one_hole two_hole three_hole four_hole six_hole eight_hole twelve_hole double_pair double_trio double_four",
)
def punch(m, y, h, j, paint):
    b, c = m.box, m.cylinder
    z = press(m, y, h, paint, "punch_paper", 2, 71, 78)
    n = (1, 2, 3, 4, 6, 8, 12, 2, 3, 4)[j]
    span = min(246, 68 * (n - 1))
    b(paint, 0, y, z + 59, span + 43, 139 if j >= 7 else 48, 38, 7)
    for x in range(n):
        u = span * (x / max(n - 1, 1) - 0.5)
        for v in [-48, 48] if j >= 7 else [0]:
            c("brass", u, y + v, z + 35, 10, 24)
            c("steel", u, y + v, z + 14, 6, 28)
            m.ring("iron", u, y + v, z + 6, 8, 12, 5)


@family(
    "crimps100",
    "pleating_presses",
    "shop",
    "pleat_press",
    "three_rib four_rib five_rib seven_rib nine_rib transverse_three transverse_four transverse_five transverse_seven transverse_nine",
)
def pleat(m, y, h, j, paint):
    z = press(m, y, h, paint, "form_pleat", 4, 116, 72)
    n = (3, 4, 5, 7, 9)[j % 5]
    m.box(paint, 0, y, z + 54, 266, 211, 36, 6)
    for i in range(n):
        f = (i + 0.5) / n - 0.5
        if j < 5:
            m.box("steel", f * 261, y, z + 19, 137 / n, 201, 38, 6)
        else:
            m.box("steel", 0, y + f * 208, z + 19, 256, 113 / n, 38, 5)


@family(
    "tampers100",
    "tamping_stations",
    "kitchen",
    "coffee_tamper",
    "solo double triple quad six_cup eight_cup wide_solo wide_double wide_triple wide_quad",
)
def tamper(m, y, h, j, paint):
    z = press(m, y, h, paint, "tamp", 1, 103, 91)
    cols, rows = ((1, 1), (2, 1), (3, 1), (2, 2), (3, 2), (4, 2), (1, 1), (2, 1), (3, 1), (2, 2))[j]
    r = 30 if j < 6 else 44
    pitch = r * 2 + 8
    m.box(paint, 0, y, z + 78, pitch * cols, pitch * rows, 26, 10)
    for i in range(cols):
        for k in range(rows):
            x = pitch * (i - (cols - 1) / 2)
            v = y + pitch * (k - (rows - 1) / 2)
            m.cylinder("walnut", x, v, z + 47, 18, 52)
            m.cylinder("steel", x, v, z + 13, r, 26)
            m.cylinder("brass", x, v, z + 23, r + 1, 9)


def track(m, y, h, paint):
    m.box(paint, 0, y, h + 12, 448, 316, 24, 9)
    for v in (-126, 126):
        m.box("blackmetal", 0, y + v, h + 27, 438, 24, 7)
        m.box("chrome", 0, y + v, h + 32, 434, 13, 7)
    for k in range(17):
        m.box("opal", 25 * (k - 8), y - 148, h + 24, 2, 14 if not k % 4 else 8, 2)
    return h + 35.5


@family(
    "fences100",
    "sliding_clamps",
    "shop",
    "bench_clamp",
    "flat tall narrow double triple pin_pair pin_trio pin_quad twin_rail five_pin",
)
def clamp(m, y, h, j, paint):
    b, c = m.box, m.cylinder
    z = track(m, y, h, paint)
    for s in (-1, 1):
        x = s * 181
        if s == 1:
            m.link = "close_jaw"
        b("iron", x, y, z + 10, 44, 282, 20, 5)
        if j in (5, 6, 7, 9):
            count = {5: 2, 6: 3, 7: 4, 9: 5}[j]
            for k in range(count):
                v = y + 218 * (k / (count - 1) - 0.5)
                c("steel", x, v, z + 73, 21, 110)
                c("rubber", x, v, z + 116, 23, 32)
        else:
            count = {3: 2, 4: 3}.get(j, 1)
            t = (76, 163, 117, 103, 103, 0, 0, 0, 148)[j]
            length = 103 if j == 2 else 271
            for k in range(count):
                v = y + length * ((k + 0.5) / count - 0.5)
                b(paint, x, v, z + t / 2 + 18, 38, length / count - 13, t, 7)
                for level in [39, 146] if j == 8 else [t / 2 + 18]:
                    b(
                        "maple",
                        x - s * 22,
                        v,
                        z + level,
                        11,
                        length / count - 17,
                        31 if j == 8 else t - 8,
                        4,
                    )
        if s == 1:
            b("walnut", x, y - 154, z + 12, 44, 35, 23, 6)
            gap = 46 if j in (5, 6, 7, 9) else 55
            m.joint((x, y - 170, z + 12), (-1, 0, 0), (0.362 - gap / 1000))


@family(
    "sliders100",
    "inspection_slides",
    "office",
    "inspection_carriage",
    "macro stereo triple_lens line_array depth_pair ring_light twin_ring grid sensor_bar twin_bar",
)
def scanner(m, y, h, j, paint):
    z = track(m, y, h, paint)
    b, c = m.box, m.cylinder
    for x in (-194, 194):
        b("iron", x, y, z + 112, 38, 253, 254, 9)
    b("steel", 0, y, z + 252, 420, 83, 31, 7)
    b("rubber", 0, y, h + 26, 335, 210, 4)
    m.link = "scan"
    x = -94
    b(paint, x, y, z + 223, 110, 158, 27, 7)
    b("black", x, y, z + 192, 63, 61, 39)
    if j in (3, 8, 9):
        n = 2 if j == 9 else 1
        for k in range(n):
            u = x + 63 * (k - (n - 1) / 2)
            b(paint, u, y, z + 150, 60, 225, 52, 7)
            b("screen", u, y, z + 124, 41, 193, 11)
            for v in range(4 if j == 3 else 8):
                c("opal", u, y + v * 24 - 84, z + 119, 7, 6)
    else:
        cols = 2 if j in (4, 7) else 1
        rows = (1, 2, 3, 0, 1, 1, 2, 2)[j]
        b(paint, x, y, z + 162, 77 * cols, 76 * rows, 31, 8)
        for u in range(cols):
            for v in range(rows):
                a = x + (u - (cols - 1) / 2) * 77
                d = y + (v - (rows - 1) / 2) * 76
                c("blackmetal", a, d, z + 124, 27, 56)
                c("chrome", a, d, z + 106, 28, 11)
                c("screen", a, d, z + 95, 22, 9)
                if j in (5, 6):
                    m.ring("opal", a, d, z + 99, 37, 13, 25)
    m.joint((x, y - 78, z + 223), (1, 0, 0), 0.188)


@family(
    "bookstops100",
    "book_clamps",
    "home",
    "book_support",
    "slab arch post_pair post_trio window rails high_window twin_arch low_rail four_post",
)
def bookend(m, y, h, j, paint):
    z = track(m, y, h, paint)
    b, c = m.box, m.cylinder
    for s in (-1, 1):
        x = s * 178
        m.link = "left_stop" if s < 0 else "right_stop"
        b("iron", x, y, z + 10, 71, 276, 20, 5)
        height = 285 if j in (2, 6, 7) else 126 if j == 8 else 205
        if j == 0:
            b("walnut", x, y, z + 115, 22, 212, 199, 9)
            b("brass", x, y, z + 215, 27, 217, 12, 5)
        elif j in (1, 7):
            for v in [-63, 63] if j == 7 else [0]:
                span = 43 if j == 7 else 101
                m.tube(
                    paint,
                    11,
                    (x, y + v - span, z + 16),
                    (x, y + v - span, z + height - 44),
                    (x, y + v, z + height),
                    (x, y + v + span, z + height - 44),
                    (x, y + v + span, z + 16),
                )
        elif j in (2, 3, 9):
            n = {2: 2, 3: 3, 9: 4}[j]
            for k in range(n):
                v = y + 199 * (k / (n - 1) - 0.5)
                c("oak", x, v, z + height / 2 + 18, 16, height)
                c("brass", x, v, z + height + 17, 18, 12)
        else:
            for v in (-103, 103):
                b("maple", x, y + v, z + height / 2 + 18, 29, 29, height)
            n = 3 if j in (5, 8) else 1
            for k in range(n):
                b(paint, x, y, z + height * (1 - k / n), 26, 201, 29, 5)
        b("brass", x, y - 144, z + 15, 46, 24, 26, 6)
        m.joint((x, y - 152, z + 15), (-s, 0, 0), 0.142)


@family(
    "gauges100",
    "height_gauges",
    "shop",
    "height_gauge",
    "point roller blade flat_pad twin_point wide_roller twin_roller fork foot_trio ball",
)
def gauge(m, y, h, j, paint):
    b, c = m.box, m.cylinder
    b("iron", 0, y, h + 17, 412, 304, 34, 8)
    b("steel", -49, y, h + 41, 238, 235, 14, 5)
    b("steel", 136, y, h + 251, 49, 59, 439)
    b("iron", 136, y, h + 480, 68, 76, 21)
    for k in range(19):
        b(
            "black",
            149 - (4 if not k % 4 else 0),
            y - 30,
            h + 77 + k * 20,
            20 if not k % 4 else 11,
            3,
            3,
        )
    m.link = "lower_probe"
    z = h + 318
    b(paint, 17, y, z + 35, 189, 55, 64, 7)
    m.badge("screen", (54, y - 29, z + 35), (92, 9, 34), "180")
    c("chrome", -48, y, z - 11, 13, 72)
    if j in (1, 5, 6):
        for v in [-46, 46] if j == 6 else [0]:
            c("iron", -48, y + v, z - 65, 25, 136 if j == 5 else 55, "y")
        c("brass", -48, y, z - 65, 11, 161 if j in (5, 6) else 76, "y")
        if j == 6:
            b("steel", -48, y, z - 56, 21, 21, 32)
    elif j in (2, 3, 7):
        b("steel", -48, y, z - 53, 80, 166, 24)
        for v in [-63, 63] if j == 7 else [0]:
            b("iron", -48, y + v, z - 76, 7 if j == 2 else 77, 162 if j != 7 else 29, 28)
    elif j == 9:
        m.oval("brass", -48, y, z - 65, 50, 50, 50)
    else:
        n = {0: 1, 4: 2, 8: 3}[j]
        b("iron", -48, y, z - 51, 40, n * 53, 16)
        for k in range(n):
            c("brass", -48, y + 53 * (k - (n - 1) / 2), z - 73, 6, 34)
    m.joint((90, y - 26, z + 35), (0, 0, -1), 0.18)


@family(
    "cutters100",
    "paper_trimmers",
    "office",
    "paper_trimmer",
    "single_blade double_blade triple_blade four_blade strip_cut twin_strip narrow_pair offset_trio twin_wide six_blade",
)
def cutter(m, y, h, j, paint):
    b, c = m.box, m.cylinder
    b(paint, 0, y, h + 15, 446, 350, 30, 9)
    b("sage", 0, y, h + 33, 351, 309, 6)
    for s in (-1, 1):
        b("iron", s * 201, y, h + 82, 39, 273, 108, 7)
    for v in (-104, 104):
        c("chrome", 0, y + v, h + 122, 9, 399, "x")
    m.link = "trim"
    x = -143
    b("blackmetal", x, y, h + 101, 69, 244, 24, 6)
    b(paint, x, y, h + 139, 59, 132, 56, 19)
    b("rubber", x, y, h + 166, 34, 91, 8, 4)
    offsets = (
        (0,),
        (-55, 55),
        (-81, 0, 81),
        (-96, -32, 32, 96),
        (-12, 12),
        (-87, -63, 63, 87),
        (-26, 26),
        (-91, -13, 31),
        (-103, 103),
        (-100, -60, -20, 20, 60, 100),
    )
    for v in offsets[j]:
        b("iron", x, y + v, h + 77, 33, 13, 32, 4)
        c("steel", x, y + v, h + 62, 26, 4, "y")
        c("brass", x, y + v, h + 62, 8, 18, "y")
    m.joint((x, y, h + 169), (1, 0, 0), 0.286)
