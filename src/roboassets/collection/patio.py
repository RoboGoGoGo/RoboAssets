"""Garden frames with spaced deck boards, hinges, folding legs and rope backs."""

from math import cos, pi, sin

from .housewares import board, corners, rail, slab
from .parts import orbit


def build(m, key):
    p, k, w = "acacia", "powder", "white"

    def deck(mat, W, D, h, n, across=False):
        for j in range(n):
            t = (j + 0.5 - n * 0.5) / n
            if across:
                board(m, mat, 0, t * D, h - 11, W, D / n - 7, 22, 4)
            else:
                board(m, mat, t * W, 0, h - 11, W / n - 7, D, 22, 4)
        for a in [-1, 1]:
            if across:
                board(m, mat, a * (W / 2 - 36), 0, h - 39, 43, D - 32, 36)
            else:
                board(m, mat, 0, a * (D / 2 - 38), h - 39, W - 16, 42, 36)

    if key == "nammaro_deck_box":
        deck(p, 800, 400, 451, 13)
        for a in [-1, 1]:
            for i in range(13):
                board(m, p, (i - 6) * 60, a * 182, 227, 51, 27, 361)
            for z in (59, 392):
                board(m, p, 0, a * 162, z, 796, 42, 48)
            for z in (59, 392):
                board(m, p, 369 * a, 0, z, 37, 349, 51)
            for y in range(-135, 136, 54):
                board(m, p, 384 * a, y, 221, 25, 44, 352)
            for b in [-1, 1]:
                board(m, p, a * 369, b * 168, 42, 44, 42, 84)
        return
    if key == "nammaro_chaise":
        for a in (-1, 1):
            board(m, p, a * 315, 0, 259, 52, 1920, 59)
            for y in (-886, 831):
                board(m, p, a * 315, y, 136, 51, 51, 272)
            rail(m, p, 25, (315 * a, 336, 251), (315 * a, 879, 672))
            rail(m, p, 17, (315 * a, 819, 264), (315 * a, 687, 524))
        for i in range(19):
            board(m, p, 0, -936 + i * 68, 291, 676, 58, 24)
        for i in range(10):
            board(m, p, 0, 342 + i * 54, 298 + i * 41, 671, 59, 28)
        return
    if key in ("lacko_bistro_table", "askholmen_gateleg_table", "visingso_pedestal_table"):
        mat, r, H = {
            "lacko_bistro_table": (k, 349, 711),
            "askholmen_gateleg_table": (p, 354, 711),
            "visingso_pedestal_table": ("47594f", 345, 740),
        }[key]
        slab(m, mat, H - 14, r, 28, 7, power=0.23 if key == "visingso_pedestal_table" else 1)
        if key == "lacko_bistro_table":
            for x, y in orbit(4, 295, 0.42):
                rail(
                    m,
                    k,
                    14,
                    (x, y, 1),
                    (x, y, 136),
                    (0.11 * x, 0.11 * y, 178),
                    (0.11 * x, 0.11 * y, H - 9),
                )
            m.cylinder(k, 0, 0, 284, 39, 22)
        elif key == "askholmen_gateleg_table":
            for i in range(-5, 6):
                y = i * 55
                board(m, "black_walnut", 0, y, H, 2 * (r * r - y * y) ** 0.5 - 15, 3, 3)
            for x, y in corners(310, 310):
                rail(m, p, 22, (x * 1.26, y * 1.26, 0), (x, y, H - 9))
            for a in [-1, 1]:
                board(m, p, 0, 174 * a, 311, 388, 41, 41)
            board(m, p, 0, 0, 311, 41, 388, 41)
        else:
            m.cylinder(mat, 0, 0, 364, 35, 718)
            for x, y in orbit(4, 411, pi / 4):
                rail(m, mat, 23, (0, 0, 75), (x, y, 28), (x, y, 4))
        return
    if key in (
        "vasman_sled_table",
        "nammaro_garden_table",
        "norrmanso_trestle_table",
        "tarno_folding_table",
        "varmanso_rail_table",
        "askholmen_canopy_table",
        "nammaro_counter_table",
        "torparo_white_table",
        "nammaro_long_bench",
    ):
        W, D, H, n = {
            "vasman_sled_table": (1346, 733, 749, 19),
            "nammaro_garden_table": (2000, 749, 749, 10),
            "norrmanso_trestle_table": (2200, 1000, 730, 11),
            "tarno_folding_table": (549, 540, 698, 7),
            "varmanso_rail_table": (2242, 930, 749, 1),
            "askholmen_canopy_table": (1429, 714, 744, 12),
            "nammaro_counter_table": (1200, 400, 1051, 12),
            "torparo_white_table": (1299, 740, 749, 10),
            "nammaro_long_bench": (1200, 400, 451, 16),
        }[key]
        mat = k if key == "varmanso_rail_table" else w if key == "torparo_white_table" else p
        edge = k if key in ("vasman_sled_table", "tarno_folding_table") else mat
        deck(
            mat,
            W,
            D,
            H,
            n,
            key in ("nammaro_garden_table", "norrmanso_trestle_table", "torparo_white_table"),
        )
        x = W / 2 - 42
        y = D / 2 - 41
        if key in ("vasman_sled_table", "varmanso_rail_table"):
            for a in [-1, 1]:
                u = a * (x - 92)
                rail(
                    m,
                    k,
                    18,
                    (u, -y, H - 31),
                    (u, -y, 45),
                    (u, -y, 19),
                    (u, y, 19),
                    (u, y, 45),
                    (u, y, H - 31),
                )
        elif key == "tarno_folding_table":
            for a in [-1, 1]:
                for b in [-1, 1]:
                    rail(m, k, 9, (a * x, b * y, 6), (a * x, -b * y, H - 32))
                m.cylinder(k, 0, a * y * 0.72, 105, 7, 2 * x, "x")
        elif key == "norrmanso_trestle_table":
            board(m, p, 0, 0, 101, W - 278, 67, 74)
            for a in [-1, 1]:
                u = a * (x - 148)
                board(m, p, u, 0, 66, 114, D - 142, 124)
                for sign in [-1, 1]:
                    rail(m, p, 41, (u, 0, 105), (a * x * 0.4, 332 * sign, H - 13))
        else:
            for a, b in corners(2 * x, 2 * y):
                board(
                    m,
                    edge,
                    a,
                    b,
                    (H - 24) / 2,
                    51 if key != "torparo_white_table" else 32,
                    49,
                    H - 24,
                    6,
                )
                if key in ("nammaro_garden_table", "askholmen_canopy_table", "nammaro_long_bench"):
                    rail(m, p, 17, (a, b, H * 0.45), (a * 0.57, b, H - 36))
            if key == "nammaro_counter_table":
                board(m, p, 0, 0, 225, W - 58, 47, 42)
                for a in [-1, 1]:
                    board(m, p, a * x, 0, 225, 45, D - 34, 42)
            if key == "askholmen_canopy_table":
                for a in [-1, 1]:
                    m.cylinder(k, a * x, 0, 1278, 11, 1114)
                m.cylinder(k, 0, 0, 1826, 12, W + 55, "x")
        return
    W, D, H, Z, mat = {
        "nammaro_patio_chair": (559, 555, 784, 419, p),
        "nammaro_folding_seat": (489, 448, 806, 451, p),
        "tarno_folding_chair": (391, 382, 791, 451, k),
        "nammaro_recliner": (594, 568, 1051, 419, p),
        "segeron_cord_chair": (670, 562, 730, 460, w),
        "lacko_wire_chair": (429, 414, 870, 451, k),
        "nammaro_folding_stool": (365, 365, 451, 451, p),
        "bondholmen_cross_chair": (772, 690, 730, 298, p),
        "nammaro_lounge_seat": (689, 624, 749, 381, p),
        "paronholmen_red_bench": (1105, 520, 832, 422, "942431"),
        "tarno_folding_bench": (1000, 420, 819, 451, k),
    }[key]
    x, y = W / 2 - 33, D / 2 - 37
    wire = key in (
        "tarno_folding_chair",
        "segeron_cord_chair",
        "lacko_wire_chair",
        "tarno_folding_bench",
    )
    r = 10 if wire else 21
    if key in ("segeron_cord_chair", "lacko_wire_chair"):
        slab(
            m,
            mat,
            Z - 16,
            W / 2,
            32,
            6,
            aspect=D / W,
            power=0.53 if key == "segeron_cord_chair" else 1,
        )
    else:
        deck(
            p if wire else mat,
            W,
            D,
            Z,
            6 if key != "nammaro_folding_stool" else 5,
            key != "nammaro_folding_stool",
        )
    for a in [-1, 1]:
        if key in (
            "nammaro_folding_seat",
            "tarno_folding_chair",
            "nammaro_folding_stool",
            "tarno_folding_bench",
        ):
            for sign in [-1, 1]:
                rail(m, mat, r, (a * x, y * sign, 5), (a * x, -y * sign, Z - 23))
            m.cylinder("steel", a * x, 0, Z / 2, 8, 2 * r + 8, "x")
        else:
            for b in [-1, 1]:
                if wire:
                    rail(m, mat, r, (x * a, y * b, 0), (x * a * 0.79, y * b * 0.79, Z - 14))
                else:
                    board(m, mat, x * a, y * b, (Z - 15) / 2, 42, 42, Z - 15)
        if key == "nammaro_folding_stool":
            continue
        if key in (
            "nammaro_patio_chair",
            "nammaro_recliner",
            "bondholmen_cross_chair",
            "nammaro_lounge_seat",
            "paronholmen_red_bench",
        ):
            board(m, mat, x * a, -y, Z + 76, 39, 41, 176)
            board(m, mat, x * a, 0, Z + 169, 54, D + 14, 36)
        if key not in ("segeron_cord_chair", "lacko_wire_chair"):
            rail(m, mat, r, (x * a, y, Z - 59), (x * a, y + 64, H))
    if key == "nammaro_folding_stool":
        return
    if key in ("segeron_cord_chair", "lacko_wire_chair"):
        count = 30 if key == "segeron_cord_chair" else 6
        curve = []
        for i in range(count + 1):
            a = pi * i / count
            u, v = x * cos(a), y * sin(a)
            curve.append((u, v + 82, H))
            rail(
                m,
                mat,
                4 if key == "segeron_cord_chair" else 6,
                (u * 0.89, v * 0.83, Z - 16),
                curve[-1],
            )
        m.tube(mat, 11, *curve)
    elif key == "nammaro_lounge_seat":
        m.add("canvas", (0, 0, Z + 54), (W - 95, D - 52, 141), "cushion", 2, 0.1)
        m.add("canvas", (0, y, H - 177), (W - 97, 109, 338), "cushion", 1, 0.9)
    elif key == "paronholmen_red_bench":
        for z in (Z + 58, H - 21):
            board(m, mat, 0, y + 34, z, W, 64, 51)
        for j in range(-9, 10):
            board(m, mat, j * 51, y + 34, (H + Z) / 2, 36, 28, H - Z - 11)
    else:
        count = {
            "bondholmen_cross_chair": 2,
            "nammaro_patio_chair": 4,
            "nammaro_recliner": 8,
            "nammaro_folding_seat": 2,
            "tarno_folding_chair": 2,
            "tarno_folding_bench": 2,
        }[key]
        for j in range(count):
            z = H - 28 - j * (68 if key != "bondholmen_cross_chair" else 284)
            board(m, p, 0, y + 64 * (z - Z) / (H - Z), z, W, 34, 51)
        if key == "bondholmen_cross_chair":
            for a in [-1, 1]:
                rail(m, p, 18, (a * x, y + 23, Z + 101), (-a * x, y + 66, H - 25))
