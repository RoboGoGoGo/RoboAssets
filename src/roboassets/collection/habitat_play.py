"""Patio cooking, floor percussion and wooden play sets."""

from .habitat import family
from .housewares import rail, shell, vessel
from .living_lab import PAINT, SIGNS
from .parts import orbit

WOODS = (
    "maple",
    "oak",
    "walnut",
    "ash",
    "pine",
    "espresso",
    "acacia",
    "reed",
    "white_oak",
    "black_walnut",
)


@family(
    "grills100",
    "patio_grills",
    "garden",
    "picnic_grill garden_kettle patio_grill camp_grill smoker_grill barbecue_bowl deck_grill park_grill cart_grill terrace_grill",
    "open_grate hooded warming_rack side_board vented_lid twin_shelves griddle chimney rotisserie domed_cover",
)
def grill(m, i, j):
    r, z = [
        (156, 208),
        (249, 718),
        (306, 785),
        (178, 299),
        (223, 649),
        (275, 636),
        (198, 551),
        (288, 745),
        (236, 692),
        (314, 587),
    ][i]
    c, b = m.cylinder, m.box
    mat = PAINT[i]
    m.mass = r * 39
    h = r * 0.61
    for x, y in orbit(3 + i % 3, r * 0.58):
        rail(m, "steel", 13, (x * 1.52, y * 1.52, 14), (x, y, z - h * 0.69))
        c("rubber", x * 1.52, y * 1.52, 14, 21, 28)
    if i == 4:
        c("iron", 0, 0, z - h - 51, 65, 116)
    if i == 7:
        rail(
            m,
            "steel",
            12,
            (-59, -r + 22, z - 51),
            (-59, -r - 65, z - 51),
            (59, -r - 65, z - 51),
            (59, -r + 22, z - 51),
        )
    if i in (1, 4, 5, 7, 8):
        c("blackmetal", 0, 0, z * 0.23, r * 0.89, 12)
    vessel(
        m,
        mat,
        [(r * 0.34, 0), (r * 0.64, h * 0.22), (r * 0.91, h * 0.62), (r, h)],
        pos=(0, 0, z - h),
        gauge=7,
    )
    m.ring("chrome", 0, 0, z, r + 4, 14, r - 8)
    if j in (1, 4, 7, 9):
        a = r * [0, 0.42, 0, 0, 0.55, 0, 0, 0.74, 0, 0.82][j]
        shell(
            m, mat, [(r, z), (r * 0.91, z + a * 0.48), (r * 0.61, z + a * 0.91), (r * 0.37, z + a)]
        )
        rail(
            m,
            "black",
            13,
            (-62, 0, z + a - 6),
            (-62, 0, z + a + 62),
            (62, 0, z + a + 62),
            (62, 0, z + a - 6),
        )
        if j in (4, 7):
            c("steel", 0, r * 0.44, z + a, 34, 73 if j == 4 else 207)
            c("black", 0, r * 0.44, z + a + (35 if j == 4 else 102), 39, 11)
    else:
        for k in range(-8, 9):
            y = k * r / 9
            c("iron", 0, y, z + 3, 5, 2 * (r * r - y * y) ** 0.5, "x", sides=12)
        if j == 6:
            c("iron", 0, 0, z + 10, r * 0.95, 11)
        if j in (2, 8):
            for s in SIGNS:
                c("iron", s * (r - 4), 0, z + 61, 9, 142)
            c("steel", 0, 0, z + 119, 7, 2 * r + 76, "x")
            if j == 2:
                b("mesh", 0, 0, z + 125, 2 * r, 146, 13)
            else:
                c("walnut", r + 48, 0, z + 119, 17, 79, "x")
    if j in (3, 5):
        for s in SIGNS if j == 5 else [1]:
            b("oak", s * (r + 89), 0, z - 19, 211, r * 1.29, 26)
            for k in range(4):
                b("walnut", s * (r + 24 + k * 45), 0, z - 4, 4, r * 1.27, 6)


