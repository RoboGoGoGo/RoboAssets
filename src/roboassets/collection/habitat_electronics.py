"""Audio equipment, checkout terminals and projection systems, in mm."""

from .habitat import family
from .habitat_kitchen import dial
from .housewares import rail
from .living_lab import PAINT, SIGNS

CASES = (
    "walnut",
    "powder",
    "oak",
    "white",
    "iron",
    "steel",
    "blackmetal",
    "ash",
    "espresso",
    "fjord",
)


def deck(m, i, w, d, h):
    for s in SIGNS:
        for t in SIGNS:
            m.cylinder("rubber", s * (w / 2 - 27), t * (d / 2 - 26), 6, 17, 12)
    m.box(CASES[i], 0, 0, h / 2 + 5, w, d, h - 10, min(h / 4, 7 + i * 2))
    m.box("blackmetal", 0, 0, 15, w - 3, d - 3, 9)


@family(
    "players100",
    "record_decks",
    "home",
    "belt_deck broadcast_deck console_deck studio_deck portable_deck club_deck hifi_deck lounge_deck archive_deck phono_deck",
    "manual pitch_slider tube_preamp lid_open equalizer strobe built_in_speakers rack_mount speed_keys vu_meter",
)
def player(m, i, j):
    w, d, h = [
        (425, 347, 60),
        (514, 416, 99),
        (569, 371, 148),
        (484, 394, 73),
        (362, 303, 87),
        (471, 396, 108),
        (449, 355, 44),
        (518, 380, 131),
        (467, 431, 89),
        (435, 356, 81),
    ][i]
    m.mass = w * h // 8
    b, c = m.box, m.cylinder
    deck(m, i, w, d, h)
    x = -w * 0.097
    r = min(156, d * 0.424)
    c("chrome", x, 0, h + 9, r, 20)
    c("rubber", x, 0, h + 20, r - 5, 4)
    c("101319", x, 0, h + 23, r - 7, 3)
    for k in range(3 + i % 4):
        m.ring("powder", x, 0, h + 25, r - 14 - 13 * k, 2, r - 16 - 13 * k)
    c(PAINT[(i + j + 3) % 10], x, 0, h + 26, 43, 4)
    c("steel", x, 0, h + 31, 5, 14)
    a = w / 2 - 43
    y = d / 2 - 55
    c("iron", a, y, h + 19, 28, 40)
    c("chrome", a, y, h + 42, 16, 12)
    rail(
        m,
        "chrome",
        6,
        (a, y + 34, h + 45),
        (a, y, h + 45),
        (a - 20 * i % 37, -79, h + 37),
        (a - 67, -106, h + 37),
    )
    c("blackmetal", a, y + 30, h + 45, 17, 29, "y")
    b("black", a - 68, -106, h + 33, 42, 21, 19)
    b(PAINT[i], a - 80, -106, h + 22, 18, 18, 8)
    for k in range(1 + i % 4):
        c("chrome", -w / 2 + 25 + 31 * k, -d / 2 + 26, h + 5, 12, 15)
    if j == 1:
        b("black", a + 14, -35, h, 12, 184, 6)
        b("steel", a + 14, -27, h + 8, 25, 16, 18)
    if j in (2, 5):
        for k in range(3 if j == 2 else 1):
            u = -w / 2 + 31 + 42 * k
            c("brass", u, y, h + 12, 16, 27)
            c("aqua_glass", u, y, h + 46, 14, 47)
            m.oval("aqua_glass", u, y, h + 67, 28, 28, 19)
    if j == 3:
        b("smoke", 0, d / 2, h + d / 2 - 14, w, 10, d)
        for s in SIGNS:
            b("steel", s * w * 0.33, d / 2, h, 48, 24, 34)
    if j in (4, 9):
        for k in range(7 if j == 4 else 2):
            if j == 4:
                dial(m, k * 36 - 108, -d / 2, h * 0.56, 11)
            else:
                m.badge(
                    "bisque",
                    (k * 112 - 56, -d / 2, h * 0.56),
                    (95, 9, min(36, h * 0.61)),
                    "-20   0   +3",
                )
    if j == 6 or i in (2, 7):
        for s in SIGNS:
            b("mesh", s * w * 0.34, -d / 2, h * 0.56, w * 0.23, 11, h * 0.59, 4)
        if j == 6:
            dial(m, 0, -d / 2, h * 0.56, 13)
    if j == 7:
        for s in SIGNS:
            rail(
                m,
                "steel",
                7,
                (s * w * 0.35, -d / 2 + 3, h / 2),
                (s * w * 0.35, -d / 2 - 43, h / 2),
                (s * w * 0.46, -d / 2 - 43, h / 2),
                (s * w * 0.46, -d / 2 + 3, h / 2),
            )
    if j == 8:
        for k in range(4):
            b(PAINT[k], a - 21 * k, -d / 2 + 21, h + 2, 18, 23, 10)


