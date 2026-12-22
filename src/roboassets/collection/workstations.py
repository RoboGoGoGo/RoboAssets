"""Writing desks, sit-stand frames, school furniture and gaming stations."""

from .housewares import board, corners, rail


def build(m, key):
    w, k, p, g = "white", "powder", "white_oak", "54685c"

    def box(mat, x, y, z, width, depth, height, edge=3):
        board(m, mat, x, y, z, width, depth, height, edge)

    def post(mat, x, y, h):
        m.cylinder(mat, x, y, h / 2, 21, h)
        m.cylinder("rubber", x, y, 7, 22, 14)
        m.cylinder(mat, x, y, h - 15, 37, 14)

    def cubes(x, y, width, depth, h, n, middle, mat=w, start=0):
        for a in (-1, 1):
            box(mat, x + a * (width - 28) / 2, y, start + h / 2, 28, depth, h)
        for i in range(n + 1):
            box(mat, x, y, start + 14 + i * (h - 28) / n, width - 54, depth, 28)
        if middle:
            box(mat, x, y, start + h / 2, 21, depth - 1, h - 40)

    if key == "ovning_school_cart":
        cubes(0, 0, 540, 330, 643, 2, True, "81a39f", 55)
        for x, y in corners(460, 261):
            m.cylinder(k, x, y, 28, 28, 33, "x")
            m.cylinder("steel", x, y, 28, 11, 39, "x")
        box("81a39f", 128, 0, 540, 249, 320, 275)
        box("81a39f", 0, 149, 393, 519, 23, 601)
        return
    W, D, H, mat = {
        "lagkapten_pedestal_desk": (1200, 600, 730, w),
        "kallax_cube_desk": (1111, 391, 772, w),
        "micke_writing_desk": (1419, 498, 749, w),
        "brytning_green_desk": (1099, 530, 749, g),
        "tonstad_oak_desk": (1400, 749, 749, p),
        "kallax_bookcase_desk": (765, 1200, 730, w),
        "alex_twin_desk": (1000, 479, 759, w),
        "lagkapten_corner_desk": (1600, 550, 730, w),
        "beteshast_pine_desk": (1200, 600, 759, "pine_board"),
        "mullsjo_gaming_station": (1349, 600, 759, "acacia"),
        "langdhopp_extension_desk": (899, 470, 744, w),
        "brytning_hutch_desk": (851, 530, 749, g),
        "fjallbo_mesh_desk": (1400, 698, 749, "black_walnut"),
        "trotten_trestle_desk": (1600, 800, 749, p),
        "mittzon_lift_desk": (1600, 800, 756, "black_walnut"),
        "idasen_split_leg_desk": (1600, 800, 737, k),
        "utespelare_gaming_desk": (1600, 800, 745, "414347"),
        "utvisning_shelf_desk": (1200, 600, 735, k),
        "froskelas_pegboard_desk": (1441, 711, 721, k),
        "huvudspelare_red_frame_desk": (1400, 800, 741, k),
        "flisat_craft_desk": (972, 651, 560, "pine_board"),
        "pahl_school_desk": (959, 581, 655, w),
        "smagora_junior_desk": (930, 511, 700, w),
        "segrare_laptop_table": (1099, 600, 745, k),
    }[key]
    u, v = W / 2 - 44, D / 2 - 41
    h = H - 26
    box(mat, 0, 0, H - 14, W, D, 28, 7)
    if key in ("lagkapten_pedestal_desk", "kallax_bookcase_desk", "lagkapten_corner_desk"):
        for y in (-v, v):
            if key == "lagkapten_pedestal_desk":
                post(w, u, y, h)
            elif key == "kallax_bookcase_desk":
                post(w, y * 0.59, -v, h)
            else:
                post(w, -u, y, h)
                post(w, u, y, h)
        if key == "lagkapten_pedestal_desk":
            x = 201 - W / 2
            box(w, x, 0, h / 2, 364, D - 51, h)
            for i in range(5):
                z = 12 + (i + 0.5) * (h - 21) / 5
                box(w, x, -v - 2, z, 360, 20, (h - 21) / 5 - 4)
                m.oval(k, x, -v - 13, z + 50, 95, 6, 17)
        elif key == "kallax_bookcase_desk":
            cubes(0, D / 2 + 195, 765, 391, 1464, 4, True)
        else:
            box(w, -W / 2 + 235, 600, H - 14, 470, 652, 28)
            for x in (-u, 426 - u):
                post(w, x, 881, h)
    elif key in (
        "kallax_cube_desk",
        "micke_writing_desk",
        "langdhopp_extension_desk",
        "smagora_junior_desk",
    ):
        if key == "kallax_cube_desk":
            cubes(u - 137, 0, 364, D, h, 2, False)
        else:
            box(w, W / 2 - 12, 0, h / 2, 24, D, h)
        box(w, 12 - W / 2, 0, h / 2, 24, D, h)
        if key != "langdhopp_extension_desk":
            box(
                w,
                -190 if key == "kallax_cube_desk" else 0,
                0,
                h - 50,
                W - 398 if key == "kallax_cube_desk" else W - 36,
                D - 12,
                104,
            )
            if key == "micke_writing_desk":
                box(w, 0, -v - 21, h - 51, 4, 39, 99)
        if key in ("langdhopp_extension_desk", "smagora_junior_desk"):
            box(w, 0, v, H + 58, W, 32, 144)
            for a in (-1, 1):
                box(w, a * (W - 26) / 2, 27, H + 51, 26, D - 54, 127, 11)
            if key == "smagora_junior_desk":
                box(w, 0, v, 421, W - 22, 24, 133)
    elif key in (
        "trotten_trestle_desk",
        "mittzon_lift_desk",
        "idasen_split_leg_desk",
        "utespelare_gaming_desk",
        "segrare_laptop_table",
    ):
        c = w if key == "trotten_trestle_desk" else k
        for a in [0] if key == "segrare_laptop_table" else [-1, 1]:
            x = a * (u - 167)
            if key in ("trotten_trestle_desk", "utespelare_gaming_desk"):
                for b in [-1, 1]:
                    rail(m, c, 22, (x, v * b, 0), (x - a * 60, v * 0.55 * b, h))
                box(c, x - 55 * a, 0, h - 15, 94, D - 78, 34)
            else:
                box(c, x, 0, 226, 91, 87, 430)
                box("blackmetal", x, 0, (h + 368) / 2, 75, 74, h - 364)
                box(c, x, 0, h - 11, 122, D - 92, 27)
                if key == "segrare_laptop_table":
                    box(k, 0, 0, 18, 834, 69, 36)
                    for b in [-1, 1]:
                        box(k, 416 * b, 0, 17, 42, D - 25, 34)
                else:
                    box(k, x, 0, 19, 87, D - 81, 38, 10)
                    if key == "idasen_split_leg_desk":
                        for b in [-1, 1]:
                            rail(m, k, 19, (x, 0, 233), (x, b * (v - 29), 24))
        box(c, 0, 0, h - 22, W - 277, 123, 52)
        if key in ("mittzon_lift_desk", "utespelare_gaming_desk", "segrare_laptop_table"):
            box("black", u - 100, -v + 15, h - 11, 121, 89, 27, 7)
        if key == "utespelare_gaming_desk":
            box("mesh", 0, 166, h - 65, 851, 265, 65)
    else:
        c = (
            k
            if key
            in (
                "mullsjo_gaming_station",
                "fjallbo_mesh_desk",
                "utvisning_shelf_desk",
                "froskelas_pegboard_desk",
                "huvudspelare_red_frame_desk",
            )
            else mat
        )
        t = 24 if c in (k, w) else 41
        for x, y in corners(u * 2, v * 2):
            box(c, x, y, h / 2, t, t, h)
            if key == "flisat_craft_desk":
                m.cylinder("3f8e70", x, y, 370, 16, 72, "x")
        for a in (-1, 1):
            for z in [116, h - 17] if key != "tonstad_oak_desk" else [h - 17]:
                box(c, u * a, 0, z, t, 2 * v, t)
        if key not in ("utvisning_shelf_desk", "huvudspelare_red_frame_desk"):
            box(c, 0, v, 141, 2 * u, t, t)
        if key in (
            "brytning_green_desk",
            "tonstad_oak_desk",
            "alex_twin_desk",
            "beteshast_pine_desk",
            "brytning_hutch_desk",
            "flisat_craft_desk",
        ):
            box(mat, 0, 0, h - 50, W - 80, D - 74, 103)
            for a in (-1, 1):
                box(mat, a * u * 0.49, -v - 2, h - 51, u * 0.97, 22, 91)
                box(
                    k if key != "tonstad_oak_desk" else "brass",
                    a * u * 0.49,
                    -v - 16,
                    h - 28,
                    101,
                    11,
                    12,
                    5,
                )
        if key in (
            "brytning_hutch_desk",
            "mullsjo_gaming_station",
            "utvisning_shelf_desk",
            "pahl_school_desk",
            "flisat_craft_desk",
        ):
            height = {
                "brytning_hutch_desk": 147,
                "pahl_school_desk": 390,
                "flisat_craft_desk": 62,
            }.get(key, 137)
            for x in (-u, u):
                box(c, x, v - 77, H + height / 2, t, 191, height)
            box(c, 0, v - 77, H + height, W - 57, 211, 21)
            if key in ("pahl_school_desk", "brytning_hutch_desk"):
                box(c, 0, v, H + height / 2, W - 77, t, height)
                box(c, 0, v - 77, H + height * 0.5, W - 66, 192, 19)
        if key in ("fjallbo_mesh_desk", "mullsjo_gaming_station"):
            for z in (116, 374):
                box(k, u - 150, 0, z, 310, 2 * v, 23)
            if key == "fjallbo_mesh_desk":
                for x in (u, u - 306):
                    box("mesh", x, 0, 390, 15, 2 * v, 654)
                box("mesh", u - 150, v, 390, 300, 13, 647)
            else:
                box(k, u - 150, 0, h - 15, 306, D - 71, 34)
        if key == "huvudspelare_red_frame_desk":
            for a in (-1, 1):
                box("enamel", a * u, 0, h - 22, 29, D, 45)
                rail(m, "enamel", 7, (a * (u - 211), -v, h), (a * u, -v, h - 240))
        if key == "froskelas_pegboard_desk":
            for x in [-u, 0, u]:
                box(k, x, v, H + 216, 24, 24, 441)
            for a in [-1, 1]:
                box("mesh", a * u * 0.5, v - 18, H + 244, u - 18, 23, 379)
                for j in range(8):
                    box(k, a * u * 0.5, v - 31, H + 103 + 40 * j, u - 50, 5, 4)
