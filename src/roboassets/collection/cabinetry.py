"""Display cabinets, drawer banks and sideboards with inset fronts and hardware."""

from .housewares import board, corners, rail


def build(m, key):
    k, w, p, b = "powder", "eeeee7", "white_oak", "brass"
    # Width, depth, overall height, leg height, carcass, cap and front layout.
    # Each tier gives its share of clear height, panel type and number of bays.
    W, D, H, leg, mat, cap, tiers = {
        "brimnes_double_cabinet": (781, 410, 949, 56, w, w, [(1, "raised", 2)]),
        "lommarp_china_cabinet": (
            860,
            489,
            1991,
            144,
            "314249",
            "314249",
            [(0.43, "raised", 2), (0.57, "panes", 2)],
        ),
        "havsta_shaker_cabinet": (810, 470, 889, 65, w, w, [(1, "raised", 2)]),
        "hauga_hutch": (
            698,
            460,
            1991,
            54,
            "726b68",
            "726b68",
            [(0.4, "raised", 2), (0.6, "open", 1)],
        ),
        "skruvby_navy_cabinet": (698, 381, 899, 49, "20344a", "white_oak", [(1, "plain", 2)]),
        "lommarp_bureau": (
            1019,
            498,
            1010,
            181,
            "32434a",
            "32434a",
            [(0.25, "drawer", 1), (0.75, "raised", 2)],
        ),
        "skruvby_glass_cabinet": (698, 375, 899, 53, "20344a", "white_oak", [(1, "glass", 2)]),
        "fryksas_cane_cabinet": (806, 410, 1235, 112, "reed", "white_oak", [(1, "cane", 2)]),
        "ivar_pine_cabinet": (800, 298, 829, 0, "pine_board", "pine_board", [(1, "plain", 2)]),
        "milsbo_display_case": (730, 419, 1749, 99, "blackmetal", k, [(1, "glass", 2)]),
        "rudsta_dark_case": (800, 371, 1200, 137, k, k, [(1, "glass", 2)]),
        "fabrikor_golden_case": (572, 470, 1499, 303, "d5ad64", "d5ad64", [(1, "glass", 1)]),
        "hemnes_glass_hutch": (
            899,
            371,
            1968,
            122,
            w,
            w,
            [(0.12, "drawer", 1), (0.105, "drawer", 1), (0.1, "drawer", 2), (0.675, "glass", 2)],
        ),
        "stockholm_2025_showcase": (1000, 400, 854, 122, p, p, [(1, "glass", 2)]),
        "brimnes_tall_case": (800, 349, 1899, 41, w, w, [(1, "panes", 2)]),
        "farjkarl_glass_console": (873, 444, 1610, 463, w, w, [(1, "glass", 2)]),
        "stockholm_2025_oak_sideboard": (1607, 419, 832, 166, p, p, [(1, "plain", 4)]),
        "idanas_buffet": (1241, 498, 949, 134, w, w, [(0.77, "raised", 4), (0.23, "drawer", 2)]),
        "radmanso_walnut_cabinet": (
            1184,
            486,
            1032,
            176,
            "black_walnut",
            "black_walnut",
            [(1, "mixed", 2)],
        ),
        "forsaljare_sliding_buffet": (
            1397,
            454,
            781,
            233,
            "black_walnut",
            "black_walnut",
            [(1, "slider", 2)],
        ),
        "fjallbo_mesh_cabinet": (1111, 470, 949, 103, k, "acacia", [(1, "mesh", 2)]),
        "hemnes_eight_drawers": (
            1600,
            498,
            959,
            112,
            w,
            w,
            [(0.36, "drawer", 2), (0.35, "drawer", 2), (0.29, "drawer", 4)],
        ),
        "storemolla_gray_dresser": (
            1711,
            498,
            911,
            178,
            "a29990",
            "a29990",
            [(0.35, "drawer", 2), (0.35, "drawer", 2), (0.30, "drawer", 4)],
        ),
        "radmanso_walnut_dresser": (
            1591,
            479,
            810,
            136,
            "black_walnut",
            "black_walnut",
            [(0.34, "drawer", 2), (0.33, "drawer", 2), (0.33, "drawer", 2)],
        ),
        "brimnes_black_chest": (
            781,
            460,
            1241,
            66,
            "292729",
            "292729",
            [(0.26, "drawer", 1)] * 3 + [(0.22, "inlay", 1)],
        ),
    }[key]
    vitrine = key in (
        "milsbo_display_case",
        "rudsta_dark_case",
        "fabrikor_golden_case",
        "stockholm_2025_showcase",
    )
    frame = 19 if vitrine else 25
    pull = (
        b
        if key
        in (
            "lommarp_china_cabinet",
            "lommarp_bureau",
            "farjkarl_glass_console",
            "radmanso_walnut_dresser",
            "radmanso_walnut_cabinet",
        )
        else k
        if mat != k
        else "chrome"
    )
    if 0 < leg < 80:
        board(m, mat, 0, 0, leg / 2, W - 42, D - 38, leg)
    elif leg:
        for x, y in corners(W - 87, D - 79):
            if key in (
                "radmanso_walnut_cabinet",
                "radmanso_walnut_dresser",
                "fabrikor_golden_case",
                "rudsta_dark_case",
            ):
                m.cylinder(k if key != "fabrikor_golden_case" else mat, x, y, leg / 2, 14, leg + 6)
            else:
                board(m, mat, x, y, leg / 2, 43, 43, leg + 5, 7)
        if key in ("stockholm_2025_oak_sideboard", "fabrikor_golden_case", "fryksas_cane_cabinet"):
            for a in [-1, 1]:
                board(m, mat, a * (W - 87) / 2, 0, leg * 0.4, 29, D - 63, 36)
    L = H - leg
    z0 = leg + frame
    inner = L - 2 * frame
    board(m, mat, 0, 0, leg + frame / 2, W, D, frame)
    board(m, cap, 0, 0, H - frame / 2, W, D, frame, 5)
    board(
        m,
        "glass"
        if key in ("milsbo_display_case", "fabrikor_golden_case", "stockholm_2025_showcase")
        else mat,
        0,
        D / 2 - 9,
        leg + L / 2,
        W - 23,
        13,
        L - 16,
    )
    for a in (-1, 1):
        x = a * (W - frame) / 2
        board(
            m,
            "glass" if vitrine else mat,
            x,
            0,
            leg + L / 2,
            8 if vitrine else frame,
            D - 9,
            L - 2 * frame + 1,
        )
        if vitrine:
            for y in (-D / 2 + 21, D / 2 - 21):
                board(m, mat, x, y, leg + L / 2, frame, 32, L - 31)
    face = -D / 2 + 12

    def handle(x, z, long=False):
        if long:
            rail(
                m,
                pull,
                6,
                (x, face, z - 65),
                (x, face - 31, z - 65),
                (x, face - 31, z + 65),
                (x, face, z + 65),
            )
        else:
            m.cylinder(pull, x, face - 15, z, 6, 21, "y")
            m.oval(pull, x, face - 27, z, 24, 18, 24)

    def drawer(x, z, width, h, inlay=False):
        board(m, mat, x, face, z, width, 21, h, 4)
        board(m, mat, x, 0, z, width - 13, D - 39, h - 26, 3)
        if inlay:
            board(m, "a0aba7", x, face - 11, z, width - 66, 4, h - 56)
        if key == "brimnes_black_chest":
            board(m, k, x, face - 15, z - h * 0.41, 224, 12, 21)
        else:
            for dx in [-width * 0.26, width * 0.26] if width > 550 else [0]:
                handle(x + dx, z + 14)

    for share, kind, n in tiers:
        h = inner * share
        pitch = (W - 2 * frame) / n
        if kind != "open":
            board(m, mat, 0, 0, z0, W - 39, D - 24, 16)
        if kind not in ("drawer", "inlay"):
            count = max(1, round(h / 365))
            for i in range(1, count):
                board(
                    m,
                    "glass" if vitrine else mat,
                    0,
                    9,
                    z0 + h * i / count,
                    W - 26,
                    D - 57,
                    10 if vitrine else 18,
                )
        for j in range(n):
            x = (j + 0.5 - n / 2) * pitch
            z = z0 + h / 2
            width = pitch - 4
            if kind == "open":
                continue
            if kind in ("drawer", "inlay"):
                drawer(x, z, width, h - 5, kind == "inlay")
                continue
            if kind == "mixed" and j:
                board(m, mat, 0, 0, z, 20, D - 24, h + 1)
                for q in range(3):
                    drawer(x, z0 + (q + 0.5) * h * 0.207, width - 12, h * 0.207 - 4)
                continue
            if kind in ("plain", "slider", "mixed"):
                board(m, "ded4b9" if kind == "slider" else mat, x, face, z, width, 22, h - 6)
            else:
                t = 19 if vitrine else 41
                for a in [-1, 1]:
                    board(m, mat, x + a * (width - t) / 2, face, z, t, 23, h - 6)
                    board(m, mat, x, face, z + a * (h - t - 6) / 2, width - 2 * t + 1, 23, t)
                pane = {"raised": mat, "mesh": "mesh", "cane": "reed"}.get(kind, "glass")
                board(m, pane, x, face + 6, z, width - 2 * t + 3, 7, h - 2 * t - 3)
                if kind == "panes":
                    for i in range(1, 4):
                        board(m, mat, x, face, z0 + i * h / 4, width - 2 * t + 3, 21, 24)
                if kind == "cane":
                    for i in range(-13, 14):
                        board(m, "pine_board", x + i * 11, face + 2, z, 4, 6, h - 79)
                if kind == "mesh":
                    for i in range(-9, 10):
                        board(m, k, x + i * 22, face, z, 5, 9, h - 64)
                    board(m, k, x, face, z, width, 17, 21)
            if key not in (
                "ivar_pine_cabinet",
                "stockholm_2025_oak_sideboard",
                "fryksas_cane_cabinet",
            ):
                a = 1 if j % 2 == 0 else -1
                if kind == "slider":
                    a = -a
                handle(
                    x + a * (width / 2 - (12 if vitrine else 24)),
                    z,
                    key
                    in ("brimnes_double_cabinet", "skruvby_navy_cabinet", "skruvby_glass_cabinet"),
                )
        z0 += h