@family(
    "drums100",
    "floor_percussion",
    "leisure",
    "snare_drum piccolo_snare field_drum tom_drum deep_tom floor_tom concert_snare tenor_drum marching_tom side_drum",
    "tripod basket_stand rim_legs low_stand high_stand stick_holder pedal_stand ring_brace braced_legs cymbal_arm",
)
def drum(m, i, j):
    r, h = [
        (177, 139),
        (164, 79),
        (187, 291),
        (152, 202),
        (176, 271),
        (202, 343),
        (186, 179),
        (192, 225),
        (160, 252),
        (146, 138),
    ][i]
    z = [463, 384, 231, 174, 590, 395, 511, 362, 219, 440][j]
    c, b = m.cylinder, m.box
    m.mass = int(r * h * 0.08 + 2100)
    c(WOODS[i] if i % 2 else PAINT[i], 0, 0, z + h / 2, r, h)
    for a in (z, z + h):
        c("white", 0, 0, a, r + 2, 7)
        m.ring("chrome", 0, 0, a, r + 9, 27, r - 4)
    for x, y in orbit(6 + i % 5, r + 6):
        c("steel", x, y, z + h / 2, 4, h + 31)
        c("chrome", x, y, z + h / 2, 11, h * 0.41)
        c("steel", x, y, z + h + 14, 7, 9, sides=6)
    for x, y in orbit(4 if j in (1, 4, 8) else 3, r):
        if j in (2, 8):
            rail(m, "chrome", 9, (x * 1.22, y * 1.22, 14), (x, y, z + 44))
        else:
            rail(m, "chrome", 9, (x * 1.22, y * 1.22, 14), (0, 0, z * 0.52))
        c("rubber", x * 1.22, y * 1.22, 13, 14, 26)
        if j in (1, 7, 8):
            rail(m, "steel", 6, (x * 1.22, y * 1.22, z * 0.18), (0, 0, z * 0.42))
    if j == 3:
        c("powder", 0, 0, 81, 65, 35)
    if j == 4:
        c("chrome", 0, 0, z * 0.68, 23, 114)
        c("black", 0, -27, z * 0.71, 12, 34, "y")
    if j not in (2, 8):
        c("iron", 0, 0, z * 0.72, 17, z * 0.61)
    if j in (1, 7):
        m.loop("chrome", 0, 0, z * 0.18, r * 1.8, r * 1.8, 9)
    if j in (5, 9):
        c("steel", r + 12, 0, z + h / 2, 19, h)
        if j == 5:
            for s in SIGNS:
                c("maple", r + 15, 8 * s, z + h, 7, 337)
        else:
            c("iron", r + 12, 0, z + h + 89, 7, 201)
            c("brass", r + 12, 0, z + h + 172, 126, 6)
            m.oval("brass", r + 12, 0, z + h + 175, 73, 73, 23)
    if j == 6:
        c("steel", 0, 0, z * 0.26, 9, z * 0.49)
        b("rubber", 0, -86, 12, 76, 221, 24)


@family(
    "boats100",
    "wooden_boats",
    "leisure",
    "harbor_tug canal_boat lake_launch tugboat pilot_boat ferry_boat riverboat workboat toy_cutter cargo_ship",
    "mast beacon lifeboat crane twin_stack deck_cargo rescue_ring radar fishing_rig wheelhouse",
)
def boat(m, i, j):
    length = [197, 292, 208, 229, 185, 264, 283, 223, 235, 318][i]
    w = [45, 39, 38, 53, 41, 56, 58, 50, 39, 54][i]
    a = length * 0.5
    h = 29 + 4 * (i % 5)
    mat = PAINT[i]
    b, c = m.box, m.cylinder
    m.mass = length * 2
    for z, t, s, material in ((h / 2, h, 0.92, mat), (h + 4, 11, 1, WOODS[i])):
        m.plate(
            material,
            [
                (x * s, y * s)
                for x, y in [
                    (-a, -0.61 * w),
                    (-a * 0.77, -w),
                    (0.51 * a, -w),
                    (0.84 * a, -0.54 * w),
                    (a, 0),
                    (0.84 * a, 0.54 * w),
                    (0.51 * a, w),
                    (-0.77 * a, w),
                    (-a, 0.61 * w),
                ]
            ],
            z,
            t,
            edge=2,
        )
    x = -a * 0.28
    top = h + 43 + 7 * (i % 4)
    b("white", x, 0, (top + h) / 2, 72, w * 1.42, top - h, 6)
    for u in range(2 + i % 3):
        for s in SIGNS:
            b("fjord", x + (u - (1 + i % 3) / 2) * 16, w * 0.71 * s, top - 15, 12, 4, 17)
    b(mat, x, 0, top, 84, w * 1.67, 11, 4)
    if i in (0, 3, 4, 7):
        m.loop("rubber", -a * 0.64, -w, h, 26, 26, 5, "y")
    if j in (0, 1, 4, 7, 9):
        for u in [-19, 19] if j == 4 else [0]:
            c("walnut", x + u, 0, top + 24, 5 if j == 0 else 13, 47)
            c("enamel", x + u, 0, top + 46, 9 if j == 0 else 14, 9)
        if j == 0:
            b("enamel", x + 16, 0, top + 34, 32, 5, 19)
        if j == 1:
            m.oval("azure", x, 0, top + 55, 28, 28, 27)
        if j == 7:
            b("white", x, 0, top + 56, 74, 12, 13)
        if j == 9:
            b("white", x, 0, top + 32, 56, 47, 40)
    u = a * 0.44
    if j in (2, 5, 6):
        if j == 2:
            m.oval("enamel", u, 0, h + 15, 66, 41, 24)
        if j == 5:
            for s in SIGNS:
                b("azure" if s == 1 else "umber", u, 17 * s, h + 24, 57, 29, 35)
        if j == 6:
            m.loop("enamel", u, 0, h + 15, 44, 44, 7)
    if j in (3, 8):
        rail(m, "brass", 6, (u, 0, h + 6), (u, 0, top + 35), (a, 0, top + 65))
        if j == 3:
            c("iron", a, 0, top + 42, 4, 49)
        else:
            b("mesh", a, 0, top + 28, 6, 71, 82)


