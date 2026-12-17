"""A full-size biped with serial leg, waist, arm, hand and optical head axes."""

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from .bodywork import panel
from .hardware import amber, cyan, pin, shell, slate, visor
from .kinematics import robot


def _leg(i, side):
    x = i * 96
    yaw, roll, hip, knee, ankle = (
        side + "_" + joint for joint in ("hip_yaw", "hip_roll", "hip", "knee", "ankle")
    )
    yield (
        yaw,
        "base",
        "z",
        (x, 0, 827),
        (-48, 48),
        1.24,
        94,
        4,
        (
            rod(slate, "z", 27, 112, x, 0, 800),
            rod(c.iron, "z", 14, 101, x, 0, 786),
        ),
    )
    yield (
        roll,
        yaw,
        "-y" if i > 0 else "y",
        (x, 0, 730),
        (-19, 38),
        1.15,
        123,
        4,
        (
            rod(slate, "y", 108, 112, x, 0, 674),
            rod(visor, "y", 12, 94, x, -60, 683),
            rod(c.steel, "y", 5, 54, x, -68.5, 703),
        ),
    )
    yield (
        hip,
        roll,
        "-x",
        (x, 0, 730),
        (-38, 106),
        3.31,
        165,
        4.5,
        (
            rod(c.iron, "x", 136, 91, x, 0, 684.5),
            rod(shell, "x", 12, 76, i * 170, 0, 692),
            rod(slate, "x", 5, 44, i * 178.5, 0, 708),
            panel(slate, 101, 109, 302, x, 0, 564, 47),
            panel(shell, 118, 136, 228, x, -6, 566, 53),
            panel(shell, 89, 97, 107, x, 0, 469, 40),
            panel(visor, 69, 8, 80, x, -72, 550, 3.7),
            *row(3, 11, B(c.steel, 46, 4, 3, x, -77, 548), "z"),
            panel(c.iron, 7, 36, 146, i * 153, 6, 569, 3),
        ),
    )
    yield (
        knee,
        hip,
        "x",
        (x, 0, 403),
        (-4, 124),
        2.08,
        154,
        5,
        (
            rod(slate, "x", 122, 107, x, 0, 349.5),
            rod(c.steel, "x", 10, 76, i * 162, 0, 365),
            rod(visor, "x", 8, 51, i * 171, 0, 377.5),
            rod(amber, "x", 4, 23, i * 177, 0, 391.5),
            panel(slate, 80, 86, 266, x, 0, 252, 34),
            panel(shell, 104, 117, 176, x, 9, 274, 43),
            panel(shell, 75, 83, 95, x, 3, 184, 30),
            panel(slate, 11, 33, 125, i * 143, 6, 277, 5),
            panel(c.iron, 64, 11, 111, x, -49, 263, 5),
            *row(2, 42, rod(c.steel, "z", 108, 18, x, 0, 111)),
        ),
    )
    yield (
        ankle,
        knee,
        "-x",
        (x, 0, 100),
        (-38, 47),
        0.71,
        93,
        4,
        (
            rod(c.iron, "x", 86, 76, x, 0, 62),
            rod(c.steel, "x", 9, 52, i * 143.5, 0, 74),
            panel(slate, 72, 73, 40, x, 0, 80, 12),
        ),
    )
    yield (
        side + "_sole",
        ankle,
        "y",
        (x, 0, 60),
        (-19, 19),
        0.89,
        74,
        4,
        (
            panel(c.rubber, 127, 241, 21, x, -44, 10.5, 9, side + "_pad"),
            panel(slate, 124, 236, 23, x, -44, 31, 11),
            panel(shell, 107, 179, 32, x, -30, 44, 15),
            panel(visor, 92, 41, 12, x, -135, 42, 5),
            *row(3, 27, B(c.steel, 9, 9, 4, x, -138, 48)),
        ),
    )


