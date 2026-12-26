"""Lanterns, toy rockets on display bases, kennels and play frames, in mm."""

from .craft import family
from .habitat_play import WOODS
from .housewares import rail, slab
from .living_field import COATS, SIDES
from .parts import orbit


@family(
    "lanterns100",
    "camp_lanterns",
    "leisure",
    "trail_lamp hurricane_light tent_lamp barn_light deck_lantern miners_lantern field_light storm_lantern camp_beacon travel_lantern",
    "bail handle_guard twin_rail roof_ring hanging_hook shade wire_cage top_cap side_grip folding_handle",
)
def lantern(m, i, j):
    c = m.cylinder
    mat = COATS[i]
    r, h, n = [
        (62, 197, 4),
        (89, 245, 2),
        (58, 137, 3),
        (101, 273, 6),
        (88, 163, 4),
        (75, 191, 6),
        (64, 241, 3),
        (96, 311, 2),
        (118, 287, 4),
        (54, 178, 5),
    ][i]
    m.mass = int(r * h * 0.041)
    slab(m, "rubber", 6, r, 12)
    m.turn(mat, 0, 0, 9, [(0, 0), (r, 0), (r, 14), (r * 0.81, 44), (r * 0.53, 56), (0, 56)])
    c("blackmetal", 0, 0, 67, r * 0.78, 15)
    m.turn(
        "opal" if i % 2 else "aqua_glass",
        0,
        0,
        72,
        [(0, 0), (r * 0.55, 0), (r * 0.705, h * 0.32), (r * 0.63, h * 0.84), (r * 0.53, h), (0, h)],
    )
    z = h + 68
    c("iron", 0, 0, z, r * 0.85, 21)
    for x, y in orbit(n, r * 0.78):
        c("brass", x, y, h / 2 + 68, 6, h + 13)
    m.turn(
        mat,
        0,
        0,
        z + 7,
        [(0, 0), (r * 0.98, 0), (r * 0.97, 9), (r * 0.54, 37), (r * 0.44, 47), (0, 47)],
    )
    c("black", 0, 0, z + 59, r * 0.32, 16)
    c("chrome", 0, -r * 0.93, 36, 17, 34, "y")
    if i in (1, 4, 7, 9):
        c("brass", r * 0.76, 0, 46, 16, 29)
    if j in (0, 1, 2, 9):
        for y in [-r * 0.33, r * 0.33] if j == 2 else [0]:
            top = z + (83 if j == 9 else 151)
            rail(
                m,
                "steel",
                7,
                (-r * 0.7, y, z),
                (-r * 1.26, y, z + 11),
                (-r * 1.21, y, top),
                (r * 1.21, y, top),
                (r * 1.26, y, z + 11),
                (r * 0.7, y, z),
            )
            c("walnut", 0, y, top, 14, r, "x")
    if j in (1, 6):
        for k in range(3 if j == 1 else 7):
            m.loop("steel", 0, 0, 88 + k * h / (3 if j == 1 else 7), r * 1.58, r * 1.58, 4)
    if j == 3:
        m.loop("brass", 0, 0, z + 94, 79, 71, 7, "y")
    if j == 4:
        rail(m, "iron", 8, (0, 0, z + 55), (0, 0, z + 156), (56, 0, z + 156), (56, 0, z + 116))
    if j == 5:
        m.turn(mat, 0, 0, z + 17, [(0, 0), (r * 1.56, 0), (r * 1.56, 7), (r * 0.47, 34), (0, 34)])
    if j == 7:
        c("chrome", 0, 0, z + 71, r * 0.56, 46)
        c(mat, 0, 0, z + 99, r * 0.66, 17)
    if j == 8:
        rail(m, "hide", 13, (r * 0.69, 0, 35), (r + 67, 0, 49), (r + 67, 0, z), (r * 0.71, 0, z))


