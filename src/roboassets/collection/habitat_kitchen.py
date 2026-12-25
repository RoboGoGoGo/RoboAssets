"""Countertop appliances with fixed tools and controls. Dimensions in mm."""

from .habitat import family
from .housewares import rail, slab, vessel
from .living_kitchen import COATS, GRIPS, SIDES
from .parts import orbit


def dial(m, x, y, z, r):
    m.cylinder("blackmetal", x, y, z, r + 3, 6, "y")
    m.cylinder("chrome", x, y - 6, z, r, 10, "y")
    m.box("black", x, y - 12, z + r * 0.55, 3, 3, r * 0.7)


@family(
    "bakers100",
    "planetary_mixers",
    "kitchen",
    "tilt_mixer orbital_mixer pastry_mixer bridge_mixer retro_mixer tower_mixer bread_mixer dough_mixer compact_mixer bakery_mixer",
    "balloon hook paddle spiral double_loop cage leaf scraper flat_beater french_whisk",
)
def mixer(m, i, j):
    mat = COATS[i]
    b, c = m.box, m.cylinder
    r, h, gap, hood = [
        (106, 124, 42, 80),
        (112, 148, 62, 70),
        (125, 145, 53, 118),
        (130, 168, 74, 82),
        (108, 150, 51, 93),
        (109, 180, 40, 94),
        (128, 150, 55, 125),
        (135, 180, 69, 110),
        (93, 111, 46, 65),
        (140, 185, 76, 128),
    ][i]
    x = r + 55
    top = h + gap + 48
    m.mass = round(r * h * 0.36)
    b("rubber", 55, 0, 6, 2 * r + 92, 1.55 * r, 12, 6)
    b(mat, 54, 0, 24, 2 * r + 116, 1.8 * r, 34, 16)
    c("chrome", 0, 0, 44, 0.58 * r, 10)
    vessel(
        m,
        ["steel", "celadon", "ceramic", "steel", "copper"][j % 5],
        [
            (0.52 * r, 0),
            (0.55 * r, 11),
            (0.78 * r, h * 0.28),
            (0.92 * r, h * 0.54),
            (r - 4, h - 8),
            (r, h),
        ],
        pos=(0, 0, 48),
    )
    if j in (2, 3, 5, 6, 9):
        rail(
            m,
            GRIPS[j],
            8,
            (-r + 10, 0, h + 80 - 50),
            (-r - 44, 0, h + 32),
            (-r - 46, 0, 88),
            (-r * 0.67, 0, 81),
        )
    b(mat, x, 0, top / 2 + 22, 92, 114, top - 32, [32, 20, 11, 8, 38][i % 5])
    c("chrome", x, 0, top - 34, 20, 124, "y")
    b(mat, x / 2, 0, top + hood / 2, x + 116, 136, hood, [35, 27, 15, 11, 46][i % 5])
    b("steel", -2, 0, top + 16, 116, 138, 10, 4)
    c("blackmetal", 0, 0, top - 4, 46, 12)
    c("steel", 0, 0, (top + 80) / 2, 8, top - 78)
    if i in (0, 2, 4, 7, 9):
        c("chrome", -54, 0, top + hood * 0.56, 23, 28, "x")
    if j in (1, 3, 7):
        m.ring("smoke", 0, 0, h + 49, r + 6, 10, r * 0.69)
        if j == 7:
            b("steel", 0, -r, h + 53, 79, 50, 9)
    if j in (3, 4, 5, 8):
        c("blackmetal", x - 30, 0, top + hood, 37, 14)
        c("chrome", x - 30, 0, top + hood + 13, 29, 16 if j == 4 else 30)
    if j in (6, 8, 9):
        b(GRIPS[j], 0, -r - 8, h + 24, 91, 45, 19, 8)
    dial(m, x, -67, top + hood / 2, 17 + i % 4)
    for k in range(3 + i % 5):
        b("black", x + (k - (2 + i % 5) / 2) * 6, -54, top - 84, 3, 9, 28)
    if j in (1, 3):
        rail(
            m, "steel", 9, (0, 0, top - 14), (35, 0, h + 42), (9, 0, 93), (-35, 0, 65), (-47, 0, 84)
        )
        if j == 3:
            rail(m, "steel", 7, (0, 0, h + 56), (-39, 28, 118), (7, 36, 92), (37, -4, 75))
    else:
        for a, y in orbit(
            [6, 1, 2, 1, 4, 8, 3, 2, 2, 5][j],
            r * [0.55, 0, 0.6, 0, 0.4, 0.5, 0.54, 0.63, 0.53, 0.35][j],
        ):
            rail(
                m,
                "steel",
                3 + j % 3,
                (0, 0, top - 17),
                (a, y, h + 24),
                (a * 0.79, y * 0.79, 92),
                (0, 0, 73),
            )
        if j in (2, 6, 7, 8):
            b("steel", 0, 0, 105, 66, 9, 13)
        if j == 7:
            b("white", 0, 0, 77, 80, 16, 13)


