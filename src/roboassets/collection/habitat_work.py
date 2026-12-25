"""Shop fixtures and garden equipment, shown as complete rigid assemblies."""

from .habitat import family
from .housewares import rail, vessel
from .living_lab import PAINT, SIGNS
from .parts import orbit


@family(
    "vices100",
    "screw_vises",
    "workshop",
    "jewelers_vise drill_vise machine_vise shop_vise service_vise pipe_vise swivel_vise carpentry_vise machinist_vise fitter_vise",
    "crossbar crank handwheel star_knob ratchet twin_bar offset_lever speed_handle tee_screw capstan",
)
def vise(m, i, j):
    w = [75, 112, 134, 151, 120, 126, 143, 211, 161, 185][i]
    gap = [24, 68, 81, 56, 28, 82, 32, 99, 103, 65][i]
    mat = PAINT[i]
    b, c = m.box, m.cylinder
    m.mass = w * w // 2
    if i in (1, 2, 4, 7, 8):
        b("iron", 0, 0, 12, 169, 184, 24)
        for s in SIGNS:
            b(mat, s * 76, 0, 28, 17, 171, 17)
    else:
        c("iron", 0, 0, 10, 92, 20)
        c(mat, 0, 0, 24, 78, 12)
        for x, y in orbit(3 + i % 4, 83):
            c("steel", x, y, 24, 7, 11, sides=6)
    b(mat, 0, 0, 51, 108, 162, 54, 12)
    x = -gap - 53
    b("iron", x / 2, 0, 66, 110 - x, 54, 45)
    b(mat, 62, 0, 97, 74, 89, 107, 11)
    b(mat, x, 0, 102, 49, 81, 106, 8)
    if i in (3, 5, 6, 9):
        b("steel", 111, 0, 112, 87, 81, 23)
    for u, d in [(23, -1), (x + 4, 1)]:
        b(mat, u, 0, 151, 43, w, 48, 6)
        b("oak" if i == 7 else "steel", u + d * 26, 0, 163, 12, w + 5, 35)
        for s in SIGNS:
            c("iron", u, w * s / 2, 153, 6, 6, "y", sides=6)
    c("chrome", x - 29, 0, 89, 17, 49, "x")
    a = x - 61
    c("steel", a, 0, 89, 22, 29, "x")
    if j in (2, 3, 9):
        r = 46 if j == 3 else 72
        for y, z in orbit({2: 3, 3: 5, 9: 8}[j], r):
            rail(m, "steel", 6, (a, 0, 89), (a, y, 89 + z))
            if j != 2:
                c("black", a - 9, y, 89 + z, 11, 24, "x")
        if j == 2:
            m.loop("iron", a, 0, 89, r * 2, r * 2, 8, "x")
    elif j in (1, 4, 6, 7):
        reach = 64 + j * 9
        rail(m, "chrome", 8, (a, 0, 89), (a, 0, 89 + reach), (a - 66, 0, 89 + reach))
        c("walnut" if j == 1 else "black", a - 42, 0, 89 + reach, 14, 64, "x")
        if j == 6:
            c("brass", a - 66, 0, 89 + reach, 19, 14, "x")
        if j == 4:
            b("blackmetal", a, 0, 89, 32, 52, 58)
        if j == 7:
            c("chrome", a, 0, 44, 8, 62)
    else:
        c("steel", a, 0, 89 + j * 5, 7, 136)
        for s in SIGNS:
            c("iron", a, 0, 89 + j * 5 + s * 65, 12, 14)
        if j == 5:
            c("chrome", a, 0, 89, 6, 161, "y")


