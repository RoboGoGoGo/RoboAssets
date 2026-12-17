"""Differential-drive picking base with a lift, nested slides and parallel gripper."""

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from ..model import Finish
from .bodywork import panel
from .hardware import amber, chassis, cyan, drive_wheel, pin, shell, slate, stereo, stop, visor
from .kinematics import robot

_jade = c.Stock("polymer", Finish((29, 141, 96), 0.35), 0.46)


def _mast():
    yield panel(slate, 548, 614, 51, 0, 12, 266, 23)
    yield panel(_jade, 460, 266, 54, 0, 157, 303, 20)
    yield panel(slate, 227, 145, 1171, 0, 220, 903, 29)
    yield panel(shell, 195, 37, 1140, 0, 284, 904, 16)
    yield panel(visor, 125, 25, 827, 0, 299, 900, 11)
    yield B(cyan, 99, 5, 8, 0, 312, 1277)
    for s in (-1, 1):
        yield B(_jade, 34, 92, 1150, s * 115, 217, 325)
        yield B(c.steel, 32, 27, 1148, s * 86, 146.5, 328)
        yield B(visor, 13, 6, 1148, s * 86, 136, 328)
        yield B(shell, 28, 30, 1081, s * 120, 243, 359)
        yield from row(6, 17, B(visor, 9, 75, 8, s * 131, 210, 352), "z")
        yield panel(visor, 64, 212, 35, s * 218, -119, 290, 14)
        yield panel(cyan, 42, 153, 9, s * 218, -119, 309, 4)
    yield rod(c.steel, "z", 1148, 33, 0, 153, 328)
    yield from row(12, 89, B(amber, 8, 7, 21, 108, 149, 876), "z")
    yield B(slate, 12, 27, 1100, 107, 159, 360)
    yield panel(_jade, 277, 200, 60, 0, 211, 1482, 24)
    yield rod(visor, "z", 22, 146, 0, 193, 1512)
    yield rod(cyan, "z", 6, 135, 0, 193, 1534)
    yield from stop(-179, 191, 330)
    yield from row(7, 19, B(slate, 81, 14, 8, 169, 102, 326), "y")
    yield panel(visor, 264, 113, 21, 0, -203, 293, 9)
    yield panel(c.iron, 240, 88, 12, 0, -203, 306, 5)
    yield from row(4, 16, B(cyan, 5, 41, 3, -91, -202, 312))
    yield B(shell, 127, 7, 3, 39, -208, 312)
    yield B(_jade, 94, 5, 3, 23, -190, 312)


def _camera():
    yield (
        "pan",
        "base",
        "z",
        (0, 193, 1540),
        (-165, 165),
        0.76,
        4,
        1.6,
        (
            rod(slate, "z", 28, 145, 0, 193, 1540),
            panel(slate, 298, 82, 32, 0, 193, 1569, 14),
            *row(2, 280, panel(_jade, 24, 81, 147, 0, 193, 1632, 11)),
            *row(2, 280, rod(slate, "x", 34, 69, 0, 193, 1637.5)),
            *row(2, 297, rod(c.steel, "x", 8, 42, 0, 193, 1651)),
        ),
    )
    yield (
        "tilt",
        "pan",
        "x",
        (0, 193, 1672),
        (-32, 74),
        0.59,
        2,
        1.5,
        (
            rod(c.steel, "x", 264, 28, 0, 193, 1658),
            panel(shell, 255, 93, 94, 0, 193, 1672, 34),
            *stereo("stereo_camera", 0, 151, 1672, 141),
            rod(c.iron, "y", 7, 33, 0, 137, 1655.5),
            rod(c.glass, "y", 6, 25, 0, 131, 1659.5),
        ),
    )


def _carriage():
    yield panel(_jade, 257, 20, 181, 0, 123, 774, 9)
    for s in (-1, 1):
        yield B(visor, 36, 62, 136, s * 86, 102, 706)
        yield from row(2, 102, rod(c.steel, "y", 8, 19, s * 86, 70, 765), "z")
        yield B(c.steel, 12, 245, 23, s * 64, -43, 765)
        yield B(amber, 6, 128, 9, s * 70, -67, 772)
    yield panel(_jade, 128, 285, 72, 0, -26, 784, 17)
    yield panel(slate, 112, 24, 62, 0, -164, 784, 11)
    yield from stereo("wrist_camera", 0, -174, 784, 46)
    yield panel(visor, 106, 157, 16, 0, -20, 820, 7)
    yield from row(4, 25, B(slate, 72, 9, 6, 0, -47, 827), "y")


