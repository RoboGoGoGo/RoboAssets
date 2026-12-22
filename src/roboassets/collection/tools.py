"""Workshop hand tools, meter and motor housings in their rigid, resting poses."""

from math import cos, pi, sin

from .forms import saw
from .parts import orbit


def build(m, key):
    steel, k, r, y = "steel", "black", "rubber", "f9b817"

    def shaft(length, radius):
        m.cylinder(steel, 0, -length / 2, 0, radius, length, "y")
        m.grasp(m.cylinder(r, 0, -length + 58, 0, radius + 5, 128, "y"))
        for i in range(10):
            m.cylinder(k, 0, 10 * i - length + 8, 0, radius + 5.4, 3, "y")
        m.cylinder(steel, 0, -length - 6, 0, radius + 4, 5, "y")

    def fastener(x, y, z, radius):
        m.cylinder("chrome", x, y, z, radius, 1.6)
        m.box("blackmetal", x, y, z + 0.85, radius * 1.44, 0.64, 0.28)

    if key == "combination_wrench":
        m.mass = 146
        m.grasp(m.box(steel, 0, -52, 0, 16.2, 86, 6.4, 2.8))
        m.add("chrome", (0, 2.3, 0), (37, 36.6, 7.5), "wrench_head")
        m.add("chrome", (0, -107, 0), (28, 28, 10), "box_end")
        for a in (-1, 1):
            m.box("chrome", 0, -53, a * 3.1, 10.4, 70, 0.36, 0.17)
    elif key == "adjustable_wrench":
        m.mass = 277
        m.grasp(m.box(steel, 0, -67, 0, 22, 140, 9, 4))
        m.box("iron", 0, -68, 4.5, 12, 113, 1)
        m.ring(steel, 0, -146, 0, 15, 10, 6)
        m.plate(
            steel,
            [
                (-12, -12),
                (10, -12),
                (25, 4),
                (27, 22),
                (24, 33),
                (16, 42),
                (9, 42),
                (9, 16),
                (-22, 16),
                (-24, 4),
            ],
            0,
            15,
            edge=0.82,
        )
        m.plate(
            "chrome",
            [(-25, 12), (-12, 11), (-11, 40), (-15, 41), (-24, 31), (-27, 21)],
            0,
            13,
            edge=0.65,
        )
        m.box("iron", -3, 5, 7.35, 27, 15, 1.2)
        m.cylinder("blackmetal", -3, 5, 5, 7, 21, "x")
        for x in range(-12, 8, 3):
            m.cylinder(steel, x, 5, 5, 7.7, 1.4, "x")
        for i in range(9):
            m.box("iron", -11 + 2 * i, 14, 7.58, 0.3, 3 if i % 4 == 0 else 1.7, 0.2)
        fastener(17, 8, 7.5, 3)
    elif key in ("ratchet_wrench", "torque_wrench"):
        torque = key == "torque_wrench"
        m.mass = 1630 if torque else 306
        shaft(472 if torque else 181, 12 if torque else 8)
        m.oval(steel, 0, -8, 0, 39, 65, 18)
        m.cylinder(steel, 0, 3, 0, 20, 19)
        m.cylinder("iron", 0, 3, 9, 15, 4)
        m.cylinder("chrome", 0, 3, 12, 7, 4)
        m.box(steel, 0, 3, -16, 12, 12, 15)
        m.ring("blackmetal", 0, 3, 9.5, 18.25, 1.5, 16.9)
        m.plate(
            "blackmetal", [(-4, -14), (-2, -19), (12, -22), (16, -18), (9, -15), (4, -12)], 10.5, 4
        )
        for x in (-12, 12):
            fastener(x, -9, 9.5, 2.2)
        m.oval("chrome", 6, 3, -18, 3, 3, 3)
        m.ring("chrome", 0, -37, 0, 13 if torque else 10, 6, 7, "y")
        if torque:
            for i in range(24):
                m.box(k, 0, -320 + 4 * i, 12, 14 if i % 4 == 0 else 7, 0.8, 0.7)
            m.cylinder("gold", 0, -345, 0, 18, 12, "y")
            for i in range(6):
                m.printed("35373b", (-6, -320 + 16 * i, 12.35), (10, 7, 0.48), str(20 + 20 * i))
            m.cylinder("blackmetal", 0, -484, 0, 14, 17, "y")
            m.ring(steel, 0, -490, 0, 15, 6, 12, "y", 64, teeth=24)
    elif key == "pipe_cutter":
        m.mass = 432
        m.plate(
            "b42a20",
            [
                (24, 42),
                (-25, 42),
                (-39, 33),
                (-45, 17),
                (-45, -18),
                (-34, -37),
                (-24, -42),
                (16, -42),
                (16, -27),
                (-23, -24),
                (-28, -17),
                (-28, 16),
                (-21, 23),
                (23, 24),
            ],
            0,
            21,
            edge=2,
        )
        for side in (-1, 1):
            m.hose(
                "8c1c17",
                2.5,
                (15, 33, 10 * side),
                (-34, 33, 10 * side),
                (-36, -33, 10 * side),
                (11, -34, 10 * side),
            )
        for x in (-14, 12):
            m.cylinder("iron", x, 24, 0, 9, 26)
            m.cylinder(steel, x, 24, 0, 4, 29)
        m.turn("blackmetal", 0, -16, -3, [(0, 0), (11, 0), (15, 2.7), (15, 3.3), (11, 6), (0, 6)])
        for a in (-1, 1):
            m.box(steel, 0, -23, a * 5, 20, 17, 4, 1)
        m.cylinder("chrome", 0, -16, 0, 4, 17)
        m.cylinder(steel, 0, -53, 0, 7, 64, "y")
        m.grasp(m.cylinder("bf2921", 0, -89, 0, 20, 21, "y"))
        for i in range(10):
            m.cylinder("iron", 0, -76 + i * 3, 0, 8, 1, "y")
    elif key in (
        "needle_nose_pliers",
        "locking_pliers",
        "wire_stripper",
        "diagonal_cutters",
        "crimping_tool",
    ):
        mat, span, tip, m.mass = {
            "needle_nose_pliers": ("17589a", 128, 63, 190),
            "locking_pliers": (steel, 174, 47, 450),
            "wire_stripper": (y, 116, 44, 170),
            "diagonal_cutters": ("b42722", 151, 30, 285),
            "crimping_tool": ("246bb3", 183, 49, 370),
        }[key]
        locking = key == "locking_pliers"
        stripper = key == "wire_stripper"
        crimper = key == "crimping_tool"
        for a in (-1, 1):

            def jaw(points, depth, edge=0.24, coat=steel, sign=a):
                m.plate(coat, [(x * sign, z) for x, z in points], 0, depth, edge=edge)

            # Tapered metal cheeks join the pivot to the molded handle.
            jaw([(1, -8), (9, -4), (20, -31), (27, -67), (16, -70), (9, -34)], 9)
            if locking:
                i = m.plate(
                    steel,
                    [
                        (a * x, h)
                        for x, h in [
                            (12, -31),
                            (22, -28),
                            (34, -96),
                            (35, -167),
                            (22, -169),
                            (21, -102),
                        ]
                    ],
                    0,
                    15,
                    edge=1.4,
                )
                m.hose("iron", 1.35, (a * 18, -47, 7), (a * 29, -99, 7), (a * 29, -159, 7))
            else:
                i = m.hose(
                    mat,
                    10,
                    (a * 17, -39, 0),
                    (a * 24, -span * 0.55, 0),
                    (a * 22, -span * 0.83, 0),
                    (a * 28, -span, 0),
                    sides=20,
                )
                m.oval(mat, 28 * a, -span, 0, 20, 19, 20)
                m.oval(mat, 18 * a, -42, 0, 27, 17, 23)
                m.hose(
                    "blackmetal",
                    1.65,
                    (a * 19, -52, 9),
                    (a * 25, -span * 0.63, 9),
                    (a * 22, -span * 0.85, 9),
                    (a * 26, -span * 0.96, 9),
                )
            if key == "diagonal_cutters":
                jaw([(0.2, 3), (12, 3), (15, 13), (14, 22), (9, 29), (3, 34), (0.2, 34)], 13, 0.62)
                m.plate(
                    "chrome",
                    [(a * x, y) for x, y in [(0.2, 8), (5, 13), (5, 28), (0.2, 33)]],
                    6.5,
                    1.2,
                )
            elif key == "needle_nose_pliers":
                jaw([(0.32, 5), (11, 4), (11, 13), (4, 49), (2.4, tip), (0.32, tip)], 8, 0.25)
                for j in range(14):
                    m.box("iron", a * 1.28, tip - 1 - 1.9 * j, 4, 2.1, 0.44, 0.32, 0.1)
            elif locking:
                jaw(
                    [
                        (1, 5),
                        (15, 4),
                        (20, 24),
                        (17, 40),
                        (11, 48),
                        (2, 48),
                        (2, 35),
                        (8, 29),
                        (9, 21),
                        (6, 14),
                    ],
                    13,
                    0.5,
                    "iron",
                )
                for h in range(36, 49, 2):
                    m.box("chrome", a * 3, h, 0, 5.3, 1.15, 13.5)
            elif stripper or crimper:
                inside = [(0.28, 9)]
                if stripper:
                    for j in range(6):
                        radius = 2.4 - 0.28 * j
                        for t in range(11):
                            inside.append(
                                (
                                    0.28 + radius * sin(t * pi / 10),
                                    15 + 5 * j - radius * cos(t * pi / 10),
                                )
                            )
                else:
                    for j in range(3):
                        h = 17 + 11 * j
                        inside.extend(
                            [(0.28, h - 4), (4 + j, h - 2), (4 + j, h + 2), (0.28, h + 4)]
                        )
                jaw(
                    inside + [(0.28, tip), (12, tip), (16, tip - 5), (16, 13), (10, 5)],
                    7.8,
                    0.06,
                    "blackmetal",
                )
                if a == 1:
                    numbers = ["10", "12", "14", "16", "18", "20"] if stripper else ["6", "4", "2"]
                    for j, num in enumerate(numbers):
                        m.printed(
                            "282930",
                            (9, 15 + 5 * j if stripper else 17 + 11 * j, 3.96),
                            (5, 4, 0.24),
                            num,
                        )
                elif crimper:
                    for j, color in enumerate(["d84b31", "2673b0", "eac52b"]):
                        m.cylinder(color, -10, 17 + 11 * j, 4, 2.3, 0.6)
        m.grasp(i)
        m.cylinder(steel, 0, 0, 0, 13, 14)
        m.ring("iron", 0, 0, 7.1, 6.4, 1, 5.75)
        fastener(0, 0, 7.35, 5.5)
        if locking:
            m.cylinder("iron", 28, -span, 0, 6, 46, "y")
            m.cylinder(steel, 28, -span - 24, 0, 10, 12, "y", 48)
            for j in range(6):
                m.cylinder("blackmetal", 28, -175 - 2 * j, 0, 6.6, 1, "y")
            m.plate("iron", [(-26, -96), (21, -130), (27, -122), (-21, -86)], 0, 7)
            m.hose(steel, 3.4, (-22, -91, 0), (4, -107, 0), (9, -154, 0))
            for x, h in [(-22, -91), (26, -126)]:
                fastener(x, h, 7.65, 4.2)
    elif key in ("ball_peen_hammer", "rubber_mallet"):
        mallet = key == "rubber_mallet"
        m.mass = 665 if mallet else 614
        m.grasp(
            m.turn(
                "wood",
                0,
                -319,
                0,
                [
                    (0, 0),
                    (10, 0),
                    (15, 3),
                    (16, 9),
                    (15, 21),
                    (15, 76),
                    (13, 148),
                    (11.5, 212),
                    (12.4, 259),
                    (14, 289),
                    (14, 334),
                    (0, 334),
                ],
                "y",
            )
        )
        if mallet:
            m.turn(
                r,
                -55,
                0,
                0,
                [
                    (0, 0),
                    (31, 0),
                    (34, 1),
                    (35, 4),
                    (35, 9),
                    (33, 11),
                    (33, 99),
                    (35, 101),
                    (35, 106),
                    (34, 109),
                    (31, 110),
                    (0, 110),
                ],
                "x",
            )
            for x in (-44, 44):
                m.ring(k, x, 0, 0, 33.5, 2, 32, "x")
        else:
            m.turn(
                "iron",
                -53,
                0,
                0,
                [
                    (0, 0),
                    (17, 0),
                    (19, 2),
                    (19, 14),
                    (16, 19),
                    (14, 24),
                    (15, 32),
                    (18, 36),
                    (18, 69),
                    (14, 75),
                    (12, 82),
                    (15, 86),
                    (0, 86),
                ],
                "x",
            )
            m.cylinder(steel, -53, 0, 0, 16.8, 1.3, "x")
            m.oval(steel, 46, 0, 0, 39, 36, 36)
            m.box("iron", 0, 0, 0, 39, 45, 34, 7)
            m.oval("maple", 0, 22, 0, 26, 3, 19)
            m.box(steel, 0, 23.3, 0, 19, 1, 2)
    elif key in ("hand_saw", "hacksaw"):
        fine = key == "hacksaw"
        m.mass = 608 if fine else 575
        length = 300 if fine else 510
        i = m.hose(y, 13, (-6, 0, 0), (-49, 0, 0), (-66, 87, 0), (-13, 100, 0), (-4, 10, 0))
        m.grasp(i)
        m.hose(k, 14, (-51, 11, 0), (-57, 37, 0), (-61, 73, 0))
        if fine:
            m.hose(k, 10, (-14, 83, 0), (3, 103, 0), (275, 103, 0), (length, 76, 0), (length, 0, 0))
            m.sculpt(steel, saw, length, 135, 12, 12, 1.15, 1.25)
            m.cylinder("chrome", -21, 6, 0, 4, 53, "x")
            m.box("iron", -46, 6, 0, 5, 28, 9, 2)
            for x in (4, length - 4):
                m.cylinder(steel, x, 6, 0, 4, 25)
        else:
            m.sculpt(steel, saw, length, 108, 96, 36, 4, 1.7)
        for yy in (0, 85):
            m.cylinder(steel, -11, yy, 0, 6, 30)
            fastener(-11, yy, 15, 4)
    elif key == "utility_knife":
        m.mass = 170
        outline = [
            (-76, -6),
            (-70, -15),
            (-58, -19),
            (39, -14),
            (72, -9),
            (73, 10),
            (55, 14),
            (0, 19),
            (-59, 17),
            (-73, 9),
        ]
        m.plate("iron", outline, 0, 2)
        for sign in (-1, 1):
            m.plate(steel, outline, 5.2 * sign, 9, edge=1.7)
        m.box("blackmetal", 0, -4, 10, 106, 6, 2)
        m.box(k, 17, -4, 13, 22, 12, 6)
        for x in range(9, 27, 3):
            m.box(r, x, -4, 16, 0.95, 10, 1)
        m.plate("chrome", [(59, -8), (105, -8), (89, 9), (59, 9)], 0, 1)
        m.plate("iron", [(75, -8), (105, -8), (102, -5.5), (75, -5.5)], 0.53, 0.16, edge=0.04)
        fastener(-52, 0, 10, 4)
        for x in range(-32, 29, 7):
            m.box("iron", x, 13, 9, 3, 7, 3)
    elif key in ("cordless_drill", "impact_driver", "hot_glue_gun", "jigsaw"):
        jig = key == "jigsaw"
        glue = key == "hot_glue_gun"
        impact = key == "impact_driver"
        mat = "3261a0" if glue else y
        m.mass = {
            "cordless_drill": 1410,
            "impact_driver": 1130,
            "hot_glue_gun": 267,
            "jigsaw": 2540,
        }[key]
        if jig:
            m.box(steel, -16, 0, 0, 169, 85, 7, 2)
            for a in (-1, 1):
                m.box(steel, 83, 32 * a, 0, 52, 21, 7)
                m.box("blackmetal", 8, 40 * a, 9, 158, 4, 13)
            m.box(mat, -5, 0, 58, 162, 73, 83, 22)
            m.box("iron", 62, 0, 60, 61, 75, 91, 14)
            m.box(k, 73, 0, 27, 32, 39, 23)
            m.grasp(
                m.hose(
                    k, 17, (-68, 0, 80), (-68, 0, 137), (-35, 0, 148), (43, 0, 148), (69, 0, 92)
                ),
                "y",
            )
            m.hose(y, 11, (-70, 0, 77), (-75, 0, 140), (-34, 0, 157), (50, 0, 157), (79, 0, 88))
            m.box(k, 34, 0, 121, 34, 22, 23, 7)
            m.box("chrome", 79, 0, -17, 8, 1.1, 86)
            for j in range(17):
                h = -60 + j * 3
                m.plate(steel, [(82, h), (85, h + 1), (82, h + 2.6)], 0, 0.95, side=True)
            m.hose(steel, 2, (91, -13, 62), (99, -13, 10), (99, 13, 10), (91, 13, 62))
            m.badge("blackmetal", (-4, -36.8, 57), (55, 1.5, 21), "JIGSAW")
            m.ring(k, -87, 0, 44, 20, 24, 14, "x")
            for a in (-1, 1):
                for x in range(-64, -30, 6):
                    m.box(k, x, 36 * a, 58, 3, 4, 27)
            return
        if glue:
            m.plate(
                mat,
                [
                    (-65, 127),
                    (-53, 113),
                    (43, 116),
                    (73, 135),
                    (73, 155),
                    (37, 174),
                    (-56, 174),
                    (-66, 164),
                ],
                0,
                43,
                edge=4,
                side=True,
            )
            m.grasp(
                m.plate(mat, [(-54, 2), (-13, 2), (11, 125), (-23, 131)], 0, 37, edge=4, side=True),
                "y",
            )
            m.plate("da5426", [(-2, 52), (11, 53), (26, 87), (22, 116), (8, 117)], 0, 21, side=True)
            m.turn(
                "brass",
                72,
                0,
                145,
                [(1.8, 0), (12, 0), (12, 8), (8, 11), (3.5, 34), (1.8, 34), (1.8, 0)],
                "x",
            )
            m.ring(k, -65, 0, 145, 14, 14, 6.4, "x")
            m.cylinder("white", -109, 0, 145, 6, 89, "x")
            m.hose(steel, 2, (46, -18, 136), (88, -18, 36), (88, 18, 36), (46, 18, 136))
            m.hose(k, 3, (-35, 0, 10), (-37, 0, -15), (-91, 8, -22), (-154, 33, -16))
            for a in (-1, 1):
                m.box(k, -17, 21 * a, 145, 61, 2, 17, 1)
                m.cylinder("white", -17, 22 * a, 145, 5, 52, "x")
                for x in (-48, 42):
                    m.cylinder(steel, x, 21 * a, 125, 3, 3, "y")
            return
        m.grasp(m.hose(r, 19, (-17, 0, 28), (-8, 0, 76), (6, 0, 131), sides=24), "y")
        m.hose(mat, 10, (-36, 0, 24), (-24, 0, 77), (-10, 0, 130))
        for j in range(5):
            m.box(k, -14 + 2 * j, 0, 46 + 9 * j, 23, 37, 2.4, 1)
        m.plate(k, [(7, 96), (20, 95), (27, 111), (24, 125), (6, 126)], 0, 25, edge=2, side=True)
        m.box(k, 3, 0, 119, 43, 53, 11, 3)
        m.box(mat, -15, 0, 30, 87, 57, 25, 10)
        m.box(k, -16, 0, 10, 110, 75, 33, 8)
        m.box(mat, -16, 0, -3, 107, 75, 8)
        m.box(r, -16, 0, -10, 112, 78, 10, 3)
        m.box(y, 38, 0, 17, 12, 43, 14, 3)
        for a in (-1, 1):
            m.box("iron", -15, 37 * a, 13, 75, 2, 14)
            m.box(mat, -16, 30 * a, 28, 80, 5, 5)
            for j in range(6):
                m.box("blackmetal", -43 + j * 6, 38 * a, 13, 3, 2, 11)
        rear = -56 if impact else -72
        neck = 37 if impact else 56
        m.turn(
            mat,
            rear,
            0,
            150,
            [
                (0, 0),
                (26, 0),
                (32, 5),
                (35, 16),
                (35, 34),
                (32, 51),
                (33, neck - rear - 7),
                (30, neck - rear),
                (0, neck - rear),
            ],
            "x",
        )
        m.turn(k, rear - 13, 0, 150, [(0, 0), (20, 0), (29, 4), (32, 12), (32, 20), (0, 20)], "x")
        m.box(mat, -3, 0, 130, 65, 58, 37, 13)
        for a in (-1, 1):
            m.box(k, 3, a * 32, 150, 39, 4, 23, 2)
            for j in range(5):
                m.box(k, rear + 10 + j * 5, a * 33, 150, 2.7, 5, 23)
            for x in [rear + 8, neck - 6]:
                m.cylinder(steel, x, 31 * a, 140, 2.4, 4, "y")
        m.badge(k, (3, -34.1, 150), (38, 0.6, 20), "IMPACT" if impact else "DRILL")
        m.badge("blackmetal", (-15, -38.25, 13), (70, 1.1, 13), "Li-ion")
        if impact:
            m.turn(
                "iron",
                neck,
                0,
                150,
                [(0, 0), (32, 0), (32, 5), (29, 8), (27, 19), (18, 29), (14, 32), (0, 32)],
                "x",
            )
            for x in [neck + 6, neck + 13]:
                m.ring("chrome", x, 0, 150, 30, 2, 25, "x")
            m.ring(k, neck + 39, 0, 150, 15, 18, 7, "x", 64, teeth=24)
            m.ring("chrome", neck + 47, 0, 150, 12, 4, 7, "x")
            m.ring("iron", neck + 46, 0, 150, 8, 5, 4, "x", 6)
        else:
            m.ring(k, neck + 10, 0, 150, 31, 23, 16, "x", 96, teeth=18)
            for a, d in orbit(12, 29):
                m.cylinder("canvas", neck + 12, a, 150 + d, 1.1, 7, "x", 8)
            m.cylinder(steel, neck + 23, 0, 150, 25, 5, "x")
            m.ring(k, neck + 39, 0, 150, 23, 31, 12, "x", 112, teeth=32)
            m.turn(
                "chrome",
                neck + 53,
                0,
                150,
                [(9, 0), (22, 0), (22, 4), (15, 11), (9, 11), (9, 0)],
                "x",
            )
            for a, d in orbit(3, 6.5):
                m.tube(
                    "iron",
                    [4.4, 2.5],
                    (neck + 52, a, 150 + d),
                    (neck + 70, a * 0.61, 150 + 0.61 * d),
                    sides=6,
                )
    elif key == "angle_grinder":
        m.mass = 1860
        m.grasp(m.cylinder(y, -101, 0, 69, 34, 174, "x"), "y")
        m.cylinder(k, -181, 0, 69, 35, 53, "x")
        m.box(steel, 0, 0, 63, 74, 67, 63, 16)
        m.cylinder(k, 0, 0, 31, 26, 29)
        m.cylinder("iron", 0, 0, 14, 58, 7)
        m.cylinder("brass", 0, 0, 9, 13, 7)
        guard = [
            (rad * cos(t * pi / 36), rad * sin(t * pi / 36))
            for rad, steps in [(63, range(17, 56)), (59, range(55, 16, -1))]
            for t in steps
        ]
        m.plate(k, guard, 17, 20)
        m.plate(k, [(0, 0)] + guard[:39], 26, 3)
        m.cylinder(k, 0, 0, 98, 10, 11)
        for a in (-1, 1):
            m.cylinder(steel, 18, a * 32, 78, 4, 6, "y")
        for j in range(4):
            m.ring(r, -178 + j * 8, 0, 69, 35, 4, 31, "x")
        m.cylinder(r, 0, 83, 70, 15, 108, "y")
        m.box(k, -119, 0, 103, 44, 19, 8)
    elif key == "orbital_sander":
        m.mass = 1270
        for z, radius, h, mat in [
            (6, 64, 12, r),
            (16, 61, 11, k),
            (37, 52, 35, y),
            (64, 42, 27, k),
        ]:
            m.cylinder(mat, 0, 0, z, radius, h)
        m.oval(y, 0, 0, 87, 103, 95, 56)
        m.cylinder(k, 0, -69, 51, 18, 70, "y")
        m.add("mesh", (0, -137, 50), (76, 114, 66), "cushion", 2, 1.53)
        m.cylinder("blackmetal", 0, -94, 51, 25, 18, "y")
        m.ring("iron", 0, 0, 4, 64.6, 3, 59)
        m.cylinder("b67a43", 0, 0, -0.8, 63, 2)
        m.box(k, 0, 42, 84, 34, 13, 21, 4)
        m.box("b32416", 0, 49, 84, 20, 4, 12)
        for x in range(-30, 31, 6):
            m.box(k, x, 43, 43, 3, 12, 19)
    elif key == "soldering_iron":
        m.mass = 164
        m.grasp(m.cylinder("2458a9", 0, -50, 0, 17, 107, "y"))
        m.cylinder(r, 0, 1, 0, 19, 36, "y")
        m.cylinder(steel, 0, 54, 0, 7, 84, "y")
        m.tube("copper", [4, 0.5], (0, 93, 0), (0, 121, 0))
        m.cylinder("iron", 0, 91, 0, 8.4, 11, "y", 6)
        for i in range(5):
            m.cylinder(r, 0, -100 - i * 4, 0, 9 - i, 3, "y")
        m.hose(
            k,
            3,
            (0, -103, 0),
            (1, -142, 0),
            (30, -176, 0),
            (110, -180, 0),
            (125, -119, 0),
            (89, -94, 0),
        )
        m.box(k, 79, -94, 0, 33, 25, 18, 6)
        for a in (-7, 7):
            m.box(steel, 53, -94 + a, 0, 21, 1.7, 6)
    elif key == "caulking_gun":
        m.mass = 712
        for x in (0, 224):
            m.ring("c23624", x, 0, 0, 31, 7, 6 if x == 0 else 16, "x")
        m.hose(steel, 4, (-143, 0, 0), (-167, 0, 0), (-170, 0, -34), (-149, 0, -41))
        m.plate("iron", [(-22, -27), (22, -27), (23, -55), (-14, -44)], 0, 23, side=True)
        m.cylinder(steel, 8, 0, -39, 5, 28, "y")
        m.box("iron", -14, 0, 6, 5, 29, 43)
        for x in range(-120, 0, 7):
            m.box("iron", x, 0, -4, 3, 4, 2)
        for a in (-1, 1):
            m.box("c23624", 112, a * 28, -7, 221, 6, 29)
        m.cylinder(steel, -45, 0, 0, 4, 201, "x")
        m.cylinder("iron", 50, 0, 0, 24, 7, "x")
        for a in (-1, 1):
            i = m.tube(k, 10, (1, 0, -10), (a * 16, 0, -64), (a * 29, 0, -122))
        m.grasp(i, "y")
    elif key == "staple_gun":
        m.mass = 730
        m.box(steel, 0, 0, 27, 161, 36, 53, 5)
        m.box(steel, 61, 0, 56, 47, 38, 95, 8)
        m.box("iron", 0, 0, 3, 165, 27, 10)
        m.grasp(m.hose(k, 10, (61, 0, 91), (22, 0, 105), (-67, 0, 85)), "y")
        for a in (-1, 1):
            m.plate(
                "chrome",
                [(-75, 13), (74, 13), (74, 90), (44, 90), (32, 48), (-66, 48), (-76, 39)],
                18 * a,
                2,
                side=True,
            )
            m.plate(
                steel,
                [(-65, 77), (32, 91), (56, 67), (64, 90), (31, 106), (-66, 92)],
                11 * a,
                2,
                side=True,
            )
        m.box(k, -86, 0, 4, 12, 25, 11, 3)
        m.box("blackmetal", 71, 0, 4, 14, 37, 6)
        m.cylinder("blackmetal", 57, 0, 83, 7, 43, "y")
        for x in (-61, 0, 66):
            m.cylinder("iron", x, 0, 31, 5, 39, "y")
    elif key == "digital_multimeter":
        m.mass = 550
        m.box(y, 0, 0, 0, 89, 168, 46, 12)
        m.printed("32373b", (0, 0, 22), (75, 153, 10), "meter", 4)
        m.printed("a0af97", (0, 47, 27), (64, 43, 4), "reading")
        m.cylinder(k, 0, -18, 31, 23, 14)
        m.box(r, 0, -18, 41, 11, 41, 9)
        m.box("white", 0, -1, 45.5, 2, 6, 0.4)
        for x in (-23, 0, 23):
            m.ring("b92421" if x else k, x, -63, 28, 9, 5, 5)
            m.cylinder("0f1012", x, -63, 27.1, 5.1, 0.5)
            m.box(k, x, 15, 29, 14, 8, 7)
