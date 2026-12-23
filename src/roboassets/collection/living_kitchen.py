"""Kettle bodies, blender drives, hob pans and filter stations. Millimetres and grams."""

from .housewares import rail, slab, vessel
from .living import family

COATS = (
    "enamel",
    "fjord",
    "copper",
    "steel",
    "blackmetal",
    "ceramic",
    "moss",
    "brass",
    "azure",
    "mint",
)
GRIPS = (
    "walnut",
    "black",
    "chrome",
    "blackmetal",
    "oak",
    "rubber",
    "espresso",
    "iron",
    "ash",
    "hide",
)
SIDES = (-1, 1)


@family(
    "kettles100",
    "stovetop_kettles",
    "kitchen",
    "bell_kettle sailor_kettle camp_kettle fluted_kettle cone_kettle globe_kettle tea_kettle hob_kettle lantern_kettle drum_kettle",
    "arch bail handlebar bentwood ridge saddle cane loop truss bent_steel",
)
def kettle(m, i, j):
    # Foot radius, widest section, shoulder height and neck height.
    foot, r, s, h = [
        (92, 96, 56, 125),
        (83, 95, 92, 149),
        (73, 76, 106, 120),
        (82, 91, 67, 156),
        (103, 104, 24, 148),
        (66, 97, 88, 166),
        (64, 83, 75, 117),
        (86, 105, 51, 105),
        (64, 88, 102, 183),
        (90, 93, 135, 153),
    ][i]
    mat = COATS[i]
    grip = GRIPS[j]
    c = m.cylinder
    c("steel", 0, 0, 5, foot, 10)
    vessel(
        m,
        mat,
        [
            (foot - 1, 7),
            (foot + 1, 14),
            (r, s),
            (r * 0.92, s + (h - s) * 0.45),
            (55, h - 8),
            (54, h),
        ],
        gauge=2,
        base=12,
        flutes=24 if i == 3 else 0,
        relief=0.024 if i == 3 else 0,
    )
    c("chrome", 0, 0, h, 56, 5)
    m.turn(mat, 0, 0, h, [(0, 1), (54, 1), (52, 6), (26, 14), (0, 15)])
    c("chrome", 0, 0, h + 17, 9, 10)
    m.oval(grip, 0, 0, h + 26, 41, 35, 20)
    # Flared spout and dark inset at the outlet.
    lip = h + 12 if i % 2 else h - 4
    outlet = -r - (50 if i in (0, 4, 8) else 35)
    m.tube(
        mat,
        [24, 22, 16, 15],
        (-r * 0.74, 0, s * 0.78),
        (-r - 9, 0, s * 0.93),
        (outlet, 0, lip - 21),
        (outlet, 0, lip),
        sides=32,
    )
    c("chrome", outlet, 0, lip, 16, 5)
    c("screen", outlet, 0, lip + 2, 13, 2)
    if i in (1, 3, 5, 9):
        c("iron", outlet, 0, lip + 5, 18, 7)
        c("brass", outlet, 0, lip + 10, 6, 6)
    # Side-pivoted bail above the lid, or an insulated side loop.
    if j in (3, 7, 9):
        top = h - 10
        extra = [0, 0, 0, 67, 0, 0, 0, 53, 0, 83][j]
        rail(
            m,
            grip,
            10,
            (50, 0, top),
            (r + extra, 0, top + 28 * (j == 7)),
            (r + extra, 0, 25),
            (foot - 6, 0, 25),
        )
        if j == 9:
            c("rubber", r + extra, 0, (top + 25) / 2, 14, (top - 25) * 0.62)
    else:
        peak = h + [112, 102, 83, 0, 95, 92, 127, 0, 108, 0][j]
        span = [81, 98, 70, 0, 49, 86, 94, 0, 52, 0][j]
        for side in SIDES:
            x = side * 54
            c("chrome", x, 0, h - 7, 14, 24, "y")
            c("brass", x, -12, h - 7, 6, 3, "y")
            rail(
                m,
                "iron" if j % 2 else "chrome",
                5,
                (x, 0, h - 10),
                (side * span, 0, peak - 28),
                (side * 47, 0, peak),
            )
            if j == 8:
                rail(m, "brass", 4, (x, 0, h + 1), (side * 15, 0, peak))
        c(grip, 0, 0, peak, 12, 105, "x")
        if j in (1, 5, 6):
            for x in range(-42, 43, 7):
                c("brass" if j == 6 else "hide", x, 0, peak, 13, 4, "x")
        if j in (2, 5):
            c(grip, 0, 0, peak, 9, span * 2, "x")
    m.mass = round(0.045 * foot * h + 185 + 15 * j)


