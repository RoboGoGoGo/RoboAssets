"""Dining chairs, stools and lounge seating with individual frames and covers."""

from math import cos, pi, sin

from .housewares import board, corners, rail, rim, slab
from .parts import orbit


def build(m, key):
    k, w, pine, ash = "powder", "white", "pine", "ash"

    def soft(mat, x, y, z, width, depth, height):
        dims = (width, depth, height)
        m.add(mat, (x, y, z), dims, "cushion", dims.index(min(dims)), x * 0.04 + z * 0.02)

    def legs(mat, w, d, h, b, splay=0):
        for x, y in corners(w, d):
            if splay:
                rail(m, mat, b / 2, (x * (1 + splay), y * (1 + splay), 0), (x, y, h))
            else:
                board(m, mat, x, y, h / 2, b, b, h, 4)

    def rung(mat, z, x, y):
        for a in (-1, 1):
            board(m, mat, x * a, 0, z, 21, 2 * y, 42)
            board(m, mat, 0, y * a, z, 2 * x, 20, 42)

    if key in ("skogsta_spindle_chair", "skogsta_counter_stool"):
        bar = key == "skogsta_counter_stool"
        h, H, W = (619, 911, 410) if bar else (460, 940, 460)
        for i in range(7):
            board(
                m,
                "wood" if i % 3 else "oak",
                (i - 3) * W / 7,
                0,
                h - 14,
                W / 7 - 2,
                380 - 9 * i * (i - 6) - 12 * (i - 3) ** 2,
                28,
                8,
            )
        for y in (-109, 109):
            board(m, "wood", 0, y, h - 36, W - 40, 39, 20)
        legs("wood", 284, 304, h - 24, 35, 0.23)
        for y in (-165, 165):
            rail(m, "wood", 13, (-160, y, h * 0.34), (160, y, h * 0.34))
        rail(m, "wood", 12, (0, -165, h * 0.34), (0, 165, h * 0.34))
        points = []
        for i in range(9):
            a = i * pi / 8
            x = (W / 2 - 20) * cos(a)
            z = h + 58 + (H - h - 73) * sin(a) ** 0.56
            y = 171 + 72 * sin(a)
            rail(m, "wood", 10, (x * 0.89, 152 + 32 * sin(a), h - 22), (x, y, z))
            points.append((x, y, z))
        rail(m, "wood", 16, *points)
    elif key in (
        "pinntorp_pine_chair",
        "nasinge_slat_chair",
        "hagernas_pine_chair",
        "stockholm_cane_chair",
        "stockholm_armchair",
    ):
        mat, h, H, W, D = {
            "pinntorp_pine_chair": (w, 451, 899, 419, 440),
            "nasinge_slat_chair": ("espresso", 479, 899, 429, 457),
            "hagernas_pine_chair": (k, 451, 870, 403, 401),
            "stockholm_cane_chair": (ash, 470, 800, 470, 446),
            "stockholm_armchair": ("espresso", 479, 759, 524, 462),
        }[key]
        legs(mat, W - 54, D - 57, h - 24, 33)
        rung(mat, h - 57, (W - 54) / 2, (D - 57) / 2)
        if key in ("nasinge_slat_chair", "stockholm_armchair"):
            soft("flax", 0, -11, h - 19, W, D, 50)
        else:
            board(m, mat, 0, -9, h - 14, W, D, 29, 7)
        y = D / 2 - 26
        for a in (-1, 1):
            board(m, mat, a * (W - 54) / 2, y, (H + h - 45) / 2, 33, 37, H - h + 45, 4)
            if key == "stockholm_armchair":
                rail(
                    m,
                    mat,
                    19,
                    (a * (W / 2 - 27), -181, h),
                    (a * 272, -180, 664),
                    (a * 265, y, 734),
                    (a * 222, y, 734),
                )
        board(m, mat, 0, y, H - 33, W - 54, 28, 63, 6)
        if key == "stockholm_cane_chair":
            board(m, mat, 0, y, H - 205, W - 54, 25, 28)
            for i in range(-20, 21):
                rail(m, "reed", 3, (i * 9, y, H - 207), (i * 9, y, H - 55))
            for i in range(15):
                rail(m, "reed", 2.6, (-192, y - 3, H - 191 + i * 9), (192, y - 3, H - 191 + i * 9))
        elif key in ("pinntorp_pine_chair", "nasinge_slat_chair"):
            board(m, mat, 0, y, h + 95, W - 54, 24, 49, 3)
            count = 3 if key == "pinntorp_pine_chair" else 6
            for i in range(count):
                board(
                    m,
                    mat,
                    (i - (count - 1) / 2) * 280 / count,
                    y,
                    (h + H) / 2 + 20,
                    23,
                    19,
                    H - h - 130,
                    5,
                )
        elif key == "hagernas_pine_chair":
            rung(mat, 175, (W - 54) / 2, (D - 57) / 2)
            board(m, mat, 0, y, 691, W - 55, 31, 72)
    elif key in ("vihals_chair", "bergmund_dining_chair", "krylbo_wrap_chair", "groton_chair"):
        H, h, width, cloth, frame = {
            "vihals_chair": (810, 479, 459, "sage", "436150"),
            "bergmund_dining_chair": (949, 511, 507, "fabric", ash),
            "krylbo_wrap_chair": (749, 489, 516, "flax", "aa9587"),
            "groton_chair": (800, 460, 440, "flax", k),
        }[key]
        legs(
            frame,
            width - 92,
            348,
            h - 26,
            37 if key == "bergmund_dining_chair" else 20,
            0.2 if key != "bergmund_dining_chair" else 0,
        )
        soft(
            cloth,
            0,
            0,
            h - 24,
            width,
            454,
            70 if key in ("bergmund_dining_chair", "krylbo_wrap_chair") else 46,
        )
        for a in (-1, 1):
            rail(m, frame, 11, (a * 166, 154, h - 46), (a * 166, 226, h), (a * 166, 255, H - 36))
        if key == "krylbo_wrap_chair":
            for a in (-1, 1):
                soft(cloth, a * 230, 146, h + 92, 78, 201, 232)
        bottom = {
            "vihals_chair": 567,
            "bergmund_dining_chair": 467,
            "krylbo_wrap_chair": 472,
            "groton_chair": 649,
        }[key]
        if key == "groton_chair":
            board(m, "walnut", 0, 249, 727, 425, 35, 148, 10)
        else:
            soft(
                cloth,
                0,
                238,
                (bottom + H) / 2,
                width - 32,
                92 if key != "vihals_chair" else 45,
                H - bottom,
            )
    elif key in (
        "domsten_tubular_stool",
        "gultarp_padded_stool",
        "hagernas_stool",
        "ibbarbo_stool",
        "stackholmen_sling_stool",
        "rudstorp_screw_stool",
        "muskan_storage_stool",
        "dalfred_bar_stool",
        "yngvar_bar_stool",
    ):
        stool(m, key, legs, rung)
    elif key == "stockholm_barrel_chair":
        legs(ash, 492, 449, 219, 66)
        slab(m, "cotton", 262, 377, 276, 97, aspect=0.9, power=0.71)
        for a in (-1, 1):
            m.cylinder(ash, 212 * a, 281, 431, 27, 179)
        soft("cotton", 0, 285, 561, 747, 152, 239)
        for a in (-1, 1):
            soft("cotton", a * 321, 162, 552, 123, 255, 217)
    elif key == "morabo_armchair":
        legs(ash, 775, 752, 206, 63)
        soft("sage", 0, 0, 236, 904, 891, 151)
        soft("sage", 0, -88, 389, 704, 715, 171)
        soft("sage", 0, 337, 565, 713, 218, 496)
        for a in (-1, 1):
            soft("sage", a * 399, -2, 380, 111, 887, 432)
            for z in (545, 680):
                m.oval("sage", a * 143, 230, z, 23, 12, 23)
    elif key == "poang_rocker":
        for a in (-1, 1):
            x = a * 314
            rail(m, "walnut", 23, *[(x, i, 24 + 0.00048 * i * i) for i in range(-440, 481, 46)])
            rail(
                m,
                "walnut",
                22,
                (x, 314, 75),
                (x, -329, 120),
                (x, -394, 551),
                (x, 226, 551),
                (x, 276, 426),
                (x, 262, 357),
            )
            board(m, "walnut", 0, a * 262, 357, 633, 56, 38)
        soft("denim", 0, -55, 400, 601, 678, 110)
        for y, z, h in [(213, 575, 307), (284, 783, 239), (260, 881, 133)]:
            soft("denim", 0, y, z, 571, 148, h)
        for x in (-128, 128):
            for z in (543, 665):
                m.oval("denim", x, 140, z, 24, 12, 24)
    else:
        long = key == "skogsta_storage_bench"
        W, D, H = (1200, 460, 451) if long else (791, 340, 470)
        mat = "wood" if long else ash
        for x, y in corners(W - 103, D - 52):
            rail(m, mat, 21, (x, y, 0), (x * (0.87 if long else 1), y, H))
        for z in (99, H - 22):
            for i in range(6):
                board(m, mat if i % 3 else pine, 0, (i - 2.5) * D / 6, z, W - 64, D / 6 - 5, 29, 4)
            for a in (-1, 1):
                board(m, mat, a * (W / 2 - 99), 0, z - 25, 44, D - 42, 37)


