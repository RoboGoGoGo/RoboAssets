"""Table fans, portable receivers, test instruments and optical scopes."""

from math import cos, sin, tau

from .housewares import rail
from .living import family
from .parts import orbit

PAINT = (
    "e0e5d6",
    "355861",
    "ac4040",
    "blackmetal",
    "356280",
    "e3af4e",
    "93b7aa",
    "394047",
    "ebded1",
    "b45f32",
)
METALS = ("steel", "blackmetal", "chrome", "brass", "iron")
SIGNS = (-1, 1)


def dial(m, x, y, z, r, mat="chrome"):
    m.cylinder("black", x, y, z, r + 2, 7, "y")
    m.cylinder(mat, x, y - 7, z, r, 15, "y", 32)
    m.box("iron" if mat != "black" else "white", x, y - 14, z + r * 0.58, 1.8, 2, r * 0.65)


@family(
    "fans100",
    "air_circulators",
    "electronics",
    "propeller_fan turbo_fan desk_breeze classic_fan breeze_fan exhaust_fan vortex_fan ventilator patio_fan turbine_fan",
    "tripod post footed twin_leg sled arch control_base pedestal carry ring_base",
)
def fan(m, i, j):
    mat = PAINT[i]
    b = m.box
    c = m.cylinder
    r, n, depth = [
        (128, 3, 51),
        (102, 7, 81),
        (83, 3, 45),
        (141, 4, 56),
        (119, 5, 42),
        (135, 6, 76),
        (90, 8, 68),
        (160, 3, 66),
        (147, 5, 83),
        (116, 9, 57),
    ][i]
    gap = [101, 119, 84, 45, 39, 65, 105, 189, 32, 76][j]
    z = gap + r
    wire = METALS[i % 5]
    # Shroud and blades turn about the horizontal Y axis.
    m.ring(mat, 0, 0, z, r + 7, depth, r, "y", 64)
    c("iron", 0, depth / 2, z, r * 0.26, depth + 24, "y")
    c(wire, 0, 0, z, r * 0.27, 29, "y")
    for k in range(n):
        a = tau * k / n

        def blade(rad, da, a=a):
            return r * rad * cos(a + da), z + r * rad * sin(a + da)

        m.plate(
            mat if i % 2 else "steel",
            [
                blade(0.19, -0.22),
                blade(0.87, -0.06),
                blade(0.95, 0.11),
                blade(0.88, 2.9 / n),
                blade(0.52, 2.4 / n),
                blade(0.19, 0.23),
            ],
            0,
            6,
            side=True,
            edge=1,
        )
    y = -depth / 2
    for y1, count in ((y, 12 if i % 2 else 10), (-y, 4)):
        for x, t in orbit(count, 1):
            rail(
                m, wire, 2, (x * r * 0.16, y1, z + t * r * 0.16), (x * (r + 4), y1, z + t * (r + 4))
            )
    for k in range(1, 4 + i % 3):
        rad = r * (0.22 + 0.77 * k / (4 + i % 3))
        m.loop(wire, 0, y, z, rad * 2, rad * 2, 2, "y", 40)
    c(wire, 0, y, z, 0.24 * r, 10, "y")
    c(mat, 0, y - 6, z, 0.19 * r, 5, "y")
    if i in (2, 5, 7):
        for x, t in orbit(4, r * 1.22, tau / 8):
            b(mat, x, 0, z + t, r * 0.34, depth, r * 0.34, 9)
            c("black", x, y, z + t, 5, 4, "y")
    if j in (0, 1, 2, 6, 7, 9):
        if j == 0:
            for x, t in orbit(3, r * 0.86, 0.45):
                rail(m, "oak", 10, (x, t, 8), (0, 0, gap - 20))
                c("rubber", x, t, 7, 12, 14)
            c(wire, 0, 0, gap - 14, 18, 32)
        else:
            if j in (2, 6):
                b(mat, 0, 0, 16, r * 1.6, r * 1.32, 32, 14)
            elif j == 9:
                m.ring(wire, 0, 0, 8, r * 0.85, 16, r * 0.72)
                b(mat, 0, 0, 9, r * 1.59, 46, 18)
            else:
                c(mat, 0, 0, 10, r * 0.78, 20)
            c(wire, 0, 0, gap / 2 + 5, 13, gap - 5)
            c(mat, 0, 0, gap - 6, 19, 17)
            if j == 7:
                c("black", 0, 0, 46, 22, 60)
            if j == 6:
                for k in range(4):
                    b("enamel" if not k else "black", k * 22 - 33, -r * 0.42, 34, 16, 18, 10)
    else:
        for s in SIGNS:
            x = s * (r + 17)
            c(wire, s * (r + 11), 0, z, 13, 36, "x")
            if j == 3:
                for t in SIGNS:
                    rail(m, wire, 9, (x, 0, z), (x, t * r * 0.69, 8))
            else:
                rail(m, wire, 10, (x, 0, z), (x, 0, 10))
                c("rubber", x, 0, 10, 11, r * 1.44, "y")
        if j == 5:
            rail(m, mat, 8, (-r - 17, 0, z), (-r - 17, 0, 8), (r + 17, 0, 8), (r + 17, 0, z))
        if j == 8:
            rail(
                m,
                "black",
                9,
                (-54, 0, z + r - 8),
                (-54, 0, z + r + 40),
                (54, 0, z + r + 40),
                (54, 0, z + r - 8),
            )
    m.mass = round(r * 9 + depth * 6 + 25 * j)