@family(
    "rockets100",
    "wooden_rockets",
    "leisure",
    "moon_rocket space_toy wooden_shuttle star_rocket orbital_toy wooden_capsule toy_booster tall_rocket lunar_toy explorer_rocket",
    "tripod fins wings side_pods ring_base twin_pods window_row observation_dome tower_launch fin_stack",
)
def rocket(m, i, j):
    c, b = m.cylinder, m.box
    mat = COATS[i]
    r, h = [
        (42, 186),
        (51, 154),
        (57, 208),
        (37, 263),
        (53, 233),
        (63, 172),
        (43, 304),
        (49, 349),
        (46, 191),
        (59, 284),
    ][i]
    m.mass = int(r * h * 0.041)
    c(WOODS[i], 0, 0, 11, r * 2.4, 22)
    c("iron", 0, 0, 42, r * 0.47, 49)
    c("brass", 0, 0, 37, r * 0.63, 18)
    c(mat, 0, 0, 61 + h / 2, r, h)
    z = h + 61
    m.turn(
        WOODS[i],
        0,
        0,
        z - 3,
        [(0, 0), (r, 0), (r * 0.67, r * 0.86), (r * 0.22, r * 1.47), (6, r * 1.54), (0, r * 1.54)],
    )
    for k in range(1 + i % 4):
        c("opal", 0, 0, 79 + k * 21, r + 2, 11)
    for k in range(3 if j == 6 else 1):
        c("steel", 0, -r, z - 39 - k * 43, 20, 11, "y")
        c("fjord", 0, -r - 6, z - 39 - k * 43, 15, 7, "y")
    if i in (3, 6, 8):
        c("brass", 0, 0, z + r * 1.48, 7, 37)
    if j in (0, 4, 7, 8):
        for x, y in orbit(3, r * 1.68):
            rail(m, "oak", 8, (x, y, 19), (0.42 * x, 0.42 * y, 106))
            c("black", x, y, 32, 14, 27)
    if j in (1, 2, 9):
        for s in SIDES:
            for k in range(2 if j == 9 else 1):
                x = r * (2.38 if j == 2 else 1.66)
                m.plate(
                    "ash",
                    [
                        (s * a, z + k * h * 0.29)
                        for a, z in [(r * 0.7, 74), (x, 37), (x, 81), (r * 0.7, 154)]
                    ],
                    0,
                    16,
                    side=True,
                )
    if j in (3, 5):
        for x, y in orbit(4 if j == 3 else 2, r * 1.34):
            c("white", x, y, h * 0.31 + 44, r * 0.45, h * 0.56)
            m.oval("enamel", x, y, h * 0.58 + 47, r * 0.91, r * 0.91, r * 1.51)
    if j == 4:
        m.ring("chrome", 0, 0, 37, r * 1.96, 12, r * 1.53)
    if j == 7:
        m.oval("aqua_glass", 0, 0, z + 14, r * 2.14, r * 2.14, r * 1.74)
    if j == 8:
        b("walnut", r * 1.59, 0, z * 0.5, 29, 38, z)
        for k in range(3):
            b("ash", r * 1.32, 0, z * 0.39 + k * h * 0.24, r, 31, 14)


@family(
    "kennels100",
    "garden_kennels",
    "household",
    "pup_house terrier_house hound_house cottage_kennel lodge_kennel cabin_kennel porch_house yard_kennel trail_house chalet_kennel",
    "gable awning feed_bowls sun_deck porch fence skylight side_wing steps roof_vent",
)
def kennel(m, i, j):
    b, c = m.box, m.cylinder
    mat = WOODS[i]
    w, d, h = [
        (521, 488, 494),
        (603, 679, 544),
        (843, 929, 748),
        (728, 811, 694),
        (914, 1084, 734),
        (851, 733, 642),
        (732, 746, 553),
        (622, 822, 644),
        (781, 985, 707),
        (977, 911, 895),
    ][i]
    m.mass = w * 22
    y = -d / 2
    b(mat, 0, 0, 36, w + 54, d + 52, 72, 12)
    b(mat, 0, d / 2 - 16, h / 2, w, 32, h)
    for s in SIDES:
        b(mat, s * (w / 2 - 17), 0, h / 2, 34, d, h)
        b(mat, s * w * 0.365, y + 15, h / 2, w * 0.28, 33, h)
        for k in range(3 + i % 4):
            b("ash", s * w * 0.36, y - 4, 108 + k * (h - 144) / (3 + i % 4), w * 0.276, 9, 14)
        b("white", s * w * 0.22, y - 7, h * 0.404, 32, 52, h * 0.73)
    b(mat, 0, y + 16, h * 0.88, w, 37, h * 0.26)
    b("white", 0, y - 7, h * 0.76, w * 0.49, 51, 32)
    rise = [178, 221, 301, 208, 276, 347, 147, 221, 266, 302][i]
    x = w / 2 + 72
    m.plate(mat, [(-w / 2, h - 4), (w / 2, h - 4), (0, h + rise + 5)], 0, d, side=True)
    m.plate(
        COATS[i],
        [(-x, h - 36), (0, h + rise), (x, h - 36), (x, h + 10), (0, h + rise + 46), (-x, h + 10)],
        0,
        d + 125,
        side=True,
    )
    if i == 4:
        c("iron", 0, y, h + 86, 64, 28, "y")
        for k in range(4):
            b("white", 0, y - 16, h + 50 + 23 * k, 111, 9, 11)
    if j in (1, 4):
        b(COATS[i], 0, y - 157, h * 0.891, w * 0.88, 414, 43)
        if j == 4:
            for s in SIDES:
                b(mat, s * w * 0.37, y - 302, h * 0.45, 52, 55, h * 0.892)
    if j in (2, 3, 4, 5, 8):
        b(mat, 0, y - 188, 28, w + 46, 401, 56)
        if j == 2:
            for s in SIDES:
                c("steel", s * w * 0.221, y - 244, 89, 103, 69)
        if j == 5:
            for s in SIDES:
                for k in range(4):
                    b("white", s * w * 0.48, y - 49 - k * 97, 155, 37, 57, 231)
                b(mat, s * w * 0.48, y - 197, 241, 48, 396, 44)
        if j == 8:
            for k in range(2):
                b("ash", 0, y - 428 - k * 94, 21 - k * 11, w * 0.72, 97, 42 - k * 22)
    if j in (6, 9):
        c("iron", 0, 0, h + rise + 58, 105, 98)
        c("aqua_glass" if j == 6 else "mesh", 0, 0, h + rise + 134, 93, 77)
        if j == 9:
            c(COATS[i], 0, 0, h + rise + 183, 142, 31)
    if j == 7:
        b(mat, w * 0.75, 0, h * 0.34, w * 0.54, d * 0.75, h * 0.68)
        b(COATS[i], w * 0.75, 0, h * 0.68, w * 0.62, d * 0.85, 38)


