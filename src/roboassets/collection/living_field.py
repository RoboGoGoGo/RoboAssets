"""Workshop and garden equipment, rolling storage, and climbing furniture."""

from .housewares import rail, vessel
from .living import family
from .parts import orbit

SIDES = (-1, 1)
COATS = (
    "cc472d",
    "285e71",
    "dcc13a",
    "408074",
    "364149",
    "a3483f",
    "7b9862",
    "4479a4",
    "ce7731",
    "563f58",
)


@family(
    "drills100",
    "power_drivers",
    "tools",
    "cordless_driver impact_driver hammer_drill mini_driver impact_wrench combi_drill rotary_driver brushless_drill pistol_driver torque_driver",
    "hex_bit cross_tip auger socket spade_bit hole_saw countersink extension wire_wheel sanding_pad",
)
def driver(m, i, j):
    c = m.cylinder
    b = m.box
    mat = COATS[i]
    h, r, barrel = [
        (184, 35, 141),
        (192, 41, 106),
        (218, 44, 184),
        (146, 30, 101),
        (207, 48, 132),
        (223, 42, 171),
        (162, 33, 127),
        (199, 38, 137),
        (179, 32, 118),
        (197, 39, 156),
    ][i]
    b("rubber", 0, -13, 9, 78, 118, 18, 6)
    b("black", 0, -13, 28, 81, 122, 33, 9)
    b(mat, 0, -10, 44, 74, 109, 11, 4)
    b("iron", 0, -12, 53, 61, 79, 16, 5)
    b(mat, 0, -67, 28, 39, 22, 19, 6)
    for s in SIDES:
        for k in range(4):
            b("iron", s * 40, -26 + 9 * k, 24, 3, 5, 15)
    m.badge("black", (0, -73, 17), (45, 4, 12), f"{12 if r < 36 else 18} V")
    rail(m, mat, 24, (0, -7, 53), (0, 15, h - r - 8), (0, 15, h))
    m.grasp(rail(m, "rubber", 21, (0, -8, 59), (0, 2, h - r - 12)))
    b("black", 0, -10, h - r - 5, 35, 37, 29, 8)
    b("black", 0, 14, h - r + 9, 42, 44, 38, 9)
    c(mat, 0, 0, h, r, barrel, "y")
    c("rubber", 0, barrel / 2, h, r + 1, 16, "y")
    c("iron", 0, -barrel / 2, h, r + 2, 24, "y")
    m.badge(
        "blackmetal",
        (0, -barrel / 2 - 11, h),
        (42, 6, 15),
        ["DRV", "IMPACT", "HAMMER", "12 V", "MAX", "COMBI", "ROTARY", "BL", "DC", "TORQUE"][i],
    )
    for side in SIDES:
        for k in range(3 + i % 4):
            b("black", side * (r - 1), barrel / 2 - 16 - k * 8, h + 4, 5, 4, r * 0.56)
        c("steel", side * r, 8, h - 9, 4, 6, "x")
    if i in (2, 5):
        c("rubber", 62, -barrel * 0.34, h, 15, 96, "x")
        c("iron", 108, -barrel * 0.34, h, 19, 11, "x")
    if i in (0, 3, 6, 8, 9):
        c("iron", 0, -barrel / 2 - 17, h, r * 0.8, 21, "y")
        for x, z in orbit(12, r * 0.78):
            c("black", x, -barrel / 2 - 19, h + z, 3, 15, "y", 12)
    y = -barrel / 2 - 17
    c("chrome", 0, y, h, 20, 27, "y")
    c("blackmetal", 0, y - 16, h, 17, 19, "y", 12)
    c("steel", 0, y - 28, h, 11, 12, "y")
    length = [43, 53, 94, 36, 105, 30, 43, 143, 40, 61][j]
    c("steel", 0, y - 31 - length / 2, h, 5, length + 2, "y", 6)
    end = y - 31 - length
    if j in (0, 7):
        c("iron", 0, end, h, 7, 17, "y", 6)
    elif j == 1:
        b("iron", 0, end - 3, h, 8, 13, 2)
        b("iron", 0, end - 3, h, 2, 13, 8)
    elif j == 2:
        for k in range(7):
            c("iron", 0, end + 10 * k, h, 9, 5, "y", 12)
        m.turn("steel", 0, end, h, [(0, -16), (5, 0), (5, 3), (0, 3)], "y")
    elif j in (3, 5):
        rad = 15 if j == 3 else 34
        c("iron", 0, end, h, rad, 7, "y")
        m.ring("steel", 0, end - 13, h, rad, 29, rad - 4, "y", 6 if j == 3 else 36)
        if j == 5:
            c("blackmetal", 0, end - 15, h, 4, 43, "y")
    elif j == 4:
        m.plate(
            "steel",
            [
                (-16, end + 2),
                (-15, end - 27),
                (-4, end - 27),
                (0, end - 40),
                (4, end - 27),
                (15, end - 27),
                (16, end + 2),
            ],
            h,
            4,
        )
    elif j == 6:
        m.turn("iron", 0, end, h, [(0, -9), (14, 6), (14, 12), (0, 12)], "y")
    else:
        c("iron", 0, end, h, 34, 9, "y")
        c("cork" if j == 9 else "steel", 0, end - 6, h, 41, 9 if j == 9 else 17, "y")
        if j == 8:
            for x, z in orbit(24, 42):
                c("space_gray", x, end - 8, h + z, 4, 18, "y", 8)
    m.mass = round(320 + h * r * 0.127 + length + 17 * j)