@family(
    "blenders100",
    "counter_blenders",
    "kitchen",
    "pulse_blender ice_crusher smoothie_blender bar_blender kitchen_blender twist_blender cafe_blender power_blender soup_blender vintage_blender",
    "square_pitcher travel_cup glass_jug ribbed_flask wide_bowl tall_jar twin_grip flip_lid measuring_jug funnel_top",
)
def blender(m, i, j):
    b = m.box
    c = m.cylinder
    mat = COATS[i]
    w, d, h = [
        (156, 167, 118),
        (188, 199, 146),
        (128, 136, 151),
        (183, 191, 127),
        (162, 204, 160),
        (138, 151, 135),
        (177, 217, 154),
        (210, 224, 161),
        (171, 187, 180),
        (154, 168, 130),
    ][i]
    for sx in SIDES:
        for sy in SIDES:
            c("rubber", sx * w * 0.31, sy * d * 0.31, 5, 12, 10)
    b("black", 0, 0, 13, w, d, 12, 6)
    b(mat, 0, 0, (h + 16) / 2, w - 4, d - 4, h - 16, 28 if i % 2 else 15)
    c("blackmetal", 0, 0, h, 62, 13)
    c("chrome", 0, 0, h + 9, 59, 12)
    y = -d / 2
    if i in (0, 4, 6, 7, 8):
        m.badge(
            "screen",
            (0, y, h * 0.72),
            (w * 0.59, 6, 25),
            [
                "PULSE",
                "ICE",
                "FRUIT",
                "BAR",
                "LOW  HIGH",
                "MIX",
                "00:45",
                "1800 W",
                "SOUP",
                "1  2  3",
            ][i],
        )
    if i in (0, 2, 4, 5, 7, 9):
        c("blackmetal", 0, y, h * 0.42, 24, 15, "y")
        c("chrome", 0, y - 11, h * 0.42, 20, 15, "y")
        b("iron", 0, y - 19, h * 0.42 + 11, 3, 3, 12)
        if i == 9:
            for side in SIDES:
                c("enamel", side * 44, y, h * 0.42, 9, 11, "y")
    else:
        n = [0, 4, 0, 2, 0, 0, 3, 0, 5][i]
        for k in range(n):
            b(
                "enamel" if k == 0 else "chrome",
                (k - (n - 1) / 2) * 29,
                y - 5,
                h * 0.41,
                21,
                24,
                18,
                4,
            )
    z = h + 14
    r, t = [
        (82, 206),
        (44, 181),
        (76, 198),
        (62, 232),
        (107, 113),
        (71, 262),
        (94, 181),
        (56, 191),
        (86, 232),
        (77, 193),
    ][j]
    power = 0.45 if j == 0 else 1
    vessel(
        m,
        "aqua_glass" if j % 3 else "glass",
        [(49, 0), (51, 19), (r - 4, t - 39), (r, t)],
        pos=(0, 0, z),
        power=power,
        gauge=4,
        flutes=14 if j == 3 else 0,
        relief=0.033 if j == 3 else 0,
    )
    c("black", 0, 0, z + 8, 54, 17)
    for k in range(1, 6):
        # Follow the straight portion of the actual jar between shoulder rings.
        q = k / 6
        radius = 51 + (r - 55) * q
        b("steel", 0, -radius, z + 19 + (t - 58) * q, 18 if k % 2 else 12, 4, 2)
    if j not in (1, 3, 7):
        for side in SIDES if j == 6 else [1]:
            rail(
                m,
                "black" if j % 2 else mat,
                9,
                (side * (r - 9), 0, z + t - 15),
                (side * (r + 48), 0, z + t - 15),
                (side * (r + 32), 0, z + 37),
                (side * 46, 0, z + 29),
            )
    z += t
    slab(m, "black", z + 5, r + 4, 14, power=power)
    c("space_gray", 0, 0, z + 14, 27, 11)
    if j == 9:
        vessel(m, "black", [(23, 0), (40, 43)], pos=(0, 0, z + 18))
    if j == 7:
        b(mat, 18, 0, z + 25, 56, 24, 14, 6)
    m.mass = 1050 + i * 116 + t * 3 + r * 6


