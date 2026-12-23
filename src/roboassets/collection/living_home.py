"""Seats and side tables. Dimensions are in millimetres."""

from .housewares import rail, slab
from .living import family
from .parts import orbit

SIDES = (-1, 1)
WOOD = (
    "white_oak",
    "acacia",
    "oak",
    "stained_wood",
    "pine_board",
    "black_walnut",
    "ash",
    "walnut",
    "maple",
    "espresso",
)


@family(
    "stools100",
    "padded_stools",
    "furniture",
    "round_pouf box_ottoman bolster_stool vanity_stool tufted_ottoman channel_stool saddle_stool drum_pouf foot_rest bench_stool",
    "tapered hoop trestle fluted crossbar swivel sled tripod low_plinth braced",
)
def stool(m, i, j):
    b = m.box
    c = m.cylinder
    w, d, t = [
        (385, 385, 105),
        (437, 417, 166),
        (590, 378, 112),
        (392, 362, 93),
        (607, 486, 151),
        (529, 414, 122),
        (457, 363, 94),
        (461, 461, 244),
        (473, 334, 113),
        (744, 353, 119),
    ][i]
    h = [320, 270, 344, 263, 308, 362, 296, 318, 135, 395][j]
    cover = [
        "sage",
        "flax",
        "denim",
        "plum",
        "hide",
        "cotton",
        "leather",
        "navy",
        "fabric",
        "canvas",
    ][i]
    wood = WOOD[j]
    mat = "blackmetal" if j % 2 else "steel"
    if i in (0, 3, 7):
        c(wood, 0, 0, h, w * 0.46, 22)
        slab(m, cover, h + t / 2 + 9, w * 0.5, t, edge=31, aspect=d / w)
        for z in (h + 27, h + t - 12):
            m.loop(cover, 0, 0, z, w - 4, d - 4, 4, n=52)
        if i == 3:
            for x, y in orbit(6, 90):
                c("gold", x, y, h + t + 9, 9, 5)
    else:
        b(wood, 0, 0, h, w - 24, d - 18, 22, 10)
        if i == 5:
            for k in range(7):
                b(cover, (k - 3) * w / 7, 0, h + t / 2 + 8, w / 7 + 1, d, t, 35)
        else:
            b(cover, 0, 0, h + t / 2 + 8, w, d, t, 37)
            if i in (2, 6):
                for s in SIDES:
                    c(cover, s * (w / 2 - 55), 0, h + t, 52, d - 13, "y")
            if i in (1, 4, 9):
                for x in range(-2, 3):
                    for y in SIDES:
                        c(
                            "brass" if i == 1 else cover,
                            x * w * 0.157,
                            y * d * 0.21,
                            h + t + 9,
                            12,
                            9,
                        )
            if i in (8, 9):
                for s in SIDES:
                    b("leather", s * w * 0.31, 0, h + t / 2, w * 0.09, d + 5, t + 17, 18)
    x = w * (0.274 if i in (0, 3, 7) else 0.366)
    y = d * 0.31
    if j in (0, 4, 9):
        for s in SIDES:
            for p in SIDES:
                dx = 42 if j == 0 else 0
                rail(m, wood, 19, (s * (x + dx), p * (y + dx), 8), (s * x, p * y, h))
                c("rubber", s * (x + dx), p * (y + dx), 7, 18, 14)
            if j in (4, 9):
                b(wood, s * x, 0, 85, 23, y * 2, 35)
        if j == 4:
            b(wood, 0, 0, 85, x * 2, 25, 41)
        if j == 9:
            for s in SIDES:
                rail(m, mat, 9, (-x, s * y, 65), (x, s * y, h - 43))
    elif j in (1, 5, 7):
        if j == 1:
            m.loop(mat, 0, 0, 14, x * 2, y * 2, 14, n=52)
            for s in SIDES:
                c(mat, s * x, 0, h / 2, 14, h)
                c(mat, 0, s * y, h / 2, 14, h)
        if j == 5:
            c(mat, 0, 0, 11, d * 0.44, 22)
            c("steel", 0, 0, h / 2, 23, h)
            c(mat, 0, 0, 68, 37, 119)
            c(mat, 0, 0, h - 19, 79, 21)
            c("iron", 83, 0, h - 28, 7, 131, "x")
        if j == 7:
            for px, py in orbit(3, d * 0.49):
                rail(m, wood, 22, (px, py, 7), (px * 0.41, py * 0.41, h))
                c("rubber", px, py, 8, 22, 16)
    elif j in (2, 6):
        for s in SIDES:
            if j == 2:
                b(wood, s * x, 0, h / 2, 37, 2 * y, h, 6)
            else:
                rail(m, mat, 15, (s * x, -y, h), (s * x, -y, 14), (s * x, y, 14), (s * x, y, h))
        if j == 2:
            b(wood, 0, 0, h * 0.38, x * 2, 33, 89)
    else:
        c(wood, 0, 0, h / 2, d * 0.362, h)
        if j == 3:
            for px, py in orbit(20, d * 0.36):
                c(wood, px, py, h / 2, 15, h)
        else:
            c("brass", 0, 0, 17, d * 0.38, 34)
    m.mass = round(w * d * t * 0.000055 + w * 4 + h * 4 + 800)


