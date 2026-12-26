"""Lighting, audio cabinets and service tools. Rigid assembled state, in mm."""

from .craft import family
from .habitat_electronics import CASES
from .habitat_kitchen import dial
from .housewares import rail, slab, vessel
from .living_lab import PAINT, SIGNS
from .parts import orbit


@family(
    "tasklamps100",
    "task_lamps",
    "office",
    "angle_lamp studio_lamp bedside_light bridge_lamp pivot_light bankers_light reading_arm twin_light desk_light cantilever_light",
    "drum cone bell cylinder saucer dome fluted_globe factory stepped lantern",
)
def light(m, i, j):
    b, c = m.box, m.cylinder
    mat = CASES[i]
    h = [442, 567, 358, 413, 511, 385, 453, 492, 348, 588][i]
    x = 120 if i in (0, 1, 4, 6, 9) else 0
    m.mass = 1670 + i * 79
    if i in (2, 3, 5, 8):
        b("rubber", 0, 0, 5, 276, 188, 10)
        b(mat, 0, 0, 26, 289, 207, 36, 14)
    else:
        slab(m, "rubber", 6, 137, 12)
        slab(m, mat, 26, 146, 35, 12)
    c("black", 0, -65, 51, 16, 20)
    if i == 8:
        b("powder", 0, -62, 58, 176, 66, 41, 10)
        b("black", 0, -62, 80, 144, 9, 8)
    if i in (3, 5, 7):
        for s in SIGNS:
            c("brass", s * 109, 0, h / 2, 9, h + 12)
        c(mat, 0, 0, h, 12, 268, "x")
    elif x:
        for y in [-21, 21] if i in (0, 6) else [0]:
            u = -105 if i in (1, 6, 9) else -46
            for p, q in [((0, y, 29), (u, y, h * 0.62)), ((u, y, h * 0.62), (x, y, h))]:
                m.tube("steel", 9, p, q)
            c(mat, u, y, h * 0.62, 24, 30, "y")
        if i == 9:
            rail(m, "brass", 10, (-105, 0, h * 0.62), (-105, 0, h), (120, 0, h))
    else:
        c("brass", 0, 63, h / 2, 12, h)
        c(mat, 0, 26, h, 14, 117, "y")
    for a in (-80, 80) if i == 7 else [x]:
        c("black", a, 0, h - 42, 17, 107)
        r = [80, 92, 88, 56, 116, 83, 91, 101, 90, 66][j] * (0.66 if i == 7 else 1)
        t = [113, 129, 144, 151, 55, 94, 108, 107, 113, 129][j]
        z = h - 79 - t
        shoulder = [1, 0.51, 0.87, 1, 0.96, 0.85, 0.98, 0.64, 0.53, 0.84][j]
        vessel(
            m,
            PAINT[(i + j) % 10],
            [(r * 0.39, 0), (r * shoulder, t * 0.42), (r, t)],
            pos=(a, 0, z + t),
            axis=(0, 0, -1),
            flutes=14 if j == 6 else 0,
            relief=0.044 if j == 6 else 0,
        )
        m.oval("opal", a, 0, z + t * 0.43, min(63, r * 1.3), min(63, r * 1.3), t * 1.3)
        if j in (0, 7, 8, 9):
            m.ring("brass", a, 0, z + 4, r + 2, 11, r - 6)
        if j == 8:
            c("blackmetal", a, 0, z + t + 9, 32, 22)
        if j == 9:
            m.loop("iron", a, 0, z, r * 1.84, r * 1.84, 5, "y")


