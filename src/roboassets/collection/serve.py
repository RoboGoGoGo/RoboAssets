"""Coffee service, cookware, bowls and presentation pieces."""

from math import cos, pi, sin

from .housewares import board, rail, rim, shell, slab, tub, vessel
from .parts import orbit


def build(m, key):
    s, k, g = "steel", "black", "glass"
    if key == "cork_base_coffee_press":
        m.pour(g, 51, 167, 50, 3)
        slab(m, "cork", 8, 54, 16, 5)
        for z in (19, 151):
            m.ring(s, 0, 0, z, 52, 9, 48)
        rail(m, s, 5, (48, 0, 151), (97, 0, 141), (109, 0, 74), (74, 0, 32), (51, 0, 19))
        m.cylinder(s, 0, 0, 111, 3, 154)
        m.cylinder("mesh", 0, 0, 35, 46, 3)
        rim(m, s, 35, 44, 2)
        for x, y in orbit(6, 46):
            rail(m, s, 1, (0, 0, 37), (x, y, 37))
        slab(m, s, 170, 54, 11, 4)
        m.turn("ash", 0, 0, 173, [(0, 0), (9, 0), (14, 29), (11, 31), (0, 31)])
    elif key == "produkt_frother":
        slab(m, k, 148, 16, 104, 12, aspect=0.75)
        m.cylinder(s, 0, 0, 52, 1, 100)
        m.tube(
            s,
            0.52,
            *[
                (
                    (10 + 1.7 * cos(i * pi / 4)) * cos(i * pi / 96),
                    (10 + 1.7 * cos(i * pi / 4)) * sin(i * pi / 96),
                    3 + 1.7 * sin(i * pi / 4),
                )
                for i in range(192)
            ],
            closed=True,
            sides=8,
        )
        rail(m, s, 0.85, (0, 0, 4), (10, 0, 4))
        board(m, "iron", 0, -12, 171, 8, 3, 25, 1)
    elif key == "mavinn_sauce_bowl":
        m.pour("bisque", 64, 73, 25, 4)
        shell(
            m, "espresso", [(58.4, 52), (63.5, 71), (63.5, 72), (62.2, 70), (57.3, 52)], closed=True
        )
        rim(m, "espresso", 72, 63, 1.7)
    elif key in ("skedstor_bail_teapot", "skalryta_glass_teapot", "gladelig_teapot"):
        tea(m, key)
    elif key in ("guldfisk_spice_jar", "citronhaj_spice_mill", "brugdhaj_oil_cruet"):
        oil = key == "brugdhaj_oil_cruet"
        r, h = {
            "guldfisk_spice_jar": (26, 62),
            "citronhaj_spice_mill": (25, 113),
            "brugdhaj_oil_cruet": (34, 153),
        }[key]
        vessel(
            m,
            "bisque" if oil else g,
            [(r - 4, 0), (r, 5), (r, h - 20), (0.95 * r, h - 13), (0.66 * r, h - 4), (0.65 * r, h)],
            gauge=2,
        )
        if oil:
            slab(m, s, h, 21, 9)
            rail(m, s, 4, (0, 0, 152), (0, 0, 185), (-31, 0, 191))
            m.ring(k, 0, 0, 147, 18, 5, 13)
        else:
            slab(
                m,
                s,
                (h + 3 if key == "guldfisk_spice_jar" else h + 19),
                r + 1,
                19 if key == "guldfisk_spice_jar" else 40,
            )
            rim(m, k, h + 5, r + 1, 1)
            if key == "citronhaj_spice_mill":
                slab(m, "iron", 154, 14, 5)
                m.cylinder(s, 0, 0, 158, 4, 6)
    elif key == "aptitlig_turntable":
        slab(m, "ash", 6, 99, 12)
        slab(m, "pine", 19, 140, 15)
        for a in (-1, 1):
            rail(
                m,
                "white",
                3,
                *[
                    (
                        138 * cos(i * pi / 28),
                        a * 138 * sin(i * pi / 28),
                        24 + 19 * sin(i * pi / 28) ** 0.3,
                    )
                    for i in range(29)
                ],
            )
    elif key in (
        "stainless_stockpot",
        "vardagen_casserole",
        "annons_lidded_pot",
        "middagsmat_steel_saucepan",
        "hemlagad_saucepan",
        "klippfisk_frying_pan",
        "guldoring_helper_pan",
    ):
        pan(m, key)
    elif key in (
        "aftonhaj_steel_bowl",
        "gladelig_baking_dish",
        "blomvecklare_pedestal_bowl",
        "mavinn_fluted_bowl",
        "vardagen_mixing_bowl",
    ):
        mat, wall = {
            "aftonhaj_steel_bowl": (
                s,
                [(69, 0), (98, 5), (118, 15), (127, 26), (126, 38), (119, 51)],
            ),
            "gladelig_baking_dish": ("azure", [(72, 0), (84, 4), (97, 16), (101, 35), (102, 51)]),
            "blomvecklare_pedestal_bowl": (
                "b25242",
                [(45, 44), (78, 51), (106, 71), (121, 96), (127, 136)],
            ),
            "mavinn_fluted_bowl": ("moss", [(46, 0), (54, 4), (63, 22), (70, 51)]),
            "vardagen_mixing_bowl": (s, [(46, 0), (58, 4), (89, 72), (114, 120), (120, 127)]),
        }[key]
        if key == "blomvecklare_pedestal_bowl":
            m.ring(mat, 0, 0, 24, 56, 48, 49)
        vessel(
            m,
            mat,
            wall,
            base=51 if key == "blomvecklare_pedestal_bowl" else 6,
            flutes=12 if key == "mavinn_fluted_bowl" else 0,
            relief=0.042 if key == "mavinn_fluted_bowl" else 0,
        )
        if key == "gladelig_baking_dish":
            rim(m, "713421", 50, 101, 2)
        if key == "aftonhaj_steel_bowl":
            rim(m, s, 4, 90, 3)
        if key == "vardagen_mixing_bowl":
            rim(m, s, 126, 119, 2.5)
        if key == "mavinn_fluted_bowl":
            rim(m, "moss", 1, 46, 2)
    elif key == "arv_cake_dome":
        shell(
            m,
            g,
            [
                (81, 0),
                (83, 4),
                (56, 10),
                (21, 23),
                (15, 32),
                (15, 57),
                (38, 68),
                (137, 79),
                (140, 85),
                (137, 88),
                (18, 87),
            ],
        )
        shell(
            m,
            g,
            [
                (117, 87),
                (125, 91),
                (126, 98),
                (123, 134),
                (115, 162),
                (99, 181),
                (72, 195),
                (32, 201),
                (6, 202),
                (8, 198),
                (61, 193),
                (96, 178),
                (115, 152),
                (121, 128),
                (122, 96),
                (116, 94),
            ],
            closed=True,
        )
        m.oval(g, 0, 0, 213, 33, 33, 32)
        rim(m, g, 86, 136, 3)
        for x, y in orbit(30, 132):
            m.oval(g, x, y, 87, 7, 7, 6)
    elif key == "fullspackad_tiered_tray":
        for z in (12, 147):
            tub(m, "ash", 0, 0, z, 265, 199, 25, 7, 3)
        for x in (-135, 135):
            rail(m, k, 4, (x, -90, 0), (x, -14, 273), (x, 14, 273), (x, 90, 0))
        m.cylinder("ash", 0, 0, 265, 13, 278, "x")
    else:
        for j in range(8):
            board(m, "pine", (j - 3.5) * 23, 0, 9, 18, 201, 18, 4)
        rail(m, "d02828", 2, (82, 68, 9), (-142, 68, 9), (-179, 0, 9), (-142, -68, 9), (82, -68, 9))


