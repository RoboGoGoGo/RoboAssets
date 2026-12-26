"""Citrus presses, mills and countertop storage. Dimensions in mm."""

from .craft import family
from .habitat_play import WOODS
from .housewares import rail, slab, vessel
from .living_kitchen import COATS, GRIPS, SIDES
from .parts import orbit


@family(
    "citrus100",
    "citrus_presses",
    "kitchen",
    "lemon_press lime_press breakfast_press orange_press cafe_press manual_juicer pomelo_press soda_press bar_juicer tall_juicer",
    "low_cup pitcher stem_glass mug highball fluted_cup carafe measuring_jug twin_spout handled_beaker",
)
def press(m, i, j):
    b, c = m.box, m.cylinder
    mat = COATS[i]
    r, t = [
        (69, 321),
        (62, 272),
        (74, 389),
        (86, 323),
        (96, 421),
        (71, 364),
        (102, 362),
        (78, 295),
        (94, 384),
        (85, 447),
    ][i]
    y = r + 48
    m.mass = r * 46
    b("rubber", 0, 41, 6, 211, 284, 12, 5)
    b(mat, 0, 42, 22, 227, 314, 28, 13)
    c("steel", 0, 0, 37, 89, 9)
    for x in [-63, 63] if i in (2, 4, 6, 8) else [0]:
        c("chrome", x, y, t / 2 + 32, 12, t + 23)
        c(mat, x, y, 58, 22, 49)
        b(mat, x, y, t - 66, 51, 66, 65, 15)
    b(mat, 0, y, t - 62, 181, 48, 34)
    c("steel", 0, y / 2, t - 66, 15, y + 6, "y")
    c(mat, 0, 0, t - 58, r, 32)
    vessel(m, "steel", [(r * 0.53, 0), (r * 0.93, 36), (r + 4, 55)], pos=(0, 0, t - 44))
    c("chrome", 0, 0, t - 84, 14, 29)
    m.turn(
        "steel",
        0,
        0,
        t + 23,
        [(0, 0), (r * 0.89, 0), (r * 0.84, 20), (r * 0.5, 50), (19, 54), (0, 54)],
    )
    b(mat, 0, y / 2, t + 77, 43, y + 51, 34, 8)
    b(mat, 0, y, t + 38, 173, 53, 52, 11)
    c("iron", 0, y, t + 64, 22, 197, "x")
    if j in (0, 3, 5, 8):
        height = [134, 0, 0, 211, 0, 161, 0, 0, 261, 0][j]
        for side in SIDES:
            rail(
                m,
                "steel",
                11,
                (92 * side, y, t + 64),
                (111 * side, 32, t + height),
                (112 * side, -141, t + height),
            )
        c(GRIPS[i], 0, -141, t + height, 20, 251, "x")
        if j == 5:
            m.loop("steel", 0, 0, t - 36, r * 2 + 91, r * 2 + 91, 7)
            for s in SIDES:
                b("steel", s * (r + 21), 0, t - 36, 55, 18, 12)
    elif j in (1, 6, 9):
        radius = {1: 110, 6: 147, 9: 87}[j]
        c("steel", 113, y, t + 64, 14, 54, "x")
        for u, v in orbit(5 if j == 9 else 3, radius):
            rail(m, "iron", 7, (132, y, t + 64), (132, y + u, t + 64 + v))
        if j != 9:
            m.loop(mat, 132, y, t + 64, radius * 2, radius * 2, 12, "x")
        c(GRIPS[i], 172, y + radius, t + 64, 15, 91, "x")
    else:
        rail(m, "steel", 11, (92, y, t + 64), (106, y - 82, t + 151), (102, -131, t + 207))
        c(GRIPS[i], 102, -169, t + 207, 19, 112, "y")
        if j == 7:
            m.loop("iron", 102, -155, t + 229, 110, 71, 9, "x")
    if i in (1, 3, 5, 9):
        c("brass", 0, y, t + 99, 23, 22)
    h = [59, 119, 132, 86, 124, 89, 128, 108, 86, 123][j]
    z = 41
    if j == 2:
        c("chrome", 0, 0, z + 5, 49, 12)
        c("chrome", 0, 0, z + 32, 8, 57)
        z += 56
        h -= 56
    if j == 8:
        for s in SIDES:
            vessel(m, "opal", [(31, 0), (38, h)], pos=(s * 39, 0, z))
            rail(m, "steel", 6, (0, 0, t - 93), (s * 35, 0, t - 119))
    else:
        r = [58, 63, 48, 49, 37, 51, 53, 61, 38, 52][j]
        profile = (
            [(r * 0.72, 0), (r, h * 0.44), (r * 0.48, h * 0.75), (r * 0.55, h)]
            if j == 6
            else [(r * 0.75, 0), (r, h)]
        )
        vessel(
            m,
            "opal" if j in (0, 3, 5) else "aqua_glass",
            profile,
            pos=(0, 0, z),
            flutes=12 if j == 5 else 0,
            relief=0.046 if j == 5 else 0,
        )
        if j in (1, 3, 7, 9):
            m.loop(GRIPS[j], r + 7, 0, z + h * 0.55, 53, h * 0.66, 7, "y")
        if j == 7:
            for k in range(4):
                b("black", 0, -48 - 3 * k, z + 23 * k + 17, 26, 8, 4)