@family(
    "planes100",
    "wooden_airplanes",
    "leisure",
    "trainer_plane bush_plane crop_plane sport_plane stunt_plane mail_plane racing_plane prop_plane touring_plane cargo_plane",
    "monoplane biplane triplane floats twin_engine high_wing winglets canopy twin_fin reserve_tanks",
)
def plane(m, i, j):
    span = [213, 257, 281, 184, 231, 295, 199, 269, 271, 329][i]
    a = [98, 103, 106, 91, 119, 134, 89, 125, 128, 149][i]
    chord = [48, 58, 61, 43, 47, 66, 38, 46, 52, 71][i]
    mat = PAINT[i]
    b, c = m.box, m.cylinder
    m.mass = span * 1.3
    b(WOODS[i], 0, 0, 51, 2 * a, 41, 43, 19)
    c(mat, a - 4, 0, 51, 21, 23, "x")
    c("steel", a + 13, 0, 51, 7, 24, "x")
    b("walnut", a + 14, 0, 51, 6, 15, 79, 3)
    b(mat, -a + 19, 0, 57, 39, span * 0.42, 10, 4)
    for y in [-32, 32] if j == 8 else [0]:
        b(mat, -a + 21, y, 74, 31, 9, 46, 4)
    m.oval("smoke", -17, 0, 72, 81 if j == 7 else 49, 32, 34 if j == 7 else 23)
    if i in (2, 5, 8, 9):
        for k in range({2: 1, 5: 2, 8: 3, 9: 4}[i]):
            c("fjord", -54 - k * 17, 0, 54, 6, 44, "y")
    if i in (0, 4, 7):
        for k in range({0: 3, 4: 5, 7: 7}[i]):
            b("blackmetal", a - 16 - k * 6, 0, 51, 3, 43, 16)
    if i == 6:
        m.oval("enamel", a + 22, 0, 51, 26, 24, 24)
    if i == 1:
        b("ash", -a * 0.42, 0, 31, 44, 59, 11)
    z = 73 if j == 5 else 39
    for k in range(j + 1 if j in (1, 2) else 1):
        b(mat, 24, 0, z + k * 41, chord, span, 11, 5)
    for s in SIGNS:
        y = s * span * 0.32
        if j in (1, 2):
            c("ash", 24, y, z + j * 20, 5, 41 * j)
        if j == 3:
            b("white", 10, s * 39, 12, a * 1.45, 24, 24, 11)
            b("steel", 29, s * 39, 28, 13, 9, 28)
        else:
            c("rubber", 41, s * 33, 15, 15, 12, "y")
            c("chrome", 41, s * 33, 15, 7, 16, "y")
            rail(m, "steel", 4, (41, s * 33, 15), (41, 0, 46))
        if j == 4:
            c("steel", 38, y, 51, 14, 71, "x")
            b("walnut", 76, y, 51, 6, 13, 61)
        if j == 6:
            b("white", 24, s * (span / 2 - 4), 54, chord, 9, 35, 4)
        if j == 9:
            m.oval("azure", 24, y, 28, 83, 23, 26)
    c("rubber", -a + 21, 0, 10, 10, 12, "y")
    c("steel", -a + 21, 0, 23, 4, 31)