def tea(m, key):
    mat, r, h = {
        "skedstor_bail_teapot": ("dotware", 83, 107),
        "skalryta_glass_teapot": ("glass", 89, 91),
        "gladelig_teapot": ("bcb7a7", 81, 113),
    }[key]
    glass = key == "skalryta_glass_teapot"
    vessel(
        m,
        mat,
        [(r * 0.64, 0), (r * 0.85, 9), (r, 29), (r, h * 0.61), (r * 0.79, h - 8), (r * 0.65, h)],
        gauge=4,
        flutes=22 if glass else 0,
        relief=0.017 if glass else 0,
    )
    shell(
        m,
        ("ceramic" if key == "skedstor_bail_teapot" else mat),
        [(21, 0), (22, 22), (13, 57), (12, 77), (9, 77), (9, 59), (16, 21), (15, 0)],
        pos=(-r * 0.83, 0, h * 0.42),
        axis=(-0.83, 0, 0.9),
        closed=True,
    )
    slab(m, "edc744" if key == "skedstor_bail_teapot" else mat, h + 3, r * 0.7, 10, 4)
    if key == "skedstor_bail_teapot":
        rim(m, "azure", 8, 68, 4)
        for side in (-1, 1):
            m.cylinder("steel", 0, side * 83, 78, 6, 21, "y")
        rail(
            m,
            "steel",
            3,
            *[(0, 90 * cos(j * pi / 36), 78 + 95 * sin(j * pi / 36)) for j in range(37)],
        )
        m.oval("black", 0, 0, 122, 26, 26, 23)
    else:
        rail(
            m,
            mat,
            7,
            (r * 0.71, 0, h - 9),
            (r + 46, 0, h),
            (r + 60, 0, 66),
            (r + 33, 0, 31),
            (r * 0.88, 0, 23),
        )
        m.oval(mat, 0, 0, h + 13, 39, 39, 16)
        rim(m, mat, h + 5, r * 0.68, 2)


