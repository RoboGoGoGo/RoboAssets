"""Desktop equipment, photography gear and personal electronics in fixed poses."""

from math import cos, pi, sin

from .parts import orbit


def build(m, key):
    s, k, g, w, screen = "steel", "black", "rubber", "white", "screen"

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
        m.oval(g, 0, 0, 10, 76, 108, 20)
        m.oval("iron", 0, 3, 39, 68, 102, 67, 2, 0.028, -0.46)
        for x in (-19, 5):
            m.oval(k, x, 21, 56, 29, 59, 38, tilt=-0.3)
        m.cylinder(g, -7, 20, 73, 11, 7, "x")
        for y in (-13, 6):
            m.box(k, 29, y, 34, 6, 16, 7)
    elif key == "monitor":
        m.mass = 4180
        display(0, 0, 276, 609, 355)
        m.box(k, 0, 17, 240, 301, 35, 138, 17)
        m.box(k, 0, 38, 112, 48, 52, 215, 11)
        m.box(k, 0, 0, 9, 260, 186, 18, 8)
        m.cylinder(w, 0, -7, 103, 2, 5, "y")
    elif key == "webcam":
        m.mass = 158
        m.box(k, 0, 0, 48, 95, 26, 32, 11)
        lens(0, -15, 48, 13, 15)
        for x in (-34, 34):
            m.box("mesh", x, -13, 48, 18, 3, 25)
        m.box(k, 0, 14, 26, 42, 62, 15)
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
    elif key == "wireless_earbuds":
        m.mass = 11
        for a in (-1, 1):
            m.oval(w, a * 18, 0, 25, 19, 20, 22)
            m.cylinder(w, a * 22, 0, 14, 4.5, 27)
            m.cylinder(s, a * 22, 0, 1, 4.6, 2)
            m.oval("mesh", a * 19, -9, 25, 9, 4, 6)
            m.oval("ceramic", a * 9, 2, 25, 11, 13, 12)
    elif key == "bluetooth_speaker":
        m.mass = 550
        m.cylinder("mesh", 0, 0, 0, 34, 170, "x")
        for a in (-1, 1):
            m.cylinder(g, 84 * a, 0, 0, 35, 11, "x")
            m.cylinder("iron", 90 * a, 0, 0, 27, 3, "x")
        m.box("ec5726", 0, -34, 0, 40, 5, 17)
        for x in (-34, 0, 34):
            m.box(k, x, 0, 34, 12, 4, 2)
        m.box(k, -34, 0, 34, 4, 12, 2)
        m.loop(k, 92, 0, 22, 30, 14, 2)
    elif key == "game_controller":
        m.mass = 289
        mat = "c42a2a"
        m.box(mat, 0, 11, 0, 139, 77, 39, 18)
        for a in (-1, 1):
            m.tube(
                mat,
                [21, 26, 19, 12],
                (a * 51, 25, 0),
                (a * 55, -7, 0),
                (a * 67, -46, -10),
                (a * 67, -60, -17),
            )
            m.box(g, 48 * a, 47, -1, 34, 15, 21)
        for x, y in [(-44, 25), (24, -8)]:
            m.cylinder(k, x, y, 20, 15, 6)
            m.cylinder(g, x, y, 27, 10, 13)
            m.cylinder("iron", x, y, 33, 13, 5)
        for x, y in orbit(4, 13):
            m.cylinder(k, 44 + x, 23 + y, 21, 5, 9)
        for u, v in ((25, 8), (8, 25)):
            m.box(k, -23, -8, 21, u, v, 6)
        m.cylinder(w, 0, 34, 22, 7, 5)
    elif key == "vr_headset":
        m.mass = 515
        m.box(w, 0, 0, 0, 185, 89, 97, 37)
        m.box("mesh", 0, 41, 0, 176, 32, 92, 13)
        for x in (-49, 0, 49):
            m.box(k, x, -44, 0, 13, 7, 52, 3)
            for z in (-13, 13):
                m.cylinder(screen, x, -49, z, 5, 4, "y")
        m.tube(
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
        m.tube("canvas", 12, (0, 14, 41), (0, 106, 109), (0, 189, 90), (0, 212, 0))
    elif key == "dslr_camera":
        m.mass = 1005
        m.box("hide", 0, 0, 0, 146, 64, 93, 15)
        m.box(k, 0, 0, 43, 71, 71, 45, 17)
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
        m.cylinder(s, 0, 31, 0, 29, 9, "y")
        m.cylinder("gold", 0, -19, 0, 37, 2, "y")
        m.box(k, 33, 9, 0, 11, 14, 23)
    elif key == "action_camera":
        m.mass = 159
        m.box(g, 0, 0, 0, 72, 31, 51, 9)
        m.box(screen, -17, -16, 2, 29, 3, 25)
        m.box(k, 17, -19, 6, 33, 13, 34, 6)
        lens(17, -25, 6, 13, 6)
        m.cylinder("bd2020", -17, 0, 26, 8, 2)
        for x in (-5, 5):
            m.box(k, x, 0, -30, 4, 16, 13)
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
    elif key == "camera_flash":
        m.mass = 360
        m.box(k, 0, 0, 60, 67, 48, 101, 13)
        m.box(k, 0, 0, 139, 75, 95, 64, 13)
        m.box("ceramic", 0, -48, 143, 64, 7, 46)
        for z in range(124, 165, 4):
            m.box("canvas", 0, -52, z, 61, 1, 1)
        m.cylinder(g, 0, 0, 14, 22, 11)
        m.box(s, 0, 0, 4, 21, 26, 9)
        m.box("screen", 0, 23, 71, 56, 4, 37)
    elif key == "wireless_router":
        m.mass = 632
        m.box(k, 0, 0, 19, 261, 135, 38, 10)
        for x in (-109, -44, 44, 109):
            m.cylinder(g, x, 68, 28, 9, 28)
            m.tube(k, [8, 6], (x, 68, 36), (x * 1.23, 107, 222))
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
        for x in (-72, 72):
            m.box(g, x, 0, -64, 15, 34, 6)
    elif key == "usb_charger":
        m.mass = 61
        m.box(w, 0, 0, 0, 42, 28, 42, 7)
        m.box(k, 0, 0, 21, 13, 6, 2, 1)
        m.box("iron", 0, 0, 22, 9, 1, 1)
        for x in (-6.35, 6.35):
            m.box(s, x, 0, -29, 1.6, 6.4, 18)
            m.cylinder("iron", x, 0, -34, 1.4, 2, "x")
    elif key == "charging_pad":
        m.mass = 136
        m.cylinder(w, 0, 0, 6, 31, 12)
        m.loop("canvas", 0, 0, 11, 56, 56, 1.5)
        m.tube(w, 2.2, (0, 30, 5), (0, 72, 5), (10, 100, 5), (76, 135, 5), (106, 170, 5))
        m.box(w, 105, 170, 5, 12, 23, 7)
        m.box(s, 105, 185, 5, 9, 9, 3)
    elif key == "smartwatch":
        m.mass = 52
        m.box("blackmetal", 0, 0, 0, 39, 46, 12, 5)
        m.box(screen, 0, 0, 6, 36, 43, 4, 2)
        m.cylinder(s, 20, 8, 0, 4, 5, "x")
        for a in (-1, 1):
            m.box(g, 0, 68 * a, -1, 25, 99, 4)
        for y in range(50, 109, 8):
            m.cylinder(k, 0, -y, 1, 1.6, 1)
        m.cylinder(s, 0, 96, 2, 3.6, 4)
    elif key == "desk_fan":
        m.mass = 721
        m.box(k, 0, 0, 11, 132, 96, 22, 11)
        m.box(g, 0, 12, 72, 26, 39, 122)
        m.ring(k, 0, 0, 143, 90, 59, 82, "y")
        m.cylinder("mesh", 0, 0, 143, 84, 36, "y")
        for x, z in orbit(29, 83):
            m.tube(k, 1.6, (0, -32, 143), (x, -29, 143 + z))
        for rad in (29, 56, 77):
            m.loop(k, 0, -32, 143, rad * 2, rad * 2, 2, "y")
        m.cylinder("iron", 0, -31, 143, 21, 14, "y")
    elif key == "laser_printer":
        m.mass = 10400
        m.box("bbbbba", 0, 0, 127, 429, 390, 234, 19)
        m.box("iron", 0, -131, 206, 351, 147, 57, 9)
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
        m.cylinder(s, 0, 0, 210, 38, 8)
        for z in (109, 161):
            m.cylinder("iron", 0, -36, z, 11, 16, "y")
