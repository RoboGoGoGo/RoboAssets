"""Desktop fittings, storage vessels, open racks and carts."""

from math import pi, sin

from .housewares import board, cane, corners, rail, rim, shell, slab, tub, vessel
from .parts import orbit


def build(m, key):
    w, k, s, p, a = "white", "powder", "steel", "paperboard", "ash"
    if key == "elloven_monitor_stand":
        for side in (-1, 1):
            board(m, w, side * 231, 0, 49, 8, 260, 98)
        board(m, w, 0, 0, 98, 470, 260, 8)
        board(m, w, 0, 0, 52, 462, 251, 7)
        board(m, a, 0, -121, 72, 447, 14, 34)
        board(m, k, 0, -129, 84, 53, 3, 11, 1)
        tub(m, w, 0, 0, 55, 447, 229, 29, 6)
    elif key == "forsasong_cable_tray":
        mat = "bd272b"
        for z in (38, 115):
            board(m, mat, 0, 38, z, 380, 8, 11)
        board(m, mat, 0, -1, 32, 381, 103, 7)
        board(m, mat, 0, -50, 45, 381, 7, 24)
        for j in range(-26, 27):
            rail(m, mat, 1.6, (7 * j, 38, 38), (7 * j, 38, 115))
        for x in (-143, 143):
            board(m, mat, x, 45, 98, 23, 7, 137)
            board(m, mat, x, 14, 164, 23, 69, 14)
            m.cylinder(s, x, 12, 121, 3, 72)
            slab(m, k, 87, 12, 9, 2, x, 12)
    elif key == "lanespelare_riser":
        for x, y in corners(835, 151):
            rail(m, k, 9, (x, y, 0), (x, y, 119))
            m.cylinder("rubber", x, y, 6, 12, 12)
        for y in (-86, 86):
            board(m, k, 0, y, 125, 974, 18, 29)
        for x in range(-480, 481, 16):
            board(m, k, x, 0, 129, 11, 167, 14)
    elif key == "bergenes_phone_dock":
        board(m, a, 0, 0, 4, 83, 127, 8, 3)
        for y, d in [(-54, 19), (-4, 55), (51, 25)]:
            board(m, a, 0, y, 13, 83, d, 14, 3)
    elif key == "mojlighet_headset_stand":
        c = "ef7f23"
        board(m, c, 0, 0, 3, 93, 145, 6)
        board(m, c, 0, -68, 17, 93, 7, 32)
        m.plate(c, [(-46, 5), (46, 5), (16, 241), (-5, 241)], 66, 7, side=True, edge=2)
        m.cylinder(c, 0, 37, 236, 7, 61, "y")
        m.cylinder(c, 0, 7, 236, 11, 7, "y")
    elif key in ("gardesgard_box", "gardesgard_drawers"):
        if key == "gardesgard_box":
            tub(m, p, 0, 0, 0, 248, 349, 147, 6)
            board(m, p, 0, 0, 151, 252, 355, 16)
            board(m, "382924", 0, -175, 126, 57, 3, 23)
        else:
            for z in (3, 79, 156):
                board(m, p, 0, 0, z, 159, 248, 6)
            for x in (-77, 77):
                board(m, p, x, 0, 80, 5, 248, 155)
            for z in (6, 82):
                tub(m, p, 0, 0, z, 146, 244, 68, 6, 1)
                board(m, "382924", 0, -123, z + 58, 35, 3, 19)
    elif key == "gardesgard_magazine_file":
        for x in (-48, 48):
            m.sculpt(p, _file_side, x)
        board(m, p, 0, 0, 3, 99, 248, 6)
        board(m, p, 0, 121, 155, 98, 6, 310)
        board(m, p, 0, -121, 98, 98, 6, 196)
        m.cylinder("espresso", 0, -124, 42, 15, 2, "y")
    elif key in ("branas_rattan_cube", "rosjon_basket"):
        large = key == "branas_rattan_cube"
        W, D, H = (304, 327, 303) if large else (168, 231, 144)
        mat = "reed" if large else "espresso"
        cane(m, mat, 0, 0, 6, W, D, H, 19 if large else 14)
        for a0 in (-1, 1):
            board(m, mat, 0, a0 * D / 2, H + 7, W * 0.84, 15, 17, 6)
            if large:
                board(m, "espresso", 0, a0 * (D / 2 + 13), H - 31, 99, 5, 31)
    elif key == "risatorp_basket":
        slab(m, w, 3, 116, 6, aspect=1.03, power=0.35)
        for z in (13, 57, 101, 164):
            shell(
                m,
                w,
                [(119, z), (119, z + 6), (115, z + 6), (115, z)],
                closed=True,
                aspect=1.04,
                power=0.35,
            )
        for x, y in orbit(76, 1):
            dx, dy = [v / abs(v) ** 0.65 if abs(v) > 1e-6 else 0 for v in (x, y)]
            rail(m, w, 1.85, (115 * dx, 119 * dy, 4), (118 * dx, 123 * dy, 167))
        rail(m, a, 9, (-126, 0, 133), (-128, 0, 286), (128, 0, 286), (126, 0, 133))
        m.cylinder(s, -126, 0, 139, 8, 19, "x")
        m.cylinder(s, 126, 0, 139, 8, 19, "x")
    elif key == "dry_food_canister":
        vessel(m, "glass", [(81, 0), (86, 9), (89, 165)], aspect=0.43, power=0.44)
        slab(m, w, 168, 90, 17, 6, aspect=0.43, power=0.44)
        slab(m, "d6d8d4", 178, 33, 5, 2, -48)
    elif key == "betthaj_ribbed_tin":
        vessel(m, s, [(47, 0), (51, 5), (51, 71)], flutes=35, relief=0.019)
        rim(m, s, 4, 51)
        rim(m, s, 71, 52)
        slab(m, s, 73, 51, 4)
        m.ring(s, 0, 0, 77, 14, 9, 11)
    elif key == "vinterfint_clamp_jar":
        vessel(
            m,
            "oliveglass",
            [(43, 0), (50, 9), (51, 121), (47, 135), (41, 143), (42, 158)],
            flutes=45,
            relief=0.017,
        )
        slab(m, "oliveglass", 163, 46, 17, 6)
        for z in (148, 159):
            rim(m, s, z, 43, 2)
        rail(m, s, 1.8, (41, -17, 148), (57, -15, 115), (58, 14, 115), (41, 17, 148))
        rail(m, s, 1.6, (55, 0, 125), (50, 0, 163), (34, 0, 168))
    else:
        racks(m, key)