def _jaw(hand, sign):
    x = sign * 72
    return (
        hand + "_finger",
        "wrist_roll",
        "slide_-x" if sign == 1 else "slide_x",
        (x, -235, 620),
        (0, 54),
        0.148,
        28,
        0.065,
        (
            panel(slate, 31, 24, 49, x, -247, 620, 6),
            B(c.steel, 14, 89, 31, x, -293, 604.5),
            panel(_jade, 13, 80, 39, x + sign * 6, -302, 620, 6),
            B(c.rubber, 7, 61, 42, sign * 64.5, -307, 599, hand + "_pad"),
            *row(2, 43, rod(slate, "x", 6, 10, x + sign * 13, -307, 615), "y"),
        ),
    )


def shelf_picker():
    drive = []
    # Keep wheel faces, rims and tires in their own link. The same chassis
    # geometry drives the planar wheel-angle helper and the URDF.
    parts = chassis(shell, 584, 704, wheel=172, include_drive=False)
    for hand, sign in (("left", 1), ("right", -1)):
        drive.append(
            (
                hand + "_wheel",
                "base",
                "x",
                (sign * 240, 0, 86),
                (-3600, 3600),
                1.94,
                18,
                12,
                (
                    *drive_wheel(hand, sign, 480, 172, 40),
                    B(amber, 3, 19, 7, sign * 270.5, 34, 82.5),
                ),
            )
        )
    extend = {"outer_slide": 200, "inner_slide": 200, "lift": 428, "tilt": 34}
    grasp = {**extend, "left_finger": 17, "right_finger": 17}
    return robot(
        "mobile_manipulators",
        "warehouse",
        48,
        (*parts, *_mast()),
        (
            *drive,
            *_camera(),
            (
                "lift",
                "base",
                "slide_z",
                (0, 133, 774),
                (-205, 578),
                6.12,
                201,
                0.44,
                tuple(_carriage()),
            ),
            (
                "outer_slide",
                "lift",
                "slide_-y",
                (0, 0, 748),
                (0, 212),
                1.94,
                120,
                0.31,
                (
                    panel(slate, 99, 282, 42, 0, -30, 727, 10),
                    *row(2, 96, B(c.steel, 10, 254, 19, 0, -24, 718)),
                    B(amber, 54, 8, 9, 0, -170, 724),
                ),
            ),
            (
                "inner_slide",
                "outer_slide",
                "slide_-y",
                (0, 0, 706),
                (0, 212),
                1.61,
                99,
                0.31,
                (
                    panel(c.steel, 79, 275, 40, 0, -37.5, 686, 8),
                    *row(2, 76, B(visor, 7, 215, 15, 0, -21, 677)),
                    panel(slate, 83, 64, 80, 0, -150, 642, 18),
                    rod(_jade, "y", 70, 92, 0, -153, 574),
                    rod(visor, "y", 10, 80, 0, -193, 580),
                ),
            ),
            (
                "wrist_roll",
                "inner_slide",
                "y",
                (0, -198, 620),
                (-175, 175),
                0.79,
                8,
                2.8,
                (
                    rod(c.steel, "y", 13, 79, 0, -204.5, 580.5),
                    panel(_jade, 183, 30, 57, 0, -220, 620, 13),
                    B(slate, 164, 11, 26, 0, -229.5, 607),
                    B(cyan, 36, 6, 8, 0, -235, 616),
                ),
            ),
            _jaw("left", 1),
            _jaw("right", -1),
        ),
        (
            pin("left_axle", "left_tire", "drive", (0, 0, 0)),
            pin("right_axle", "right_tire", "drive", (0, 0, 0)),
            pin("stop", "mushroom", "stop press"),
            pin("charge", "socket", "dock charge", (0, 1, 0)),
            pin("camera", "stereo_camera", "look inspect", (0, -1, 0)),
            pin("tool_camera", "wrist_camera", "inspect reach", (0, -1, 0)),
            pin("left_contact", "left_pad", "grasp pick", (-1, 0, 0)),
            pin("right_contact", "right_pad", "grasp pick", (1, 0, 0)),
        ),
        {
            "scan": {"pan": -53, "tilt": 28, "lift": 185},
            "approach": extend,
            "pick": grasp,
            "clear": {**grasp, "lift": 470},
            "carry": {"lift": -87, "left_finger": 17, "right_finger": 17, "tilt": 48},
            "turn_part": {
                "lift": 141,
                "outer_slide": 132,
                "inner_slide": 132,
                "wrist_roll": 90,
                "tilt": 45,
            },
        },
        mobile=True,
    )