@family(
    "radios100",
    "portable_receivers",
    "electronics",
    "transistor_radio travel_radio bedside_radio stereo_radio band_receiver pocket_radio mantle_radio field_radio broadcast_radio clock_radio",
    "strap tuner mast bumper side_dial stand folding_handle keypad twin_aerial dock",
)
def radio(m, i, j):
    w, h, d = [
        (224, 144, 78),
        (169, 113, 64),
        (218, 101, 87),
        (350, 151, 105),
        (255, 159, 88),
        (129, 174, 55),
        (297, 153, 101),
        (192, 155, 89),
        (282, 135, 95),
        (181, 95, 94),
    ][i]
    mat = [
        "walnut",
        "334f5b",
        "mint",
        "black",
        "ash",
        "c95234",
        "oak",
        "4b5948",
        "ebd98d",
        "blackmetal",
    ][i]
    b = m.box
    c = m.cylinder
    half = w / 2
    y = -d / 2
    b(mat, 0, 0, h / 2, w, d, h, 13 if i % 2 else 7)
    for x in (-w * 0.34, w * 0.34):
        b("rubber", x, 0, 0, 24, d * 0.68, 7)
    stereo = i in (3, 6, 8)
    r = min(w * 0.224, h * 0.39) if not stereo else min(w * 0.154, h * 0.372)
    for x in [0] if i == 5 else [-w * 0.308, w * 0.308] if stereo else [-w * 0.237]:
        z = r + 13 if i == 5 else h * 0.48
        c("chrome", x, y, z, r + 4, 6, "y")
        c("mesh", x, y - 4, z, r, 5, "y")
        if i in (0, 1, 5, 7):
            for k in range(-4, 5):
                b(
                    mat,
                    x,
                    y - 7,
                    z + k * r * 0.2,
                    2 * (r * r - (k * r * 0.2) ** 2) ** 0.5 + 2,
                    5,
                    3,
                    1,
                )
        if i == 3:
            c("steel", x, y - 8, z, r * 0.36, 7, "y")
    x = 0 if stereo or i == 5 else w * 0.246
    sw = w * 0.245 if stereo else w * 0.77 if i == 5 else w * 0.398
    z = h * 0.82 if i == 5 else h * 0.73
    m.badge(
        "screen" if i % 3 else "stone",
        (x, y - 1, z),
        (sw, 7, 26 if h > 106 else 20),
        [
            "FM  88  96  108",
            "104.3",
            "07:12",
            "STEREO",
            "AM  FM",
            "99.5",
            "RADIO",
            "SW  2",
            "FM 92.7",
            "21:30",
        ][i],
    )
    n = 2 if sw > 64 else 1
    for k in range(n):
        dial(
            m,
            x + (k - (n - 1) * 0.5) * sw * 0.5,
            y - 1,
            h * (0.565 if i == 5 else 0.324),
            min(16, h * 0.14),
            "chrome" if i % 2 else "black",
        )
    for k in range(3 + i % 4):
        b("iron", k * 13 - w * 0.29, 0, h + 3, 10, 18, 9)
    if j in (0, 6):
        rail(
            m,
            "leather" if not j else "steel",
            7,
            (-half + 4, 0, h * 0.82),
            (-half - 9, 0, h + 44),
            (half + 9, 0, h + 44),
            (half - 4, 0, h * 0.82),
        )
        if j == 6:
            c("black", 0, 0, h + 44, 11, w * 0.49, "x")
    if j in (2, 8):
        for s in [1] if j == 2 else SIGNS:
            c("black", s * (half - 22), 14, h, 8, 14)
            rail(m, "chrome", 2.7, (s * (half - 22), 14, h + 5), (s * half * 1.42, 14, h + 131))
            m.oval("black", s * half * 1.42, 14, h + 131, 8, 8, 8)
    if j == 1:
        c("iron", w * 0.28, 0, h + 4, 21, 12)
        c("chrome", w * 0.28, 0, h + 14, 18, 14)
    if j == 3:
        for s in SIGNS:
            b("rubber", s * (half - 4), 0, h / 2, 17, d + 9, h + 12, 8)
            for t in SIGNS:
                c("steel", s * (half - 4), y - 6, h / 2 + t * (h / 2 - 15), 4, 5, "y")
    if j == 4:
        c("iron", half, 0, h * 0.52, d * 0.4, 21, "x")
        c("steel", half + 12, 0, h * 0.52, d * 0.34, 11, "x")
    if j == 5:
        for s in SIGNS:
            c("steel", s * half, 0, h * 0.45, 14, 23, "x")
            rail(
                m,
                "iron",
                6,
                (s * (half + 6), 0, h * 0.45),
                (s * (half + 6), 0, -17),
                (s * (half + 6), y, -17),
            )
        c("iron", 0, 0, -17, 6, w + 14, "x")
    if j in (7, 9):
        b("black", 0, -18, -11, w + 19, d + 54, 22, 8)
        if j == 7:
            for k in range(8):
                b("enamel" if not k else "white", (k - 3.5) * w / 9, y - 26, 0, w * 0.086, 19, 9, 3)
        else:
            b("steel", 0, y - 19, 11, w * 0.77, 15, 26, 5)
    m.mass = round(110 + w * d * h * 0.0003 + 21 * j)