@family(
    "mills100",
    "coffee_mills",
    "kitchen",
    "drawer_mill spindle_mill burr_mill hand_mill cafe_mill barrel_mill pantry_mill field_mill box_mill estate_mill",
    "crank flywheel double_crank palm_grip handwheel side_arm balance_arm offset_knob spoke_wheel butterfly",
)
def mill(m, i, j):
    b, c = m.box, m.cylinder
    mat = WOODS[i]
    w, h = [
        (136, 102),
        (89, 187),
        (108, 133),
        (93, 142),
        (149, 149),
        (128, 109),
        (122, 166),
        (88, 101),
        (155, 125),
        (173, 174),
    ][i]
    m.mass = w * 11
    if i in (1, 3, 5, 7):
        slab(m, "rubber", 5, w * 0.55, 10)
        m.turn(
            mat,
            0,
            0,
            8,
            [
                (0, 0),
                (w * 0.5, 0),
                (w * 0.51, h * 0.25),
                (w * (0.36 + 0.02 * i), h * 0.61),
                (w * 0.51, h - 8),
                (0, h - 8),
            ],
        )
        c("brass", 0, 0, h * 0.27, w * 0.53, 9)
    else:
        for z in [7, h - 6]:
            b(mat, 0, 0, z, w + 17, w + 17, 14, 4)
        b(mat, 0, 0, h / 2, w, w, h - 18, 5)
        b("iron", 0, -w / 2, h / 2, w - 21, 6, h - 35)
        b("oak", 0, -w / 2 - 4, h / 2, w - 27, 8, h - 41)
        c("brass", 0, -w / 2 - 14, h / 2, 12, 21, "y")
    metal = ("steel", "brass", "iron")[i % 3]
    c(metal, 0, 0, h + 9, w * 0.42, 21)
    vessel(m, metal, [(w * 0.27, 0), (w * 0.49, 51), (w * 0.52, 59)], pos=(0, 0, h + 17))
    c("iron", 0, 0, h + 59, 8, 112)
    z = h + 112
    c("chrome", 0, 0, z, 17, 22)
    if j in (1, 5, 8):
        c(metal, w * 0.39, 0, h, 9, w * 0.83, "x")
        x = w * 0.76
        r = w * 0.61
        for y, a in orbit(3 if j == 1 else 6 if j == 8 else 1, r):
            rail(m, metal, 5, (x, 0, h), (x, y, h + a))
        if j != 5:
            m.loop(metal, x, 0, h, 2 * r, 2 * r, 8, "x")
        c("walnut", x + 27, r, h, 11, 61, "x")
    elif j in (3, 4, 9):
        n = {3: 3, 4: 6, 9: 2}[j]
        for x, y in orbit(n, 56):
            rail(m, metal, 9, (0, 0, z), (x, y, z))
            if j != 4:
                m.oval(mat, x, y, z, 33, 31, 32)
        if j == 4:
            m.loop("iron", 0, 0, z, 115, 115, 8)
    else:
        for s in SIDES if j in (2, 6) else (1,):
            end = 63 * s if j == 6 and s < 0 else 104 * s
            v = 44 if j == 7 else 0
            rail(m, metal, 7, (0, 0, z), (end * 0.36, v, z), (end, v, z + 17))
            m.oval("brass" if j == 6 and s < 0 else mat, end, v, z + 33, 36, 36, 58)