@family(
    "grinders100",
    "bench_grinders",
    "workshop",
    "hobby_grinder tool_sharpener wheel_grinder shop_polisher twin_grinder lathe_buffer motor_grinder compact_buffer edge_sharpener industrial_grinder",
    "fine_stone buffing_pad wire_wheel wet_stone face_guard spark_shield lamp_arm tool_rest dust_port polishing_stack",
)
def grinder(m, i, j):
    r = [61, 78, 101, 82, 113, 87, 94, 66, 89, 124][i]
    span = [133, 152, 169, 204, 192, 226, 161, 143, 216, 215][i]
    z = r + 55
    b, c = m.box, m.cylinder
    mat = PAINT[i]
    m.mass = round(r * span * 0.55)
    b("rubber", 0, 0, 6, 216, 146, 12)
    b(mat, 0, 0, 24, 229, 159, 29, 9)
    b(mat, 0, 0, z / 2, 120, 112, z, 16)
    b("blackmetal", 0, -56, 58, 64, 23, 49)
    for s in SIGNS:
        b("moss" if s < 0 else "enamel", 15 * s, -70, 59, 23, 11, 31)
    c(mat, 0, 0, z, r * 0.71, span, "x")
    c("chrome", 0, 0, z, 17, span * 2 + 77, "x")
    if i == 6:
        b("blackmetal", 0, 0, z + r * 0.69, 92, 75, 25)
    for k in range(2 + i % 4):
        c("blackmetal", k * 10 - 18, 0, z, r * 0.73, 5, "x")
    for s in SIGNS:
        x = s * span
        c("iron", x - s * 27, 0, z, r + 3, 9, "x")
        c(
            "stone"
            if s < 0
            else [
                "stone",
                "cotton",
                "mesh",
                "iron",
                "stone",
                "stone",
                "stone",
                "iron",
                "stone",
                "flax",
            ][j],
            x,
            0,
            z,
            r,
            38,
            "x",
        )
        c("chrome", x + s * 21, 0, z, r * 0.32, 9, "x")
        c("iron", x + s * 34, 0, z, 21, 17, "x", sides=6)
        if j == 1:
            c("cotton", x + s * 20, 0, z, r * 0.88, 12, "x")
        if j == 2:
            m.ring("mesh", x + s * 15, 0, z, r + 7, 26, r - 14, "x")
        if j == 3:
            b(mat, x, 0, 52, 89, r * 2 + 30, 35)
        if j == 5:
            b("iron", x, -r, z + r + 64, 113, 19, 15)
        if j in (4, 5, 6):
            rail(
                m,
                "blackmetal",
                6,
                (x - s * 27, 0, z + r - 8),
                (x - s * 27, 0, z + r + 38),
                (x - s * 27, -r, z + r + 38),
            )
            b("glass" if j != 6 else mat, x, -r, z + r + 36, 88, 9, 61)
            if j == 6:
                c("opal", x, -r - 4, z + r + 36, 20, 11, "y")
        if j in (3, 7, 8):
            b("iron", x - s * 26, -r * 0.76, z - 29, 9, r, 16)
            b(mat, x, -r - 37, z - 17, 96, 69, 10)
            if j == 8:
                c("black", x, -r - 37, z - 38, 25, 38)
        if j == 9:
            c("cotton", x + s * 39, 0, z, r * 0.92, 26, "x")


@family(
    "reels100",
    "garden_reels",
    "garden",
    "deck_reel cart_reel garden_reel patio_reel wheeled_reel workshop_reel irrigation_reel yard_reel orchard_reel field_reel",
    "starter_hose brass_nozzle spray_wand loop_grip double_coil guide_bar parts_tray feed_roller long_crank wheel_crank",
)
def reel(m, i, j):
    w = [190, 300, 241, 168, 251, 211, 276, 351, 337, 306][i]
    r = [129, 176, 168, 131, 188, 137, 217, 188, 167, 222][i]
    z = r + 72
    c, b = m.cylinder, m.box
    mat = PAINT[i]
    m.mass = w * 26
    x = w / 2 + 32
    c("iron", 0, 0, z, 19, w + 125, "x")
    c("black", 0, 0, z, r * 0.55, w, "x")
    for k in range(11):
        m.loop(
            "316655" if j % 2 else "be692a",
            (k - 5) * w / 11,
            0,
            z,
            r * 1.19,
            r * 1.19,
            w / 21,
            "x",
            n=54,
        )
    for s in SIGNS:
        u = s * x
        c(mat, s * w / 2, 0, z, r, 14, "x")
        c("steel", u, 0, z, 39, 22, "x")
        for end in SIGNS:
            rail(m, "powder", 12, (u, end * r, 12), (u, 0, z))
        b("powder", u, 0, 12, 26, r * 2 + 42, 24)
        if i in (1, 4, 7, 8, 9):
            c("rubber", u, r, 73, 73, 58, "x")
            c(mat, u, r, 73, 47, 64, "x")
        if j in (1, 2, 3, 4):
            m.loop("black", s * w / 4, 0, z, r * 1.36, r * 1.36, 13, "x")
    rail(
        m,
        "steel",
        13,
        (-x, 0, z),
        (-x, r, z + r + 72 + i * 28),
        (x, r, z + r + 72 + i * 28),
        (x, 0, z),
    )
    c("rubber", 0, r, z + r + 72 + i * 28, 21, w * 0.58, "x")
    if j == 9:
        m.loop("iron", x + 27, 0, z, 211, 211, 12, "x")
    h = 147 if j == 8 else 101
    b("steel", x + 26, 0, z + h / 2, 21, 31, h + 18)
    c("black", x + 65, 0, z + h, 17, 76, "x")
    if j in (1, 2, 3):
        c("brass", -x - 42, 0, z, 21, 59, "x")
        c("black", -x - 66, 0, z + 35 * j, 14, 128 * j, "z")
        if j == 1:
            c("brass", -x - 66, 0, z + 105, 23, 32)
        elif j == 2:
            rail(
                m,
                "steel",
                10,
                (-x - 66, 0, z + 187),
                (-x - 66, 0, z + 242),
                (-x - 66, -65, z + 242),
            )
            c("brass", -x - 66, -67, z + 242, 25, 23, "y")
        else:
            m.loop("black", -x - 66, -33, z + 136, 173, 73, 12, "x")
    if j in (5, 6, 7):
        rail(m, "iron", 11, (-x, 0, z), (-x, -r - 58, z), (x, -r - 58, z), (x, 0, z))
        if j == 6:
            b(mat, 0, -r - 66, z, w, 87, 49)
        if j == 7:
            c("chrome", 0, -r - 58, z, 27, w * 0.8, "x")


