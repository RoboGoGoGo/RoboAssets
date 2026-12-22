"""Bookcases, cantilever shelves and braced utility racks."""

from .housewares import board, corners, rail


def build(m, key):
    w, k, p, s = "white", "powder", "pine_board", "steel"
    if key == "vilto_towel_ladder":
        for a in (-1, 1):
            rail(m, k, 17, (a * 267, 0, 0), (a * 222, 0, 1498))
        for j in range(5):
            m.cylinder(k, 0, 0, 309 + j * 246, 14, 529 - j * 15, "x")
        board(m, "fabric", 0, -14, 1110, 246, 18, 369)
        return
    if key in (
        "hemnes_painted_shelf",
        "brimnes_drawer_shelf",
        "laiva_ladder_shelf",
        "skruvby_navy_shelf",
        "kallax_cubby_shelf",
        "kallax_drawer_cubes",
        "kallax_raised_cubes",
        "lack_tower_shelf",
    ):
        W, D, H, n, cols, mat = {
            "hemnes_painted_shelf": (899, 371, 1968, 6, 1, "809886"),
            "brimnes_drawer_shelf": (600, 349, 1899, 6, 1, w),
            "laiva_ladder_shelf": (619, 241, 1651, 4, 1, k),
            "skruvby_navy_shelf": (600, 375, 1400, 4, 1, "203549"),
            "kallax_cubby_shelf": (765, 391, 1464, 4, 2, "black_walnut"),
            "kallax_drawer_cubes": (1464, 391, 765, 2, 4, "white_oak"),
            "kallax_raised_cubes": (1470, 391, 940, 2, 4, "black_walnut"),
            "lack_tower_shelf": (298, 279, 1899, 6, 1, w),
        }[key]
        z = 175 if key == "kallax_raised_cubes" else 0
        cube = cols > 1
        t = 36 if cube else 21
        pitch = (H - z - t) / n
        if key == "kallax_raised_cubes":
            for x, y in corners(W - 64, D - 60):
                board(m, k, x, y, 88, 27, 27, 176)
            board(m, k, 0, 0, 161, W - 29, D - 27, 30)
        if key == "lack_tower_shelf":
            board(m, w, 0, D / 2 - 21, H / 2, W, 42, H)
        else:
            for a in (-1, 1):
                x = (W - t) / 2 * a
                if key == "laiva_ladder_shelf":
                    for b in [-1, 1]:
                        board(m, k, x, b * (D / 2 - 13), H / 2, t, 26, H)
                else:
                    board(m, mat, x, 0, z + (H - z) / 2, t, D, H - z)
            for i in range(1, cols):
                board(
                    m, mat, (i / cols - 0.5) * (W - 2 * t), 0, z + (H - z) / 2, 18, D - 6, H - z - t
                )
            if not cube:
                if key == "laiva_ladder_shelf":
                    for i in [0, 3]:
                        board(m, k, 0, D / 2 - 9, 17 + (i + 0.5) * pitch, W - 29, 14, pitch)
                else:
                    board(m, mat, 0, D / 2 - 7, H / 2, W - 12, 12, H)
        for i in range(n + 1):
            thick = t if i in (0, n) else 19
            board(
                m,
                "white_oak"
                if (key == "hemnes_painted_shelf" and i < n)
                or (key == "skruvby_navy_shelf" and i == n)
                else mat,
                0,
                0,
                z + t / 2 + i * pitch,
                W if key == "lack_tower_shelf" else W - 2 * t + 2,
                D,
                thick,
            )
        if key in ("brimnes_drawer_shelf", "kallax_drawer_cubes"):
            for j in range(2):
                for i in range(cols):
                    width = (W - t * 2) / cols
                    x = width * (i + 0.5 - cols * 0.5)
                    step = pitch if key == "brimnes_drawer_shelf" else pitch / 2
                    h = t / 2 + step * (j + 0.5) + (0 if key == "brimnes_drawer_shelf" else 5)
                    board(m, mat, x, 0, h, width - 16, D - 11, step - 12)
                    board(m, mat, x, -D / 2, h, width - 13, 14, step - 21)
                    board(
                        m,
                        "steel" if key == "brimnes_drawer_shelf" else "acacia",
                        x,
                        -D / 2 - 9,
                        h + step * 0.32,
                        122,
                        13,
                        15,
                    )
        return
    W, D, H, n, frame, finish = {
        "ekenabben_aspen_shelf": (698, 340, 1540, 5, "white_oak", w),
        "fjallbo_curved_shelf": (1000, 359, 1359, 3, k, "black_walnut"),
        "baggebo_wire_shelf": (600, 251, 1159, 4, w, w),
        "jonaxel_white_shelf": (800, 381, 1600, 5, w, w),
        "vittsjo_glass_shelf": (1000, 359, 1749, 5, k, "glass"),
        "ivar_pine_shelf": (889, 498, 1791, 4, p, p),
        "kronikor_red_shelf": (603, 349, 905, 3, "b63732", "b63732"),
        "ikea_ps_2026_twin_bay": (1600, 349, 1607, 5, "white_oak", "white_oak"),
        "sagmastare_steel_shelf": (832, 362, 1276, 4, "88a4ab", "88a4ab"),
        "hyllis_galvanized_shelf": (600, 270, 740, 3, s, s),
        "bror_workbench": (1099, 549, 879, 3, k, k),
        "hejne_brace_shelf": (781, 498, 1711, 4, p, p),
        "kolbjorn_utility_shelf": (800, 349, 810, 3, "d4cbb6", "d4cbb6"),
        "omar_chrome_shelf": (921, 359, 1810, 6, "chrome", "chrome"),
        "frosjon_bridge_shelf": (651, 298, 1559, 4, k, k),
        "storedamm_slat_shelf": (600, 279, 711, 3, "acacia", "acacia"),
    }[key]
    t = 32 if frame in (p, "white_oak", "acacia") or key == "bror_workbench" else 18
    x = W / 2 - t / 2 if key != "ikea_ps_2026_twin_bay" else W * 0.235
    y = D / 2 - t / 2
    start = (
        901 if key == "frosjon_bridge_shelf" else 112 if key != "hyllis_galvanized_shelf" else 39
    )
    top = (
        H - 162 if key in ("kronikor_red_shelf", "ivar_pine_shelf", "hejne_brace_shelf") else H - 18
    )

    def span(z):
        return (
            y * (1 - 0.27 * z / H) if key in ("storedamm_slat_shelf", "kronikor_red_shelf") else y
        )

    for a in (-1, 1):
        for b in (-1, 1):
            if key in (
                "omar_chrome_shelf",
                "frosjon_bridge_shelf",
                "fjallbo_curved_shelf",
                "baggebo_wire_shelf",
                "kronikor_red_shelf",
                "storedamm_slat_shelf",
            ):
                rail(m, frame, t * 0.5, (a * x, b * y, 1), (a * x, b * span(H), H))
            else:
                board(m, frame, a * x, b * y, H / 2, t, t, H)
                if key in ("ekenabben_aspen_shelf", "ivar_pine_shelf", "hejne_brace_shelf"):
                    for z in range(53, H - 1, 149):
                        m.cylinder("iron", a * (x + t / 2), b * y, z, 3, 3, "x", 16)
        if key in (
            "ivar_pine_shelf",
            "ikea_ps_2026_twin_bay",
            "hejne_brace_shelf",
            "frosjon_bridge_shelf",
        ):
            for z in (start, H - 28):
                board(m, frame, a * x, 0, z, t, 2 * y, t)
        if key in ("ivar_pine_shelf", "ikea_ps_2026_twin_bay", "hejne_brace_shelf"):
            rail(m, s, 2, (a * x, y, 182), (-a * x, y, H - 188))
    for j in range(n):
        z = start + (top - start) * j / (n - 1)
        depth = span(z) * 2
        if key in ("omar_chrome_shelf", "frosjon_bridge_shelf"):
            for a in (-1, 1):
                for dz in (-8, 8):
                    rail(m, frame, 3, (-x, a * y, z + dz), (x, a * y, z + dz))
                rail(m, frame, 5, (a * x, -y, z), (a * x, y, z))
            for i in range(21):
                u = x * (i - 10) / 10
                rail(m, frame, 2.8, (u, -y, z + 9), (u, y, z + 9))
        elif key == "storedamm_slat_shelf":
            for i in range(7):
                board(m, finish, 0, depth * (i - 3) / 7, z, W - 19, depth / 7 - 5, 23)
            for a in [-1, 1]:
                board(m, finish, a * x, 0, z - 17, 24, depth, 22)
        else:
            mat = (
                "maple"
                if key == "bror_workbench" and j == n - 1
                else k
                if key in ("fjallbo_curved_shelf", "vittsjo_glass_shelf") and j == 0
                else finish
            )
            height = (
                9
                if mat == "glass"
                else 32
                if key in ("bror_workbench", "kolbjorn_utility_shelf")
                else 21
            )
            board(m, mat, 0, 0, z, W - t * 0.8, depth + 4, height)
            if key in (
                "vittsjo_glass_shelf",
                "fjallbo_curved_shelf",
                "sagmastare_steel_shelf",
                "hyllis_galvanized_shelf",
                "kolbjorn_utility_shelf",
                "bror_workbench",
                "baggebo_wire_shelf",
            ):
                for a in [-1, 1]:
                    board(m, frame, 0, a * span(z), z - height / 2, W - 5, 14, 19)
    if key == "kronikor_red_shelf":
        board(m, frame, 0, span(H) - 1, H - 77, W - 3, 14, 153)
    if key == "fjallbo_curved_shelf":
        for a in [-1, 1]:
            rail(m, k, 9, (-x, a * y, H), (x, a * y, H))
        board(m, k, 0, y, H / 2, 18, 18, H)
    if key == "vittsjo_glass_shelf":
        board(m, k, 0, 0, 63, W, D - 4, 16)
