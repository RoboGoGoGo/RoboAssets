"""Candle sockets, lantern cages, handles, chimneys and glass cups."""

from math import pi, sin

from .housewares import board, rail, rim, shell, slab, vessel
from .parts import orbit


def build(m, key):
    k, b, g, w = "powder", "brass", "glass", "ceramic"
    if key in (
        "finsmak_ribbed_tealight",
        "bladfagel_petal_holder",
        "smanackros_flower_holder",
        "finsmak_fluted_stick",
        "bladfagel_scalloped_dish",
        "raffelbjork_prism_holder",
        "snorptrad_hurricane",
    ):
        mat, r, h, n, f = {
            "finsmak_ribbed_tealight": (g, 25, 38, 26, 0.025),
            "bladfagel_petal_holder": ("blush", 33, 32, 6, 0.094),
            "smanackros_flower_holder": ("opal", 36, 57, 12, 0.066),
            "finsmak_fluted_stick": ("celadon", 26, 38, 32, 0.027),
            "bladfagel_scalloped_dish": (g, 51, 13, 10, 0.065),
            "raffelbjork_prism_holder": (g, 34, 51, 24, 0.034),
            "snorptrad_hurricane": (g, 50, 76, 45, 0.014),
        }[key]
        vessel(
            m,
            mat,
            [(r * 0.78, 0), (r * 0.93, 3), (r * 0.97, h * 0.48), (r, h)],
            base=4,
            gauge=2.6,
            flutes=n,
            relief=f,
        )
        if key in ("finsmak_ribbed_tealight", "bladfagel_petal_holder", "smanackros_flower_holder"):
            slab(m, "steel", 11, 18, 15, 1)
            slab(m, "cotton", 18, 17, 4, 1)
            m.cylinder(k, 0, 0, 22, 0.8, 6)
        if key == "bladfagel_scalloped_dish":
            rim(m, g, 1, 39, 1.8)
        if key == "finsmak_fluted_stick":
            shell(
                m,
                mat,
                [(39, 0), (41, 4), (39, 9), (24, 17), (20, 17), (19, 0)],
                closed=True,
                flutes=36,
                relief=0.024,
            )
        if key == "snorptrad_hurricane":
            slab(m, b, 14, 51, 28, 4)
        if key == "raffelbjork_prism_holder":
            rim(m, "chrome", 50, 33, 1.2)
    elif key in (
        "silverparon_double_taper",
        "kungstarna_champagne_holder",
        "blomster_rose_stick",
        "vinterfint_candelabra",
        "snoduva_arch_holder",
    ):
        mat = {
            "silverparon_double_taper": "chrome",
            "kungstarna_champagne_holder": b,
            "snoduva_arch_holder": "chrome",
            "blomster_rose_stick": "bd9398",
            "vinterfint_candelabra": "91222b",
        }[key]
        if key == "silverparon_double_taper":
            rail(
                m,
                mat,
                2.3,
                (-72, 41, 169),
                (-72, 41, 12),
                (-72, 41, 2),
                (-76, -49, 2),
                (11, 70, 2),
                (32, -75, 2),
                (76, -47, 2),
                (76, -47, 12),
                (76, -47, 180),
            )
            for x, y, z in [(-72, 41, 167), (76, -47, 180)]:
                vessel(m, mat, [(15, 0), (17, 6), (14, 30)], pos=(x, y, z))
        elif key == "snoduva_arch_holder":
            for x, y in orbit(3, 62):
                rail(m, mat, 9, (x, y, 0), (x, y, 46), (0, 0, 74), (0, 0, 115))
            rail(m, mat, 10, (-55, 0, 211), (-55, 0, 103), (0, 0, 91), (55, 0, 104), (55, 0, 233))
            for a, z in [(-1, 192), (1, 215)]:
                vessel(m, mat, [(12, 0), (14, 33)], pos=(a * 55, 0, z), gauge=2)
        else:
            r, h = {
                "kungstarna_champagne_holder": (44, 184),
                "blomster_rose_stick": (60, 210),
                "vinterfint_candelabra": (45, 241),
            }[key]
            shell(m, mat, [(r, 0), (r, 3), (r * 0.3, 6), (5, 11), (3, h - 41), (12, h - 38)])
            if key == "vinterfint_candelabra":
                for a in (-1, 1):
                    m.plate(
                        mat,
                        [
                            (0, 201),
                            (50 * a, 182),
                            (93 * a, 178),
                            (143 * a, 188),
                            (174 * a, 201),
                            (143 * a, 180),
                            (93 * a, 162),
                            (50 * a, 171),
                        ],
                        0,
                        4,
                        edge=0.5,
                        side=True,
                    )
                for x in (-174, 0, 174):
                    slab(m, mat, 202, 20, 5, 1, x)
                    vessel(m, mat, [(13, 0), (14, 39)], pos=(x, 0, 202))
            else:
                vessel(
                    m,
                    mat,
                    [
                        (11, 0),
                        (16, 4),
                        (31 if key == "blomster_rose_stick" else 17, 17),
                        (33 if key == "blomster_rose_stick" else 17, 41),
                    ],
                    pos=(0, 0, h - 41),
                )
                if key == "kungstarna_champagne_holder":
                    vessel(
                        m, g, [(21, 0), (31, 4), (40, 24)], pos=(0, 0, 160), flutes=32, relief=0.03
                    )
    elif key in ("godtagbar_chamberstick", "turturduva_lace_holder"):
        r = 66 if key == "godtagbar_chamberstick" else 76
        vessel(m, w, [(43, 0), (51, 4), (r, 29)], base=6)
        vessel(m, w, [(21, 0), (16, 72 if key == "godtagbar_chamberstick" else 34)], pos=(0, 0, 4))
        if key == "godtagbar_chamberstick":
            rail(m, w, 5, (11, 0, 68), (56, 0, 77), (60, 0, 39), (48, 0, 16))
        else:
            for x, y in orbit(42, 75):
                m.oval(w, x, y, 29, 8, 8, 7)
    elif key in (
        "hostagille_tower_lantern",
        "borrby_square_lantern",
        "vinterfint_red_lantern",
        "snosiska_house_lamp",
    ):
        mat, r, h = {
            "hostagille_tower_lantern": ("754b39", 89, 584),
            "borrby_square_lantern": (k, 120, 438),
            "vinterfint_red_lantern": ("99322b", 54, 222),
            "snosiska_house_lamp": (w, 63, 159),
        }[key]
        z = h * 0.73
        board(m, mat, 0, 0, 6, 2 * r, 2 * r, 12)
        board(m, mat, 0, 0, z, 2 * r, 2 * r, 8)
        for a in (-1, 1):
            for c in (-1, 1):
                board(m, mat, a * (r - 6), c * (r - 6), z / 2, 12, 12, z)
                if key != "snosiska_house_lamp":
                    board(
                        m,
                        g,
                        0 if c == 1 else a * (r - 6),
                        0 if c == -1 else a * (r - 6),
                        z / 2,
                        2 * r - 17 if c == 1 else 2,
                        2 if c == 1 else 2 * r - 17,
                        z - 17,
                        0.5,
                    )
            if key == "snosiska_house_lamp":
                for x in (-32, 0, 32):
                    board(m, w, x, a * 58, z / 2, 14, 10, z)
                    board(m, w, a * 58, x, z / 2, 10, 14, z)
                for j in (12, 59, 106):
                    board(m, w, 0, 0, j, 124, 124, 14)
            else:
                board(m, mat, a * (r - 5), 0, z * 0.77, 15, 2 * r, 6)
        shell(m, mat, [(r, z), (r * 0.52, h * 0.9), (r * 0.49, h * 0.97)], power=0.18)
        if key != "snosiska_house_lamp":
            slab(m, mat, h * 0.97, r * 0.55, 6, 1, power=0.22)
            m.loop(mat, 0, 0, h * 1.015, r * 0.95, h * 0.15, 3, "y")
            for i in range(-2, 3):
                board(m, "black", i * 0.16 * r, -r * 0.51, h * 0.935, r * 0.07, 4, h * 0.04)
    elif key == "knoltang_chimney_lamp":
        slab(m, w, 31, 25, 62, 4)
        slab(m, b, 67, 22, 27, 3)
        shell(
            m,
            g,
            [(24, 75), (24, 101), (17, 128), (16, 178), (14, 178), (15, 126), (21, 98), (21, 75)],
            closed=True,
        )
        m.cylinder(b, 22, 0, 69, 3, 29, "x")
        m.cylinder(b, 36, 0, 69, 9, 4, "x")
    elif key == "flodsvala_round_lantern":
        slab(m, "blush", 7, 57, 14, 6)
        m.cylinder(b, 0, 0, 25, 18, 29)
        m.ring("blush", 0, 0, 100, 69, 90, 53, "y", 80)
        slab(m, "blush", 173, 32, 16, 4)
        m.loop(b, 0, 0, 194, 55, 50, 2, "y")
    else:
        mat, r, h, count = {
            "parlband_frame_holder": (k, 49, 102, 5),
            "kungstarna_fluted_lantern": (b, 54, 244, 6),
            "pavefink_wicker_lantern": ("reed", 103, 234, 26),
            "tofsand_yellow_lantern": ("dea92f", 60, 198, 4),
            "silverand_wire_lantern": (k, 87, 279, 32),
        }[key]
        slab(m, mat, 8, r * 0.87, 16, 5)
        rim(m, mat, h, r * 0.77, 4)
        if key != "pavefink_wicker_lantern":
            vessel(
                m,
                g,
                [(r * 0.68, 0), (r * 0.75, 9), (r * 0.75, h - 10)],
                pos=(0, 0, 11),
                flutes=36 if key == "kungstarna_fluted_lantern" else 0,
                relief=0.015 if key == "kungstarna_fluted_lantern" else 0,
            )
        for x, y in orbit(count, r):
            rail(
                m,
                mat,
                2.7,
                (x * 0.7, y * 0.7, 5),
                (x, y, h * 0.28),
                (x, y, h * 0.75),
                (x * 0.77, y * 0.77, h),
            )
        if key == "pavefink_wicker_lantern":
            for j in range(15):
                t = j / 14
                rim(m, mat, h * (0.05 + 0.9 * t), r * (0.78 + 0.22 * sin(t * pi) ** 0.52), 5)
        if key != "parlband_frame_holder":
            rail(
                m,
                mat,
                2,
                (-r * 0.76, 0, h),
                (-r * 0.76, 0, h + r),
                (r * 0.76, 0, h + r),
                (r * 0.76, 0, h),
            )
