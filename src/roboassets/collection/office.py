"""Desktop equipment, photography gear and personal electronics in fixed poses."""

from math import cos, pi, sin

import numpy as np

from .forms import _strip
from .parts import orbit


def _mouse():
    t = np.arange(48) * np.pi / 24
    rings = []
    for h, r, x, y in [
        (2, 0.83, 0, 0),
        (6, 1, 0, 0),
        (11, 0.98, -1, 0),
        (17, 0.85, -2, -2),
        (25, 0.77, -3, -3),
        (41, 0.75, -7, -4),
        (54, 0.67, -10, -4),
        (64, 0.54, -13, 1),
        (71, 0.35, -14, 2),
        (74, 0.12, -15, 4),
    ]:
        dent = np.maximum(0, np.cos(t)) ** 4 * max(0, 1 - abs(h - 26) / 18)
        rings.append(
            np.c_[x + 38 * r * np.cos(t) - 8 * dent, y + 54 * r * np.sin(t), np.full_like(t, h)]
        )
    return _strip(rings, ends=True)


def _fan_blade(angle):
    rings = []
    t = np.arange(18) * np.pi / 9
    for radius, width, offset in [
        (14, 8, 0),
        (30, 14, 0.04),
        (52, 21, 0.16),
        (74, 23, 0.32),
        (79, 16, 0.38),
    ]:
        u = width * np.cos(t)
        a = angle + offset
        rings.append(
            np.c_[
                radius * cos(a) - u * sin(a),
                0.32 * u + 1.7 * np.sin(t),
                143 + radius * sin(a) + u * cos(a),
            ]
        )
    return _strip(np.array(rings)[:, ::-1], ends=True)


