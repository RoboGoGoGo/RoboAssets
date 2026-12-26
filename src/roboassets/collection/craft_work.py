"""Drill presses, wheelbarrows, lifting equipment and painter's easels in mm."""

from .craft import family
from .habitat_play import WOODS
from .housewares import rail, vessel
from .living_field import COATS, SIDES
from .parts import orbit


@family(
    "pillar100",
    "drill_presses",
    "tools",
    "mini_pillar bench_drill hobby_press floor_drill radial_press gear_drill mill_drill tooling_press precision_press pillar_drill",
    "square_bed cross_table machinist_vise fence round_table guard clamp_pair depth_stop handle_wheel long_table",
)
def press(m, i, j):
    b, c = m.box, m.cylinder
    mat = COATS[i]
    h = [527, 712, 624, 1098, 850, 932, 770, 661, 598, 1310][i]
    y = 191 + 26 * (i % 4)
    m.mass = h * 32
    b("iron", 0, 61, 25, 341, y + 267, 50, 13)
    for s in SIDES:
        b("black", 72 * s, -48, 50, 11, 175, 6)
    c(mat, 0, y, 79, 89, 63)
    c("chrome", 0, y, h / 2, 34, h - 14)
    b(mat, 0, y / 2, h - 101, 176, y + 193, 183, 31)
    b("blackmetal", 0, y / 2, h - 12, 188, y + 211, 44, 17)
    c("iron", 0, y + 92, h - 115, 68, 164)
    for k in range(4 + i % 5):
        b("black", 89, 41 + 13 * k, h - 86, 6, 7, 63)
    c("steel", 0, 0, h - 206, 37, 81)
    c("blackmetal", 0, 0, h - 255, 28, 54)
    c("chrome", 0, 0, h - 311, 7, 73)
    c("chrome", 113, 0, h - 90, 19, 84, "x")
    for a, u in orbit(3 if j != 8 else 5, 117):
        rail(m, "steel", 6, (148, 0, h - 90), (148, a, h - 90 + u))
        m.oval("black", 148, a, h - 90 + u, 41, 33, 33)
    if j == 8:
        m.loop("black", 148, 0, h - 90, 234, 234, 9, "x")
    z = min(h * 0.47, h - 443)
    c(mat, 0, y, z, 62, 71)
    b("iron", 0, y / 2, z, 79, y, 37)
    if j == 4:
        c("steel", 0, 0, z + 21, 146, 26)
    else:
        b("steel", 0, 0, z + 21, 465 if j == 9 else 261, 212, 27, 8)
    if j == 1:
        b(mat, 0, 0, z + 51, 317, 156, 37)
        c("chrome", 157, 0, z + 46, 11, 111, "x")
        c("black", 205, 0, z + 46, 31, 18, "x")
    if j in (2, 3, 6):
        for s in SIDES if j != 3 else [1]:
            b(mat, 0, s * 66, z + 54, 197, 36, 53)
            b("chrome", 0, s * 49, z + 66, 183, 7, 32)
            if j == 6:
                c("iron", 92, s * 66, z + 82, 9, 87)
    if j == 5:
        c("steel", -73, 0, h - 235, 9, 168)
        m.ring("aqua_glass", 0, 0, h - 293, 81, 78, 73)
    if j == 7:
        c("brass", 61, 0, h - 242, 7, 169)
        c("iron", 61, 0, h - 291, 19, 17)
    if j == 2:
        c("steel", 0, -132, z + 56, 12, 133, "y")
        c("black", 0, -184, z + 56, 9, 152, "x")
    if j == 3:
        b(mat, 0, 77, z + 82, 425, 33, 103)
        for s in SIDES:
            b("iron", s * 153, 17, z + 77, 27, 164, 55)
    if j in (4, 6):
        for s in SIDES:
            b("iron", s * 97, 0, z + 33, 12, 167, 6)
            if j == 6:
                c("black", 92, s * 66, z + 125, 29, 16)
    if j == 7:
        b("iron", -124, 0, h - 103, 97, 122, 91)
        m.badge("screen", (-131, -63, h - 103), (88, 12, 49), "12.5")
    if j == 9:
        for s in SIDES:
            c("black", s * 210, 0, z + 49, 21, 213, "y")
    if i in (2, 4, 6, 8):
        c("iron", 0, y, h + 68, 68, 122)
        for k in range(4):
            c(mat, 0, y, h + 45 + 18 * k, 75, 8)
    if i in (1, 3, 5, 7):
        b("iron", 0, -96, h - 117, 118, 23, 81, 8)
        for s in SIDES:
            c("moss" if s < 0 else "enamel", s * 28, -114, h - 117, 19, 19, "y")
    if i in (3, 5, 9):
        b(mat, 0, y, h * 0.21, 139, 125, h * 0.35, 9)