@family(
    "meters100",
    "lab_instruments",
    "electronics",
    "bench_supply signal_generator frequency_counter waveform_monitor power_meter audio_analyzer load_tester process_timer sensor_display bench_multimeter",
    "rack desktop tilt_handle stackable guarded dual_channel logging modular flying_leads top_handle",
)
def instrument(m, i, j):
    w = [226, 272, 218, 325, 194, 294, 251, 161, 229, 247][i]
    h = [153, 103, 88, 161, 136, 133, 127, 91, 149, 106][i]
    d = 154 + 18 * (i % 4)
    b = m.box
    c = m.cylinder
    x = w / 2
    y = -d / 2
    mat = PAINT[i]
    b("iron", 0, 0, h / 2, w, d, h, 9)
    b(mat, 0, 0, h / 2, w + 4, d - 24, h + 4, 10)
    b("white" if i % 2 else "space_gray", 0, y, h / 2, w - 8, 8, h - 8, 4)
    for s in SIGNS:
        for t in SIGNS:
            b("rubber", s * (x - 23), t * (-y - 25), -5, 24, 29, 11, 4)
    for k in range(6):
        b("black", x + 2, k * 10 - 24, h * 0.67, 3, 5, h * 0.35)
    sw = w * (0.62 if i in (2, 3, 5, 9) else 0.51)
    xx = -x + sw / 2 + 16
    m.badge(
        "screen",
        (xx, y - 5, h * 0.64),
        (sw, 6, h * 0.47),
        [
            "12.08 V",
            "1.00 MHz",
            "128.40 kHz",
            "CH 1",
            "56.0 W",
            "-12 dB",
            "4.32 A",
            "00:45",
            "23.7 C",
            "0.560 V",
        ][i],
    )
    if i in (3, 5):
        for k in range(13):
            b("61ccab", xx + (k - 6) * sw / 15, y - 9, h * 0.485, sw / 21, 2, 6 + (k * 11) % 17)
    n = 1 + i % 3
    for k in range(n):
        dial(
            m,
            x - 32,
            y - 6,
            h * (0.76 - 0.46 * k / max(n - 1, 1)),
            min(19, h * 0.23 / n + 4),
            "black",
        )
    for k in range(2 + i % 4):
        px = -x + 26 + k * 25
        c("black" if k % 2 else "enamel", px, y - 8, 19, 9, 19, "y")
        c("chrome", px, y - 17, 19, 5, 6, "y")
        c("screen", px, y - 21, 19, 3, 4, "y")
    if j in (0, 4):
        for s in SIGNS:
            b("blackmetal", s * x, y + 7, h / 2, 37, 12, h - 2)
            if not j:
                for t in SIGNS:
                    c("steel", s * (x + 9), y, h / 2 + t * (h / 2 - 14), 5, 7, "y")
            else:
                rail(
                    m,
                    "steel",
                    6,
                    (s * (x + 5), y + 5, 14),
                    (s * (x + 5), y - 34, 14),
                    (s * (x + 5), y - 34, h - 14),
                    (s * (x + 5), y + 5, h - 14),
                )
    if j in (2, 9):
        for s in SIGNS:
            c("steel", s * (x + 5), 0, h / 2, 17, 21, "x")
        z = h + 55 if j == 9 else -45
        rail(
            m, "black", 7, (-x - 11, 0, h / 2), (-x - 11, 0, z), (x + 11, 0, z), (x + 11, 0, h / 2)
        )
        c("rubber", 0, 0, z, 13, w * 0.56, "x")
    if j == 3:
        for k in SIGNS:
            b("rubber", k * (x - 17), 0, h + 6, 34, d - 19, 11)
    if j in (5, 6, 7):
        side = j == 7
        ox = x + 39 if side else 0
        oz = h / 2 if side else h + 31
        width = 78 if side else w * 0.84
        b(mat, ox, 0, oz, width, d, h if side else 62, 8)
        if j == 5:
            m.badge("screen", (ox, y, oz), (width * 0.81, 8, 32), "CH2   2.50 V")
        elif j == 6:
            b("black", 0, y - 2, oz, width * 0.67, 7, 9)
            b("stone", 0, y - 26, oz, width * 0.58, 50, 2)
        else:
            for k in SIGNS:
                dial(m, ox, y, oz + k * h * 0.23, 14)
    if j == 8:
        for k, color in enumerate(("enamel", "black")):
            a = -x + 26 + k * 25
            rail(
                m,
                color,
                3,
                (a, y - 16, 19),
                (a, y - 70, 19),
                (a - 36, y - 79, 85),
                (a - 58, y - 16, h + 50),
            )
            c(color, a - 58, y - 16, h + 70, 7, 52)
            c("steel", a - 58, y - 16, h + 105, 2, 22)
    m.mass = round(450 + w * d * h * 0.00037 + 61 * j)