@family(
    "swings100",
    "garden_swings",
    "leisure",
    "toddler_swing backyard_swing park_swing patio_swing deck_swing lawn_swing beam_swing yard_swing garden_glider veranda_swing",
    "board tire chair bench bucket trapeze basket twin_seat canopy platform",
)
def swing(m, i, j):
    b, c = m.box, m.cylinder
    mat = WOODS[i]
    w = [1160, 1660, 2180, 1830, 1480, 2010, 1860, 2120, 2390, 1780][i]
    h = [1390, 1880, 2360, 1630, 1700, 2130, 2280, 1840, 2220, 1910][i]
    d = h * (0.29 + 0.025 * (i % 4))
    m.mass = w * 24
    for s in SIDES:
        x = s * w / 2
        for t in SIDES:
            m.tube(mat, 44, (x, t * d, 39), (x, 0, h))
            c("iron", x, t * d, 29, 56, 58)
        b(mat, x, 0, h * 0.37, 69, d * 1.41, 81)
        if i in (4, 8):
            c("chrome", x, 0, h, 77, 134, "x")
        if i in (2, 5, 9):
            for k in range({2: 2, 5: 1, 9: 3}[i]):
                b(mat, x, 0, h * (0.53 + 0.113 * k), 61, d * (1.12 - 0.226 * k), 52)
        if i in (0, 3, 5, 9):
            b(mat, x, 0, 37, 117, d * 2.11, 74)
        if i in (2, 6, 7, 8):
            m.tube("steel", 26, (x, 0, h * 0.99), (x * 0.68, 0, h - 214))
    c(COATS[i], 0, 0, h, 59, w + 219, "x")
    z = h * 0.261
    if j == 8:
        b("canvas", 0, 0, h + 74, w + 196, d * 1.11, 55, 21)
        for s in SIDES:
            b("denim", 0, s * d * 0.54, h + 19, w + 176, 38, 89)
    for x in [-w * 0.203, w * 0.203] if j == 7 else [0]:
        a = w * (0.264 if j in (3, 8, 9) else 0.124 if j == 7 else 0.189)
        for s in SIDES:
            u = x + a * s
            c("iron", u, 0, h, 68, 39, "x")
            for t in SIDES if j in (2, 3, 4, 6, 8, 9) else [0]:
                rail(m, "reed", 14, (u, 0, h - 24), (u, t * 131, z))
        if j == 1:
            m.ring("rubber", x, 0, z, a * 1.24, 148, a * 0.66)
        elif j == 5:
            c("ash", x, 0, z, 33, a * 2.47, "x")
        elif j == 6:
            c("mesh", x, 0, z, a + 54, 61)
            m.loop("iron", x, 0, z + 33, 2 * a + 73, 2 * a + 73, 24)
        else:
            b(mat, x, 0, z, a * 2 + 92, 621 if j == 9 else 344, 57, 15)
            if j in (2, 3, 4, 8):
                b("denim", x, 0, z + 58, a * 2, 315, 74, 26)
                b(mat, x, 154, z + 214, a * 2 + 62, 55, 441)
                for s in SIDES:
                    b(mat, x + a * s, 0, z + 104, 55, 291, 212)
                    b("ash", x + a * s, 0, z + 221, 79, 373, 34)
                if j == 4:
                    c("iron", x, -147, z + 192, 21, 2 * a + 29, "x")
                if j == 3:
                    b("flax", x, 112, z + 247, a * 1.91, 71, 314, 31)