@family(
    "watering100",
    "garden_watering_cans",
    "household",
    "orchard_can window_can patio_can nursery_can florist_can bonsai_can seedling_can allotment_can conservatory_can herb_can",
    "rose straight long_neck diffuser swan_neck angled copper_tip broad_spray reach upturned",
)
def watering(m, i, j):
    mat = [
        "moss",
        "celadon",
        "55a4a6",
        "d5b649",
        "copper",
        "23544b",
        "mint",
        "steel",
        "azure",
        "c86843",
    ][i]
    r, h = [
        (125, 231),
        (81, 153),
        (110, 167),
        (143, 215),
        (91, 203),
        (75, 102),
        (94, 134),
        (132, 271),
        (105, 225),
        (84, 141),
    ][i]
    base = r * (0.75 if i % 2 else 0.92)
    c = m.cylinder
    vessel(
        m,
        mat,
        [(base, 0), (base + 4, 10), (r, h * 0.67), (r * 0.91, h - 12), (r * 0.93, h)],
        gauge=4,
        base=7,
        flutes=12 if i in (3, 8) else 0,
        relief=0.023 if i in (3, 8) else 0,
    )
    m.loop("steel" if i % 2 else mat, 0, 0, h - 3, 1.83 * r, 1.83 * r, 4)
    if i in (0, 2, 3, 7, 8):
        rail(
            m,
            mat,
            11,
            (0, -r * 0.83, h - 24),
            (0, -r * 1.25, h + 97),
            (0, r * 1.25, h + 97),
            (0, r * 0.83, h - 24),
        )
        c("walnut" if i in (0, 7) else "rubber", 0, 0, h + 97, 14, r * 1.2, "y")
    if i in (1, 5, 9):
        rail(
            m,
            mat,
            9,
            (r * 0.73, 0, h * 0.26),
            (r + 91, 0, h * 0.31),
            (r + 81, 0, h + 15),
            (r * 0.76, 0, h * 0.89),
        )
    else:
        rail(
            m,
            mat,
            10,
            (base - 6, 0, 18),
            (r + 67, 0, 31),
            (r + 65, 0, h - 9),
            (r * 0.84, 0, h - 25),
        )
    if i in (4, 5, 8):
        c(mat, 0, 0, h - 3, r * 0.921, 6)
        c("brass", 0, 0, h + 4, 19, 12)
    if i == 9:
        # A raised filler neck keeps the small herb can from spilling.
        c(mat, 0, 0, h - 4, r * 0.92, 6)
        m.ring("brass", 0, 0, h + 11, 38, 28, 34)
        c("smoke", 0, 0, h, 34, 3)
    if i in (0, 7):
        for k in (0.23, 0.66):
            m.loop("steel", 0, 0, k * h, r * 1.98, r * 1.98, 6)
    # The outlet ends with a horizontal run, keeping the diffuser perpendicular.
    length = [170, 142, 264, 175, 198, 152, 208, 165, 318, 135][j]
    end = -r - length
    peak = h + [17, -8, 23, 33, 62, 31, 5, -3, 45, 67][j]
    path = [(-base * 0.88, 0, h * 0.22), (-r - 39, 0, h * 0.32)]
    if j in (4, 6, 8):
        path.append((end + 91, 0, peak - 17))
    if j in (5, 9):
        path.append((end + 36, 0, peak * 0.49))
    path.extend([(end + 17, 0, peak), (end, 0, peak)])
    tip = 9 if j in (2, 4, 6, 8) else 15
    m.tube(mat, [19, 17] + [tip] * (len(path) - 2), *path, sides=24)
    c("brass" if j == 6 else mat, end, 0, peak, tip + 2, 12, "x")
    c("screen", end - 6, 0, peak, tip - 2, 2, "x")
    if j in (0, 3, 7):
        radius = [34, 0, 0, 26, 0, 0, 0, 47][j]
        m.turn(
            "black" if j == 3 else "brass",
            end,
            0,
            peak,
            [(0, -36), (radius, -36), (radius, -29), (15, -5), (0, -5)],
            "x",
        )
        for x, z in orbit(12, radius * 0.71):
            c("iron", end - 36, x, peak + z, 2, 2, "x", 12)
    m.mass = round(r * h * 0.018 + 124 + length * 0.41)