@family(
    "terminals100",
    "checkout_displays",
    "home",
    "cafe_terminal desk_register till_station store_terminal service_counter self_checkout order_terminal ticket_terminal kiosk_register payment_station",
    "touch pinpad receipt thermal_printer bar_reader cash_drawer keypad twin_screen signature_pad customer_display",
)
def checkout(m, i, j):
    w, h, t = [
        (325, 212, 189),
        (365, 245, 230),
        (433, 258, 213),
        (299, 242, 221),
        (396, 260, 313),
        (287, 368, 310),
        (321, 396, 371),
        (255, 200, 179),
        (331, 378, 344),
        (279, 181, 233),
    ][i]
    m.mass = 3900 + i * 320 + 5600 * (j == 5)
    mat = CASES[i]
    b = m.box
    base = 95 if j == 5 else 0
    if j == 5:
        b("blackmetal", 0, 0, 48, 440, 396, 96, 10)
        b("powder", 0, -199, 52, 422, 13, 66)
        m.cylinder("chrome", 0, -206, 50, 11, 10, "y")
    b(mat, 0, 0, base + 15, 292, 247, 31, 14)
    z = t + base
    for s in SIGNS if i in (2, 4, 8) else [0]:
        b("iron", s * 93, 64, (z + base) / 2, 68, 65, t + 12, 14)
    b("black", 0, 22, z, w, 49, h, 17)
    b("screen", 0, -3, z, w - 26, 6, h - 27, 3)
    m.cylinder("mint", w * 0.33, -2, z - h / 2 + 9, 3, 8, "y")
    if i in (0, 1, 3, 5, 9):
        b("steel", 0, 20, z + h / 2, 65, 36, 18, 7)
        m.cylinder("black", 0, 1, z + h / 2 + 2, 6, 6, "y")
    if j in (1, 6, 8):
        b("blackmetal", 0, -84, base + 43, 188, 103, 27, 10)
        if j == 8:
            b("smoke", 0, -85, base + 57, 150, 85, 5)
            m.cylinder("chrome", 84, -84, base + 58, 5, 91, "y")
        else:
            n = 4 if j == 1 else 8
            for k in range(n * 3):
                b(
                    "white" if k % 4 != 3 else "mint",
                    21 * (k % n - (n - 1) / 2),
                    -60 - k // n * 24,
                    base + 59,
                    18,
                    20,
                    10,
                )
    if j in (2, 3, 4):
        x = w / 2 + 48
        b(mat, x / 2, 0, base + 18, x + 122, 145, 26)
        b("powder", x, 0, base + 83, 117, 132, 113, 17)
        if j == 4:
            b("enamel", x, -66, base + 95, 80, 9, 37)
        else:
            b("black", x, 0, base + 140, 97, 14, 5)
            b("white", x, 0, base + 144 + 24 * j, 83, 3, 53 * j)
    if j == 7:
        b(mat, 0, 100, z, w * 0.85, 44, h * 0.8)
        b("screen", 0, 123, z, w * 0.79, 6, h * 0.7)
    if j == 9:
        b("steel", 0, 68, z + h * 0.36, 36, 58, h * 0.88)
        m.badge("screen", (0, 94, z + h * 0.78), (214, 46, 74), "8.50")


