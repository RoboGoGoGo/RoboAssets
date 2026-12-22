"""Workshop hand tools, meter and motor housings in their rigid, resting poses."""

from .parts import orbit


def build(m, key):
    steel, k, r, y = "steel", "black", "rubber", "f9b817"

    def shaft(length, radius):
        m.cylinder(steel, 0, -length / 2, 0, radius, length, "y")
        m.grasp(m.cylinder(r, 0, -length + 58, 0, radius + 5, 128, "y"))
        for i in range(10):
            m.cylinder(k, 0, 10 * i - length + 8, 0, radius + 5.4, 3, "y")
        m.cylinder(steel, 0, -length - 6, 0, radius + 4, 5, "y")

    def jaws(x, z, a):
        for sign in (-1, 1):
            m.tube(steel, [9, 9, 6], (x, 0, z), (x + sign * a, 12, z), (x + sign * (a + 4), 36, z))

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
        jaws(0, 0, 20)
        m.box(steel, 0, 7, 0, 49, 28, 14, 6)
        m.cylinder("iron", 0, 2, 0, 9, 24, "x")
        for x in range(-9, 12, 4):
            m.cylinder(steel, x, 2, 0, 10, 2, "x")
        m.box(steel, 16, 27, 0, 15, 24, 12)
    elif key in ("ratchet_wrench", "torque_wrench"):
        torque = key == "torque_wrench"
        m.mass = 1630 if torque else 306
        shaft(472 if torque else 181, 12 if torque else 8)
        m.oval(steel, 0, -8, 0, 39, 65, 18)
        m.cylinder(steel, 0, 3, 0, 20, 19)
        m.cylinder("iron", 0, 3, 9, 15, 4)
        m.cylinder("chrome", 0, 3, 12, 7, 4)
        m.box(steel, 0, 3, -16, 12, 12, 15)
        m.box(k, 7, -16, 10, 16, 7, 4)
        if torque:
            for i in range(24):
                m.box(k, 0, -320 + 4 * i, 12, 14 if i % 4 == 0 else 7, 0.8, 0.7)
            m.cylinder("gold", 0, -345, 0, 18, 12, "y")
    elif key == "pipe_cutter":
        m.mass = 432
        m.tube(
            "b42a20",
            12,
            (25, 34, 0),
            (-24, 34, 0),
            (-34, 23, 0),
            (-34, -21, 0),
            (-22, -33, 0),
            (14, -33, 0),
        )
        for x in (-14, 12):
            m.cylinder("iron", x, 24, 0, 9, 26)
            m.cylinder(steel, x, 24, 0, 4, 29)
        m.cylinder(k, 0, -13, 0, 15, 6)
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
        for a in (-1, 1):
            m.tube(steel, [8, 7, 7], (0, 0, 0), (a * 14, -29, 0), (a * 21, -62, 0))
            i = m.tube(
                mat,
                [10, 10, 9, 11],
                (a * 18, -44, 0),
                (a * 23, -span * 0.61, 0),
                (a * 24, -span * 0.9, 0),
                (a * 28, -span, 0),
            )
            if key == "diagonal_cutters":
                m.oval(steel, a * 6, 15, 0, 15, 37, 16)
            elif key == "needle_nose_pliers":
                m.tube(steel, [8, 5, 2], (a * 6, 5, 0), (a * 5, 21, 0), (a * 2, tip, 0))
            elif key == "locking_pliers":
                m.tube("iron", 7, (0, 0, 0), (a * 16, 16, 0), (a * 11, tip, 0))
                for d in range(6):
                    m.box(steel, a * 6, tip - d * 3, 0, 10, 1.8, 11)
            else:
                m.box("iron", a * 8, tip * 0.55, 0, 15, tip, 9, 3)
                for j in range(5):
                    m.cylinder(k, 0, 12 + 7 * j, 0, 1 + j * 0.55, 10)
        m.grasp(i)
        m.cylinder(steel, 0, 0, 0, 14, 17)
        m.cylinder("iron", 0, 0, 9, 5, 2)
        if key == "locking_pliers":
            m.cylinder("iron", 28, -span, 0, 6, 46, "y")
            m.cylinder(steel, 28, -span - 24, 0, 10, 12, "y")
            m.tube(steel, 5, (-21, -91, 0), (6, -107, 0), (7, -154, 0))
    elif key in ("ball_peen_hammer", "rubber_mallet"):
        mallet = key == "rubber_mallet"
        m.mass = 665 if mallet else 614
        m.grasp(
            m.tube("wood", [16, 14, 11, 15], (0, -305, 0), (0, -239, 0), (0, -82, 0), (0, 7, 0))
        )
        if mallet:
            m.cylinder(r, 0, 0, 0, 34, 109, "x")
            for x in (-50, 50):
                m.cylinder(k, x, 0, 0, 35, 6, "x")
        else:
            m.cylinder("iron", 0, 0, 0, 17, 84, "x")
            m.cylinder(steel, -43, 0, 0, 19, 18, "x")
            m.oval(steel, 47, 0, 0, 40, 36, 36)
            m.box("iron", 0, 0, 0, 39, 45, 34, 7)
    elif key in ("hand_saw", "hacksaw"):
        fine = key == "hacksaw"
        m.mass = 608 if fine else 575
        length = 300 if fine else 510
        i = m.tube(y, 14, (-8, 0, 0), (-47, 0, 0), (-66, 87, 0), (-13, 100, 0), (-5, 10, 0))
        m.grasp(i)
        if fine:
            m.tube(k, 11, (-10, 80, 0), (3, 103, 0), (275, 103, 0), (length, 76, 0), (length, 0, 0))
            m.box(steel, length / 2, 0, 0, length + 19, 14, 2)
        else:
            for j in range(20):
                h = 104 - 3 * j
                m.box(steel, (j + 0.5) * length / 20, h / 2 - 6, 0, length / 20 + 0.2, h, 2)
        for j in range(50):
            m.tube(
                steel,
                [3, 0.35],
                (length * j / 50, -5, 0),
                (length * (j + 0.55) / 50, -12, 0),
                sides=5,
            )
        for yy in (0, 85):
            m.cylinder(steel, -11, yy, 0, 6, 32)
    elif key == "utility_knife":
        m.mass = 170
        m.box(steel, 0, 0, 0, 145, 37, 20, 9)
        m.box("iron", 0, -4, 10, 106, 5, 2)
        m.box(k, 17, -4, 13, 22, 12, 6)
        m.box("chrome", 82, 0, 0, 31, 19, 1)
        m.cylinder("iron", -47, 6, 10, 4, 2)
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
        m.grasp(m.tube(r, [21, 17, 22], (-17, 0, 28), (-7, 0, 76), (6, 0, 131)), "y")
        m.tube(mat, 8, (-38, 0, 24), (-23, 0, 77), (-12, 0, 131))
        m.box(k, 18, 0, 105, 19, 28, 34)
        m.box(mat if not glue else k, -18, 0, 24, 87, 58, 23, 9)
        length = 110 if impact else 145
        m.cylinder(mat, 0, 0, 150, 33, length, "x")
        m.cylinder(k, -length / 2, 0, 150, 31, 17, "x")
        for i in range(6):
            for a in (-1, 1):
                m.box(k, -length / 2 + 10 + 5 * i, 31 * a, 150, 2, 4, 22)
        if glue:
            m.tube("gold", [16, 4], (70, 0, 150), (106, 0, 150))
            m.cylinder("white", -109, 0, 150, 6, 70, "x")
            m.tube(steel, 2, (48, -15, 138), (87, -15, 67), (87, 15, 67), (48, 15, 138))
        elif jig:
            m.box(steel, 0, 0, 0, 210, 85, 13)
            m.box(mat, 63, 0, 96, 72, 77, 139, 16)
            m.box(k, 66, 0, 29, 30, 45, 41)
            m.box(steel, 65, 0, -15, 9, 2, 112)
        else:
            m.box(k, -17, 0, 7, 112, 77, 32, 9)
            m.box(mat, -17, 0, -4, 108, 77, 9)
            m.cylinder("iron", length / 2 + 9, 0, 150, 28, 30, "x")
            if impact:
                m.cylinder("chrome", length / 2 + 12, 0, 150, 29, 24, "x")
                m.box(k, -7, -32, 149, 37, 6, 26)
                m.box("iron", -7, -36, 150, 25, 3, 5)
            else:
                for a, d in orbit(14, 28):
                    m.cylinder("canvas", length / 2 + 12, a, 150 + d, 1, 9, "x", 8)
            m.cylinder(steel, length / 2 + 25, 0, 150, 23, 9, "x")
            m.cylinder(k, length / 2 + 37, 0, 150, 16 if impact else 21, 27, "x")
            m.cylinder("iron", length / 2 + 54, 0, 150, 10, 13, "x", 6)
            for i in range(5):
                m.cylinder(r, length / 2 + 28 + i * 4, 0, 150, 17 if impact else 22, 2, "x")
    elif key == "angle_grinder":
        m.mass = 1860
        m.grasp(m.cylinder(y, -101, 0, 69, 34, 174, "x"), "y")
        m.cylinder(k, -181, 0, 69, 35, 53, "x")
        m.box(steel, 0, 0, 63, 74, 67, 63, 16)
        m.cylinder(k, 0, 0, 31, 26, 29)
        m.cylinder("iron", 0, 0, 14, 58, 7)
        m.cylinder("brass", 0, 0, 9, 13, 7)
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
        m.oval("mesh", 0, -134, 50, 75, 107, 69)
        for x in range(-30, 31, 6):
            m.box(k, x, 43, 43, 3, 12, 19)
    elif key == "soldering_iron":
        m.mass = 164
        m.grasp(m.cylinder("2458a9", 0, -50, 0, 17, 107, "y"))
        m.cylinder(r, 0, 1, 0, 19, 36, "y")
        m.cylinder(steel, 0, 54, 0, 7, 84, "y")
        m.tube("copper", [4, 0.5], (0, 93, 0), (0, 121, 0))
        m.tube(k, 3, (0, -103, 0), (1, -142, 0), (30, -176, 0), (82, -180, 0))
    elif key == "caulking_gun":
        m.mass = 712
        for x in (0, 224):
            m.cylinder("c23624", x, 0, 0, 31, 7, "x")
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
        m.grasp(m.tube(k, 11, (61, 0, 91), (22, 0, 105), (-67, 0, 85)), "y")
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