def build(m, key):
    s, k, g, w, screen = "steel", "black", "rubber", "white", "screen"

    def socket(x, y, z, width, height):
        m.box("iron", x, y, z, width, height * 0.52, height, 1)
        m.box("090a0b", x, y + height * 0.24, z, width - 1.6, 1.4, height - 1.6, 0.38)
        m.box("blackmetal", x, y + height * 0.32, z, width * 0.64, 1, 0.92)

    def display(x, y, z, W, H, mat=k):
        m.box(mat, x, y, z, W, 16, H, 7)
        m.box(screen, x, y - 8, z, W - 12, 2, H - 14)
        m.cylinder(g, x, y - 7, z + H / 2 - 4, 1.6, 6, "y")

    def keyboard(width, depth, y0, z, h):
        rows = [
            "Ctrl:1.4 Fn Alt Cmd:1.3 _:5.9 Alt Ctrl < ^ v >",
            "Shift:2.2 Z X C V B N M , . / Shift:2.8",
            "Caps:1.8 A S D F G H J K L ; ' Enter:2.2",
            "Tab:1.5 Q W E R T Y U I O P [ ] |:1.5",
            "` 1 2 3 4 5 6 7 8 9 0 - = Back:2",
            "Esc F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 Del",
        ]
        for j, line in enumerate(rows):
            keys = [(s.partition(":")[0], float(s.partition(":")[2] or 1)) for s in line.split()]
            pitch = width / sum(units for _, units in keys)
            x = -width / 2
            for text, units in keys:
                span = pitch * units
                center = (x + span / 2, y0 + (j - 2.5) * depth / 6, z)
                size = (span - 1.65, depth / 6 - 1.8, h)
                if text == "_":
                    m.box(k, *center, *size, 1.2)
                else:
                    m.printed(k, center, size, text, 1.2)
                x += span

    def lens(x, y, z, radius, length):
        m.cylinder("hide", x, y, z, radius, length, "y")
        for j in range(6):
            m.cylinder(g, x, y + length * (j - 2.5) * 0.13, z, radius + 1.5, 3.3, "y")
        m.cylinder(k, x, y - length / 2, z, radius + 1, 7, "y")
        m.ring("blackmetal", x, y - length / 2 - 5, z, radius, 6, radius * 0.79, "y")
        m.cylinder(screen, x, y - length / 2 - 5, z, radius * 0.81, 4, "y")
        m.oval("19394b", x, y - length / 2 - 7, z, radius * 1.25, 5, radius * 1.25)
        m.oval(k, x, y - length / 2 - 9, z, radius * 0.77, 3, radius * 0.77)

    if key in ("laptop", "mechanical_keyboard"):
        if key == "laptop":
            m.mass = 1250
            m.box(s, 0, 0, 5, 304, 214, 10, 4)
            m.box("9fa3a4", 0, -63, 10, 126, 77, 1)
            m.box(k, 0, 43, 10, 279, 107, 3)
            keyboard(278, 101, 43, 12, 3)
            for y in (37, 61):
                m.box("iron", -151.9, y, 5, 1, 12, 4, 1.5)
                m.box(k, -152.4, y, 5, 1, 9, 2.5, 0.7)
            display(0, 100, 108, 304, 205, s)
            m.cylinder("iron", 0, 99, 12, 7, 246, "x")
        else:
            m.mass = 980
            m.box(k, 0, 0, 13, 361, 153, 26, 9)
            m.box("25407d", 0, 0, 27, 350, 125, 4)
            keyboard(347, 118, 0, 32, 8)
            for x in (-158, 157):
                m.box(g, x, 52, 0, 26, 20, 5)
    elif key == "ergonomic_mouse":
        m.mass = 126
        m.sculpt("blackmetal", _mouse)
        m.oval(g, 0, 0, 3, 75, 105, 6)
        m.hose(k, 1.4, (-15, -3, 74), (-16, 9, 73), (-17, 31, 64), (-12, 45, 46))
        m.cylinder(g, -15, 23, 68, 9, 7, "x", 64)
        m.ring(s, -15, 23, 68, 9.5, 3, 8, "x", 48, teeth=18)
        for y in (-12, 7):
            m.box(k, 16, y, 34, 7, 16, 5, 2)
        m.box("iron", 0, 0, 0, 16, 24, 2)
        m.oval("883a29", 0, 0, -0.8, 6, 11, 2)
    elif key == "monitor":
        m.mass = 4180
        display(0, 0, 276, 609, 355)
        m.box(k, 0, 17, 240, 301, 35, 138, 17)
        m.box(k, 0, 38, 112, 48, 52, 215, 11)
        m.box(k, 0, 0, 9, 260, 186, 18, 8)
        m.cylinder(w, 0, -7, 103, 2, 5, "y")
        m.cylinder("iron", 0, 39, 209, 23, 85, "x")
        for x in (-104, -77, -50, 78):
            socket(x, 34, 195, 17, 8)
        for x in range(-120, 121, 8):
            m.box(g, x, 34, 286, 4, 2, 18)
        m.box("iron", 0, -9, 102, 594, 2, 8)
        for x in (-55, 55):
            for z in (190, 290):
                m.cylinder(s, x, 34, z, 3, 3, "y")
    elif key == "webcam":
        m.mass = 158
        m.box(k, 0, 0, 48, 95, 26, 32, 11)
        lens(0, -15, 48, 13, 15)
        for x in (-34, 34):
            m.box("mesh", x, -13, 48, 18, 3, 25)
        m.box(k, 0, 14, 26, 42, 62, 12)
        m.box("iron", 0, -15, 20, 42, 7, 15)
        m.cylinder("69bde2", -20, -14, 49, 1.32, 3, "y")
        m.ring("blackmetal", 0, 14, 3, 7, 4, 3, "z")
        for x in (-20, 20):
            m.cylinder(s, x, 40, 17, 6, 3, "x")
        m.box(g, 0, 14, 10, 42, 62, 13)
        m.cylinder(s, 0, 40, 17, 7, 43, "x")
    elif key == "headphones":
        m.mass = 251
        m.tube(
            "hide",
            13,
            *((102 * cos(i * pi / 36), 0, 100 + 105 * sin(i * pi / 36)) for i in range(37)),
        )
        for a in (-1, 1):
            m.cylinder(s, 102 * a, 0, 78, 7, 66)
            m.oval(k, 99 * a, 0, 29, 41, 88, 115)
            m.loop("hide", 78 * a, 0, 29, 71, 96, 12, "x")
            m.oval("mesh", 86 * a, 0, 29, 15, 70, 97)
            m.cylinder(k, 102 * a, 0, 93, 10, 38)
            m.ring("blackmetal", 102 * a, 0, 78, 10.5, 3, 7)
            m.cylinder("iron", 115 * a, 0, 49, 10, 9, "x")
            m.loop("blackmetal", 91 * a, 0, 29, 76, 102, 2, "x")
        for z in (16, 28):
            m.box("iron", 98, -43, z, 7, 4, 8)
    elif key == "wireless_earbuds":
        m.mass = 11
        for a in (-1, 1):
            m.oval(w, a * 18, 0, 25, 19, 20, 22)
            m.cylinder(w, a * 22, 0, 14, 4.5, 27)
            m.cylinder(s, a * 22, 0, 1, 4.6, 2)
            m.oval("mesh", a * 19, -9, 25, 9, 4, 6)
            m.ring("ceramic", a * 9, 2, 25, 6.8, 9, 3.2, "x")
            m.cylinder("mesh", a * 11, 2, 25, 3.5, 1, "x")
            m.oval("mesh", a * 26, -1, 14, 1.7, 4, 8)
            m.cylinder("iron", a * 22, 0, 0, 1.9, 0.7)
    elif key == "bluetooth_speaker":
        m.mass = 550
        m.cylinder("mesh", 0, 0, 0, 34, 170, "x")
        for a in (-1, 1):
            m.cylinder(g, 84 * a, 0, 0, 35, 11, "x")
            m.cylinder("iron", 90 * a, 0, 0, 27, 3, "x")
        m.badge("d24d24", (0, -34, 0), (43, 4, 17), "SOUND")
        for a in (-1, 1):
            m.ring(k, 91 * a, 0, 0, 29, 5, 24, "x")
            m.cylinder(g, 92 * a, 0, 0, 21, 3, "x")
        socket(50, 34, 0, 13, 6)
        m.box(g, 0, 0, -32, 97, 25, 6)
        for x in (-34, 0, 34):
            m.box(k, x, 0, 34, 12, 4, 2)
        m.box(k, -34, 0, 34, 4, 12, 2)
        m.loop(k, 92, 0, 22, 30, 14, 2)
    elif key == "game_controller":
        m.mass = 289
        mat = "c42a2a"
        m.box(mat, 0, 11, 0, 139, 77, 39, 18)
        for a in (-1, 1):
            m.hose(
                mat, 20, (a * 50, 23, 0), (a * 55, -14, 0), (a * 61, -43, -8), (a * 63, -55, -13)
            )
            m.oval(mat, a * 63, -54, -13, 40, 38, 40)
            m.box(g, 48 * a, 47, -1, 34, 15, 21, 7)
            m.box(k, 48 * a, 45, 11, 36, 14, 9, 4)
            m.cylinder(k, 11 * a, 14, 20, 4, 3)
        m.box("blackmetal", 0, 11, -16, 84, 60, 12, 5)
        socket(0, 49, 0, 13, 6)
        for x, y in [(-44, 25), (24, -8)]:
            m.cylinder(k, x, y, 20, 15, 6)
            m.cylinder(g, x, y, 27, 10, 13)
            m.cylinder("iron", x, y, 33, 13, 5)
        for (x, y), letter in zip(orbit(4, 13), "BYXA", strict=True):
            m.cylinder(k, 44 + x, 23 + y, 21, 5, 9)
            m.printed(k, (44 + x, 23 + y, 25.6), (6.9, 6.9, 0.32), letter)
        for u, v in ((25, 8), (8, 25)):
            m.box(k, -23, -8, 21, u, v, 6)
        m.cylinder(w, 0, 34, 22, 7, 5)
    elif key == "vr_headset":
        m.mass = 515
        m.box(w, 0, 0, 0, 185, 89, 97, 37)
        m.box(k, 0, 43, 0, 171, 14, 89, 6)
        for a in (-1, 1):
            m.ring("iron", a * 35, 55, 0, 31, 16, 26, "y")
            m.oval("233447", a * 35, 59, 0, 53, 12, 53)
            m.loop("mesh", a * 40, 60, 0, 87, 79, 9, "y")
            m.box("iron", a * 92, 68, 0, 9, 32, 31, 4)
        for x in (-49, 0, 49):
            m.box(k, x, -44, 0, 13, 7, 52, 3)
            for z in (-13, 13):
                m.cylinder(screen, x, -49, z, 5, 4, "y")
        m.hose(
            "canvas",
            12,
            (-88, 0, 0),
            (-102, 124, 0),
            (-72, 190, 0),
            (0, 212, 0),
            (72, 190, 0),
            (102, 124, 0),
            (88, 0, 0),
        )
        m.hose("canvas", 12, (0, 14, 41), (0, 106, 109), (0, 189, 90), (0, 212, 0))
    elif key == "dslr_camera":
        m.mass = 1005
        m.box("hide", 0, 0, 0, 146, 64, 93, 15)
        m.plate(
            k,
            [(-36, 34), (-33, 47), (-21, 65), (15, 65), (33, 48), (36, 34)],
            0,
            68,
            side=True,
            edge=3,
        )
        m.box(g, 0, 35, 49, 39, 13, 24, 5)
        m.box(screen, 0, 42, 49, 27, 2, 15)
        m.box("blackmetal", 0, 0, 65, 35, 27, 2)
        for x in (-57, -43, -29, 30):
            m.cylinder(k, x, 33, 40, 4, 5, "y")
        for z in (-32, -18, -4, 10, 24):
            m.cylinder("blackmetal", -51, 33, z, 4, 6, "y")
        m.ring(g, 62, 33, 0, 11, 6, 6, "y", 48, teeth=12)
        m.cylinder(k, 62, 35, 0, 6, 6, "y")
        m.cylinder(k, -51, -38, 46, 12, 6)
        m.cylinder(s, -51, -38, 49, 7, 6)
        for x, z in orbit(6, 29):
            m.cylinder("iron", 6 + x, -43, z, 1.5, 2, "y")
        m.box("hide", -54, -29, 0, 43, 57, 96, 16)
        m.ring(s, 6, -36, 0, 32, 13, 26, "y")
        m.cylinder("iron", 6, -37, 0, 26, 6, "y")
        m.cylinder(screen, 6, -41, 0, 22, 3, "y")
        for x in (-51, 53):
            m.cylinder(k, x, 0, 50, 14, 14)
            m.cylinder(s, x, 0, 57, 8, 2)
        for x in (-21, 21):
            m.box(s, x, 0, 66, 5, 26, 3)
        m.box(screen, 9, 32, 0, 91, 8, 66)
    elif key == "camera_lens":
        m.mass = 185
        lens(0, 0, 0, 36, 54)
        m.ring(s, 0, 31, 0, 29, 9, 21, "y")
        m.ring(k, 0, 33, 0, 21, 11, 16, "y")
        m.oval("203c49", 0, 35, 0, 33, 7, 33)
        for i in range(8):
            m.cylinder("gold", 25 * sin(i * 0.117), 36, 25 * cos(i * 0.117), 0.85, 2, "y")
        m.ring("blackmetal", 0, 2, 0, 38, 19, 33, "y", 144, teeth=48)
        m.cylinder("gold", 0, -19, 0, 37, 2, "y")
        m.box(k, 33, 9, 0, 11, 14, 23)
    elif key == "action_camera":
        m.mass = 159
        m.box(g, 0, 0, 0, 72, 31, 51, 9)
        m.box(screen, -17, -16, 2, 29, 3, 25)
        m.box(k, 17, -19, 6, 33, 13, 34, 6)
        lens(17, -25, 6, 13, 6)
        m.cylinder("bd2020", -17, 0, 26, 8, 2)
        m.box(k, 0, 15, 0, 69, 5, 47, 2)
        m.box(screen, 0, 18, 0, 60, 2, 40, 0.9)
        for x in (-5, 5):
            m.ring(k, x, 0, -33, 8, 4, 2.6, "x")
            m.box(k, x, 0, -26, 4, 15, 7)
        for z in (-14, -10, -6):
            m.box("iron", 15, -16, z, 13, 2, 1.5)
    elif key == "tripod":
        m.mass = 1450
        for x, y in orbit(3, 444):
            m.tube("blackmetal", [11, 15, 18], (x, y, 0), (0.5 * x, 0.5 * y, 595), (0, 0, 1200))
            for q in (0.33, 0.68):
                m.cylinder(k, x * q, y * q, 1200 * (1 - q), 22, 47)
            m.cylinder(g, x, y, 7, 19, 23)
        m.cylinder(k, 0, 0, 1270, 36, 159)
        m.oval("iron", 0, 0, 1370, 93, 93, 89)
        m.box(k, 0, 0, 1413, 110, 88, 22)
        m.tube(g, 15, (0, 0, 1370), (214, 0, 1267))
        m.cylinder("chrome", 0, 0, 1428, 5, 14)
        m.ring("iron", 0, 0, 1336, 41, 12, 27, "z", 64, teeth=22)
        m.cylinder(s, 0, 0, 1366, 18, 132, "y")
        m.cylinder(k, 0, -72, 1366, 24, 18, "y")
        for x, y in orbit(3, 444):
            m.tube(s, 6, (0, 0, 897), (0.44 * x, 0.44 * y, 672))
            for q in (0.33, 0.68):
                m.box(g, x * q + 14, y * q, 1200 * (1 - q), 31, 19, 36, 6)
    elif key == "camera_flash":
        m.mass = 360
        m.box(k, 0, 0, 60, 67, 48, 101, 13)
        m.box(k, 0, 0, 139, 75, 95, 64, 13)
        m.box("ceramic", 0, -48, 143, 64, 7, 46)
        for z in range(124, 165, 4):
            m.box("canvas", 0, -52, z, 61, 1, 1)
        m.cylinder(g, 0, 0, 14, 22, 11)
        m.box(s, 0, 0, 4, 21, 26, 9)
        m.box("94a58f", 0, 23, 71, 56, 4, 37)
        m.cylinder("iron", 0, 0, 109, 16, 76, "x")
        for x in (-20, 20):
            for z in (28, 42):
                m.cylinder("blackmetal", x, 24, z, 4, 5, "y")
        m.ring(g, 0, 25, 36, 12, 6, 7.5, "y")
        m.cylinder(k, 0, 25, 36, 7, 7, "y")
        for x, y in orbit(4, 6):
            m.cylinder("gold", x, y, 0, 1.3, 2)
    elif key == "wireless_router":
        m.mass = 632
        m.box(k, 0, 0, 19, 261, 135, 38, 10)
        for x in (-109, -44, 44, 109):
            m.cylinder(g, x, 68, 28, 9, 28)
            m.tube(k, [8, 6], (x, 68, 36), (x * 1.23, 107, 222))
        for x in (-66, -24, -5, 14, 33):
            socket(x, 67, 17, 17, 14)
            for j in range(4):
                m.box("brass", x - 4 + 2.5 * j, 71, 19, 1, 1, 4)
        m.ring("iron", 80, 67, 17, 6, 6, 3, "y")
        for x in range(-88, 89, 6):
            m.box("mesh", x, 11, 38, 3, 82, 2)
        for x in range(-42, 43, 14):
            m.cylinder("68d862", x, -68, 19, 2, 2, "y")
    elif key == "external_drive":
        m.mass = 1120
        m.box("blackmetal", 0, 0, 0, 179, 43, 126, 6)
        for x in range(-79, 82, 8):
            m.tube("iron", 1.5, (x - 7, -22, -51), (x + 5, -22, 51))
        m.box("4466e3", 68, -23, 44, 9, 2, 2)
        socket(-45, 21, -36, 18, 9)
        m.ring(k, 54, 21, -36, 6, 5, 3.4, "y")
        for x in range(-78, 78, 7):
            m.box(g, x, 21, 41, 3, 2, 23)
        m.badge(k, (42, -24, -32), (50, 3, 16), "STORAGE")
        for x in (-72, 72):
            m.box(g, x, 0, -64, 15, 34, 6)
    elif key == "usb_charger":
        m.mass = 61
        m.box(w, 0, 0, 0, 42, 28, 42, 7)
        m.box(k, 0, 0, 21, 12, 5, 1, 0.48)
        m.box("iron", 0, 0, 21.7, 8, 1, 0.6)
        m.plate(
            "c7c8c6",
            [
                (14 * sx + 6 * cos(i * pi / 16), 7 * sy + 6 * sin(i * pi / 16))
                for j, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)])
                for i in range(j * 8, j * 8 + 9)
            ],
            -16,
            0.65,
            edge=0.12,
        )
        m.badge(w, (0, -14, 0), (24, 0.25, 12), "USB-C")
        for x in (-6.35, 6.35):
            m.box(s, x, 0, -29, 1.6, 6.4, 18)
            m.cylinder("iron", x, 0, -34, 1.4, 2, "x")
    elif key == "charging_pad":
        m.mass = 136
        m.cylinder(w, 0, 0, 6, 31, 12)
        m.loop("canvas", 0, 0, 11, 56, 56, 1.5)
        m.hose(w, 2.2, (0, 30, 5), (0, 72, 5), (10, 100, 5), (76, 135, 5), (106, 170, 5))
        m.box(w, 105, 170, 5, 12, 23, 7)
        m.box(s, 105, 185, 5, 9, 9, 3)
        m.cylinder(w, 0, 34, 5, 3.4, 11, "y")
        m.tube(w, 3, (104, 162, 5), (99, 155, 5))
        m.box(k, 105, 189.5, 5, 7, 0.5, 1.7)
        m.ring("iron", 0, 0, 4, 31.4, 3, 30)
    elif key == "smartwatch":
        m.mass = 52
        m.box("blackmetal", 0, 0, 0, 39, 46, 12, 5)
        m.box(screen, 0, 0, 6, 36, 43, 4, 2)
        m.cylinder(s, 20, 8, 0, 4, 5, "x")
        m.box(g, 0, 68, -1, 25, 99, 4, 1.9)
        m.box(g, 0, -30, -1, 25, 23, 4, 1.8)
        size = (25, 65, 4)
        m.add(
            g,
            (0, -74, -1),
            size,
            "drilled",
            size,
            1,
            8,
            [(0, (i - 3.5) * 65 / 8) for i in range(8)],
            1.7,
            0.25,
        )
        m.box(g, 0, -110, -1, 25, 9, 4, 1.8)
        m.cylinder("iron", 0, 0, -6, 16, 3)
        m.cylinder(screen, 0, 0, -8, 13, 2)
        for x, y in orbit(4, 7):
            m.cylinder("335658", x, y, -9, 3, 0.8)
        m.printed("11171c", (0, 0, 8.1), (31, 36, 0.4), "10:09")
        m.cylinder(s, 0, 96, 2, 3.6, 4)
    elif key == "desk_fan":
        m.mass = 721
        m.box(k, 0, 0, 11, 132, 96, 22, 11)
        m.box(g, 0, 12, 72, 26, 39, 122)
        m.ring(k, 0, 0, 143, 90, 59, 82, "y")
        m.cylinder("iron", 0, 0, 143, 22, 48, "y")
        for angle in range(5):
            m.sculpt("425364", _fan_blade, angle * 2 * pi / 5)
        for side in (-1, 1):
            for x, z in orbit(27 if side < 0 else 12, 83):
                m.tube(k, 1.28, (0, 32 * side, 143), (x, 29 * side, 143 + z))
            m.cylinder("blackmetal", 0, 31 * side, 143, 22, 12, "y")
        for rad in (29, 56, 77):
            m.loop(k, 0, -32, 143, rad * 2, rad * 2, 2, "y")
        m.cylinder("iron", 0, -31, 143, 21, 14, "y")
    elif key == "laser_printer":
        m.mass = 10400
        m.box("bbbbba", 0, 0, 93, 429, 390, 166, 15)
        m.box("bbbbba", 0, 71, 205, 428, 247, 79, 8)
        for a in (-1, 1):
            m.box("bbbbba", a * 193, -106, 204, 42, 180, 81, 5)
            m.cylinder("iron", a * 155, 190, 318, 16, 60, "x")
        m.box(g, 0, -125, 181, 327, 151, 9)
        m.box(w, 0, -166, 187, 275, 111, 3)
        for x in (-91, 0, 91):
            m.cylinder("iron", x, -68, 214, 11, 46, "x")
        m.box(w, 0, -187, 65, 377, 63, 91, 8)
        m.box("iron", 0, -219, 89, 131, 19, 18)
        m.box(w, 0, 0, 278, 435, 411, 71, 15)
        m.box("iron", 0, 0, 316, 428, 395, 13)
        m.box(w, 0, 0, 337, 428, 395, 31)
        m.box(k, 0, -211, 270, 372, 41, 45)
        m.box("screen", -47, -233, 271, 114, 5, 24)
        for x in range(46, 151, 22):
            m.cylinder(g, x, -234, 273, 8, 8, "y")
    elif key == "barcode_scanner":
        m.mass = 166
        m.grasp(m.tube(g, [22, 17, 22], (12, 12, 0), (0, 0, 77), (0, -14, 137)))
        m.box(k, 0, 4, 145, 68, 102, 57, 19)
        m.box("420e18", 0, -47, 141, 55, 7, 35)
        for a in (-1, 1):
            m.box(k, a * 28, -48, 141, 6, 14, 40)
            m.box(k, 0, -48, 141 + a * 18, 57, 14, 6)
        m.box("e34239", 0, -51, 141, 37, 1, 1.5)
        m.cylinder(k, 0, 12, 5, 23, 10)
        m.box("c53f26", 0, -29, 106, 22, 16, 23)
        m.box("4ece86", 0, 11, 173, 21, 12, 3)
    elif key == "label_maker":
        m.mass = 350
        m.box(k, 0, 0, 0, 117, 203, 48, 23)
        m.box("iron", 0, 0, 20, 107, 190, 13, 6)
        m.printed("a5b69a", (0, 55, 27), (81, 47, 4), "preview")
        for i in range(9):
            for j in range(5):
                text = ["-.:/0<>+=", "ZXCVBNM?!", "ASDFGHJKL", "QWERTYUIO", "123456789"][j][i]
                m.printed(g, (i * 11 - 44, -76 + j * 14, 29), (9, 11, 7), text, 2)
        m.cylinder("ea661a", 33, 11, 29, 11, 7)
        m.box(k, 0, 101, 1, 54, 4, 6)
        m.box(w, 0, 106, 1, 48, 22, 0.55)
    elif key == "desk_microphone":
        m.mass = 1530
        m.cylinder(k, 0, 0, 8, 69, 16)
        m.cylinder("iron", 0, 0, 42, 27, 61)
        m.tube(s, 9, (-57, 0, 155), (-57, 0, 68), (0, 0, 50), (57, 0, 68), (57, 0, 155))
        m.cylinder(k, 0, 0, 143, 36, 154)
        m.cylinder(s, 0, 0, 153, 11, 133, "x")
        m.oval("mesh", 0, 0, 231, 74, 74, 122)
        for side in (-1, 1):
            m.cylinder("iron", side * 67, 0, 153, 14, 8, "x")
            m.cylinder(g, side * 71, 0, 153, 11, 6, "x")
        m.ring("blackmetal", 0, 0, 87, 37, 4, 35)
        m.ring("iron", 0, 33, 123, 7, 11, 4, "y")
        m.badge(k, (0, -36, 137), (24, 2, 8), "MUTE")
        m.cylinder("b72429", 0, -44, 161, 3.1, 2, "y")
        m.cylinder(s, 0, 0, 210, 38, 8)
        for z in (109, 161):
            m.cylinder("iron", 0, -36, z, 11, 16, "y")