@family(
    "amps100",
    "instrument_amplifiers",
    "electronics",
    "practice_amp bass_combo stage_amp blues_combo twin_combo tube_combo stack_amp monitor_amp studio_combo gig_amp",
    "cloth_grille open_cones corner_guards carry_bar tilt_legs pedal_board head_unit cable_wrap side_handles eq_panel",
)
def amp(m, i, j):
    b, c = m.box, m.cylinder
    cols, rows, r = [
        (1, 1, 79),
        (1, 1, 147),
        (2, 2, 101),
        (1, 1, 106),
        (2, 1, 124),
        (2, 1, 92),
        (2, 2, 133),
        (1, 2, 87),
        (1, 2, 117),
        (3, 1, 78),
    ][i]
    w = (2 * r + 18) * cols + 54
    h = (2 * r + 18) * rows + 129
    d = 145 + r * 0.73
    mat = CASES[i]
    m.mass = round(w * h * 0.041)
    for s in SIGNS:
        for t in SIGNS:
            c("rubber", s * (w / 2 - 28), t * (d / 2 - 26), 11, 18, 22)
    b(mat, 0, 0, h / 2 + 9, w, d, h - 18, 16)
    y = -d / 2
    b("mesh", 0, y, h / 2 - 22, w - 31, 18, h - 118, 7)
    b("brass" if i % 2 else "powder", 0, y, h - 48, w - 37, 20, 61)
    for k in range(4 + i % 4):
        dial(m, (k - (3 + i % 4) / 2) * (w - 81) / (4 + i % 4), y - 11, h - 48, 11)
    if j in (1, 4, 6, 9):
        for a in range(cols):
            for u in range(rows):
                x = (a - (cols - 1) / 2) * (r * 2 + 18)
                z = (u - (rows - 1) / 2) * (r * 2 + 18) + h / 2 - 22
                c("black", x, y - 13, z, r, 21, "y")
                m.ring("iron", x, y - 26, z, r * 0.88, 13, r * 0.77, "y")
                m.oval("powder", x, y - 23, z, r * 0.86, 39, r * 0.86)
    else:
        m.badge("iron", (0, y - 13, h - 141), (129, 11, 43), "SOUND")
    if j == 2:
        for x in SIGNS:
            for z in (42, h - 25):
                b("chrome", x * (w / 2 - 21), y + 9, z, 54, 43, 53, 11)
    if j in (3, 7):
        rail(m, "hide", 12, (-81, 0, h - 6), (-81, 0, h + 44), (81, 0, h + 44), (81, 0, h - 6))
    if j in (4, 8):
        for s in SIGNS:
            x = s * w / 2
            if j == 4:
                rail(m, "steel", 11, (x, 0, h * 0.54), (x + s * 26, d * 0.78, 11))
            else:
                rail(
                    m,
                    "iron",
                    11,
                    (x - s * 5, -64, h * 0.68),
                    (x + s * 41, -64, h * 0.68),
                    (x + s * 41, 64, h * 0.68),
                    (x - s * 5, 64, h * 0.68),
                )
    if j == 5:
        b("blackmetal", 0, y - 63, 21, 209, 148, 42, 8)
        for x in (-63, 0, 63):
            c("chrome", x, y - 87, 46, 13, 17)
    if j in (6, 9):
        b(mat, 0, 0, h + 57, w * 0.87, d * 0.84, 119, 13)
        for k in range(6):
            dial(m, (k - 2.5) * w * 0.113, y * 0.84, h + 59, 9)
        if j == 9:
            for k in range(7):
                b("mesh", (k - 3) * 21, 0, h + 117, 11, 109, 6)
    if j == 7:
        m.loop("rubber", w / 2, 0, h * 0.47, 146, 211, 14, "x")


@family(
    "stereos100",
    "portable_stereos",
    "electronics",
    "tape_player beach_radio field_stereo boombox music_center monitor_stereo portable_deck patio_stereo cassette_unit tabletop_receiver",
    "tuner cassette twin_tape graphic_eq aerial dial_pair top_loader telescoping_handle dock meter_pair",
)
def stereo(m, i, j):
    b, c = m.box, m.cylinder
    mat = PAINT[i]
    r = [62, 85, 51, 102, 94, 79, 69, 59, 91, 73][i]
    center = 235 + 18 * (i % 3)
    w = 4 * r + center + 53
    h = 2 * r + 58 + 32 * (i % 2)
    m.mass = w * 6
    b("rubber", 0, 0, 7, w - 53, 133, 14)
    b(mat, 0, 0, h / 2 + 5, w, 158, h - 10, 22)
    for s in SIGNS:
        x = s * (center / 2 + r + 7)
        c("blackmetal", x, -79, h / 2, r + 9, 19, "y")
        c("mesh", x, -91, h / 2, r, 13, "y")
        c("iron", x, -99, h / 2, r * 0.41, 11, "y")
        if i % 2:
            c("chrome", x, -105, h / 2, r * 0.23, 8, "y")
        for a, u in orbit(4, r + 3, 0.78):
            c("steel", x + a, -89, h / 2 + u, 4, 6, "y")
    if i == 4:
        for s in SIGNS:
            c("black", w * 0.33 * s, 0, h + 9, 32, 24)
    if i == 5:
        for s in SIGNS:
            b("iron", s * (w / 2 - 5), 0, h / 2, 23, 179, h - 19, 8)
    if i in (0, 2, 4, 8):
        b("black", 0, 0, h + 3, 238, 88, 11)
    m.badge("screen", (0, -82, h - 53), (center - 22, 12, 57), "FM    98.7")
    if j in (1, 2, 9):
        for x in [-53, 53] if j != 1 else [0]:
            b("black", x, -81, 66, 101, 13, 69)
            if j == 9:
                m.badge("bisque", (x, -89, 66), (93, 6, 51), "VU   +3")
            else:
                b("smoke", x, -89, 66, 86, 7, 42)
                for s in SIGNS:
                    c("steel", x + 22 * s, -93, 66, 11, 6, "y")
    elif j == 3:
        for k in range(8):
            b("iron", k * 24 - 84, -81, 63, 9, 9, 66)
            b("black", k * 24 - 84, -89, 45 + 17 * (k % 3), 18, 12, 12)
    else:
        for x in [-68, 68] if j == 5 else [0]:
            dial(m, x, -80, 61, 29)
    for k in range(4 + i % 4):
        b("black", k * 26 - 66, -39, h + 5, 22, 33, 19)
    if j == 4:
        rail(m, "chrome", 4, (w * 0.37, 0, h - 8), (w * 0.18, 0, h + 248))
    if j == 6:
        c("blackmetal", 0, 6, h + 13, 74, 31)
    if j == 8:
        b("iron", 0, 0, h + 23, 154, 57, 52)
        b("screen", 0, 0, h + 69, 117, 13, 133)
    height = 184 if j == 7 else 83
    rail(
        m,
        "blackmetal",
        12,
        (-w * 0.35, 23, h - 6),
        (-w * 0.35, 23, h + height),
        (w * 0.35, 23, h + height),
        (w * 0.35, 23, h - 6),
    )


