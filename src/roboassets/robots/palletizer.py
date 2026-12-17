"""A cylindrical-coordinate palletizer sized to the parcel handling line."""

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from .bodywork import panel
from .hardware import amber, cyan, cylinder, pin, shell, slate, visor
from .kinematics import robot


def _vacuum_head(x, z):
    # Two transverse mounting bars with spring stems and four bellows cups.
    yield cylinder("rotary_flange", c.steel, "z", 20, 146, x, 0, z + 98)
    yield panel(slate, 326, 94, 38, x, 0, z + 83, 10)
    yield panel(amber, 160, 98, 21, x, 0, z + 85, 9)
    for p in (-123, 123):
        yield panel(c.steel, 54, 298, 26, x + p, 0, z + 54, 6)
        for y in (-119, 119):
            yield rod(slate, "z", 15, 44, x + p, y, z + 65)
            yield rod(c.brass, "z", 20, 27, x + p, y, z + 76)
            yield rod(c.steel, "z", 45, 25, x + p, y, z + 21)
            yield rod(visor, "z", 10, 45, x + p, y, z + 31)
            yield rod(c.rubber, "z", 14, 49, x + p, y, z + 18)
            yield rod(c.iron, "z", 8, 43, x + p, y, z + 12)
            yield cylinder(_cup(p, y), c.rubber, "z", 13, 60, x + p, y, z)


def _cup(x, y):
    return ("outer" if x > 0 else "inner") + ("_front" if y < 0 else "_back")


def palletizer():
    mast = -600
    tip = 470
    return robot(
        "robot_arms",
        "warehouse",
        86,
        (
            panel(slate, 648, 652, 52, mast, 0, 26, 21),
            rod(amber, "z", 104, 494, mast, 0, 52),
            rod(visor, "z", 28, 471, mast, 0, 156),
            rod(c.steel, "z", 23, 443, mast, 0, 184),
            *row(2, 534, rod(c.steel, "z", 26, 58, mast, -265, 52)),
            *row(2, 534, rod(c.steel, "z", 26, 58, mast, 265, 52)),
            B(c.steel, 182, 75, 12, mast, 277, 52, "top"),
        ),
        (
            (
                "turntable",
                "base",
                "z",
                (mast, 0, 207),
                (-165, 165),
                137,
                1420,
                1.6,
                (
                    rod(slate, "z", 73, 455, mast, 0, 207),
                    rod(amber, "z", 18, 457, mast, 0, 248),
                    panel(amber, 316, 282, 1841, mast, 0, 1187, 27),
                    *row(2, 283, panel(slate, 122, 18, 1547, mast - 15, 0, 1170, 8), "y"),
                    *row(2, 304, panel(visor, 86, 7, 1096, mast - 15, 0, 1210, 3), "y"),
                    *row(2, 316, panel(c.steel, 39, 7, 103, mast - 15, 0, 1718, 3), "y"),
                    *row(2, 186, B(c.steel, 36, 36, 1754, mast + 169, 0, 311), "y"),
                    *row(2, 160, rod(c.steel, "z", 1796, 18, mast + 196, 0, 294), "y"),
                    rod(visor, "z", 1790, 54, mast + 190, 0, 304),
                    panel(slate, 429, 307, 119, mast + 28, 0, 2091, 32),
                    panel(amber, 402, 297, 47, mast + 28, 0, 2153, 20),
                    rod(slate, "z", 73, 121, mast + 148, 0, 2170),
                    rod(c.steel, "z", 15, 90, mast + 148, 0, 2243),
                    rod(visor, "z", 35, 78, mast - 99, 0, 2173),
                    rod(amber, "z", 45, 61, mast - 99, 0, 2208),
                    rod(slate, "z", 14, 64, mast - 99, 0, 2253),
                    panel(slate, 109, 219, 361, mast - 190, 0, 511, 19),
                    *row(6, 25, B(visor, 7, 116, 11, mast - 245, 0, 502), "z"),
                ),
            ),
            (
                "lift",
                "turntable",
                "slide_z",
                (mast + 216, 0, 1620),
                (-965, 195),
                54,
                2500,
                1.02,
                (
                    panel(slate, 131, 271, 400, -342, 0, 1620, 27),
                    *row(2, 275, panel(amber, 121, 14, 278, -342, 0, 1620, 6), "y"),
                    *row(2, 186, B(c.steel, 83, 67, 365, -389, 0, 1436), "y"),
                    panel(amber, 648, 221, 183, -7, 0, 1653, 27),
                    *row(2, 221, panel(visor, 499, 7, 52, -22, 0, 1663, 3), "y"),
                    *row(2, 229, panel(shell, 382, 5, 10, -62, 0, 1663, 2), "y"),
                    panel(slate, 64, 238, 202, 288, 0, 1653, 17),
                    *row(2, 156, rod(c.steel, "x", 558, 29, -15, 0, 1721), "y"),
                    panel(slate, 302, 150, 75, -115, 0, 1778, 19),
                    panel(visor, 176, 154, 47, -118, 0, 1782, 12),
                    *row(2, 155, panel(cyan, 119, 5, 14, -118, 0, 1782, 2), "y"),
                ),
            ),
            (
                "extension",
                "lift",
                "slide_x",
                (317, 0, 1653),
                (-36, 465),
                18,
                812,
                0.81,
                (
                    panel(c.steel, 693, 159, 132, 108, 0, 1653, 19),
                    *row(2, 161, B(slate, 660, 7, 59, 109, 0, 1623), "y"),
                    *row(2, 172, B(c.steel, 632, 7, 18, 109, 0, 1644), "y"),
                    panel(amber, 187, 199, 194, tip, 0, 1620, 38),
                    rod(slate, "z", 92, 159, tip, 0, 1705),
                    rod(c.steel, "z", 13, 142, tip, 0, 1797),
                    rod(amber, "z", 31, 147, tip, 0, 1810),
                    rod(visor, "z", 41, 155, tip, 0, 1483),
                    rod(c.steel, "z", 45, 109, tip, 0, 1438),
                    *row(2, 99, rod(slate, "y", 16, 35, tip, -100, 1640)),
                ),
            ),
            (
                "orient",
                "extension",
                "z",
                (tip, 0, 1439),
                (-180, 180),
                6.2,
                85,
                2.75,
                tuple(_vacuum_head(tip, 1321)),
            ),
        ),
        tuple(
            pin(_cup(x, y) + "_cup", _cup(x, y), "pick transfer release", (0, 0, -1))
            for x in (-123, 123)
            for y in (-119, 119)
        ),
        {
            "pickup": {"lift": -262.61, "extension": 250},
            "clear": {"extension": 250},
            "swing": {"turntable": -90, "orient": 90, "extension": 410},
            "stack": {"turntable": -90, "orient": 90, "extension": 410, "lift": -933.61},
        },
    )