@family(
    "tables100",
    "occasional_tables",
    "furniture",
    "tray_table oval_table cafe_table reading_table side_table accent_table tea_table chess_table console_table nesting_table",
    "tulip block legged frame wishbone hairpin turned lower_shelf column twin_trestle",
)
def table(m, i, j):
    w, d, h = [
        (480, 480, 493),
        (690, 417, 544),
        (638, 638, 676),
        (531, 421, 633),
        (455, 423, 519),
        (581, 581, 642),
        (771, 474, 453),
        (592, 592, 648),
        (1021, 429, 703),
        (501, 454, 491),
    ][i]
    mat = [
        "acacia",
        "stone",
        "stained_wood",
        "white_oak",
        "pine_board",
        "black_walnut",
        "glass",
        "maple",
        "oak",
        "b56338",
    ][i]
    frame = WOOD[j]
    b = m.box
    c = m.cylinder
    z = h - 29
    if i in (0, 1, 2, 5):
        slab(m, mat, h - 15, w / 2, 30, edge=9, aspect=d / w)
        if i in (0, 2):
            m.ring("brass" if i == 2 else mat, 0, 0, h + 9, w / 2, 26, w / 2 - 9)
        if i == 5:
            c("brass", 0, 0, h - 16, w / 2 + 1, 6)
    else:
        b(mat, 0, 0, h - 15, w, d, 30, 9)
        if i == 3:
            b(mat, 0, d / 2 - 8, h + 24, w, 16, 62)
            for s in SIDES:
                b(mat, s * (w / 2 - 8), 0, h + 19, 16, d, 52)
        if i == 4:
            b(mat, 0, 0, z - 53, w - 61, d - 62, 110, 6)
            b("walnut", 0, -d / 2 + 26, z - 51, w - 82, 16, 89)
            c("chrome", 0, -d / 2 + 13, z - 51, 12, 27, "y")
        if i == 7:
            for k in range(8):
                for p in range(k % 2, 8, 2):
                    b("walnut", 64 * (k - 3.5), 64 * (p - 3.5), h, 64, 64, 2, 0.3)
        if i == 8:
            b(frame, 0, d / 2 - 21, h + 47, w, 27, 107)
            b(mat, 0, d / 2 - 61, h + 95, w, 129, 18)
        if i == 9:
            b(frame, 0, 0, z - 54, w - 44, d - 105, 14)
    if i == 4:
        z -= 106
    x = w * (0.29 if i in (0, 1, 2, 5) else 0.377)
    y = d * (0.27 if i in (0, 1, 2, 5) else 0.336)
    # Mounting stretcher for pedestal and post connections.
    b(frame, 0, 0, z - 10, x * 2 + 39, y * 2 + 29, 23, 4)
    if j in (0, 6, 8):
        c(frame, 0, 0, 14, d * 0.447, 28)
        if j == 0:
            m.turn(
                "white",
                0,
                0,
                23,
                [
                    (0, 0),
                    (d * 0.41, 0),
                    (76, 39),
                    (39, 96),
                    (32, z - 125),
                    (86, z - 41),
                    (0, z - 41),
                ],
            )
        elif j == 6:
            c(frame, 0, 0, z / 2, 41, z)
            for k in range(4):
                m.oval(frame, 0, 0, z * (k + 1) / 5, 121, 121, z * 0.21)
        else:
            c("blackmetal", 0, 0, z / 2, 67, z)
            for k in range(4):
                c("brass", 0, 0, z - 67 - k * 18, 69, 7)
    elif j == 1:
        b(frame, 0, 0, z / 2, x * 1.57, y * 1.52, z, 19)
    elif j == 4:
        for s in SIDES:
            rail(m, frame, 23, (s * x, -y, 14), (0, 0, z * 0.53), (-s * x, -y, z - 5))
            rail(m, frame, 23, (s * x, y, 14), (0, 0, z * 0.53), (-s * x, y, z - 5))
    else:
        for s in SIDES:
            if j == 9:
                b(frame, s * x, 0, z / 2, 31, y * 2, z)
                b(frame, s * x, 0, 23, 75, y * 2 + 38, 46)
            else:
                for t in SIDES:
                    if j == 5:
                        rail(
                            m,
                            "blackmetal",
                            8,
                            (s * x - s * 49, t * y, z - 6),
                            (s * (x + 17), t * (y + 19), 2),
                            (s * x, t * y - t * 49, z - 6),
                        )
                    else:
                        b(frame if j != 3 else "blackmetal", s * x, t * y, z / 2, 33, 33, z, 5)
                if j == 3:
                    b("blackmetal", s * x, 0, 15, 33, y * 2, 30)
        if j == 7:
            b(mat, 0, 0, 124, 2 * x + 14, 2 * y + 14, 24, 9)
        if j == 9:
            b(frame, 0, 0, 114, x * 2, 41, 64)
    m.mass = round(w * d * 0.017 + z * 5 + 127 * j)