def caster(m, x, y, r):
    c = m.cylinder
    c("rubber", x, y, r, r, 24, "x")
    for s in SIDES:
        c("steel", x + s * 12, y, r, r * 0.61, 6, "x")
        c("iron", x + s * 17, y, r, 8, 7, "x")
        m.box("iron", x + s * 16, y, 1.53 * r, 6, 22, r * 1.34, 2)
    m.box("steel", x, y, 2.16 * r, 42, 37, 9)
    c("blackmetal", x, y, 2.3 * r, 15, 15)


@family(
    "carts100",
    "utility_carts",
    "furniture",
    "tea_trolley lab_cart shop_cart produce_cart art_cart prep_cart salon_cart book_cart laundry_cart garden_cart",
    "end_rail rails tray_top divided deep_bin slatted high_handle caddy pull_bar basket_top",
)
def cart(m, i, j):
    w, d, h, n = [
        (720, 390, 720, 2),
        (583, 437, 839, 3),
        (781, 481, 767, 2),
        (575, 463, 834, 4),
        (484, 347, 796, 3),
        (793, 510, 811, 2),
        (490, 452, 892, 4),
        (809, 398, 907, 3),
        (629, 446, 767, 2),
        (823, 497, 725, 2),
    ][i]
    body = [
        "white_oak",
        "steel",
        "a93931",
        "pine_board",
        "637872",
        "acacia",
        "white",
        "black_walnut",
        "flax",
        "466754",
    ][i]
    post = "chrome" if i % 2 else "blackmetal"
    b = m.box
    r = 41 if i in (2, 5, 7, 9) else 29
    xx = w / 2 - 25
    yy = d / 2 - 25
    foot = 2.3 * r + 14
    for sx in SIDES:
        for sy in SIDES:
            x, y = sx * xx, sy * yy
            caster(m, x, y, r)
            m.cylinder(post, x, y, (h + foot) / 2, 13, h - foot + 5)
    for k in range(n):
        z = foot + (h - foot) * k / (n - 1)
        b(body, 0, 0, z, w, d, 20, 7)
        if k < n - 1:
            ht = [25, 45, 55, 98, 83, 43, 57, 94, 192, 104][i]
            b(body, 0, d / 2 - 8, z + ht / 2, w, 16, ht + 3)
            for s in SIDES:
                b(body, s * (w / 2 - 7), 0, z + ht / 2, 14, d, ht + 4)
            if i in (3, 4, 6, 8, 9):
                b(body, 0, -d / 2 + 8, z + ht * 0.29, w, 17, ht * 0.58)
            if i in (3, 7):
                b(body, 0, 0, z + ht / 2, 14, d, ht)
    if i == 2:
        # Shop trolley with an underslung tool drawer and a recessed pull.
        b(body, 0, 0, h - 73, w - 112, d - 46, 132, 5)
        b("iron", 0, -d / 2 + 20, h - 73, w - 146, 10, 97)
        b("steel", 0, -d / 2 + 11, h - 54, 246, 21, 21, 5)
    if j in (0, 1, 6, 8):
        for s in SIDES if j == 1 else [1]:
            dz = [88, 79, 0, 0, 0, 0, 228, 0, 49][j]
            dx = 111 if j == 8 else 34
            rail(
                m,
                post,
                14,
                (s * xx, -yy, h),
                (s * (xx + dx), -yy, h + dz),
                (s * (xx + dx), yy, h + dz),
                (s * xx, yy, h),
            )
            m.cylinder("rubber", s * (xx + dx), 0, h + dz, 17, yy, "y")
    if j in (2, 3, 4, 5, 7, 9):
        height = [0, 0, 62, 119, 238, 147, 197, 131, 0, 235][j]
        for s in SIDES:
            b(body, s * (w / 2 - 8), 0, h + height / 2, 16, d, height + 8)
            if j in (5, 9):
                for k in range(3):
                    b(post, 0, s * (d / 2 - 9), h + (k + 1) * height / 3, w, 13, 21)
                if j == 9:
                    for k in range(-4, 5):
                        m.cylinder(post, k * w * 0.098, s * (d / 2 - 9), h + height / 2, 6, height)
            else:
                b(body, 0, s * (d / 2 - 9), h + height / 2, w, 18, height)
        if j in (3, 7):
            for k in (-1, 1):
                b(body, k * w / 6, 0, h + height / 2, 15, d, height)
            if j == 7:
                b(body, 0, 0, h + height * 0.84, w, 19, height * 1.63)
                b(post, 0, 0, h + height * 1.67, 210, 37, 26)
    m.mass = round(w * d * 0.012 * n + 2800 + 170 * j)


