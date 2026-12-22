"""Preparation islands, mobile carts, draining racks and kitchen accessories."""

from .housewares import board, corners, rail, slab, tub, vessel


def build(m, key):
    w, k, p, s = "white", "powder", "pine_board", "steel"
    if key in (
        "tornviken_prep_island",
        "vadholma_black_island",
        "forhoja_chef_cart",
        "rimforsa_steel_island",
        "bekvam_pine_cart",
        "resaro_drop_cart",
        "vadholma_hanging_island",
        "kungsfors_steel_cart",
    ):
        W, D, H, c, top = {
            "tornviken_prep_island": (1260, 772, 899, "ede8dd", "acacia"),
            "vadholma_black_island": (1260, 791, 899, k, "acacia"),
            "forhoja_chef_cart": (1000, 429, 899, p, p),
            "rimforsa_steel_island": (1200, 651, 921, s, "acacia"),
            "bekvam_pine_cart": (581, 498, 851, p, p),
            "resaro_drop_cart": (641, 629, 911, p, p),
            "vadholma_hanging_island": (1260, 791, 899, k, "acacia"),
            "kungsfors_steel_cart": (600, 400, 899, s, s),
        }[key]
        x = W / 2 - 61
        y = D / 2 - 49
        wheels = key in ("forhoja_chef_cart", "bekvam_pine_cart", "kungsfors_steel_cart")
        for a, b in corners(x * 2, y * 2):
            low = 69 if wheels and (a < 0 or key == "kungsfors_steel_cart") else 0
            board(m, c, a, b, (H + low - 21) / 2, 39, 39, H - low - 21)
            if low:
                m.cylinder("rubber", a, b, 41, 41, 27, "y")
                m.cylinder(s, a, b, 41, 19, 38, "y")
        board(m, top, 0, 0, H - 21, W, D, 42, 5)
        if key != "kungsfors_steel_cart":
            for j in range(1, 9):
                board(
                    m,
                    "wood" if key == "rimforsa_steel_island" else "black_walnut",
                    0,
                    D * (j / 9 - 0.5),
                    H,
                    W - 7,
                    1.3,
                    1.2,
                    0.4,
                )
        if key in ("tornviken_prep_island", "kungsfors_steel_cart"):
            board(m, c, 0, y, H / 2 + 33, W - 69, 18, H - 125)
            for a in [-1, 1]:
                if key == "tornviken_prep_island":
                    board(m, c, x * a, 0, H / 2 + 33, 21, D - 99, H - 120)
                else:
                    for i in range(4):
                        rail(m, s, 6, (a * x, -y, H - 98 - i * 44), (a * x, y, H - 98 - i * 44))
        for z in [142, H * 0.49]:
            if key in ("tornviken_prep_island", "kungsfors_steel_cart"):
                board(m, top if key == "tornviken_prep_island" else s, 0, 0, z, W - 91, D - 66, 28)
                for a in [-1, 1]:
                    board(m, c, 0, a * y, z + 7, W - 94, 21, 47)
            else:
                for a in [-1, 1]:
                    board(m, c, 0, y * a, z, W - 106, 31, 39)
                n = 12 if key == "rimforsa_steel_island" else round(W / 67)
                for i in range(n):
                    u = (W - 92) * ((i + 0.5) / n - 0.5)
                    if key == "rimforsa_steel_island":
                        rail(m, s, 7, (u, -y, z + 21), (u, y, z + 21))
                    else:
                        board(m, c, u, 0, z + 27, (W - 92) / n - 12, D - 99, 17)
        if key in ("forhoja_chef_cart", "rimforsa_steel_island"):
            for a in [-1, 1]:
                u = a * x / 2
                board(
                    m,
                    w if key == "rimforsa_steel_island" else p,
                    u,
                    0,
                    H - 107,
                    x - 16,
                    D - 93,
                    141,
                )
                if key == "forhoja_chef_cart":
                    m.oval(k, u, -y, H - 72, 32, 18, 26)
                else:
                    rail(
                        m,
                        s,
                        7,
                        (u - 119, -y + 21, H - 101),
                        (u - 119, -y - 28, H - 101),
                        (u + 119, -y - 28, H - 101),
                        (u + 119, -y + 21, H - 101),
                    )
        if key == "vadholma_hanging_island":
            rail(
                m,
                k,
                16,
                (-x, y, H - 8),
                (-x, y, H + 736),
                (-x, y, H + 806),
                (x, y, H + 806),
                (x, y, H + 736),
                (x, y, H - 8),
            )
            m.cylinder(k, 0, y, H + 594, 13, W - 104, "x")
            for i in range(-5, 6):
                rail(
                    m,
                    k,
                    4,
                    (91 * i, y + 17, H + 553),
                    (91 * i, y, H + 622),
                    (91 * i, y - 24, H + 582),
                    (91 * i, y - 13, H + 509),
                    (91 * i, y - 39, H + 512),
                )
        if key == "resaro_drop_cart":
            for a in (-1, 1):
                board(m, p, a * (W / 2 + 147), 0, H - 21, 296, D - 6, 38)
                board(m, p, a * (W / 2 + 251), 0, (H - 42) / 2, 41, 50, H - 42)
                board(m, p, a * (W / 2 + 79), 0, H - 70, 359, 50, 58)
        return
    if key in (
        "raskog_lid_cart",
        "vesken_narrow_cart",
        "nissafors_utility_cart",
        "raskog_tub_cart",
        "juttersbo_round_cart",
        "hornavan_wire_cart",
    ):
        W, D, H, c = {
            "raskog_lid_cart": (381, 279, 610, "818575"),
            "vesken_narrow_cart": (540, 181, 711, w),
            "nissafors_utility_cart": (505, 298, 829, k),
            "raskog_tub_cart": (381, 279, 610, "edc3b1"),
            "juttersbo_round_cart": (359, 359, 860, "52594b"),
            "hornavan_wire_cart": (479, 260, 772, w),
        }[key]
        round_trays = key == "juttersbo_round_cart"
        x = W / 2 - 25
        y = D / 2 - 18
        for a, b in corners(2 * x, 2 * y):
            if round_trays:
                a, b = a * 0.68, b * 0.68
            m.cylinder(k if c != w else "c5c4be", a, b, 27, 27, 22, "y")
            m.cylinder(s, a, b, 27, 12, 28, "y")
            m.cylinder(s, a, b, 58, 10, 41)
            if not round_trays:
                m.cylinder(c, a, b, (H + 46) / 2, 11, H - 69)
        end = H - 190 if round_trays else H - 82
        for z in (72, (end + 72) / 2, end):
            if round_trays:
                vessel(m, c, [(152, 0), (179, 12), (179, 48)], pos=(0, 0, z), gauge=6)
            elif key in ("raskog_lid_cart", "raskog_tub_cart"):
                vessel(
                    m,
                    c,
                    [(166, 0), (186, 12), (189, 72)],
                    pos=(0, 0, z),
                    power=0.33,
                    aspect=D / W,
                    gauge=5,
                )
            elif key == "hornavan_wire_cart":
                board(m, c, 0, 0, z, W, D, 11)
                for a in (-1, 1):
                    for height in (19, 51):
                        rail(m, c, 4, (-x, a * y, z + height), (x, a * y, z + height))
                        rail(m, c, 4, (a * x, -y, z + height), (a * x, y, z + height))
                    for index in range(-6, 7):
                        m.cylinder(c, index * 30, a * y, z + 25, 2.7, 54)
            else:
                tub(m, c, 0, 0, z, W, D, 58 if key != "nissafors_utility_cart" else 36, 9)
        if key == "raskog_lid_cart":
            slab(m, p, H - 7, W / 2, 14, 4, aspect=D / W, power=0.32)
        if round_trays:
            rail(
                m,
                c,
                11,
                (-166, 0, 73),
                (-166, 0, H - 52),
                (0, 0, H + 64),
                (166, 0, H - 52),
                (166, 0, 73),
            )
        if key in ("nissafors_utility_cart", "hornavan_wire_cart"):
            for a in [-1, 1]:
                rail(
                    m,
                    c,
                    11,
                    (a * x, y, H - 49),
                    (a * x, y, H + 9),
                    (a * x, -y, H + 9),
                    (a * x, -y, H - 49),
                )
        return
    if key in ("aptitlig_bamboo_board", "stolthet_elevated_board", "artistisk_paddle_board"):
        if key == "artistisk_paddle_board":
            m.plate(
                "acacia",
                [
                    (-257, -27),
                    (-195, -22),
                    (-148, -111),
                    (211, -123),
                    (258, -114),
                    (282, -82),
                    (282, 85),
                    (251, 112),
                    (212, 121),
                    (-143, 113),
                    (-196, 23),
                    (-257, 27),
                ],
                13,
                25,
                edge=8,
            )
            m.ring("black_walnut", -274, 0, 13, 32, 25, 12)
            for j in [-1, 1]:
                board(m, "black_walnut", 53, j * 61, 25, 391, 4, 2)
        else:
            W, D, H = (451, 279, 31) if key == "aptitlig_bamboo_board" else (349, 222, 83)
            board(m, "white_oak", 0, 0, H - 13, W, D, 26, 9)
            for j in range(10):
                board(
                    m, p if j % 3 else "reed", 0, D * 0.094 * (j - 4.5), H, W - 11, D * 0.093, 2, 1
                )
            if key == "stolthet_elevated_board":
                for x in (-113, 113):
                    board(m, p, x, 0, 29, 31, D - 31, 58, 4)
            else:
                board(m, "acacia", 0, -128, 6, 437, 16, 12)
    elif key == "resgods_lap_tray":
        tub(m, "white_oak", 0, 0, 209, 521, 292, 44, 13)
        for a in [-1, 1]:
            rail(
                m,
                p,
                12,
                (a * 209, -117, 220),
                (a * 303, -117, 9),
                (a * 303, 117, 9),
                (a * 209, 117, 220),
            )
            m.cylinder("chrome", a * 217, 0, 217, 7, 291, "y")
    elif key == "uppdatera_cutlery_tray":
        tub(m, "white_oak", 0, 0, 0, 371, 495, 57, 9)
        for x in (-103, -21, 61):
            board(m, p, x, 0, 29, 8, 481, 50)
        board(m, p, -63, 91, 33, 248, 9, 47)
    else:
        drainer(m, key)