@family(
    "synths100",
    "studio_keyboards",
    "home",
    "pocket_synth mini_synth travel_keys bass_synth lead_keyboard studio_keys stage_synth home_keyboard performance_synth ensemble_keys",
    "rotary pads faders sequencer speakers dual_bank touch_panel patch_bay organ_tabs sampler",
)
def keys(m, i, j):
    n = [10, 12, 14, 15, 18, 21, 22, 25, 28, 29][i]
    pitch = 16 if i < 3 else 22
    w = pitch * n + 90
    d = 238 + 25 * (i % 3)
    m.mass = n * 144
    b = m.box
    deck(m, i, w, d, 48)
    b("black", 0, 0, 48, w - 16, d - 13, 8)
    for s in SIGNS:
        b(CASES[i], s * (w / 2 - 8), 0, 47, 16, d, 50, 5)
    for k in range(n):
        x = 16 + (k - (n - 1) / 2) * pitch
        b("white", x, -d / 2 + 73, 55, pitch - 1.5, 139, 20, 3)
        if k % 7 not in (2, 6) and k < n - 1:
            b("black", x + pitch / 2, -d / 2 + 96, 72, pitch * 0.63, 89, 20, 3)
    for k in range(1 + i % 2):
        m.cylinder("powder", -w / 2 + 29 + k * 19, -d / 2 + 79, 57, 18, 15, "x")
    y = 72
    b(PAINT[i], 0, y, 56, w - 32, d - 160, 11)
    if j in (4, 6, 9):
        b("screen", 0, y, 63, w * 0.36, 63, 9)
        if j == 4:
            for s in SIGNS:
                b("mesh", w * 0.32 * s, y, 64, w * 0.22, 67, 11)
    if j != 4:
        for k in range([6, 8, 7, 10, 0, 12, 4, 14, 9, 8][j]):
            count = [6, 4, 7, 10, 0, 6, 2, 7, 9, 4][j]
            x = (k % count - (count - 1) / 2) * (w - 64) / count
            if j in (6, 9):
                x = (1 if x > 0 else -1) * w * 0.22 + x * 0.49
            v = y + (k // count - 0.5) * 36 if j in (1, 5, 6, 7, 9) else y
            if j in (0, 5, 6, 7):
                m.cylinder("black", x, v, 70, 11, 21)
                m.cylinder("chrome" if j != 7 else "brass", x, v, 81, 6, 4)
            elif j == 2:
                b("black", x, v, 62, 6, 61, 5)
                b("opal", x, v + 13 * (k % 3 - 1), 70, 17, 12, 14)
            else:
                b(
                    PAINT[(k // 2 + j) % 10],
                    x,
                    v,
                    66,
                    min((w - 69) / count - 2, 31),
                    52 if j == 8 else 29,
                    14,
                )


@family(
    "projectors100",
    "projection_units",
    "home",
    "beam_projector hd_projector media_projector cinema_projector slide_projector gallery_projector lecture_projector movie_projector stage_projector classroom_projector",
    "standard long_throw short_throw carrying_handle dual_optic focus_rail cooling_bank tilt_frame remote_dock stacked",
)
def projector(m, i, j):
    w, d, h = [
        (225, 179, 96),
        (296, 244, 101),
        (265, 213, 151),
        (394, 295, 171),
        (238, 276, 190),
        (195, 186, 137),
        (340, 235, 103),
        (306, 261, 173),
        (413, 323, 193),
        (278, 232, 129),
    ][i]
    mat = CASES[i]
    m.mass = round(w * d * h * 0.00037) * (1 + (j == 9))
    b, c = m.box, m.cylinder
    deck(m, i, w, d, h)
    for k in range(1 + (j == 9)):
        z = h * (k + 0.55)
        if k:
            b(mat, 0, 0, h * 1.5, w, d, h + 3, 16)
        x = -w * 0.225
        r = min(w * 0.164, h * 0.36)
        for u in [x, -x] if j == 4 else [x]:
            length = [22, 109, 37, 24, 49, 91, 17, 44, 29, 21][j]
            c("blackmetal", u, -d / 2 - length / 2 + 7, z, r, length + 21, "y")
            c("chrome", u, -d / 2 - length, z, r + 2, 8, "y")
            c("black", u, -d / 2 - length - 4, z, r * 0.89, 6, "y")
            m.oval("aqua_glass", u, -d / 2 - length - 7, z, 1.5 * r, 12, 1.5 * r)
        if j != 4:
            for q in range(5 + i % 5):
                b("powder", w * 0.24, -d / 2, z + 7 * (q - (4 + i % 5) / 2), w * 0.32, 6, 4)
        if j in (5, 6):
            for q in range(8):
                b("mesh", w / 2, 14 * q - 49, z, 5, 9, h * 0.6)
    for k in range(2 + i % 5):
        c("black", w / 2 - 44 - 22 * k, 22, h * (1 + (j == 9)), 8, 12)
    if j in (3, 7):
        for s in SIGNS if j == 7 else [1]:
            rail(
                m,
                "steel",
                9,
                (s * w * 0.29, -d * 0.32, h - 4),
                (s * w * 0.29, -d * 0.32, h + 47),
                (s * w * 0.29, d * 0.32, h + 47),
                (s * w * 0.29, d * 0.32, h - 4),
            )
    if j == 5:
        b("steel", -w * 0.225, -d / 2 - 48, h * 0.15, 96, 133, 13)
    if j == 8:
        b("black", -w * 0.25, 0, h + 9, 54, 132, 20, 9)
