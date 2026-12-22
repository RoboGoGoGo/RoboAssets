"""Turned knobs, bent wire hooks and cabinet fittings."""

from math import cos, pi, sin

from .housewares import board, rail, shell

S, B, K, W, WOOD = "steel", "brass", "blackmetal", "white", "white_oak"


def build(m, key):
    knobs = {
        "eneryda_button_pull": (
            B,
            [(8, 0), (9, 1), (6, 6), (7, 12), (13, 17), (13.5, 20), (12, 22), (6, 24)],
        ),
        "kalerum_disc_knob": ("gold", [(6, 0), (5, 16), (7, 19), (14, 20), (15, 22), (14, 24)]),
        "bagganas_steel_knob": (K, [(5, 0), (5, 10), (10, 16), (10.5, 21), (10, 22)]),
        "hamphult_oak_knob": (WOOD, [(7, 0), (7, 18), (11, 18.5), (11, 24), (10, 25)]),
    }
    if key in knobs:
        c, p = knobs[key]
        shell(m, c, p)
        m.ring(S, 0, 0, 0, 3.6, 2, 1.9)
    elif key == "gribbol_square_knob":
        board(m, K, 0, 0, 26, 13, 40, 10, 1)
        board(m, K, 0, 0, 11, 10, 10, 23, 1)
        m.ring(S, 0, 0, 0, 3.4, 1, 2)
    elif key in ("begripa_half_pull", "eneryda_cup_pull"):
        r = 65 if key == "begripa_half_pull" else 44
        c = "f1c637" if r == 65 else B
        if r == 65:
            m.plate(
                c,
                [(r * cos(i * pi / 48), -r * sin(i * pi / 48)) for i in range(49)],
                -10,
                4,
                side=True,
            )
            board(m, c, 0, 0, -2, 130, 22, 4)
        else:
            shell(
                m,
                c,
                [(43, 0), (44, 2), (42, 5), (39, 7), (37, 15), (33, 19), (26, 21), (17, 22)],
                aspect=0.34,
                power=0.52,
            )
            board(m, c, 0, 0, 1, 89, 30, 2, 1)
        for x in [-0.76 * r, 0.76 * r]:
            m.cylinder(c, x, 0, 1, 3, 3)
    elif key in (
        "gribbol_brass_bar",
        "kalerum_strap_handle",
        "eneryda_bow_pull",
        "borghamn_black_handle",
        "bagganas_towel_pull",
        "hamphult_oak_handle",
        "nydala_bronze_bar",
        "lappmes_bead_handle",
    ):
        c, length, w, h, p = {
            "gribbol_brass_bar": ("gold", 140, 13, 30, 96),
            "kalerum_strap_handle": (S, 138, 19, 35, 128),
            "eneryda_bow_pull": (B, 113, 12, 30, 96),
            "borghamn_black_handle": (K, 170, 10, 35, 160),
            "bagganas_towel_pull": (S, 143, 10, 32, 128),
            "hamphult_oak_handle": (WOOD, 146, 17, 31, 128),
            "nydala_bronze_bar": ("iron", 154, 16, 25, 128),
            "lappmes_bead_handle": (W, 113, 10, 38, 96),
        }[key]
        z = h - w / 2
        if key in ("eneryda_bow_pull", "bagganas_towel_pull", "lappmes_bead_handle"):
            rail(
                m,
                c,
                5,
                (-p / 2, 0, 0),
                (-p / 2, 0, z),
                (-p * 0.33, 0, z),
                (p * 0.33, 0, z),
                (p / 2, 0, z),
                (p / 2, 0, 0),
            )
            if key == "lappmes_bead_handle":
                for x in range(-30, 31, 15):
                    m.oval("maple", x, 0, z, 16, 21, 21)
            if key == "eneryda_bow_pull":
                m.oval(c, 0, 0, z, 86, 14, 12)
        else:
            if key == "nydala_bronze_bar":
                m.cylinder(c, 0, 0, z, w / 2, length, "x")
            else:
                board(m, c, 0, 0, h - 4, length, w, 8, 3)
            for x in [-p / 2, p / 2]:
                if key in ("gribbol_brass_bar", "nydala_bronze_bar"):
                    m.cylinder(c, x, 0, z / 2, 4, z + 1)
                else:
                    board(m, c, x, 0, (h - 6) / 2, length - p, w, h - 6, 3)
        for x in [-p / 2, p / 2]:
            if key in ("bagganas_towel_pull", "eneryda_bow_pull", "lappmes_bead_handle"):
                m.cylinder(c, x, 0, 1, 8, 3)
            m.ring(S, x, 0, 0, 3, 1, 1.7)
    elif key == "bumerang_wood_hanger":
        for s in [-1, 1]:
            rail(
                m,
                WOOD,
                11,
                (0, 0, 0),
                (s * 37, 0, -14),
                (s * 91, 0, -59),
                (s * 211, 0, -109),
                (s * 218, 0, -123),
                (s * 200, 0, -127),
                (0, 0, -127),
            )
        board(m, WOOD, 0, 0, -6, 52, 24, 27, 8)
        rail(
            m,
            "chrome",
            2,
            (0, 0, 3),
            (0, 0, 33),
            (21, 0, 47),
            (16, 0, 70),
            (-13, 0, 75),
            (-21, 0, 54),
        )
    elif key in ("hovolm_peg_rail", "flisat_peg_board", "enudden_door_hooks", "ploga_coat_tree"):
        vertical = key == "ploga_coat_tree"
        w, h, n, c = {
            "hovolm_peg_rail": (572, 51, 6, WOOD),
            "flisat_peg_board": (470, 44, 4, "pine_board"),
            "enudden_door_hooks": (349, 31, 6, W),
            "ploga_coat_tree": (35, 597, 6, WOOD),
        }[key]
        board(m, c, 0, 0, 0, w, 19, h, 4)
        for i in range(n):
            f = (i + 0.5) / n - 0.5
            x, z = (0, f * h) if vertical else (w * f, 0)
            col = (
                ["mint", "blush", "moss", "azure"][i]
                if key == "flisat_peg_board"
                else S
                if vertical
                else c
            )
            if vertical:
                x = 180 * (-1) ** i
                rail(m, S, 4, (0, 0, z), (x, 0, z))
                m.oval("powder", x, 0, z, 18, 18, 18)
            else:
                m.cylinder(col, x, -25, z, 9, 39, "y")
                m.cylinder(col, x, -43, z, 13, 9, "y")
        if key == "enudden_door_hooks":
            for s in (-1, 1):
                rail(
                    m,
                    W,
                    7,
                    (s * 160, 0, 0),
                    (s * 160, 0, 110),
                    (s * 160, 48, 110),
                    (s * 160, 48, 80),
                )
    elif key == "flisat_book_ledge":
        board(m, WOOD, 0, 0, 7, 698, 89, 14)
        for s in [-1, 1]:
            board(m, WOOD, s * 341, 0, 78, 16, 89, 156)
        board(m, WOOD, 0, 36, 106, 670, 16, 96)
        m.cylinder(WOOD, 0, -31, 74, 9, 678, "x")
    elif key == "obonas_ledge":
        board(m, "b5ae9c", 0, 0, 62, 237, 10, 118, 5)
        shell(
            m,
            "b5ae9c",
            [(134, 0), (139, 5), (139, 33), (135, 34), (133, 8)],
            pos=(0, -47, 0),
            aspect=0.366,
            power=0.27,
        )
        for x in [-86, 86]:
            m.cylinder("b5ae9c", x, -6, 87, 13, 11, "y")
    elif key == "jordmanen_wire_hooks":
        pts = []
        for i in range(3):
            x = i * 36
            pts.extend([(x, 0, 0), (x, 0, 53), (x + 21, 0, 53), (x + 21, 0, 0)])
        rail(m, "314839", 2.7, *pts)
        for x in [0, 93]:
            rail(m, "314839", 3, (x, 0, 2), (x, -28, 2), (x, -30, 11))
    else:
        if key == "hogaffel_hanging_hook":
            m.ring("iron", 0, 0, 44, 7, 5, 3, "y")
            rail(m, "iron", 3, (0, 0, 40), (0, 0, 3), (0, -20, 3), (0, -20, 19))
        else:
            board(m, K, 0, 0, 27, 39, 5, 36)
            m.cylinder(K, 0, 0, 44, 19, 5, "y")
            for s in (-1, 1):
                rail(
                    m, K, 3, (s * 13, 0, 17), (s * 16, 0, -27), (s * 38, -21, -27), (s * 38, -26, 1)
                )
                m.cylinder(S, s * 10, -2.5, 35, 3, 2, "y")