@family(
    "cats100",
    "climbing_trees",
    "household",
    "kitten_tree lounge_tree scratch_tower cat_perch feline_loft cubby_tree condo_tree play_tree nap_tower lookout_tree",
    "basket bowl canopy two_level tunnel side_perch cradle platform hammock penthouse",
)
def cat_tree(m, i, j):
    b = m.box
    c = m.cylinder
    fur = [
        "flax",
        "plum",
        "denim",
        "cotton",
        "sage",
        "navy",
        "fabric",
        "red_fabric",
        "hide",
        "canvas",
    ][i]
    z = [340, 533, 705, 496, 870, 452, 942, 672, 813, 1030][i]
    w = 425 + 24 * i
    b(fur, 0, 0, 19, w, 435, 38, 17)
    for x in [-w * 0.28, w * 0.28] if i in (2, 4, 6, 7, 8, 9) else [0]:
        c("reed", x, 0, z / 2 + 18, 49, z - 31)
        for level in [56, z - 18]:
            c(fur, x, 0, level, 55, 39)
        for k in range(1, 6):
            c("oak", x, 0, 76 + 12 * k, 50, 6)
    if i in (1, 4, 6, 9):
        b(fur, 0, 0, 55, 319, 303, 39, 16)
        b(fur, 0, 142, 172, 323, 28, 260, 10)
        for s in SIDES:
            b(fur, s * 149, 0, 171, 27, 300, 257, 11)
        b(fur, 0, 0, 309, 331, 314, 39, 15)
    if i in (3, 5, 7, 8, 9):
        for k in range(2 if i in (7, 9) else 1):
            x = (-1) ** k * (w * 0.31)
            b(fur, x, -43, z * (0.43 + 0.24 * k), w * 0.79, 266, 38, 16)
    b(fur, 0, 0, z, w, 355, 46, 19)
    if j in (0, 1, 6):
        vessel(
            m,
            fur,
            [
                (129, 0),
                (158 if j == 1 else 141, 45),
                (187 if j == 1 else 157, 143 if j == 0 else 83),
            ],
            pos=(0, 0, z + 18),
            gauge=18,
            base=25,
            aspect=0.83 if j == 6 else 1,
        )
        if j == 6:
            m.oval("flax", 0, 0, z + 51, 252, 178, 74)
    elif j in (2, 3, 5, 9):
        for s in SIDES:
            x = s * 147
            c("reed", x, 79, z + 143, 23, 258)
            if j == 2:
                c("reed", x, -89, z + 143, 23, 258)
            if j == 9:
                b(fur, x, 0, z + 135, 23, 295, 252)
        b(fur, 0, 0, z + 271, 355, 303, 33, 13)
        if j == 9:
            b(fur, 0, 138, z + 134, 298, 23, 248)
        if j == 5:
            b(fur, 191, 58, z + 159, 270, 201, 30, 12)
    elif j == 4:
        m.ring(fur, 0, 0, z + 151, 135, 297, 107, "y")
    elif j == 8:
        for x in [-171, 171]:
            c("reed", x, 0, z + 133, 26, 257)
        rail(m, fur, 51, (-172, 0, z + 224), (0, 0, z + 82), (172, 0, z + 224))
    else:
        c("reed", 0, 0, z + 109, 46, 185)
        c(fur, 0, 0, z + 202, 171, 44)
    c("reed", w * 0.31, -135, z - 98, 3, 181)
    m.oval("sage", w * 0.31, -135, z - 196, 78, 78, 74)
    m.mass = round(3430 + z * 5.2 + w * 4 + 152 * j)
