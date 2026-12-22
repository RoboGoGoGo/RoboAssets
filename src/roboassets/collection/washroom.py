"""Basin fittings, organizers, mirrors and bathroom accessories."""

from math import cos, sin

from .housewares import board, rail, rim, shell, slab, tub, vessel


def build(m, key):
    s, k, w = "chrome", "black", "white"
    if key in ("tvalsjon_wash_set", "ekoln_pump", "grossjon_wash_set", "stegesund_dispenser"):
        pair = key in ("tvalsjon_wash_set", "grossjon_wash_set")
        mat = {
            "tvalsjon_wash_set": "azure",
            "ekoln_pump": "bba7a0",
            "grossjon_wash_set": "oliveglass",
            "stegesund_dispenser": "ash",
        }[key]
        cap = k if key == "tvalsjon_wash_set" else w if key == "stegesund_dispenser" else s
        x = -44 if pair else 0
        if key == "grossjon_wash_set":
            # Pressed-glass tray with a raised lip and a straight-sided tumbler.
            vessel(m, mat, [(90, 0), (94, 5), (95, 14)], aspect=0.53, power=0.71, base=7)
            vessel(m, mat, [(32, 0), (35, 4), (36, 94)], pos=(43, 0, 7), base=9)
        elif pair:
            slab(m, mat, 7, 93, 14, 5, aspect=0.5, power=0.63)
            vessel(m, mat, [(31, 0), (36, 7), (38, 97)], pos=(43, 0, 14))
            rim(m, s, 111, 37, 1, 43)
        z = 14 if pair else 0
        if key == "grossjon_wash_set":
            z = 7
            shell(
                m,
                mat,
                [
                    (27, 0),
                    (33, 2),
                    (36, 7),
                    (36, 102),
                    (35, 108),
                    (32, 113),
                    (18, 124),
                    (14, 128),
                    (14, 135),
                    (10, 135),
                    (10, 126),
                    (28, 110),
                    (32, 102),
                    (32, 9),
                ],
                pos=(x, 0, z),
            )
            rim(m, mat, z + 10, 35, 1.5, x)
        elif key == "stegesund_dispenser":
            board(m, mat, 0, 0, 68, 72, 61, 136, 4)
            slab(m, mat, 135, 34, 3, 1, aspect=0.78, power=0.18)
        else:
            shell(
                m,
                mat,
                [(28, 0), (35, 3), (39, 11), (39, 105), (36, 119), (22, 133), (15, 135)],
                pos=(x, 0, z),
                aspect=0.83 if key == "ekoln_pump" else 1,
            )
        slab(m, cap, z + 141, 16, 17, 2, x)
        m.cylinder(cap, x, 0, z + 160, 7, 24)
        slab(m, cap, z + 174, 17, 7, 2, x)
        rail(m, cap, 4, (x, 0, z + 174), (x - 33, 0, z + 174), (x - 44, 0, z + 165))
    elif key == "humlesjon_dispenser":
        shell(
            m,
            "mint",
            [(29, 0), (37, 5), (42, 42), (41, 85), (37, 98), (28, 112), (12, 120), (5, 121)],
        )
        m.cylinder("mint", 0, -43, 48, 11, 24, "y")
        m.oval("mint", 0, -56, 48, 25, 21, 25)
        rim(m, "mint", 8, 37)
    elif key in ("tisken_soap_dish", "gansjon_soap_tray"):
        if key == "gansjon_soap_tray":
            vessel(m, "65b3cb", [(78, 0), (87, 5), (89, 25)], aspect=0.57, power=0.7)
            slab(m, "65b3cb", 8, 72, 5, 2, aspect=0.53, power=0.69)
        else:
            for a in (-1, 1):
                board(m, w, 0, a * 45, 12, 140, 11, 24)
                board(m, w, a * 65, 0, 12, 10, 84, 24)
            for x in range(-55, 56, 22):
                board(m, w, x, 0, 7, 12, 89, 14, 4)
            board(m, w, 0, 54, 45, 25, 21, 79, 6)
            m.cylinder(w, 0, 64, 73, 33, 13, "y")
            m.cylinder(w, 0, 53, 73, 21, 16, "y")
    elif key == "dragan_brush_holder":
        tub(m, "ash", 0, 0, 0, 81, 78, 127, 8, 1)
        for z in (34, 94):
            board(m, "pine", 0, -39, z, 81, 1, 7)
    elif key == "gansjon_tumbler":
        vessel(m, "52b4c4", [(33, 0), (37, 5), (38, 102)], gauge=5)
        rim(m, "52b4c4", 2, 33)
    elif key in (
        "taksjon_basin_tap",
        "majsjon_basin_tap",
        "dalskar_basin_tap",
        "tanesjon_basin_tap",
        "majsjon_spray_tap",
        "tanesjon_brass_mixer",
        "edsvik_dual_tap",
    ):
        taps(m, key)
    elif key == "vastersjon_basin":
        vessel(
            m, "ceramic", [(92, 0), (120, 10), (165, 51), (191, 102), (200, 140)], gauge=12, base=17
        )
        m.cylinder(s, 0, 0, 18, 28, 4)
        m.cylinder(k, 0, 0, 20, 18, 3)
        m.cylinder(w, 0, 0, -56, 23, 116)
        rail(m, w, 19, (0, 0, -99), (0, 0, -213), (0, 88, -213), (0, 88, -137), (0, 186, -137))
        for z in (-41, -93):
            m.cylinder(w, 0, 0, z, 32, 18)
    elif key in ("brogrund_touch_bin", "parlslinke_pedal_bin"):
        steel = key == "brogrund_touch_bin"
        mat, r, q = ("steel", 105, 0.66) if steel else (w, 86, 1)
        slab(m, k, 12, r - 4, 24, 7, aspect=q)
        slab(m, mat, 127, r, 231, 9, aspect=q)
        slab(m, k, 242, r, 6, aspect=q)
        slab(m, mat, 257, r, 31, 10, aspect=q)
        if not steel:
            board(m, k, 0, -83, 25, 71, 38, 21, 8)
            board(m, "steel", 0, -89, 35, 61, 27, 4)
            board(m, w, 0, 83, 230, 61, 36, 61, 9)
    elif key in ("ekfonn_table_mirror", "ekfonn_wall_mirror"):
        z = 300
        m.ring(k, 0, 0, z, 100, 19, 90, "y", 96)
        m.cylinder("mirror", 0, 0, z, 91, 16, "y", 96)
        m.loop("opal", 0, -8, z, 182, 182, 3, "y", n=96)
        if key == "ekfonn_table_mirror":
            slab(m, k, 9, 77, 18, 5)
            m.cylinder(k, 0, 0, 115, 11, 213)
            m.cylinder("iron", 0, 0, 207, 14, 28, "x")
        else:
            rail(
                m,
                k,
                9,
                (0, 0, 210),
                (0, 0, 159),
                (-151, 0, 159),
                (-151, 0, 91),
                (0, 0, 91),
                (0, 0, 27),
            )
            m.cylinder(k, 0, 13, 32, 64, 22, "y")
    elif key == "krokfjorden_wire_caddy":
        for x in (-92, 92):
            m.cylinder(s, x, 58, 84, 31, 12, "y")
            m.cylinder(s, x, 46, 84, 17, 17, "y")
        for z in (60, 88):
            p = [
                (106, 53, z),
                (-106, 53, z),
                (-117, 44, z),
                (-117, -44, z),
                (-106, -53, z),
                (106, -53, z),
                (117, -44, z),
                (117, 44, z),
            ]
            m.tube(s, 3, *p, closed=True)
        for x in range(-110, 111, 22):
            rail(
                m,
                s,
                2.1,
                (x, -53, 86),
                (x, -53, 2),
                (x, -44, 2),
                (x, 44, 2),
                (x, 53, 2),
                (x, 53, 86),
            )
        for a in (-1, 1):
            rail(m, s, 2.5, (-112, a * 28, 0), (112, a * 28, 0))
    elif key == "gansjon_brush":
        vessel(m, "mint", [(41, 0), (49, 11), (49, 156)], gauge=4)
        m.cylinder("mint", 0, 0, 234, 8, 294)
        m.cylinder("mesh", 0, 0, 60, 32, 109)
        rim(m, "mint", 156, 47)
    elif key == "krokfjorden_roll_stand":
        rim(m, s, 5, 83, 5)
        m.cylinder(s, 77, 0, 196, 6, 390)
        rail(m, s, 6, (-77, 0, 4), (-77, 0, 552), (-71, 0, 552), (58, 0, 552), (64, 0, 562))
        rail(m, s, 4, (-81, 0, 16), (81, 0, 16))
    else:
        m.cylinder("steel", 49, 27, 36, 32, 8, "y")
        board(m, "steel", 49, -5, 32, 18, 64, 12, 5)
        m.cylinder("steel", 0, -32, 32, 9, 127, "x")
        m.cylinder("steel", -62, -32, 32, 14, 5, "x")