@family(
    "cookers100",
    "countertop_cookers",
    "kitchen",
    "rice_pot grain_steamer family_cooker mini_cooker soup_pot oval_cooker warming_pot multi_cooker countertop_kettle pressure_pot",
    "bridge_lid twin_grip dial_control vent_cap glass_lid basket_stack hinged_lid two_tier locking_bar timer_panel",
)
def cooker(m, i, j):
    mat = COATS[i]
    r, h, a, p = [
        (130, 153, 1, 0.8),
        (125, 199, 1, 1),
        (169, 176, 0.84, 0.67),
        (98, 130, 1, 0.72),
        (140, 222, 1, 1),
        (185, 146, 0.69, 1),
        (151, 119, 0.94, 0.55),
        (151, 195, 0.92, 0.51),
        (118, 197, 0.9, 0.69),
        (157, 220, 1, 0.9),
    ][i]

    def layer(material, z, t, scale=1):
        slab(m, material, z, r * scale, t, edge=7, aspect=a, power=p)

    m.mass = int(0.11 * r * h)
    layer("rubber", 8, 16, 0.84)
    layer(mat, h / 2 + 8, h - 12)
    layer("steel", h - 5, 12, 1.01)
    layer("blackmetal", h + 3, 8)
    for s in SIDES:
        m.box(GRIPS[i], s * (r + 16), 0, h - 32, 67, 88, 26, 11)
        if i in (1, 4, 8, 9):
            m.box("black", s * (r + 20), 0, h - 49, 33, 56, 15)
    z = h + 6
    for _ in range({5: 1, 7: 2}.get(j, 0)):
        layer("steel", z + 28, 56)
        layer("black", z + 54, 6, 1.02)
        z += 56
    layer("smoke" if j == 4 else mat, z + 12, 26)
    if j in (0, 5, 6, 8):
        rail(
            m,
            GRIPS[j],
            13,
            (-r * 0.48, 0, z + 19),
            (-r * 0.46, 0, z + 73),
            (r * 0.46, 0, z + 73),
            (r * 0.48, 0, z + 19),
        )
    else:
        for x in [-48, 48] if j == 1 else [0]:
            m.cylinder("black", x, 0, z + 34, 17, 20)
            slab(m, GRIPS[j], z + 47, 31, 19, 6, x=x)
    if i == 9:
        for s in SIDES:
            m.box("blackmetal", s * r, 0, z + 6, 23, 72, 48, 6)
        m.cylinder("chrome", 0, -81, z + 41, 14, 39)
    if j == 4:
        layer("steel", z + 26, 7, 0.94)
        layer("smoke", z + 30, 6, 0.9)
        m.cylinder("blackmetal", -r * 0.56, 0, z + 34, 11, 6)
    if j in (3, 6, 8):
        m.cylinder("blackmetal", 0, 62, z + 32, 18, 18)
        m.cylinder("chrome", 0, 62, z + 44, 11, 9)
    if j == 6:
        m.box("black", 0, r * a, z, 102, 43, 45, 9)
    if j == 8:
        m.box("steel", 0, 0, z + 31, r * 2 + 30, 37, 17)
    y = -r * a
    m.box("blackmetal", 0, y, h * 0.5, 118, 34, 78, 14)
    if j in (2, 4):
        dial(m, 0, y - 17, h * 0.5, 26)
    else:
        m.badge("screen", (0, y - 18, h * 0.5 + 9), (78, 4, 31), "0:45")
        for k in range(3 + j % 3):
            m.cylinder("mint", 21 * (k - (2 + j % 3) / 2), y - 19, h * 0.5 - 19, 6, 6, "y")