@family(
    "pans100",
    "hob_cookware",
    "kitchen",
    "saute_pan omelet_pan flat_griddle sauce_pot braiser stock_pot milk_pan chef_wok crepe_pan stew_pot",
    "loop_pair riveted wood_handle lugged pouring helper_grip twin_bale covered brass_knobs long_reach",
)
def pan(m, i, j):
    foot, r, h = [
        (102, 124, 64),
        (79, 112, 39),
        (115, 128, 25),
        (70, 85, 91),
        (112, 137, 78),
        (97, 107, 166),
        (63, 74, 113),
        (61, 153, 94),
        (103, 121, 17),
        (86, 104, 121),
    ][i]
    c = m.cylinder
    body = COATS[i]
    grip = GRIPS[j]
    c("iron", 0, 0, 3, foot, 6)
    vessel(m, body, [(foot, 4), (foot + 5, 9), (r - 2, h * 0.78), (r, h)], gauge=3, base=8)
    m.loop("steel", 0, 0, h - 1, 2 * r - 3, 2 * r - 3, 2, n=64)
    z = h * 0.74
    pairs = (0, 3, 6, 8)
    if j not in pairs:
        length = [0, 176, 181, 0, 144, 172, 0, 159, 0, 228][j]
        rail(m, "steel", 9, (r - 13, 0, z), (r + 36, 0, z + 12), (r + length, 0, z + 14))
        c(grip, r + length * 0.59, 0, z + 14, 14, length * 0.82, "x")
        c("steel", r + length, 0, z + 14, 14, 6, "x")
        if j in (1, 9):
            m.loop(grip, r + length + 18, 0, z + 14, 38, 21, 4)
        if j == 4:
            m.plate(body, [(-r - 24, -19), (-r + 4, -22), (-r + 4, 22), (-r - 24, 19)], h - 2, 5)
    if j in pairs or j == 5:
        for side in SIDES if j != 5 else [-1]:
            length = [43, 0, 0, 34, 0, 41, 64, 0, 52][j]
            if j == 3:
                m.box("iron", side * (r + 7), 0, z, 55, 72, 13, 6)
            else:
                rise = 46 if j == 6 else 9
                rail(
                    m,
                    grip,
                    7,
                    (side * (r - 14), -38, z),
                    (side * (r + length), -38, z + rise),
                    (side * (r + length), 38, z + rise),
                    (side * (r - 14), 38, z),
                )
                if j == 8:
                    c("brass", side * (r + length), 0, z + rise, 11, 55, "y")
    if j in (7, 8):
        m.turn(
            "glass" if j == 7 else body,
            0,
            0,
            h,
            [(0, -1), (r, -1), (r, 4), (r * 0.67, 16), (18, 26), (0, 26)],
        )
        c("brass" if j == 8 else "black", 0, 0, h + 31, 13, 17)
        m.oval(grip, 0, 0, h + 44, 51, 38, 20)
    m.mass = round((foot**2 + r * h * 2) * 0.043 + 190 + 21 * j)


@family(
    "drippers100",
    "filter_stands",
    "kitchen",
    "cone_brewer v_filter ceramic_dripper flat_bed_brewer ribbed_brewer funnel_brewer immersion_brewer basket_dripper cafe_dripper wave_dripper",
    "gantry offset arch scale pillar square_base raised twin_post pedestal cantilever",
)
def dripper(m, i, j):
    c = m.cylinder
    b = m.box
    mat = COATS[i]
    base = GRIPS[j]
    h = [180, 211, 182, 178, 197, 194, 201, 187, 206, 185][j]
    if j in (1, 2, 4, 8):
        c(base, 0, 0, 9, 112, 18)
    else:
        b(base, 0, 0, 10, 222, 226, 20, 19)
    if j in (3, 6, 8):
        b("black", 0, -14, 26, 147, 169, 20, 10)
        if j == 3:
            m.badge("screen", (0, -97, 26), (61, 6, 17), "000.0 g")
        if j == 8:
            c("brass", 0, 0, 48, 64, 26)
    if j in (0, 2, 7):
        for side in SIDES:
            c("brass" if j == 2 else "steel", side * 92, 0, h / 2 + 6, 8, h)
            c(base, side * 70, 0, h, 9, 55, "x")
        if j == 2:
            rail(m, "brass", 6, (-92, 0, h), (-92, 0, h + 140), (92, 0, h + 140), (92, 0, h))
        if j == 7:
            for side in SIDES:
                c("blackmetal", side * 92, 0, 53, 12, 85)
    else:
        y = 87
        x = 66 if j == 1 else 0
        if j in (4, 5, 9):
            b(base, 0, y, h / 2 + 6, 72 if j == 4 else 31, 32, h)
        else:
            c("blackmetal", x, y, h / 2 + 6, 11, h)
        rail(m, "steel", 9, (x, y, h), (0, 46, h))
        if j in (6, 9):
            rail(m, "brass", 5, (0, y, h - 77), (0, 48, h))
    m.ring("brass" if j % 2 else "steel", 0, 0, h, 57, 10, 32)
    r, t = [
        (74, 84),
        (65, 102),
        (69, 89),
        (72, 54),
        (71, 97),
        (82, 88),
        (57, 128),
        (84, 70),
        (64, 82),
        (76, 77),
    ][i]
    c("iron", 0, 0, h - 7, 17, 33)
    c(mat, 0, 0, h + 8, 47, 8)
    vessel(
        m,
        mat,
        [(24 if i in (0, 1, 5) else 43, 0), (r - 4, t - 10), (r, t)],
        pos=(0, 0, h + 10),
        gauge=4,
        flutes=18 if i in (4, 9) else 0,
        relief=0.037 if i in (4, 9) else 0,
    )
    if i in (2, 3, 6, 8):
        rail(
            m,
            mat,
            5,
            (0, -r + 10, h + t),
            (0, -r - 33, h + t + 4),
            (0, -r - 27, h + 33),
            (0, -38, h + 31),
        )
    m.mass = 590 + 35 * i + 47 * j