@family(
    "barrows100",
    "wheelbarrows",
    "garden",
    "garden_barrow contractors_barrow yard_barrow builders_barrow utility_barrow nursery_barrow farm_barrow stable_barrow soil_barrow landscape_barrow",
    "single_wheel dual_wheel wire_extension slat_sides front_bumper tool_clip flat_cover folding_brace deep_tray rack",
)
def barrow(m, i, j):
    b, c = m.box, m.cylinder
    r = [334, 417, 361, 454, 318, 354, 481, 393, 401, 429][i]
    height = [221, 279, 246, 214, 190, 255, 308, 281, 227, 257][i] + (83 if j == 8 else 0)
    z = 366
    mat = COATS[i]
    m.mass = r * 29
    vessel(
        m,
        mat,
        [(r * 0.67, 0), (r * 0.8, height * 0.27), (r, height)],
        gauge=8,
        base=12,
        pos=(0, 0, z),
        aspect=0.727,
        power=0.45 + 0.09 * (i % 4),
    )
    x = r * 0.87
    c("steel", x, 0, 149, 21, 536, "y")
    for y in [-211, 211] if j in (1, 5, 8) else [0]:
        c("rubber", x, y, 149, 149, 96, "y")
        c("steel", x, y, 149, 94, 103, "y")
        c(mat, x, y, 149, 46, 111, "y")
    for s in SIDES:
        y = s * 155
        m.tube(
            "iron",
            19,
            (-r - 339, y, z + 115),
            (-r * 0.44, y, z - 11),
            (r * 0.47, y, z - 11),
            (x, y, 149),
        )
        rail(
            m, "iron", 18, (-r * 0.49, y, z), (-r * 0.64, y, 18), (-r * 0.13, y, 18), (0, y, z - 8)
        )
        c("rubber", -r - 293, y, z + 109, 24, 129, "x")
        if j == 4:
            m.tube("steel", 17, (x, y, 149), (x + 211, y, 166), (x + 211, 0, 166))
        if j == 5:
            c("steel", -r * 0.26, y, z - 49, 24, 173, "x")
            b("iron", -r * 0.31, y, z - 36, 32, 68, 39)
        if j == 7:
            m.tube("chrome", 14, (-r * 0.59, y, 115), (x, y, 149))
    if i in (5, 7):
        b("oak", -r - 188, 0, z + 70, 68, 427, 39, 9)
    if i in (3, 8):
        c("chrome", -r * 0.59, 0, 126, 17, 346, "y")
    if j in (2, 3, 9):
        for s in SIDES:
            y = s * r * 0.621
            b(mat, 0, y, z + height, r * 1.57, r * 0.29, 18)
            for k in range(4):
                b("iron", (k - 1.5) * r * 0.37, y, z + height + 82, 29, 29, 223)
            for k in range({2: 5, 3: 3, 9: 1}[j]):
                b(
                    "ash" if j == 3 else "steel",
                    0,
                    y,
                    z + height + 45 + k * (57 if j == 3 else 34),
                    r * 1.64,
                    19,
                    48 if j == 3 else 13,
                )
    if j == 6:
        b("canvas", 0, 0, z + height, r * 2.07, r * 1.51, 32, 15)


@family(
    "jacks100",
    "lifting_jacks",
    "tools",
    "bottle_jack low_jack shop_jack stubby_jack tall_jack heavy_jack pad_jack service_jack hydraulic_jack workshop_jack",
    "flat_pad grooved_pad axle_fork saddle riser screw_pad rubber_cap cradle twin_saddle timber_pad",
)
def jack(m, i, j):
    c, b = m.cylinder, m.box
    r, h = [
        (49, 172),
        (67, 113),
        (77, 213),
        (56, 109),
        (71, 318),
        (97, 206),
        (59, 144),
        (62, 201),
        (81, 177),
        (85, 253),
    ][i]
    mat = COATS[i]
    m.mass = int(r * r * h * 0.005)
    b("iron", 32, 0, 12, 2 * r + 136, 2 * r + 32, 24, 9)
    c(mat, 0, 0, h / 2 + 12, r, h - 19)
    for k in range(1 + i % 3):
        c("iron", 0, 0, 42 + 19 * k, r + 3, 9)
    c("black", 0, 0, h, r + 4, 18)
    c("chrome", 0, 0, h + 29, r * 0.52, 48)
    x = r + 49
    c(mat, x, 0, 59, 29, 74)
    c("steel", x, 0, 109, 17, 42)
    b(mat, x, 0, 141, 43, 62, 42, 7)
    c("iron", x, 0, 141, 14, 62, "x")
    m.tube("steel", 9, (x, -22, 144), (x, -139, 181), (x, -243, 182))
    c("rubber", x, -231, 182, 14, 87, "y")
    c("brass", x, 51, 33, 11, 25, sides=6)
    z = h + 53
    c("blackmetal", 0, 0, z + 8, r * 0.79, 19)
    if j in (1, 2, 3, 7, 8):
        w = 217 if j == 8 else 123
        b("steel", 0, 0, z + 23, w, 75, 17, 5)
        for s in SIDES:
            x = s * (w / 2 - 11)
            if j in (2, 7):
                rail(m, mat, 11, (x * 0.5, 0, z + 23), (x, 0, z + 72))
            else:
                b("iron", x, 0, z + 37, 21, 74, 23)
            if j == 7:
                c("black", x, 0, z + 74, 21, 69, "y")
            if j == 8:
                c("rubber", x, 0, z + 56, 37, 21)
        if j == 3:
            c("rubber", 0, 0, z + 37, 27, 16)
    if j in (4, 5):
        c("steel", 0, 0, z + 67, 26, 112)
        c("iron", 0, 0, z + 127, 41, 19)
        if j == 5:
            for k in range(6):
                c("chrome", 0, 0, z + 29 + k * 14, 29, 7)
    if j == 6:
        c("rubber", 0, 0, z + 27, r * 0.91, 24)
    if j == 9:
        b("oak", 0, 0, z + 39, 166, 119, 51, 6)
    if i in (2, 5, 9):
        rail(
            m,
            "iron",
            8,
            (-r + 8, 0, h * 0.42),
            (-r - 58, 0, h * 0.42),
            (-r - 58, 0, h * 0.91),
            (-r + 8, 0, h * 0.91),
        )