def _file_side(x):
    from .forms import _strip

    return _strip(
        [
            [
                (u, y, z)
                for y, z in [(-124, 0), (124, 0), (124, 311), (62, 311), (-87, 197), (-124, 197)]
            ]
            for u in (x - 2, x + 2)
        ],
        ends=True,
    )


def racks(m, key):
    k, s, a = "powder", "steel", "ash"
    if key in ("tjusig_shoe_rack", "mackapar_coat_rack"):
        tall = key == "mackapar_coat_rack"
        mat = "white" if tall else k
        for x in (-377, 377):
            for y in (-141, 141):
                board(m, mat, x, y, 182, 29, 32, 365)
            for z in (88, 298):
                board(m, mat, x, 0, z, 32, 317, 52)
            if tall:
                rail(m, mat, 10, (x, -141, 319), (x, -141, 1993), (x, 129, 1993), (x, 129, 314))
        for z in (94, 302):
            for y in range(-127, 128, 42):
                m.cylinder(s if not tall else mat, 0, y, z, 9, 759, "x")
        if tall:
            board(m, mat, 0, 124, 1550, 763, 22, 39)
            for i in range(-3, 4):
                rail(m, mat, 7, (i * 104, 121, 1550), (i * 104, 65, 1544), (i * 104, 62, 1576))
            for x in (-377, 377):
                board(m, mat, x, 0, 1980, 25, 295, 24)
            for y in range(-130, 131, 65):
                m.cylinder(mat, 0, y, 1980, 9, 762, "x")
    elif key == "turbo_garment_rail":
        rail(
            m,
            k,
            16,
            (-561, 0, 59),
            (-561, 0, 1469),
            (-501, 0, 1469),
            (501, 0, 1469),
            (561, 0, 1469),
            (561, 0, 59),
        )
        rail(m, k, 16, (-561, 0, 93), (561, 0, 93))
        for x in (-561, 561):
            for y in (-281, 281):
                rail(m, k, 15, (x, 0, 741), (x, y, 30))
                m.cylinder(k, x, y, 25, 24, 31, "x")
    elif key in ("tjusig_tree_hook", "tjusig_door_rail"):
        if key == "tjusig_tree_hook":
            board(m, k, 0, 0, 390, 45, 32, 780)
            for j in range(5):
                rail(m, k, 16, (0, 0, 83 + j * 132), (83 * (-1) ** j, 0, 206 + j * 132))
        else:
            board(m, k, 0, 0, 43, 597, 25, 43)
            for i in range(-2, 3):
                m.cylinder(s, i * 125, -23, 43, 6, 26, "y")
                m.cylinder(s, i * 125, -37, 43, 13, 7, "y")
            for x in (-266, 266):
                rail(m, s, 3, (x, 0, 52), (x, 0, 95), (x, 41, 95), (x, 41, 70))
    elif key == "alganas_coat_stand":
        vessel(m, k, [(116, 0), (121, 6), (162, 323)], gauge=6, base=14)
        m.cylinder(k, 0, 0, 865, 16, 1730)
        for j, (x, y) in enumerate(orbit(8, 119)):
            z = 814 + 109 * j
            rail(m, k, 9, (0, 0, z), (x, y, z), (x, y, z + 103))
            m.oval(k, x, y, z + 104, 27, 27, 29)
    elif key == "haddarp_step_stool":
        for x, y in corners(350, 333):
            rail(m, k, 16, (x, y, 0), (x * 0.8, y * 0.67 + 34, 452))
        for z, y, d in [(203, -52, 240), (451, 39, 249)]:
            board(m, k, 0, y, z, 347, d, 35, 6)
            for x in (-143, 143):
                board(m, k, x, y, z - 29, 22, d, 29)
    elif key == "stegesund_cart":
        for z in (86, 376, 688):
            tub(m, a, 0, 0, z, 401, 315, 67, 12, 3)
        for x, y in corners(382, 295):
            board(m, a, x, y, 425, 27, 28, 682)
            m.cylinder(k, x, y, 34, 33, 19, "x")
            m.cylinder(s, x, y, 34, 11, 31, "x")
            board(m, s, x, y, 78, 15, 15, 68)
        rail(m, a, 13, (-192, 134, 735), (-192, 137, 784), (193, 137, 784), (193, 137, 735))
    elif key == "knockla_pedal_bin":
        shell(m, k, [(211, 15), (233, 45), (236, 586)], aspect=0.62, power=0.19)
        slab(m, "black", 592, 240, 39, 13, aspect=0.62, power=0.2)
        board(m, s, 0, -138, 34, 161, 74, 26, 10)
        board(m, k, 0, 132, 570, 265, 38, 52)
    else:
        tall = key == "ivar_bottle_shelf"
        mat = "pine"
        w, d, h = (851, 261, 1240) if tall else (301, 264, 339)
        for x, y in corners(w, d):
            board(m, mat, x, y, h / 2, 26, 25, h)
        for x in (-w / 2, w / 2):
            for z in (76, h - 44):
                board(m, mat, x, 0, z, 26, d, 29)
        for z in range(146, 1210, 190) if tall else (41, 151, 261):
            for y in (-d / 2, d / 2):
                if tall:
                    m.tube(
                        "iron",
                        5,
                        *[
                            ((i / 96 - 0.5) * w, y, z + 15 * sin(i * pi / 6 + pi / 2))
                            for i in range(97)
                        ],
                        sides=9,
                    )
                else:
                    board(m, mat, 0, y, z, w, 22, 26)
                    for x in (-52, 52):
                        board(m, mat, x, y, z + 18, 13, 23, 19)
            if tall:
                for x in (-399, 399):
                    rail(m, "iron", 5, (x, -130, z + 8), (x, 130, z + 8))