def drainer(m, key):
    c = (
        "powder"
        if key in ("kvot_folding_rack", "rinnig_plate_stand")
        else "white_oak"
        if key == "ostbit_peg_rack"
        else "steel"
    )
    W, D, H, n = {
        "kvot_folding_rack": (479, 289, 229, 20),
        "ordning_tall_drainer": (498, 270, 359, 22),
        "ostbit_peg_rack": (279, 127, 76, 7),
        "kungsfors_steel_rack": (597, 298, 102, 28),
        "rinnig_plate_stand": (279, 102, 76, 10),
        "valvardad_bail_rack": (318, 121, 159, 12),
    }[key]
    x, y = W / 2 - 9, D / 2 - 12
    if key == "ostbit_peg_rack":
        for a in [-1, 1]:
            board(m, c, 0, a * y, 9, W, 19, 18)
            for i in range(-3, 4):
                m.cylinder(c, i * 42, a * y, 42, 6, 68)
            board(m, c, a * 76, 0, 8, 12, D - 18, 12)
        return
    if key in ("ordning_tall_drainer", "kungsfors_steel_rack"):
        tub(m, c, 0, 0, 0, W, D, 29, 6)
    if key == "kvot_folding_rack":
        for a in [-1, 1]:
            for b in [-1, 1]:
                rail(m, c, 6, (a * x, b * y, 3), (a * x, -b * y, H))
        for a in [-1, 1]:
            rail(m, c, 6, (-x, a * y, H), (x, a * y, H))
            rail(m, c, 5, (-x, a * y * 0.45, 61), (x, a * y * 0.45, 61))
        for i in range(n):
            u = 2 * x * (i / (n - 1) - 0.5)
            rail(m, c, 3, (u, -y, H), (u, 0, 74), (u, 0, 74 + 4), (u, y, H))
        return
    z = 176 if key == "ordning_tall_drainer" else 18
    for a in [-1, 1]:
        if key == "ordning_tall_drainer":
            rail(m, c, 6, (x * a, -y, 5), (x * a, -y, H), (x * a, y, H), (x * a, y, 5))
        else:
            rail(m, c, 4, (x * a, -y, z), (x * a, y, z))
        rail(m, c, 5, (-x, a * y, z), (x, a * y, z))
    for i in range(n):
        u = (W - 45) * (i / (n - 1) - 0.5)
        top = 81 if key == "valvardad_bail_rack" and i not in (0, n - 1) else H - 7
        rail(m, c, 3, (u, -y, z), (u - 19, -y, top), (u - 19, y, top), (u, y, z))