@family(
    "optics100",
    "optical_scopes",
    "electronics",
    "finder_scope field_scope bench_scope spotter_scope marine_scope star_scope survey_scope guide_scope travel_scope studio_scope",
    "tripod fork_mount pedestal geared swivel tabletop rail_base twin_pier focus_stage column",
)
def scope(m, i, j):
    r = [29, 41, 52, 36, 57, 48, 39, 43, 30, 55][i]
    barrel = [147, 232, 197, 264, 304, 380, 194, 261, 174, 239][i]
    z = [266, 205, 241, 177, 219, 134, 160, 224, 175, 297][j]
    mat = PAINT[i]
    c = m.cylinder
    b = m.box
    # Front lens, rubber hood, focusing rings and eyepiece.
    c(mat, 0, 0, z, r, barrel, "y")
    for s in SIGNS:
        c("blackmetal", 0, s * (barrel / 2 - 12), z, r + 3, 23, "y")
    m.ring("black", 0, -barrel / 2 - 14, z, r + 6, 39, r - 4, "y", 48)
    c("smoke", 0, -barrel / 2 - 3, z, r - 2, 9, "y")
    c("steel", 0, barrel / 2 + 11, z, r * 0.6, 26, "y")
    c("rubber", 0, barrel / 2 + 42, z, 17, 42, "y")
    for k in range(3 + i % 4):
        c("iron", 0, barrel / 2 - 41 - k * 7, z, r + 2, 4, "y")
    if i in (1, 4, 5, 7):
        for y in (-26, 26):
            b("iron", 0, y, z + r + 6, 14, 13, 18)
        c("steel", 0, 0, z + r + 19, 12, barrel * 0.52, "y")
        c("black", 0, -barrel * 0.26, z + r + 19, 14, 23, "y")
    if i in (2, 6, 9):
        c("iron", 0, barrel * 0.13, z + r, 14, 33)
    c("iron", 0, 0, z, r + 7, 35, "y")
    b("blackmetal", 0, 0, z - r - 10, 53, 57, 17, 4)
    u = z - r - 16
    if j in (0, 5):
        for x, y in orbit(3, 143 if not j else 85):
            rail(m, "steel", 9, (x, y, 7), (0, 0, u - 11))
            c("rubber", x, y, 8, 12, 16)
        c("black", 0, 0, u - 12, 27, 28)
    else:
        if j in (1, 6, 7, 8):
            b("iron", 0, 0, 10, 201, 157, 20, 6)
        else:
            c("iron", 0, 0, 11, 94, 22)
        if j == 7:
            # Twin cylindrical piers and a lateral focus wheel.
            for s in SIGNS:
                x = s * 70
                c("steel", x, 0, u / 2, 12, u)
                c(mat, x, 0, u * 0.28, 22, u * 0.54)
            b("iron", 0, 0, u - 6, 178, 45, 18)
            c("black", 0, 0, u - 12, 8, 242, "x")
            for s in SIGNS:
                c(mat, s * 113, 0, u - 12, 34, 18, "x")
                c("steel", s * 121, 0, u - 12, 13, 8, "x")
        elif j == 1:
            for s in SIGNS:
                x = s * (r + 19)
                b(mat, x, 0, z / 2, 23, 47, z, 6)
                c("steel", x, 0, z, 18, 55, "x")
            b("iron", 0, 0, u - 6, 2 * r + 44, 36, 16)
        else:
            c("chrome", 0, 0, u / 2 + 8, 18, u - 12)
            if j in (3, 8):
                b("blackmetal", 0, 0, u - 29, 79, 86, 37)
                c("iron", 0, 0, u - 29, 15, 132, "x")
                for s in SIGNS:
                    c("rubber", 61 * s, 0, u - 29, 22, 17, "x")
            if j in (4, 8):
                c("black", 0, 0, 35, 68, 28)
            if j == 6:
                for s in SIGNS:
                    c("steel", s * 41, 0, 23, 7, 203, "y")
            if j == 9:
                c("iron", 0, 0, 67, 26, 96)
            if j == 2:
                c("iron", 0, 0, 28, 38, 29)
            if j == 3:
                rail(m, "black", 7, (22, 0, u - 32), (94, 119, u - 62))
    m.mass = round(r * barrel * 0.09 + 640 + j * 82)