def pan(m, key):
    s, k = "steel", "black"
    r, h, base, mat = {
        "stainless_stockpot": (140, 178, 129, s),
        "vardagen_casserole": (115, 76, 91, "blush"),
        "annons_lidded_pot": (101, 102, 91, s),
        "middagsmat_steel_saucepan": (89, 89, 81, s),
        "hemlagad_saucepan": (95, 89, 88, "blackmetal"),
        "klippfisk_frying_pan": (139, 51, 103, "azure"),
        "guldoring_helper_pan": (165, 51, 122, "iron"),
    }[key]
    vessel(m, mat, [(base - 5, 0), (base, 4), (base + 5, 11), (r - 3, h * 0.74), (r, h)], gauge=4)
    rim(m, mat, h, r, 2)
    slab(m, s, -1, base - 6, 4)
    if key in (
        "stainless_stockpot",
        "vardagen_casserole",
        "annons_lidded_pot",
        "guldoring_helper_pan",
    ):
        for a in (-1,) if key == "guldoring_helper_pan" else (-1, 1):
            rail(
                m,
                mat if key != "annons_lidded_pot" else k,
                7,
                (a * (r - 13), -35, h - 17),
                (a * (r + 44), -45, h - 6),
                (a * (r + 54), 0, h + 1),
                (a * (r + 44), 45, h - 6),
                (a * (r - 13), 35, h - 17),
            )
            for y in (-35, 35):
                m.cylinder(mat, (r - 6) * a, y, h - 17, 10, 28, "x")
    if key in (
        "middagsmat_steel_saucepan",
        "hemlagad_saucepan",
        "klippfisk_frying_pan",
        "guldoring_helper_pan",
    ):
        rail(m, s, 11, (r - 8, 0, h - 17), (r + 45, 0, h))
        rail(
            m,
            "walnut" if key == "klippfisk_frying_pan" else k,
            14,
            (r + 29, 0, h - 4),
            (r + 193, 0, h + 26),
        )
        m.loop(s, r + 194, 0, h + 26, 31, 20, 4)
        for y in (-9, 9):
            m.cylinder(s, r - 5, y, h - 18, 5, 17, "x")
    if key not in ("klippfisk_frying_pan", "guldoring_helper_pan"):
        lid = mat if key in ("stainless_stockpot", "vardagen_casserole") else "glass"
        shell(
            m,
            lid,
            [
                (r - 7, h - 4),
                (r + 1, h),
                (r, h + 4),
                (r * 0.78, h + 12),
                (r * 0.42, h + 18),
                (9, h + 19),
                (9, h + 15),
                (r * 0.49, h + 13),
                (r * 0.84, h + 6),
                (r - 11, h - 2),
            ],
            closed=True,
        )
        rim(m, s if lid == "glass" else mat, h + 2, r, 2)
        m.cylinder(lid, 0, 0, h + 17, 12, 4)
        if key == "vardagen_casserole":
            for i in (42, 67, 86):
                rim(m, mat, h + 19.5 - i * 0.094 + (0.45 if i == 67 else 0), i, 2)
        if key == "stainless_stockpot":
            rail(m, s, 6, (-38, 0, h + 12), (-26, 0, h + 49), (26, 0, h + 49), (38, 0, h + 12))
        else:
            m.cylinder(s, 0, 0, h + 24, 12, 19)
            slab(m, s if key == "vardagen_casserole" else k, h + 36, 26, 14, 5)