def stool(m, key, legs, rung):
    k = "powder"
    if key == "gultarp_padded_stool":
        # Upholstered dome with welt above the pressed seat pan.
        mat = "536e57"
        slab(m, mat, 408, 153, 12, 4)
        slab(m, "sage", 430, 165, 42, 18)
        rim(m, "sage", 422, 163, 2.5)
        for a in (-1, 1):
            y = a * 115
            rail(
                m,
                mat,
                9,
                (-195, y, 6),
                (-153, y, 365),
                (-147, y, 395),
                (-132, y, 402),
                (-93, y, 402),
                (93, y, 402),
                (132, y, 402),
                (147, y, 395),
                (153, y, 365),
                (195, y, 6),
            )
            for b in (-1, 1):
                m.cylinder("black", 195 * b, y, 5, 10, 10)
    elif key == "domsten_tubular_stool":
        mat = "c4a8da"
        for a in (-1, 1):
            y = a * 113
            rail(
                m,
                mat,
                14,
                (-142, y, 0),
                (-122, y, 428),
                (-96, y, 432),
                (96, y, 432),
                (122, y, 428),
                (142, y, 0),
            )
        slab(m, "pine", 433, 168, 38, 8)
    elif key in ("hagernas_stool", "muskan_storage_stool"):
        mat = "wood" if key == "hagernas_stool" else "white"
        r = 136 if key == "hagernas_stool" else 168
        legs(mat, 2 * r, 2 * r, 424, 34)
        rung(mat, 383, r, r)
        board(m, mat, 0, 0, 436, 2 * r + 45, 2 * r + 45, 28, 5)
        if key == "muskan_storage_stool":
            for z in range(154, 423, 60):
                rung(mat, z, r, r)
            board(m, mat, 0, 0, 121, 345, 344, 23)
            board(m, mat, 0, 0, 473, 365, 366, 48, 7)
            rung(mat, 437, 160, 160)
    elif key == "ibbarbo_stool":
        slab(m, k, 431, 172, 40, 11)
        for x, y in orbit(4, 141, 0.78):
            rail(m, k, 22, (x * 1.26, y * 1.26, 0), (x, y, 419))
    elif key == "stackholmen_sling_stool":
        for a in (-1, 1):
            for b in (-1, 1):
                rail(m, "wood", 22, (a * 208, b * 145, 0), (a * 146, b * 145, 382))
            board(m, "wood", a * 168, 0, 143, 39, 300, 34)
            board(m, "wood", 0, a * 151, 381, 469, 41, 42, 6)
        for i in range(-11, 12):
            rail(
                m,
                "hide",
                8,
                (i * 19, -153, 351),
                (i * 19, -173, 427),
                (i * 19, 0, 394),
                (i * 19, 173, 427),
                (i * 19, 153, 351),
            )
    elif key in ("rudstorp_screw_stool", "dalfred_bar_stool"):
        tall = key == "dalfred_bar_stool"
        height = 688 if tall else 491
        for x, y in orbit(4, 220, 0.785):
            rail(m, k, 21, (x, y, 0), (x * 0.24, y * 0.24, height - 150))
        m.cylinder(k, 0, 0, height - 165, 72, 47)
        m.cylinder("steel", 0, 0, height - 83, 16, 148)
        m.tube(
            k,
            3,
            *[
                (16 * cos(i * 0.22), 16 * sin(i * 0.22), height - 156 + i * 0.34)
                for i in range(385)
            ],
            sides=6,
        )
        slab(m, k, height - 15, 149, 30, 6)
        if tall:
            rim(m, k, 234, 175, 14)
    else:
        slab(m, k, 730, 222, 39, 13, aspect=0.89, power=0.63)
        for a in (-1, 1):
            rail(
                m,
                k,
                13,
                (249 * a, -221, 0),
                (209 * a, -172, 712),
                (207 * a, 165, 715),
                (240 * a, 232, 0),
            )
            rail(m, k, 9, (238 * a, -211, 293), (217 * a, 207, 293))
            rail(m, k, 12, (164 * a, 162, 721), (178 * a, 196, 940))
        rail(m, k, 11, (-237, -213, 293), (237, -213, 293))
        board(m, k, 0, 194, 944, 455, 45, 93, 18)