def _arm(i, side):
    lift, roll, yaw, elbow, wrist = (
        side + "_" + joint for joint in ("shoulder", "lateral", "upper_twist", "elbow", "wrist")
    )
    x = i * 242
    yield (
        lift,
        "chest",
        "-x",
        (i * 170, 0, 1287),
        (-56, 160),
        1.08,
        73,
        4,
        (
            rod(slate, "x", 71, 124, i * 205.5, 0, 1225),
            rod(c.steel, "x", 12, 127, i * 194, 0, 1223.5),
        ),
    )
    yield (
        roll,
        lift,
        "-y" if i > 0 else "y",
        (x, 0, 1287),
        (-6, 105),
        0.89,
        49,
        4,
        (
            panel(shell, 112, 151, 143, x, 0, 1280, 55),
            rod(c.iron, "x", 16, 88, i * 295, 0, 1243),
            rod(c.steel, "x", 7, 62, i * 306.5, 0, 1256),
            rod(visor, "x", 4, 39, i * 312, 0, 1267.5),
            B(cyan, 4, 18, 6, i * 316, 0, 1284),
            rod(slate, "z", 28, 96, x, 0, 1181),
        ),
    )
    yield (
        yaw,
        roll,
        "z",
        (x, 0, 1181),
        (-95, 95),
        1.04,
        44,
        4.6,
        (
            rod(c.steel, "z", 17, 88, x, 0, 1164),
            panel(slate, 73, 80, 169, x, 0, 1089, 31),
            panel(shell, 91, 105, 127, x, 0, 1099, 41),
            panel(visor, 40, 7, 56, x, -53, 1098, 3),
            panel(amber, 22, 4, 7, x, -57, 1113, 1.8),
        ),
    )
    yield (
        elbow,
        yaw,
        "-x",
        (x, 0, 1009),
        (0, 139),
        1.27,
        52,
        4.3,
        (
            rod(slate, "x", 100, 93, x, 0, 962.5),
            rod(c.steel, "x", 8, 68, i * 296, 0, 975),
            rod(visor, "x", 4, 44, i * 302, 0, 987),
            panel(slate, 74, 78, 228, x, 0, 885, 35),
            panel(shell, 92, 103, 156, x, -2, 893, 43),
            panel(shell, 73, 84, 61, x, 0, 811, 27),
            panel(c.iron, 8, 34, 106, i * 285, 0, 895, 3.5),
            *row(3, 13, B(c.steel, 5, 19, 4, i * 290, 0, 889), "z"),
            rod(visor, "z", 17, 74, x, 0, 762),
            rod(cyan, "z", 6, 72, x, 0, 756),
        ),
    )
    yield (
        wrist,
        elbow,
        "z",
        (x, 0, 756),
        (-145, 145),
        0.44,
        13,
        5,
        (
            rod(c.steel, "z", 24, 64, x, 0, 732),
            panel(slate, 54, 85, 86, x, 0, 692, 24, side + "_palm"),
            panel(shell, 15, 70, 54, x + i * 23, 0, 696, 7),
            panel(c.iron, 26, 26, 78, x - i * 24, -33, 671, 11, pitch=i * 19),
            panel(c.rubber, 21, 23, 31, x - i * 34, -35, 640, 9),
        ),
    )
    digits = []
    for j in range(4):
        y = -29 + 19 * j
        length = (63, 75, 68, 54)[j]
        digits.extend(
            (
                panel(c.iron, 20, 16, length, x, y, 650 - length / 2, 7),
                panel(c.rubber, 18, 15, 29, x - i * 3.5, y, 645 - length, 7, pitch=i * 22),
                panel(shell, 7, 12, 30, x + i * 9, y, 629, 3),
            )
        )
    yield (
        side + "_grip",
        wrist,
        "y" if i == 1 else "-y",
        (x, 0, 650),
        (0, 32),
        0.106,
        5,
        2.6,
        tuple(digits),
    )


