"""Bed frames with slats, storage, upholstery, guard rails and ladders."""

from .housewares import board, corners, rail, shell


def build(m, key):
    w, p, k = "efeee7", "pine_board", "powder"

    def mattress(x, y, z, W, D, h):
        # Rolled perimeter piping at the transition from the ticking to each face.
        r = W / 2
        for f in (12, h - 12):
            shell(
                m,
                "flax",
                [(r - 4, f - 4), (r + 1, f - 3), (r + 3, f), (r + 1, f + 3), (r - 4, f + 4)],
                closed=True,
                pos=(x, y, z),
                aspect=D / W,
                power=0.133,
            )
        shell(
            m,
            "cotton",
            [
                (r - 28, 0),
                (r - 8, 4),
                (r, 12),
                (r - 2, 19),
                (r, h * 0.5),
                (r - 2, h - 19),
                (r, h - 12),
                (r - 8, h - 4),
                (r - 32, h),
                (r * 0.72, h + 4),
            ],
            pos=(x, y, z),
            aspect=D / W,
            power=0.133,
        )

    if key in ("tuffing_metal_bunk", "mydal_pine_bunk", "stora_loft_bed", "smastad_study_loft"):
        loft = key in ("stora_loft_bed", "smastad_study_loft")
        mat, W, D, H = {
            "tuffing_metal_bunk": (k, 1968, 1029, 1305),
            "mydal_pine_bunk": (p, 1981, 1041, 1568),
            "stora_loft_bed": ("stained_wood", 2029, 1470, 2140),
            "smastad_study_loft": (w, 1968, 1140, 1819),
        }[key]
        a, b = W / 2 - 28, D / 2 - 28
        for x, y in corners(a * 2, b * 2):
            if key == "tuffing_metal_bunk":
                m.cylinder(mat, x, y, H / 2, 21, H)
            else:
                board(m, mat, x, y, H / 2, 56, 56, H)
        for z in [H - 349] if loft else [128, H - 357]:
            for side in [-1, 1]:
                board(m, mat, 0, b * side, z, W, 39, 111)
                board(m, mat, a * side, 0, z, 45, D, 90)
                for h in [z + 151, z + 289]:
                    board(m, mat, side * a, 0, h, 41, D - 26, 74)
            for i in range(16):
                board(m, "maple", (i - 7.5) * (W - 134) / 16, 0, z, 70, D - 39, 22)
            if key in ("tuffing_metal_bunk", "smastad_study_loft"):
                mattress(0, 0, z + 10, W - 92, D - 88, 153)
        for side in [-1, 1]:
            gap = 442 if side == -1 else 0
            for dz in [202, 302]:
                board(m, mat, -gap / 2, b * side, H - dz + 137, W - gap, 32, 55)
            if key == "tuffing_metal_bunk":
                board(m, "mesh", -gap / 2, b * side, H - 157, W - gap, 10, 221)
        x = a - 185
        for off in (-205, 205):
            rail(m, mat, 24, (x + off, -b - 174, 0), (x + off, -b, H - 33))
        for i in range(1, round(H / 248)):
            z = i * 248
            board(m, mat, x, -b - 174 * (1 - z / (H - 33)), z, 419, 62, 34)
        if loft:
            for sign in [-1, 1]:
                board(m, mat, sign * a, 0, 801, 47, D, 68)
            board(m, mat, 0, b, 830, W, 48, 69)
        if key == "smastad_study_loft":
            board(m, w, 0, 135, 726, W - 51, D - 253, 43)
            for j in range(6):
                board(m, w, -a + 165, 0, 133 + j * 240, 379, D, 28)
            board(m, w, -a + 342, 0, 720, 34, D, 1440)
        return
    if key in (
        "utaker_stack_bed",
        "slakt_storage_bed",
        "kura_reversible_bed",
        "hemnes_daybed",
        "fyresdal_steel_daybed",
        "flekke_corner_daybed",
        "minnen_scroll_daybed",
    ):
        mat, H, z = {
            "utaker_stack_bed": (p, 229, 139),
            "slakt_storage_bed": (w, 565, 466),
            "kura_reversible_bed": (p, 1159, 358),
            "hemnes_daybed": (w, 829, 351),
            "fyresdal_steel_daybed": (w, 940, 298),
            "flekke_corner_daybed": ("stained_wood", 860, 332),
            "minnen_scroll_daybed": ("de9eac", 801, 297),
        }[key]
        a, b = 974, 510
        for side in [-1, 1]:
            board(m, mat, 0, side * b, z, 1971, 38, 131)
            board(m, mat, side * a, 0, z, 39, 1048, 131)
        for i in range(15):
            board(m, p, i * 125 - 875, 0, z, 91, 1014, 23)
        for x, y in corners(2 * a, 2 * b):
            if key in ("fyresdal_steel_daybed", "minnen_scroll_daybed"):
                m.cylinder(mat, x, y, H / 2, 18, H)
            else:
                board(m, mat, x, y, H / 2, 47, 47, H)
        if key in ("slakt_storage_bed", "hemnes_daybed", "flekke_corner_daybed"):
            board(m, mat, 0, b, H / 2, 1956, 36, H)
            for x in [-a, a]:
                board(m, mat, x, 0, H / 2, 33, 1036, H)
            count = 3 if key == "hemnes_daybed" else 2
            for i in range(count):
                x = (i + 0.5 - count / 2) * 1899 / count
                board(m, mat, x, -6, (z - 47) / 2, 1899 / count - 6, 1036, z - 73)
                if key != "flekke_corner_daybed":
                    m.oval(k, x, -527, z - 136, 36, 32, 36)
            if key in ("hemnes_daybed", "slakt_storage_bed"):
                mattress(0, 0, z + 10, 1900, 975, 156)
        if key == "kura_reversible_bed":
            for a1 in [-1, 1]:
                board(m, mat, a * a1, 0, H - 18, 42, 1051, 41)
                board(m, mat, 0, b * a1, H - 18, 1982, 42, 41)
            board(m, w, -a, 0, 742, 22, 1027, 748)
            board(m, w, 0, -b, 187, 1922, 19, 259)
            mattress(0, 0, z + 10, 1900, 974, 131)
        if key in ("fyresdal_steel_daybed", "minnen_scroll_daybed"):
            for x in [-a, a]:
                rail(m, mat, 15, (x, -b, z), (x, -b, H), (x, b, H), (x, b, z))
                for i in range(-4, 5):
                    m.cylinder(mat, x, 95 * i, (H + z) / 2, 7, H - z - 23)
            if key == "fyresdal_steel_daybed":
                rail(m, mat, 18, (-a, b, H - 39), (a, b, H - 39))
                for i in range(-8, 9):
                    m.cylinder(mat, 102 * i, b, (H + z) / 2 - 21, 6, H - z - 23)
            else:
                for x in [-a, a]:
                    for i in range(4):
                        rail(
                            m,
                            mat,
                            7,
                            (x, -b, z + 51 * i),
                            (x * 0.69, -b, z + 192 - i * 36),
                            (x * 0.6, -b, z),
                        )
        return
    W, D, H, z, mat = {
        "tarva_slatted_bed": (1600, 2089, 912, 265, p),
        "malm_platform_bed": (1680, 2111, 1000, 296, w),
        "brimnes_drawer_bed": (1581, 2419, 1111, 421, "28252b"),
        "stjarno_iron_bed": (1610, 2111, 1349, 326, "blackmetal"),
        "radmanso_walnut_bed": (2010, 2219, 946, 321, "black_walnut"),
        "ramnefjall_arch_bed": (1670, 2111, 998, 267, "canvas"),
        "tonstad_oak_bed": (1610, 2111, 1159, 321, "white_oak"),
        "mellgrund_scroll_bed": (1600, 2099, 1460, 359, w),
        "slattum_fabric_bed": (1559, 2080, 864, 299, "mesh"),
        "gullaberg_panel_bed": (1629, 2099, 1130, 318, w),
        "neiden_pine_bed": (1391, 1949, 716, 251, p),
        "idanas_spindle_bed": (1629, 2089, 1149, 378, "stained_wood"),
        "tarnkullen_skirt_bed": (1759, 2121, 932, 289, "flax"),
        "idanas_tufted_bed": (1626, 2251, 1130, 388, "canvas"),
    }[key]
    u, v = W / 2 - 27, D / 2 - 28
    for x, y in corners(2 * u, 2 * v):
        if key in (
            "stjarno_iron_bed",
            "mellgrund_scroll_bed",
            "slattum_fabric_bed",
            "radmanso_walnut_bed",
        ):
            m.cylinder(
                k if key in ("slattum_fabric_bed", "radmanso_walnut_bed") else mat,
                x,
                y,
                z / 2,
                19,
                z + 52,
            )
        else:
            board(m, mat, x, y, z / 2, 55, 54, z + 62)
    for sign in (-1, 1):
        board(
            m,
            mat,
            sign * u,
            0,
            z,
            48,
            D,
            172 if key not in ("stjarno_iron_bed", "mellgrund_scroll_bed") else 79,
        )
        board(m, mat, 0, sign * v, z, W, 43, 149)
    board(m, "pine_board", 0, 0, z, W - 62, D - 61, 49)
    mattress(0, -7, z + 23, W - 74, D - 106, 180)
    if key in ("tarva_slatted_bed", "neiden_pine_bed", "idanas_spindle_bed"):
        for x in [-u, u]:
            board(m, mat, x, v, (H + z) / 2, 52, 54, H - z)
        board(m, mat, 0, v, H - 41, W, 54, 82)
        if key == "idanas_spindle_bed":
            for j in range(-10, 11):
                board(m, mat, j * 69, v, (H + z) / 2, 28, 31, H - z - 74)
        if key == "tarva_slatted_bed":
            for h in [H - 187, H - 329]:
                board(m, mat, 0, v, h, W, 35, 66)
            board(m, mat, 0, v, (H + z) / 2, 45, 47, H - z)
    elif key in ("stjarno_iron_bed", "mellgrund_scroll_bed"):
        for sign in [-1, 1]:
            y = sign * v
            h = H if sign == 1 else 801
            rail(
                m,
                mat,
                21,
                (-u, y, z),
                (-u, y, h - 102),
                (-u, y, h),
                (u, y, h),
                (u, y, h - 102),
                (u, y, z),
            )
            rail(m, mat, 15, (-u, y, h - 203), (u, y, h - 203))
            for i in range(-4, 5):
                m.cylinder(mat, i * 155, y, (h + z - 197) / 2, 10, h - z - 195)
            if key == "mellgrund_scroll_bed":
                for i in range(7):
                    m.loop(mat, (i - 3) * 190, y, h - 104, 181, 211, 7, "y")
    elif key in (
        "ramnefjall_arch_bed",
        "slattum_fabric_bed",
        "tarnkullen_skirt_bed",
        "idanas_tufted_bed",
    ):
        m.add(mat, (0, v - 12, (H + z) / 2), (W, 116, H - z), "cushion", 1, 0.32)
        if key == "idanas_tufted_bed":
            for y in (683, 902):
                for i in range(-3, 4):
                    m.oval("bisque", i * 188, v - 71, y, 26, 24, 26)
        if key == "tarnkullen_skirt_bed":
            for a in [-1, 1]:
                board(m, "flax", a * u, 0, 222, 68, D, 395, 21)
    else:
        board(m, mat, 0, v, (H + z) / 2, W, 59, H - z, 9)
        if key == "gullaberg_panel_bed":
            for i in range(-9, 10):
                board(m, mat, 83 * i, v - 31, (H + z) / 2, 58, 11, H - z - 35)
        if key == "radmanso_walnut_bed":
            for x in (-u * 0.76, u * 0.76):
                board(m, k, x, v - 29, z + 111, 44, 34, 403)
    if key in (
        "malm_platform_bed",
        "brimnes_drawer_bed",
        "tonstad_oak_bed",
        "gullaberg_panel_bed",
        "idanas_spindle_bed",
    ):
        board(m, mat, 0, -v, 254, W, 49, 452, 8)
    if key in ("brimnes_drawer_bed", "idanas_tufted_bed"):
        for a in [-1, 1]:
            for c in [-1, 1]:
                board(m, mat, a * (u - 179), c * v * 0.48, (z - 68) / 2, 441, v * 0.94, z - 85, 7)
                board(m, k, a * (u + 39), c * v * 0.48, 192, 16, 251, 26)
