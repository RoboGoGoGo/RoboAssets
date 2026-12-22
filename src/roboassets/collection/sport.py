"""Sports and outdoor inventory. Cords, straps and strings retain their rest shapes."""

from math import cos, pi, sin

from .home import shoe
from .parts import orbit


def build(m, key):
    s, k, g, w = "steel", "black", "rubber", "white"
    if key in (
        "basketball",
        "soccer_ball",
        "baseball",
        "tennis_ball",
        "rugby_ball",
        "medicine_ball",
    ):
        rad, mat, m.mass = {
            "basketball": (120, "leather", 620),
            "soccer_ball": (110, "football", 430),
            "baseball": (36.5, "ceramic", 145),
            "tennis_ball": (33, "c2d434", 58),
            "rugby_ball": (95, w, 440),
            "medicine_ball": (178, "hide", 6360),
        }[key]
        length = 148 if key == "rugby_ball" else rad
        m.oval(mat, 0, 0, 0, length * 2, rad * 2, rad * 2)
        if key == "soccer_ball":
            # Each face of the football follows the great-circle seams.
            # The small valve is an independent part.
            m.cylinder("black", 0, 0, -109, 4, 3)
        elif key in ("tennis_ball", "baseball"):
            path = []
            for j in range(120):
                u = 2 * pi * j / 120
                phi = 0.91 * sin(2 * u)
                x, y, z = rad * cos(phi) * cos(u), rad * cos(phi) * sin(u), rad * sin(phi)
                path.append((x, y, z))
                if key == "baseball" and j % 2 == 0:
                    m.oval("aa2a28", x, y, z, 2.9, 2.3, 2.7)
            m.tube(
                "b23121" if key == "baseball" else w,
                0.6 if key == "baseball" else 1.4,
                *path,
                closed=True,
                sides=7,
            )
        else:
            band = "0b365c" if key == "rugby_ball" else g
            for axis in ("z", "y"):
                m.loop(
                    band,
                    0,
                    0,
                    0,
                    2 * length if axis == "z" else 2 * rad,
                    2 * rad if axis == "z" else 2 * length,
                    rad * 0.016,
                    axis,
                    n=64,
                )
            if key == "basketball":
                for a in (-1, 1):
                    path = []
                    for i in range(80):
                        u = i * pi / 40
                        phi = a * (0.47 + 0.23 * cos(2 * u))
                        path.append(
                            (rad * sin(phi), rad * cos(phi) * cos(u), rad * cos(phi) * sin(u))
                        )
                    m.tube(g, 2.1, *path, closed=True, sides=8)
            if key == "medicine_ball":
                m.loop("mesh", 0, 0, 0, 355, 355, 4, "x")
                m.oval("canvas", 0, -176, 0, 81, 11, 51)
            if key == "rugby_ball":
                for x in range(-32, 33, 8):
                    m.box("navy", x, 0, 94 - abs(x) * 0.04, 3, 25, 4)
    elif key in ("tennis_racket", "badminton_racket"):
        badminton = key == "badminton_racket"
        mat = "174c3e" if not badminton else "da4c20"
        W, D, grip, m.mass = (198, 247, 11, 85) if badminton else (276, 334, 16, 305)
        m.loop(mat, 0, 0, 0, W, D, 5 if badminton else 11, n=64)
        for j in range(-8, 9):
            a = j / 9
            f = (1 - a * a) ** 0.5
            m.cylinder("canvas", a * W / 2, 0, 0.5, 0.68, D * f, "y", 8)
            m.cylinder("canvas", 0, a * D / 2, -0.5, 0.68, W * f, "x", 8)
        if badminton:
            m.cylinder(k, 0, -238, 0, 4, 244, "y")
        else:
            for a in (-1, 1):
                m.tube(mat, 10, (a * 83, -131, 0), (a * 62, -200, 0), (a * 9, -292, 0))
        start = 345 if badminton else 275
        m.grasp(m.cylinder("hide", 0, -start - 70, 0, grip, 156, "y", 8))
        for j in range(10):
            m.cylinder(g, 0, -start - 15 * j, 0, grip + 1, 2, "y", 8)
        m.cylinder(k, 0, -start - 149, 0, grip + 3, 7, "y")
    elif key == "baseball_bat":
        m.mass = 890
        m.grasp(
            m.turn(
                "maple",
                0,
                0,
                0,
                [
                    (0, 0),
                    (23, 0),
                    (25, 6),
                    (24, 11),
                    (14, 16),
                    (13, 242),
                    (17, 420),
                    (31, 610),
                    (34, 758),
                    (33, 823),
                    (28, 838),
                    (0, 838),
                ],
            )
        )
        m.cylinder("walnut", 0, 0, 653, 33, 12)
        m.cylinder("walnut", 0, 0, 672, 34, 4)
    elif key == "golf_club":
        m.mass = 330
        m.tube("blackmetal", [6, 8], (0, 0, 30), (-142, 0, 1115))
        m.grasp(m.tube(g, [11, 14], (-116, 0, 914), (-146, 0, 1143)))
        m.oval("blackmetal", 44, 0, 33, 124, 109, 71)
        m.oval(s, 46, -42, 36, 102, 34, 50)
        for j in range(5):
            m.box("iron", 47, -58, 29 + j * 4, 63, 3, 1)
    elif key == "hockey_stick":
        m.mass = 385
        m.tube(k, [16, 15, 14], (0, 0, 40), (-130, 0, 1035), (-191, 0, 1598))
        m.box("hide", 119, 0, 37, 274, 19, 73, 9)
        m.tube("mesh", 18, (-175, 0, 1445), (-191, 0, 1598))
        for i in range(8):
            m.box(g, 137 + 13 * i, 0, 37, 8, 21, 73)
    elif key == "kettlebell":
        m.mass = 16000
        m.oval("iron", 0, 0, 92, 194, 164, 178)
        m.cylinder("iron", 0, 0, 11, 55, 22)
        m.grasp(
            m.tube(
                "iron",
                18,
                (-68, 0, 136),
                (-89, 0, 209),
                (-80, 0, 236),
                (-55, 0, 250),
                (55, 0, 250),
                (80, 0, 236),
                (89, 0, 209),
                (68, 0, 136),
            ),
            "y",
        )
        m.cylinder(k, 0, -79, 98, 34, 8, "y")
        for x in (-87, 87):
            m.cylinder("f6c32a", x, 0, 214, 19, 10)
    elif key == "foam_roller":
        m.mass = 530
        m.cylinder(g, 0, 0, 0, 76, 454, "x")
        for x in (-225, 225):
            m.cylinder(k, x, 0, 0, 73, 7, "x")
            m.loop("iron", x * 1.02, 0, 0, 124, 124, 1.5, "x")
    elif key == "yoga_block":
        m.mass = 196
        m.box("7c558e", 0, 0, 0, 228, 152, 102, 15)
        m.box("9162a0", 0, 0, 0, 228.4, 152.4, 8, 3)
    elif key == "ab_roller":
        m.mass = 608
        m.cylinder(s, 0, 0, 0, 14, 314, "x")
        m.ring(g, 0, 0, 0, 91, 74, 60, "x")
        for a in (-1, 1):
            m.grasp(m.cylinder(k, 101 * a, 0, 0, 19, 111, "x"), "y")
            for i in range(7):
                m.cylinder(g, a * (60 + i * 14), 0, 0, 20, 6, "x")
        for x, y in orbit(8, 62):
            m.tube("iron", 8, (0, 0, 0), (0, x, y))
    elif key == "bicycle_helmet":
        m.mass = 266
        m.oval(w, 0, 0, 0, 213, 283, 161, 4, 0.025)
        m.loop("iron", 0, 0, -28, 201, 266, 11)
        for x in range(-3, 4):
            m.oval("mesh", 25 * x, 0, 75 - 2.3 * x * x, 14, 137, 16)
        for a in (-1, 1):
            m.tube(k, 5, (a * 87, -49, -35), (a * 51, 0, -140), (a * 84, 73, -32))
    elif key == "boxing_glove":
        m.mass = 397
        m.oval("redskin", 0, 39, 0, 146, 173, 121, 2, 0.04)
        m.oval("redskin", -58, 4, 12, 61, 114, 68, tilt=-0.3)
        m.box("hide", 0, -68, 0, 121, 95, 90, 31)
        m.box(w, 0, -79, 45, 81, 38, 4)
        m.loop(k, 0, -114, 0, 64, 92, 6, "y")
    elif key == "swim_goggles":
        m.mass = 47
        for a in (-1, 1):
            m.loop(g, a * 33, 0, 0, 57, 37, 6)
            m.oval("mirror", a * 33, 0, 4, 56, 36, 17)
        m.box(k, 0, 0, 0, 19, 9, 6)
        m.tube(
            "rubber",
            3,
            (-65, 0, 0),
            (-81, 0, -66),
            (-56, 0, -154),
            (0, 0, -172),
            (56, 0, -154),
            (81, 0, -66),
            (65, 0, 0),
        )
    elif key == "roller_skate":
        m.mass = 1340
        m.oval(w, 34, 0, 111, 206, 99, 86)
        m.box(w, -58, 0, 172, 126, 99, 201, 36)
        m.box("wood", 0, 0, 80, 245, 93, 23, 7)
        for x in (-84, 84):
            m.cylinder(s, x, 0, 42, 11, 134, "y")
            for y in (-55, 55):
                m.cylinder("9cd5dc", x, y, 35, 35, 34, "y")
                m.cylinder(s, x, y, 35, 15, 39, "y")
        for z in range(151, 249, 12):
            m.box("canvas", 4, 0, z, 8, 59, 4)
        m.cylinder("rubber", 126, 0, 54, 21, 39)
    elif key == "carabiner":
        m.mass = 94
        m.tube(
            s,
            6,
            (-1, 0, -39),
            (-21, 0, -36),
            (-29, 0, -19),
            (-30, 0, 26),
            (-25, 0, 42),
            (-9, 0, 52),
            (18, 0, 49),
            (32, 0, 33),
            (7, 0, -33),
            closed=True,
        )
        m.grasp(m.tube("brass", 10, (14, 0, -14), (26, 0, 18)), "y")
        for z in range(-9, 16, 6):
            m.cylinder(k, 19 + 0.36 * z, 0, z, 11, 2)
    elif key == "camping_mug":
        m.mass = 90
        m.turn("163863", 0, 0, 0, [(0, 0), (30, 0), (32, 3), (32, 57), (30, 57), (30, 4), (0, 4)])
        m.loop(w, 0, 0, 56, 63, 63, 2)
        m.loop("163863", 40, 0, 31, 38, 26, 4, "y")
    elif key == "hiking_boot":
        m.mass = 496
        shoe(m, True)
    elif key == "trekking_pole":
        m.mass = 246
        for z, rad, h, mat in [
            (63, 5, 126, "iron"),
            (264, 7, 341, s),
            (620, 8, 397, "cb4f22"),
            (950, 9, 331, k),
        ]:
            m.cylinder(mat, 0, 0, z, rad, h)
        m.grasp(m.cylinder("rubber", 0, 0, 1177, 17, 159))
        for z in (427, 800):
            m.cylinder(k, 0, 0, z, 13, 40)
            m.box(g, 12, 0, z, 15, 18, 32)
        m.cylinder(g, 0, 0, 91, 28, 5)
        m.loop("mesh", 34, 0, 1160, 145, 60, 5, "y")
    elif key == "binoculars":
        m.mass = 585
        m.box(k, 0, 0, 0, 105, 72, 28)
        for a in (-1, 1):
            m.cylinder(g, a * 36, 0, 0, 29, 125, "y")
            m.cylinder("screen", a * 36, -63, 0, 24, 4, "y")
            m.cylinder(k, a * 36, 76, 0, 19, 33, "y")
            for z in (63, 70, 77, 84):
                m.cylinder(g, a * 36, z, 0, 20, 4, "y")
        m.cylinder("iron", 0, 33, 0, 15, 28, "y")
    elif key == "gas_canister":
        m.mass = 375
        m.turn(
            "bd2622",
            0,
            0,
            0,
            [(0, 0), (54, 0), (55, 5), (55, 63), (52, 71), (42, 78), (18, 86), (0, 86)],
        )
        m.loop(s, 0, 0, 3, 110, 110, 2)
        m.cylinder(s, 0, 0, 87, 18, 7)
        m.cylinder("brass", 0, 0, 94, 7, 9)
        m.cylinder(w, 0, 0, 29, 55.35, 6)