@family(
    "solder100",
    "soldering_stations",
    "tools",
    "repair_station bench_iron precision_iron rework_console solder_base craft_iron detail_station service_iron solder_control heat_station",
    "cradle wire_spool twin_iron sponge_tray helping_hands magnifier nozzle_rack smoke_filter tip_cleaner parts_tray",
)
def solder(m, i, j):
    b, c = m.box, m.cylinder
    mat = PAINT[i]
    w = [148, 135, 118, 188, 179, 107, 125, 192, 154, 144][i]
    h = [107, 86, 134, 123, 89, 92, 156, 151, 138, 117][i]
    m.mass = 1930
    b("rubber", 28, 0, 6, 398, 221, 12)
    b("powder", 28, 0, 21, 413, 232, 22, 8)
    b(mat, -56, 0, 31 + h / 2, w, 201, h, 16)
    if i % 2:
        m.badge("screen", (-56, -101, h + 7), (w - 25, 9, 29), "320 C")
    dial(m, -56, -100, 74, 21)
    for k in range(4 + i % 5):
        b("black", -87 + 11 * k, 16, h + 31, 6, 86, 6)
    for x in [91, 177] if j == 2 else [145]:
        c("iron", x, 18, 49, 39, 38)
        c("chrome", x, 18, 143, 11, 172)
        for k in range(5):
            m.ring("steel", x, 18, 73 + k * 12, 24, 9, 10)
        c("rubber", x, 18, 211, 18, 103)
        c(mat, x, 18, 273, 12, 28)
    if j == 1:
        c("iron", 142, 79, 108, 8, 158)
        c("steel", 142, 79, 153, 44, 92, "x")
        for s in SIGNS:
            c("black", 142 + s * 45, 79, 153, 51, 9, "x")
    if j in (3, 8, 9):
        b("black", 143, -68, 44, 139, 75, 28)
        if j == 3:
            b("d5b74b", 143, -68, 59, 121, 58, 17)
        if j == 8:
            m.oval("brass", 143, -68, 67, 90, 68, 61, 9, 0.14)
        if j == 9:
            for s in SIGNS:
                b("iron", 143 + s * 32, -68, 61, 56, 56, 22)
    if j in (4, 5, 7):
        c("chrome", 58, 76, 152, 9, 247)
        if j == 4:
            for s in SIGNS:
                rail(m, "steel", 6, (58, 76, 241), (58 + 84 * s, 18, 316))
        if j == 5:
            m.ring("black", 58, 27, 326, 80, 17, 68, "y")
            c("glass", 58, 27, 326, 69, 7, "y")
            rail(m, "chrome", 6, (58, 76, 265), (58, 28, 251))
        if j == 7:
            b("blackmetal", 58, 67, 306, 211, 64, 126)
            b("mesh", 58, 34, 306, 192, 9, 106)
    if j == 6:
        for k in range(5):
            c("steel", 82 + k * 29, -69, 59, 9, 61 + k * 4)