def taps(m, key):
    mat = (
        "brass"
        if key == "tanesjon_brass_mixer"
        else "steel"
        if key in ("taksjon_basin_tap", "majsjon_spray_tap")
        else "chrome"
    )
    if key in ("taksjon_basin_tap", "majsjon_basin_tap", "dalskar_basin_tap", "tanesjon_basin_tap"):
        h = {
            "taksjon_basin_tap": 206,
            "majsjon_basin_tap": 194,
            "dalskar_basin_tap": 181,
            "tanesjon_basin_tap": 219,
        }[key]
        slab(m, mat, 4, 30, 8)
        if key == "majsjon_basin_tap":
            board(m, mat, 0, 0, 79, 47, 51, 157, 10)
            board(m, mat, -50, 0, 126, 134, 49, 37, 8)
            board(m, mat, -105, 0, 102, 31, 49, 43, 7)
            m.cylinder(mat, 0, 0, 156, 18, 14)
            board(m, mat, 0, 0, 174, 46, 50, 31, 9)
            board(m, mat, -38, 0, 190, 108, 39, 8, 4)
        else:
            m.cylinder(mat, 0, 0, (h - 35) / 2, 22, h - 35)
            if key == "tanesjon_basin_tap":
                rail(
                    m,
                    mat,
                    14,
                    (0, 0, 130),
                    (-23, 0, 111),
                    (-67, 0, 144),
                    (-101, 0, 119),
                    (-101, 0, 83),
                )
            else:
                rail(m, mat, 16, (0, 0, h - 89), (-51, 0, 114), (-93, 0, 96), (-107, 0, 76))
            m.cylinder(mat, 0, 0, h - 23, 24, 35)
            rail(m, mat, 6, (0, 0, h - 9), (-79, 0, h - 9))
            m.cylinder(
                "iron",
                -101 if key == "tanesjon_basin_tap" else -106,
                0,
                82 if key == "tanesjon_basin_tap" else 78,
                11,
                5,
            )
            rim(m, mat, h - 52, 22)
        return
    h = {"majsjon_spray_tap": 568, "tanesjon_brass_mixer": 333, "edsvik_dual_tap": 321}[key]
    slab(m, mat, 6, 33, 12)
    m.cylinder(mat, 0, 0, 102, 21, 195)
    if key == "edsvik_dual_tap":
        m.cylinder(mat, 0, 0, 33, 17, 202, "x")
        for x in (-87, 87):
            m.cylinder(mat, x, 0, 46, 19, 91)
            for axis in ("x", "y"):
                m.cylinder(mat, x, 0, 95, 6, 72, axis)
        x = 0
    else:
        x = 49
        m.cylinder(mat, x / 2, 0, 66, 18, 65, "x")
        m.cylinder(mat, x, 0, 66, 20, 23, "x")
        rail(m, "ceramic" if key == "tanesjon_brass_mixer" else mat, 6, (56, 0, 67), (56, 0, 158))
    if key == "majsjon_spray_tap":
        m.cylinder(mat, 0, 0, 287, 13, 280)
        rail(m, mat, 11, (0, 0, 402), (0, 0, 543), (-90, 0, 584), (-186, 0, 536), (-186, 0, 269))
        for x in (-186, 0):
            m.tube(
                mat,
                2,
                *[(x + 15 * cos(i * 0.32), 15 * sin(i * 0.32), 394 + i * 0.24) for i in range(316)],
                sides=7,
            )
        m.cylinder(mat, -186, 0, 265, 21, 101)
        rail(m, mat, 11, (0, 0, 264), (-183, 0, 264))
    else:
        rail(
            m,
            mat,
            13,
            (0, 0, 177),
            (0, 0, h - 21),
            (-90, 0, h + 8),
            (-184, 0, h - 23),
            (-190, 0, 205),
        )
        m.cylinder(mat, -190, 0, 211, 19, 37)
        m.cylinder("iron", -190, 0, 192, 15, 4)
    for z in (18, 109, 169):
        rim(m, mat, z, 22, 2.5)
