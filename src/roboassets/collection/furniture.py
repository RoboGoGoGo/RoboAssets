"""Rigid furniture assemblies. Positions describe one resting configuration."""

from .parts import orbit


def build(m, key):
    steel, k, w, f = "steel", "blackmetal", "white", "fabric"

    def legs(width, depth, h, r, mat, taper=0):
        for a in (-1, 1):
            for d in (-1, 1):
                m.tube(
                    mat,
                    [r, r * 1.1],
                    (a * (width / 2 + taper), d * (depth / 2 + taper), 0),
                    (a * width / 2, d * depth / 2, h),
                )

    def cushion(mat, x, y, z, W, D, H):
        return m.add(
            mat,
            (x, y, z),
            (W, D, H),
            "cushion",
            (W, D, H).index(min(W, D, H)),
            0.013 * x + 0.017 * z,
        )

    if key == "mesh_office_chair":
        m.mass = 19900
        for x, y in orbit(5, 310):
            m.tube(k, 22, (0, 0, 129), (x * 0.7, y * 0.7, 95), (x, y, 68))
            m.cylinder("rubber", x, y, 34, 34, 46, "x")
        m.cylinder(k, 0, 0, 260, 35, 298)
        m.cylinder(steel, 0, 0, 360, 24, 171)
        cushion(f, 0, 0, 473, 510, 482, 90)
        m.box("mesh", 0, 221, 840, 443, 54, 707, 25)
        for x in (-221, 221):
            m.tube(k, 17, (x, 180, 470), (x, 233, 850), (x, 256, 1164))
            m.tube(k, 15, (x, 0, 426), (x * 1.18, 0, 488), (x * 1.18, 0, 666))
            m.box(k, x * 1.18, 0, 675, 61, 271, 35, 14)
        cushion(f, 0, 178, 1144, 416, 112, 181)
        m.box(k, 0, 185, 698, 390, 42, 81)
    elif key in ("folding_chair", "rocking_chair", "bar_stool", "upholstered_chair"):
        high = key == "bar_stool"
        rocker = key == "rocking_chair"
        dining = key == "upholstered_chair"
        h = 740 if high else 426
        m.mass = 7500 if rocker or dining else 4100
        mat = "maple" if rocker else w if dining else k
        for a in (-1, 1):
            x = 224 * a
            if rocker:
                m.tube(mat, 24, (x, -415, 54), (x, -267, 18), (x, 0, 0), (x, 266, 18), (x, 484, 83))
                m.tube(
                    mat,
                    23,
                    (x, 264, 21),
                    (x, -131, 110),
                    (x, -217, 487),
                    (x, -199, 613),
                    (x, 192, 613),
                    (x, 260, 503),
                )
            elif dining or high:
                m.box(mat, x, -186, h / 2, 36, 36, h)
                m.box(mat, x, 189, (h + 342) / 2, 36, 36, h + 342)
            else:
                m.tube(mat, 14, (x, -204, 0), (x, 164, h), (x, 201, 800))
                m.tube(mat, 14, (x, 202, 0), (x, -152, h))
                m.cylinder("chrome", x, 0, 228, 15, 43, "x")
        cloth = "canvas" if dining or rocker else "black"
        cushion(cloth, 0, 0, h, 485, 470, 95 if rocker or dining else 38)
        cushion(
            cloth,
            0,
            210,
            h + 232,
            474,
            86 if dining or rocker else 42,
            439 if dining or rocker else 178,
        )
        if rocker:
            cushion("canvas", 0, 210, 921, 473, 129, 173)
            m.box("maple", 0, 0, h - 57, 459, 72, 46)
        if high:
            for y in (-185, 185):
                m.cylinder(k, 0, y, 258, 14, 463, "x")
        if dining:
            for x in (-116, 0, 116):
                m.oval(f, x, 165, 680, 19, 10, 19)
    elif key == "glass_coffee_table":
        m.mass = 13900
        m.cylinder("glass", 0, 0, 455, 370, 11, sides=128)
        for x, y in orbit(4, 365):
            m.cylinder("rubber", x, y, 448.5, 6, 3)
        m.ring(k, 0, 0, 443, 378, 10, 355, sides=128)
        m.cylinder("walnut", 0, 0, 88, 358, 16)
        m.ring(k, 0, 0, 90, 378, 21, 356, sides=128)
        for x, y in orbit(4, 367):
            m.box(k, x, y, 224, 20, 20, 448)
    elif key in ("round_dining_table", "marble_side_table"):
        small = key == "marble_side_table"
        r, h, m.mass = (210, 455, 7400) if small else (516, 743, 26300)
        mat = "walnut" if small else w
        m.cylinder("stone" if small else w, 0, 0, h, r, 31)
        m.turn(
            mat,
            0,
            0,
            0,
            [
                (0, 0),
                (0.65 * r, 0),
                (0.67 * r, 14),
                (0.56 * r, 26),
                (0.33 * r, 61),
                (0.14 * r, h * 0.25),
                (0.10 * r, h * 0.51),
                (0.13 * r, h * 0.82),
                (0.32 * r, h - 31),
                (0.39 * r, h - 14),
                (0, h - 14),
            ],
        )
        if small:
            for z, rad in ((25, 123), (40, 103), (57, 79)):
                m.cylinder("gold", 0, 0, z, rad, 6)
    elif key == "standing_desk":
        m.mass = 27500
        m.box(w, 0, 0, 932, 1180, 600, 28, 10)
        for x in (-440, 440):
            m.box(w, x, 0, 27, 88, 562, 43, 12)
            m.box(w, x, 0, 336, 77, 92, 620)
            m.box(steel, x, 0, 738, 61, 76, 360)
            m.box(w, x, 0, 900, 89, 497, 37)
        m.box(w, 0, 0, 844, 861, 62, 48)
        m.box(k, 381, -272, 905, 113, 64, 28)
        for x in (356, 409):
            m.cylinder(steel, x, -304, 903, 8, 4, "y")
    elif key == "folding_table":
        m.mass = 7700
        m.cylinder(w, 0, 0, 719, 300, 23)
        for x in (-147, 147):
            for a in (-1, 1):
                m.tube(w, 13, (x, a * 240, 8), (x, -a * 214, 708))
            m.cylinder(steel, x, 0, 373, 18, 44, "x")
        for y in (-239, 239):
            m.cylinder(w, 0, y, 12, 13, 308, "x")
    elif key in ("leather_sofa", "fabric_loveseat", "recliner", "chaise_longue"):
        W, D, n, mat, m.mass = {
            "leather_sofa": (2050, 900, 3, "leather", 59000),
            "fabric_loveseat": (1200, 763, 2, f, 24600),
            "recliner": (892, 965, 1, "canvas", 32100),
            "chaise_longue": (914, 1490, 1, "canvas", 29200),
        }[key]
        if key == "recliner":
            m.cylinder(k, 0, 0, 45, 311, 76)
            m.box("iron", 0, 0, 146, 442, 500, 133)
        else:
            legs(W - 182, D - 162, 199, 28, k, 34)
        cushion(mat, 0, 0, 254, W, D, 223)
        arm = 0 if key == "chaise_longue" else 119
        span = (W - 2 * arm) / n
        for i in range(n):
            x = (i + 0.5 - n / 2) * span
            cushion(mat, x, -69, 409, span - 7, D - 156, 165)
            cushion(mat, x, D / 2 - 103, 638, span - 3, 212, 532)
            if mat == "leather":
                for a in (-1, 1):
                    m.oval("walnut", x + a * 138, D / 2 - 210, 700, 27, 9, 27)
        if arm:
            for a in (-1, 1):
                cushion(mat, a * (W - arm) / 2, 12, 453, arm, D - 23, 387)
        if key == "recliner":
            cushion(mat, 0, 334, 921, 710, 249, 247)
            cushion(mat, 0, -476, 278, 668, 104, 270)
        if key == "chaise_longue":
            cushion(f, -146, 337, 597, 461, 193, 256)
    elif key == "beanbag_chair":
        m.mass = 4200
        m.oval("navy", 0, 0, 195, 779, 837, 394, 6, 0.039)
        m.oval("navy", 0, 261, 407, 722, 443, 598, 5, 0.044)
        for x in (-281, 281):
            m.oval("navy", x, -76, 335, 266, 573, 285)
        m.loop(k, 0, 0, 185, 770, 833, 6)
    elif key in (
        "bookshelf",
        "filing_cabinet",
        "wardrobe",
        "drawer_chest",
        "shoe_cabinet",
        "vanity_table",
    ):
        W, D, H, n, m.mass = {
            "bookshelf": (800, 280, 1060, 3, 21000),
            "filing_cabinet": (510, 450, 1200, 4, 42200),
            "wardrobe": (780, 500, 1900, 2, 69000),
            "drawer_chest": (780, 460, 950, 3, 37000),
            "shoe_cabinet": (490, 280, 930, 2, 17000),
            "vanity_table": (1000, 480, 780, 1, 28000),
        }[key]
        vanity = key == "vanity_table"
        mat = steel if key == "filing_cabinet" else w
        base = H - 147 if vanity else 64
        for a in (-1, 1):
            m.box(mat, a * (W - 22) / 2, 0, H / 2, 22, D, H - 20, 2)
        for z in (base, H - 12):
            m.box(mat, 0, 0, z, W, D, 22, 2)
        m.box(mat, 0, D / 2 - 8, (H + base) / 2, W, 14, H - base)
        if key == "bookshelf":
            for j in (1, 2):
                m.box(w, 0, 0, base + j * (H - base) / n, W - 42, D - 8, 18)
        elif key == "wardrobe":
            for a in (-1, 1):
                m.box(w, a * (W - 37) / 4, -D / 2, (H + base) / 2, W / 2 - 23, 24, H - base - 34)
                m.box(k, a * 38, -D / 2 - 21, 944, 13, 29, 318)
        else:
            step = (H - 31 - base) / n
            for j in range(n):
                z = base + 10 + step * (j + 0.5)
                m.box(mat, 0, -D / 2, z, W - 39, 24, step - 5, 2)
                m.box("blackmetal", 0, -D / 2 - 19, z + step * 0.25, W * 0.32, 29, 19)
                if key == "filing_cabinet":
                    m.box(steel, 0, -D / 2 - 14, z, 110, 5, 46)
                    m.box("canvas", 0, -D / 2 - 17, z, 96, 2, 35)
    elif key == "bunk_bed":
        m.mass = 61700
        for x in (-950, 950):
            for y in (-480, 480):
                m.box("maple", x, y, 790, 82, 72, 1580)
        for h in (260, 1220):
            for y in (-480, 480):
                m.box("maple", 0, y, h, 1920, 46, 154)
            for x in (-950, 950):
                for z in (h, h + 184, h + 310):
                    m.box("maple", x, 0, z, 41, 950, 87)
            for j in range(12):
                m.box("wood", j * 149 - 820, 0, h + 14, 108, 931, 32)
        for z in (1420, 1530):
            m.box("maple", -187, -480, z, 1519, 38, 71)
            m.box("maple", 0, 480, z, 1890, 38, 71)
        for x in (556, 899):
            m.box("maple", x, -539, 790, 52, 49, 1580)
        for z in range(170, 1300, 254):
            m.box("maple", 730, -539, z, 342, 60, 42)
    elif key == "upholstered_bed":
        m.mass = 41400
        legs(1400, 1850, 205, 39, k)
        cushion(f, 0, 980, 542, 1620, 114, 956)
        cushion(f, 0, 0, 247, 1618, 2041, 244)
        cushion("canvas", 0, -50, 426, 1510, 1910, 199)
        for x in (-494, 0, 494):
            m.box("mesh", x, 922, 760, 5, 5, 433)
    elif key == "kitchen_trolley":
        m.mass = 7150
        for z in (122, 427, 725):
            m.box(w, 0, 0, z, 337, 441, 18, 8)
            for a in (-1, 1):
                m.box(w, 162 * a, 0, z + 38, 12, 429, 76)
                m.box(w, 0, 213 * a, z + 38, 318, 13, 76)
        for a in (-1, 1):
            m.tube(
                w,
                13,
                (a * 154, -178, 60),
                (a * 154, -178, 760),
                (a * 154, 178, 760),
                (a * 154, 178, 60),
            )
            for y in (-178, 178):
                m.cylinder(k, a * 154, y, 35, 35, 24, "x")
    elif key == "coat_rack":
        m.mass = 4920
        m.cylinder(k, 0, 0, 904, 18, 1808)
        for x, y in orbit(4, 265):
            m.tube(k, 13, (0, 0, 106), (x, y, 14))
            m.tube(k, 10, (0, 0, 1546), (x * 0.53, y * 0.53, 1665), (x * 0.65, y * 0.65, 1798))
            m.oval("oak", x * 0.65, y * 0.65, 1798, 46, 46, 48)
            m.tube(k, 11, (0, 0, 1111), (x * 0.45, y * 0.45, 1202))