@family(
    "cutlery100",
    "knife_stands",
    "kitchen",
    "chef_block prep_block carving_block steak_block pantry_block cook_block counter_block knife_tower kitchen_block butcher_stand",
    "classic shears slotted_guard honing_rod cleaver twin_rod side_pegs utensil_pot paring_pair serving_fork",
)
def block(m, i, j):
    b, c = m.box, m.cylinder
    n = [3, 4, 5, 6, 7, 4, 5, 3, 6, 8][i]
    t = [211, 187, 233, 149, 188, 256, 179, 244, 226, 261][i]
    w = n * 36 + 27
    mat = WOODS[i]
    m.mass = w * 9
    b("rubber", 0, 0, 5, w + 27, 141, 10)
    b(mat, 0, 0, 20, w + 39, 155, 25, 9)
    for k in range(n):
        x = (k - (n - 1) / 2) * 36
        z = t - 18 * k if i in (1, 3, 7) else t - 21 * (k % 2) if i % 2 == 0 else t
        b(mat, x, 16, z / 2 + 14, 37, 92, z - 22, 6)
        b("black", x, 16, z + 3, 10, 59, 6)
        b("steel", x, 16, z + 12, 7, 42, 20)
        b("chrome", x, 16, z + 25, 23, 43, 13, 5)
        b(GRIPS[j], x, 16, z + 82, 24, 33, 111, 11)
        for level in (49, 109):
            c("brass", x, 16, z + level, 4, 27, "x")
    b(mat, 0, -34, 87, w, 22, 117, 5)
    if j == 1:
        for x in [-16, 16]:
            b("steel", x, -31, 197, 7, 11, 151)
            m.loop("black", x, -31, 283, 26, 51, 6, "y")
    if j in (2, 4, 8, 9):
        b(mat, 0, -61, 76, w * 0.69, 34, 117)
        if j == 2:
            for k in range(4):
                b("iron", (k - 1.5) * 23, -61, 135, 7, 18, 4)
        if j == 4:
            b("steel", 0, -61, 179, 81, 7, 97)
            b("black", 23, -61, 266, 29, 18, 96, 8)
        if j in (8, 9):
            for x in [-28, 28] if j == 8 else [0]:
                c("steel", x, -61, 160, 7, 58)
                c("oak", x, -61, 218, 13, 78)
    if j in (3, 5, 6):
        for s in SIDES if j != 3 else (1,):
            x = w * 0.5 * s
            b(mat, x, 12, 78, 46, 77, 107)
            if j == 6:
                c("brass", x + s * 27, 12, 104, 11, 44, "x")
            else:
                c("steel", x, 12, 198, 7, 144)
                c("black", x, 12, 315, 13, 97)
    if j == 7:
        b(mat, w * 0.5, 0, 23, 148, 112, 21)
        c("steel", w * 0.5 + 47, 0, 97, 44, 129)
        for s in SIDES:
            c("ash", w * 0.5 + 47 + s * 17, 0, 227, 6, 143)
            m.oval("ash", w * 0.5 + 47 + s * 17, 0, 314, 29, 13, 51)


@family(
    "spices100",
    "spice_organizers",
    "kitchen",
    "three_jar_shelf four_jar_shelf five_jar_shelf pantry_shelf tiered_rack chef_rack galley_rack spice_stand cafe_rack long_rack",
    "cork_cap shaker grinder wide_tin dome_cap wood_stop flask knob_cap twin_band pour_lid",
)
def spices(m, i, j):
    b, c = m.box, m.cylinder
    n = 3 + i % 5
    mat = WOODS[i]
    w = n * 76 + 24
    levels = 1 + i // 3
    m.mass = 470 + n * levels * 174
    b(mat, 0, 0, 11, w, 118, 22, 5)
    for s in SIDES:
        b(mat, s * (w / 2 - 7), 0, levels * 85, 15, 104, levels * 170, 4)
    for k in range(levels):
        z = 14 + k * 163
        b(mat, 0, 0, z, w, 112, 13)
        c("brass", 0, -48, z + 55, 5, w, "x")
        for a in range(n):
            x = (a - (n - 1) / 2) * 76
            height = [77, 86, 101, 61, 84, 80, 101, 74, 94, 86][j]
            c(
                ["clay_brown", "moss", "umber", "bisque"][(a + k) % 4],
                x,
                0,
                z + height / 2 + 6,
                32 if j == 3 else 29,
                height,
            )
            c("opal", x, 0, z + 46, 30 if j != 3 else 33, 24)
            t = z + height + 5
            c(GRIPS[j], x, 0, t + 8, 34 if j == 3 else 29, 18)
            if j in (0, 5, 7):
                c(mat, x, 0, t + 22, [18, 12, 22][j % 3], 16)
            if j == 7:
                m.oval("chrome", x, 0, t + 32, 29, 29, 22)
            if j == 2:
                c("black", x, 0, t + 36, 8, 12)
            if j == 1:
                for u, v in orbit(6, 17):
                    c("black", x + u, v, t + 18, 3, 4)
            if j in (4, 2):
                m.oval("steel", x, 0, t + 16, 54, 54, 34)
            if j == 6:
                c("chrome", x, 0, t + 23, 14, 27)
            if j == 8:
                c("brass", x, 0, z + 95, 31, 10)
            if j == 9:
                b("black", x, -13, t + 22, 16, 39, 15)
    if j in (2, 3, 7):
        b(mat, 0, 0, levels * 170, w + 36, 141, 15, 6)
        if j == 3:
            b("brass", 0, -62, levels * 170 + 9, w, 14, 14)
    if j in (4, 5, 8):
        for s in SIDES:
            m.loop("brass", s * w / 2, 0, levels * 92, 85, 124, 8, "x")
            if j == 5:
                b(mat, s * (w / 2 + 13), 0, 54, 36, 113, 87)
    if i % 2 == 0:
        rail(
            m,
            "iron",
            7,
            (-w / 2 + 7, 0, levels * 169),
            (-w / 2 + 7, 0, levels * 177 + 86),
            (w / 2 - 7, 0, levels * 177 + 86),
            (w / 2 - 7, 0, levels * 169),
        )