def _upper():
    yield (
        "waist",
        "base",
        "z",
        (0, 0, 968),
        (-55, 55),
        2.03,
        92,
        3.4,
        (
            rod(c.steel, "z", 18, 154, z=968),
            rod(slate, "z", 67, 179, z=986),
            *row(3, 12, rod(visor, "z", 6, 183, z=1018), "z"),
        ),
    )
    yield (
        "chest",
        "waist",
        "x",
        (0, 0, 1053),
        (-19, 24),
        8.9,
        135,
        3.2,
        (
            rod(slate, "x", 189, 105, z=1000.5),
            panel(slate, 220, 162, 179, 0, 0, 1121, 65),
            *row(2, 183, panel(shell, 49, 131, 145, 0, 3, 1124, 24)),
            panel(visor, 154, 28, 105, 0, -68, 1117, 12),
            *row(4, 15, panel(slate, 127, 11, 9, 0, -85, 1118, 4), "z"),
            panel(shell, 305, 192, 182, 0, 0, 1233, 70),
            panel(shell, 340, 185, 120, 0, 0, 1291, 53),
            panel(visor, 178, 22, 56, 0, -93, 1278, 10, "chest_screen"),
            panel(cyan, 62, 6, 7, 0, -104, 1277, 2.5),
            *row(2, 134, rod(c.glass, "y", 6, 24, y=-102, z=1266)),
            *row(3, 17, panel(slate, 45, 6, 6, 0, -95, 1216, 2.6), "z"),
            panel(slate, 204, 57, 176, 0, 91, 1242, 25, "pack"),
            *row(6, 20, panel(visor, 124, 7, 8, 0, 119, 1242, 3), "z"),
            rod(c.iron, "z", 17, 142, z=1351),
        ),
    )
    yield (
        "neck",
        "chest",
        "z",
        (0, 0, 1368),
        (-80, 80),
        0.85,
        17,
        3.6,
        (
            rod(c.steel, "z", 20, 116, z=1368),
            rod(visor, "z", 48, 100, z=1388),
            rod(cyan, "z", 5, 102, z=1407),
            rod(slate, "x", 105, 71, z=1400.5),
        ),
    )
    yield (
        "head",
        "neck",
        "x",
        (0, 0, 1436),
        (-30, 35),
        2.78,
        16,
        3,
        (
            panel(slate, 147, 151, 108, 0, -17, 1480, 52),
            panel(shell, 211, 204, 208, 0, 0, 1546, 93),
            panel(visor, 202, 129, 152, 0, -56, 1547, 61, "visor"),
            *row(2, 209, rod(slate, "x", 26, 113, 0, 5, 1492.5)),
            *row(2, 238, rod(shell, "x", 11, 87, 0, 5, 1505.5)),
            *row(2, 253, rod(visor, "x", 4, 51, 0, 5, 1523.5)),
            *row(2, 259, rod(cyan, "x", 3, 22, 0, 5, 1538)),
            *row(2, 86, rod(c.iron, "y", 9, 47, y=-118, z=1536.5)),
            *row(2, 86, rod(c.glass, "y", 6, 34, y=-125.5, z=1543)),
            *row(2, 86, rod(visor, "y", 3, 19, y=-130, z=1550.5)),
            *row(2, 86, rod(cyan, "y", 2, 9, y=-132.5, z=1555.5)),
            panel(cyan, 29, 4, 5, 0, -121, 1518, 1.7),
            *row(5, 13, panel(slate, 5, 11, 17, 0, -86, 1448, 2.2)),
        ),
    )


def _biped():
    return robot(
        "humanoid_robots",
        "workshop",
        6.1,
        (
            panel(slate, 286, 183, 124, 0, 0, 889, 57),
            panel(shell, 236, 190, 103, 0, -5, 900, 50),
            panel(visor, 85, 15, 33, 0, -98, 914, 7),
            B(amber, 33, 7, 8, 0, -105, 910),
            rod(c.iron, "z", 23, 185, z=945),
        ),
        (
            *_leg(-1, "left"),
            *_leg(1, "right"),
            *_upper(),
            *_arm(-1, "left"),
            *_arm(1, "right"),
        ),
        (
            pin("stereo", "visor", "observe", (0, -1, 0)),
            pin("status", "chest_screen", "signal", (0, -1, 0)),
            pin("battery", "pack", "charge", (0, 1, 0)),
            pin("left_hand", "left_palm", "grasp", (1, 0, 0)),
            pin("right_hand", "right_palm", "grasp", (-1, 0, 0)),
            pin("left_foot", "left_pad", "step", (0, 0, -1)),
            pin("right_foot", "right_pad", "step", (0, 0, -1)),
        ),
        {
            "wave": {
                "right_shoulder": 71,
                "right_lateral": 12,
                "right_elbow": 106,
                "right_wrist": -50,
                "left_elbow": 13,
                "neck": 14,
                "head": -5,
            },
            "carry": {
                "left_shoulder": 22,
                "right_shoulder": 22,
                "left_elbow": 74,
                "right_elbow": 74,
                "left_grip": 24,
                "right_grip": 24,
                "head": 12,
            },
            "squat": {
                "left_hip": 30,
                "right_hip": 30,
                "left_knee": 60,
                "right_knee": 60,
                "left_ankle": 30,
                "right_ankle": 30,
                "left_shoulder": 46,
                "right_shoulder": 46,
                "left_elbow": 27,
                "right_elbow": 27,
                "chest": 10,
                "head": -10,
            },
            "look_left": {
                "waist": -16,
                "neck": -40,
                "left_shoulder": 13,
                "left_elbow": 16,
                "right_elbow": 12,
            },
        },
        mobile=True,
    )


HUMANOIDS = {"humanoid_robot": _biped()}