@family(
    "easels100",
    "artists_easels",
    "leisure",
    "tabletop_easel travel_easel easel_stand academy_easel gallery_easel studio_easel exhibition_easel portrait_easel sketch_easel plein_air_easel",
    "blank_canvas framed_panel twin_canvas clamp_board supply_tray brush_cup paper_roll square_canvas paint_box crossbar",
)
def easel(m, i, j):
    b, c = m.box, m.cylinder
    mat = WOODS[i]
    w, h = [
        (331, 473),
        (482, 724),
        (550, 1118),
        (675, 1495),
        (691, 1342),
        (731, 1690),
        (715, 1164),
        (424, 1017),
        (465, 680),
        (586, 1270),
    ][i]
    m.mass = w * 9
    y = -w * 0.17
    z = h * 0.32
    b(mat, 0, y, h / 2, 52, 43, h, 5)
    for s in SIDES:
        x = w * 0.37 * s
        m.tube(mat, 21, (x, y, 23), (x if i % 2 else x * 0.12, y, h * 0.86))
        b(mat, x, 0, 19, 57, w * 0.66, 38, 5)
        m.tube(mat, 18, (x, w * 0.24, 21), (0, y, h * 0.72))
        c("steel", x, y, 22, 8, 62, "y")
    if i in (4, 5, 7):
        b(mat, 0, y, z * 0.48, w * 0.81, 43, 44)
    if i in (6, 8):
        b(mat, 0, y, h * 0.92, 211, 48, 46)
        c("brass", 0, y, h * 0.92, 14, 71, "y")
    b(mat, 0, y, z, w, 67, 39)
    b(mat, 0, y - 43, z + 11, w + 47, 122, 26)
    height = h * (0.43 if j == 7 else 0.54)
    width = height if j == 7 else w * 0.89
    if j != 9:
        for x in [-width / 4, width / 4] if j == 2 else [0]:
            a = width * 0.486 if j == 2 else width
            b("canvas" if j != 3 else "cork", x, y - 44, z + 22 + height / 2, a, 29, height)
            if j == 1:
                for s in SIDES:
                    b("walnut", s * a / 2, y - 54, z + 22 + height / 2, 33, 37, height)
                    b("walnut", 0, y - 54, z + 22 + height / 2 + s * height / 2, a + 32, 37, 32)
        b(mat, 0, y - 21, z + height + 31, 135, 89, 26)
        c("brass", 0, y - 67, z + height + 31, 11, 17, "y")
    if j == 3:
        for s in SIDES:
            b("steel", s * width * 0.36, y - 61, z + height + 10, 42, 15, 47)
    if j in (4, 5, 8):
        b(mat, 0, y - 52, z * 0.5, w * 0.77, 179, 26)
        if j == 5:
            c("steel", w * 0.21, y - 99, z * 0.5 + 61, 39, 101)
            for k in range(4):
                c("oak", w * 0.21 + 15 * k - 21, y - 99, z * 0.5 + 93, 6, 152 + 11 * k)
        if j == 8:
            b("walnut", 0, y - 79, z * 0.5 + 43, w * 0.65, 125, 69, 9)
    if j == 6:
        c("cotton", 0, y - 49, z + height + 64, 44, w * 0.83, "x")
    if j == 9:
        b(mat, 0, y, h * 0.66, w * 0.86, 62, 42)