@family(
    "scales100",
    "weighing_stations",
    "kitchen",
    "dial_scale deli_scale market_balance portion_scale weigh_station postal_scale baking_scale counter_balance produce_scale shop_scale",
    "round_plate deep_bowl square_pan timber_board steel_tray high_bin oval_bowl rimmed_plate butcher_block scoop_pan",
)
def scale(m, i, j):
    mat = COATS[i]
    w, d, h = [
        (166, 180, 170),
        (220, 231, 110),
        (244, 200, 161),
        (145, 165, 58),
        (268, 261, 99),
        (194, 207, 74),
        (175, 194, 126),
        (234, 232, 172),
        (260, 274, 188),
        (287, 269, 125),
    ][i]
    m.mass = w * 8
    b = m.box
    b("rubber", 0, 0, 5, w, d, 10)
    b(mat, 0, 0, 19, w + 10, d + 12, 22, 9)
    b(mat, 0, 0, h / 2 + 12, w - 22, d - 10, h - 19, min(i * 4 + 8, 38))
    if i in (0, 2, 6, 7, 8):
        r = h * 0.39
        y = -d / 2
        m.cylinder("steel", 0, y, h * 0.53, r + 6, 30, "y")
        m.cylinder("ceramic", 0, y - 16, h * 0.53, r, 4, "y")
        for x, z in orbit(12 + i, r - 6):
            m.cylinder("black", x, y - 19, h * 0.53 + z, 2, 3, "y")
        rail(m, "umber", 2, (0, y - 20, h * 0.53), (-r * 0.48, y - 20, h * 0.75))
        m.cylinder("black", 0, y - 20, h * 0.53, 6, 6, "y")
    else:
        b("black", 0, -d / 2, h * 0.55, w - 32, 26, 38)
        m.badge("screen", (-18, -d / 2 - 14, h * 0.55), (78, 5, 26), "125 g")
        dial(m, w / 2 - 38, -d / 2 - 13, h * 0.55, 10)
    slab(m, "blackmetal", h + 9, 44, 21)
    r = w * 0.56
    if j in (1, 5, 6, 9):
        height = [0, 70, 0, 0, 0, 110, 64, 0, 0, 44][j]
        vessel(
            m,
            ["steel", "opal", "copper", "ash"][j % 4],
            [(0.58 * r, 0), (0.76 * r, 13), (r, height)],
            pos=(0, 0, h + 18),
            aspect=0.75 if j > 5 else 1,
            power=0.44 if j == 5 else 1,
        )
    elif j in (0, 7):
        slab(m, "steel", h + 23, r, 11)
        if j == 7:
            m.ring("chrome", 0, 0, h + 34, r, 14, r - 5)
    else:
        t = {2: 9, 3: 18, 4: 6, 8: 35}[j]
        b({2: "steel", 3: "walnut", 4: "steel", 8: "maple"}[j], 0, 0, h + 18 + t / 2, w + 40, d, t)
        if j == 4:
            for s in SIDES:
                b("steel", s * (w / 2 + 18), 0, h + 35, 5, d, 29)
                b("steel", 0, s * (d / 2 - 2), h + 35, w + 40, 5, 29)