@family(
    "feeders100",
    "garden_birdhouses",
    "garden",
    "cottage_nest_box bluebird_house martin_house wren_box loft_birdhouse nesting_lodge sparrow_house garden_roost finch_box terrace_roost",
    "porch balcony seed_tray awning fence side_baskets twin_perches front_steps chimney suet_rack",
)
def birdhouse(m, i, j):
    mat = ["pine", "ash", "walnut", "maple", "oak"][i % 5]
    w, d, h = [
        (162, 145, 190),
        (188, 166, 257),
        (272, 171, 159),
        (132, 142, 207),
        (198, 226, 319),
        (228, 187, 213),
        (281, 217, 257),
        (196, 191, 265),
        (151, 133, 166),
        (324, 205, 216),
    ][i]
    b, c = m.box, m.cylinder
    m.mass = w * h // 24
    b(mat, 0, -24, 10, w + 62, d + 94, 20)
    b(mat, 0, 0, h / 2 + 8, w, d, h, 5)
    rise = [70, 110, 67, 90, 126, 74, 135, 65, 79, 98][i]
    x = w / 2 + 29
    m.plate(
        PAINT[i],
        [(-x, h), (0, h + rise), (x, h), (x, h + 20), (0, h + rise + 20), (-x, h + 20)],
        -5,
        d + 74,
        side=True,
    )
    m.plate(mat, [(-w / 2, h - 1), (w / 2, h - 1), (0, h + rise + 4)], 0, d, side=True)
    y = -d / 2
    for a in [-w / 4, w / 4] if w > 215 else [0]:
        c("black", a, y, h * 0.68, 29, 8, "y")
        m.ring("walnut", a, y - 5, h * 0.68, 35, 11, 28, "y")
        c("ash", a, y - 36, h * 0.68 - 52, 7, 78, "y")
        if j == 6:
            c("ash", a, y - 36, 38, 6, 81, "y")
    if i in (4, 6, 9):
        c("black", 0, y, h + 26, 21, 4, "y")
    if j in (0, 3):
        b(PAINT[i], 0, y - 38, h * 0.91, w + 25, 88, 14)
        if j == 0:
            for s in SIGNS:
                b(mat, s * (w / 2 - 9), y - 57, h * 0.46, 15, 17, h * 0.91)
    if j in (1, 2, 4):
        b(mat, 0, y - 33, 32, w + 34, 74, 24)
        if j == 2:
            b("walnut", 0, y - 67, 51, w + 28, 9, 21)
        else:
            for k in range(4 + j):
                b(mat, w * (k / (3 + j) - 0.5), y - 61, 63, 11, 11, 52)
            b(mat, 0, y - 61, 92, w + 24, 14, 14)
    if j in (5, 9):
        for s in SIGNS:
            if j == 5:
                vessel(m, "clay_brown", [(31, 0), (44, 61)], pos=(s * (w / 2 + 33), 0, 48))
            else:
                b("mesh", s * (w / 2 + 14), 0, h / 2, 38, 114, 123)
    if j == 7:
        for k in range(3):
            b("oak", 0, y - 15 - 21 * k, 57 - 14 * k, 95, 23, 21)
    if j == 8:
        b("umber", w * 0.28, 29, h + rise * 0.63, 34, 43, rise + 51)