@family(
    "toasters100",
    "bread_toasters",
    "kitchen",
    "bistro_toaster long_slot_toaster family_toaster compact_toaster brunch_toaster buffet_toaster toast_station twin_toaster three_slot_toaster diner_toaster",
    "knob timer defrost sandwich_rack warming_rail toast_cage bakery_rack twin_dial digital_panel crumb_drawer",
)
def toaster(m, i, j):
    mat = COATS[i]
    n, length, h, r = [
        (2, 156, 161, 36),
        (1, 290, 189, 28),
        (4, 164, 170, 18),
        (1, 139, 148, 22),
        (2, 245, 187, 49),
        (4, 198, 214, 32),
        (3, 175, 186, 49),
        (2, 145, 152, 13),
        (3, 161, 169, 24),
        (2, 175, 199, 62),
    ][i]
    w = length + 78
    d = 64 * n + 36
    m.mass = round(w * d * 0.036)
    b = m.box
    b("rubber", 0, 0, 7, w - 26, d - 20, 14, 6)
    b(mat, 0, 0, h / 2 + 5, w, d, h - 10, r)
    b("chrome", 0, 0, 25, w + 1, d + 1, 10, 4)
    b("steel", 0, 0, h - 5, w - 43, d - 14, 18, 8)
    for k in range(n):
        y = (k - (n - 1) / 2) * 62
        b("blackmetal", 0, y, h + 4, length, 39, 4)
        for s in SIDES:
            b("chrome", 0, y + 19 * s, h + 7, length + 4, 4, 6)
            if j in (3, 5):
                z = h + 52 + 23 * (j == 5)
                rail(
                    m,
                    "steel",
                    3,
                    (-length * 0.43, y + 12 * s, h + 4),
                    (-length * 0.43, y + 12 * s, z),
                    (length * 0.43, y + 12 * s, z),
                    (length * 0.43, y + 12 * s, h + 4),
                )
                if j == 5:
                    b(GRIPS[i], length * 0.34, y + s * 12, z, 74, 11, 13)
    if j in (4, 6):
        for k in range(j - 2):
            y = d * 0.62 * (k / (j - 3) - 0.5)
            rail(
                m,
                "steel",
                4,
                (-length * 0.48, y, h),
                (-length * 0.48, y, h + 45),
                (length * 0.48, y, h + 45),
                (length * 0.48, y, h),
            )
    b("black", w / 2, 0, h * 0.59, 5, 9, h * 0.5)
    b(GRIPS[i], w / 2 + 15, 0, h * 0.76, 40, 54, 17, 7)
    if i == 6:
        for k in range(5):
            b("blackmetal", -w / 2, k * 12 - 24, h / 2, 6, 5, 64)
    if i == 7:
        for x in (-w * 0.39, w * 0.39):
            b("chrome", x, -d / 2 + 2, h / 2, 12, 12, h * 0.7, 4)
        b("black", -w / 2, 0, h * 0.59, 6, 10, h * 0.52)
        b("black", -w / 2 - 15, 0, h * 0.76, 40, 54, 17, 7)
    if j in (1, 8):
        m.badge("screen", (0, -d / 2, h * 0.6), (89, 8, 41), "2:30")
    else:
        for x in [-43, 43] if j == 7 else [0]:
            dial(m, x, -d / 2, h * 0.56, 23)
    if j in (2, 6, 8):
        for k in range(j // 2 + 1):
            m.cylinder("black", w / 2 - 58, -d / 2 + 3, 59 + k * 21, 7, 10, "y")
    if j == 9:
        b("steel", 0, -d / 2, 35, w - 58, 10, 20)
        b("black", 0, -d / 2 - 9, 35, 50, 13, 12)
