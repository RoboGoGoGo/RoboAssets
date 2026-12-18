"""Standing-height mobile assistant with steerable wheels and two full hands."""

from math import cos, degrees, pi, sin

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from ..model import Finish
from .bodywork import panel
from .coupling import carbon, ceramic, copper
from .hands import DEXTEROUS, press_angle
from .hardware import cyan, cylinder, pin, visor
from .kinematics import robot
from .mounting import FORWARD, attach

_ocean = c.Stock("polymer", Finish((26, 70, 88), 0.35), 0.5)
_sun = c.Stock("polymer", Finish((230, 116, 53), 0.38), 0.44)
_SIDES = (("right", -1), ("left", 1))
WRIST_X, WRIST_Y, WRIST_Z = 230, -344, 862


def _base():
    yield panel(carbon, 586, 551, 102, 0, 0, 241, 46)
    yield panel(_ocean, 607, 566, 63, 0, 0, 253, 30)
    yield panel(ceramic, 588, 539, 97, 0, 0, 307, 46)
    yield panel(visor, 318, 27, 61, 0, -263, 273, 13, "bumper")
    for x in (-103, 103):
        yield rod(carbon, "y", 12, 42, x, -276, 252)
        yield rod(copper, "y", 3, 33, x, -283, 256.5)
        yield rod(visor, "y", 3, 26, x, -285, 260)
    yield panel(cyan, 115, 7, 9, 0, -276, 273, 3)
    for s in (-1, 1):
        yield panel(carbon, 48, 167, 61, s * 275, 0, 310, 20)
        yield from row(7, 18, B(_ocean, 10, 9, 33, s * 296, 0, 296), "y")
        yield panel(_sun, 36, 120, 23, s * 278, 0, 230, 11)
    yield rod(carbon, "z", 12, 112, 0, -177, 355)
    yield cylinder("lidar", visor, "z", 41, 98, 0, -177, 367)
    yield rod(_sun, "z", 9, 100, 0, -177, 408)
    yield from row(2, 130, B(c.brass, 51, 9, 22, 0, 267, 294))
    yield panel(_ocean, 302, 234, 88, 0, 0, 385, 40)
    # The central carriage slides through a clear bore.
    yield from row(2, 208, panel(ceramic, 50, 180, 236, 0, 0, 531, 21))
    yield from row(2, 169, panel(carbon, 194, 32, 221, 0, 0, 539.5, 15), "y")
    for x in (-62, 62):
        yield B(c.steel, 21, 9, 206, x, -102, 439)
    yield from row(3, 43, B(cyan, 39, 9, 9, 0, -103, 477), "z")


def _wheels():
    for side, s in _SIDES:
        for end, t in (("front", -1), ("rear", 1)):
            key = side + "_" + end
            x, y = 206 * s, 187 * t
            swivel = key + "_steer"
            yield (
                swivel,
                "base",
                "z",
                (x, y, 190),
                (-105, 105),
                1.4,
                19,
                3.1,
                (
                    rod(carbon, "z", 18, 112, x, y, 172),
                    panel(_ocean, 107, 104, 18, x, y, 163, 8),
                    *row(2, 80, panel(c.steel, 12, 57, 99, x, y, 118, 5)),
                ),
            )
            hub = x + s * 36
            yield (
                key + "_wheel",
                swivel,
                "x",
                (x, y, 76),
                (-720, 720),
                1.8,
                24,
                13,
                (
                    rod(c.rubber, "x", 64, 152, x, y),
                    rod(carbon, "x", 67, 125, x, y, 13.5),
                    rod(ceramic, "x", 8, 103, hub, y, 24.5),
                    rod(_ocean, "x", 10, 81, hub + s * 7, y, 35.5),
                    rod(_sun, "x", 8, 42, hub + s * 14, y, 55),
                    rod(c.steel, "x", 5, 23, hub + s * 19, y, 64.5),
                    *(
                        rod(
                            carbon,
                            "x",
                            4,
                            9,
                            hub + s * 12,
                            y + 31 * sin(i * pi / 3),
                            71.5 + 31 * cos(i * pi / 3),
                        )
                        for i in range(6)
                    ),
                ),
            )


def _torso():
    yield rod(_ocean, "z", 68, 253, z=752)
    yield rod(cyan, "z", 6, 254, z=789)
    yield panel(_ocean, 251, 154, 166, 0, 0, 876, 71)
    yield from row(4, 21, panel(carbon, 228, 174, 18, 0, 0, 854, 8), "z")
    yield panel(ceramic, 321, 189, 269, 0, 0, 1065, 87)
    yield panel(_ocean, 288, 197, 134, 0, 0, 1111, 61)
    yield panel(visor, 174, 32, 74, 0, -96, 1108, 15)
    for s in (-1, 1):
        yield rod(copper, "y", 8, 31, 55 * s, -111, 1092.5)
        yield cylinder(
            "chest_" + ("left" if s > 0 else "right"), visor, "y", 5, 22, 55 * s, -116, 1097
        )
        yield rod(cyan, "y", 2, 7, 55 * s, -119, 1104.5)
        yield panel(carbon, 33, 127, 133, 150 * s, 0, 1121, 16)
    yield from row(5, 11, B(cyan, 5, 4, 16, 0, -112, 1100))
    yield panel(_sun, 109, 9, 16, 0, -93, 1005, 4)
    yield panel(carbon, 172, 18, 104, 0, 91, 1074, 8)
    yield from row(6, 13, panel(c.steel, 113, 4, 4, 0, 101, 1072, 1.9), "z")
    yield rod(carbon, "z", 32, 124, z=1195)


def _head():
    yield panel(_ocean, 212, 153, 168, 0, -20, 1358, 64)
    yield panel(ceramic, 235, 168, 155, 0, -10, 1375, 72)
    yield panel(visor, 219, 87, 124, 0, -83, 1366, 42, "mask")
    for side, s in _SIDES:
        x = 54 * s
        yield rod(carbon, "y", 16, 52, x, -122, 1344)
        yield rod(cyan, "y", 4, 44, x, -131, 1348)
        yield cylinder(side + "_eye", visor, "y", 4, 38, x, -134, 1351)
        yield rod(_ocean, "y", 3, 19, x, -137, 1360.5)
        yield rod(ceramic, "y", 2, 6, x - 5, -139, 1372)
        yield rod(carbon, "x", 19, 72, s * 111, -24, 1321)
        yield rod(_sun, "x", 8, 60, s * 121, -24, 1327)
        yield rod(_ocean, "x", 5, 43, s * 127, -24, 1335.5)
        yield from row(3, 10, rod(c.steel, "x", 2, 5, s * 130, -24, 1355), "y")
    yield panel(cyan, 49, 5, 5, 0, -126, 1329, 2)
    yield panel(_ocean, 67, 71, 13, 0, 0, 1449, 6)


def _arm(side, s):
    x = WRIST_X * s
    prefix = side + "_"
    tool = attach(
        DEXTEROUS[f"dexterous_{side}_hand"],
        prefix + "wrist_pitch",
        (x, WRIST_Y, WRIST_Z),
        FORWARD,
        prefix,
    )
    shoulder = (x, 0, 1135)
    links = [
        (
            prefix + "shoulder",
            "waist",
            "x",
            shoulder,
            (-145, 52),
            1.28,
            76,
            2.6,
            (
                rod(carbon, "x", 68, 119, s * 188, 0, 1075.5),
                rod(ceramic, "x", 81, 138, s * 236, 0, 1066),
                rod(_sun, "x", 9, 108, s * 279, 0, 1081),
                rod(_ocean, "x", 7, 87, s * 285, 0, 1091.5),
                rod(c.steel, "x", 6, 42, s * 291, 0, 1114),
            ),
        ),
        (
            prefix + "abduction",
            prefix + "shoulder",
            "-y" if s > 0 else "y",
            shoulder,
            (-11, 125),
            0.84,
            52,
            2.6,
            (
                panel(_ocean, 108, 103, 99, x, 0, 1064, 44),
                rod(carbon, "z", 20, 98, x, 0, 1003),
                rod(copper, "z", 5, 99, x, 0, 1008),
            ),
        ),
        (
            prefix + "upper_roll",
            prefix + "abduction",
            "z",
            (x, 0, 1003),
            (-150, 150),
            1.12,
            37,
            3.2,
            (
                rod(_ocean, "z", 52, 97, x, 0, 951),
                panel(ceramic, 106, 108, 126, x, -6, 933, 46),
                panel(_ocean, 41, 12, 78, x, -57, 944, 5),
                panel(cyan, 12, 4, 45, x, -63, 949, 1.8),
                rod(carbon, "x", 91, 103, x, -19, 810.5),
                rod(_ocean, "x", 17, 81, x + 47 * s, -19, 821.5),
                rod(copper, "x", 5, 54, x + 58 * s, -19, 835),
            ),
        ),
        (
            prefix + "elbow",
            prefix + "upper_roll",
            "-x",
            (x, -19, WRIST_Z),
            (-88, 68),
            1.18,
            44,
            3.7,
            (
                rod(_ocean, "y", 71, 91, x, -77, 816.5),
                panel(ceramic, 101, 148, 98, x, -145, 862, 45),
                panel(_sun, 12, 82, 34, x + s * 46, -150, 862, 5),
                rod(carbon, "y", 22, 91, x, -216, 816.5),
            ),
        ),
        (
            prefix + "forearm_roll",
            prefix + "elbow",
            "-y",
            (x, -227, WRIST_Z),
            (-178, 178),
            0.66,
            19,
            4,
            (
                rod(_ocean, "y", 57, 86, x, -255.5, 819),
                rod(cyan, "y", 5, 87, x, -238, 818.5),
                rod(carbon, "x", 77, 71, x, -282, 826.5),
                *row(2, 79, rod(c.steel, "x", 6, 52, x, -282, 836)),
                *row(2, 87, rod(copper, "x", 4, 31, x, -282, 846.5)),
            ),
        ),
        (
            prefix + "wrist_pitch",
            prefix + "forearm_roll",
            "x",
            (x, -282, WRIST_Z),
            (-68, 75),
            0.31 + tool.base_mass,
            14,
            4.3,
            (
                panel(_ocean, 60, 59, 57, x, -308, 862, 27),
                rod(c.steel, "y", 15, 82, x, -336.5, 821),
                *tool.base,
            ),
        ),
        *tool.links,
    ]
    return links, tool.sites


def _posture(pressed, nod, look):
    # A 30 mm fingertip reach below the wrist lands on the depressed key.
    q = {"torso_lift": -38, "nod": nod, "gaze": look}
    for finger in pressed:
        angle = press_angle(finger.split("_")[1], 30)
        q[finger + "_mcp"] = angle
        q[finger + "_dip"] = -angle
    return q


KEY_TOUCHES = {
    "melody": ("right_index",),
    "reply": ("left_little",),
    "interval": ("right_ring", "left_middle"),
    "chord": ("right_index", "right_little", "left_index", "left_little"),
}


def _fingers(side, pose):
    hand = DEXTEROUS[f"dexterous_{side}_hand"]
    return {f"{side}_{j}": degrees(value) for j, value in dict(hand.poses)[pose]}


def assistant():
    links = [
        *_wheels(),
        (
            "torso_lift",
            "base",
            "slide_z",
            (0, 0, 731),
            (-62, 141),
            6.2,
            710,
            0.26,
            (
                panel(_ocean, 146, 123, 222, 0, 0, 607, 19),
                panel(c.steel, 82, 11, 195, 0, -63, 609, 3),
                rod(carbon, "z", 36, 238, z=716),
            ),
        ),
        ("waist", "torso_lift", "z", (0, 0, 752), (-74, 74), 8.2, 87, 2, tuple(_torso())),
        (
            "gaze",
            "waist",
            "z",
            (0, 0, 1227),
            (-86, 86),
            0.55,
            8.2,
            3.1,
            (
                rod(_ocean, "z", 78, 105, z=1227),
                rod(carbon, "x", 98, 82, 0, -20, 1269),
            ),
        ),
        ("nod", "gaze", "x", (0, -20, 1325), (-25, 48), 1.75, 7.8, 2.8, tuple(_head())),
    ]
    sites = [pin("scan", "lidar", "scan", (0, -1, 0))]
    for side, s in _SIDES:
        arm, contacts = _arm(side, s)
        links.extend(arm)
        sites.append(pin(side + "_camera", side + "_eye", "inspect", (0, -1, 0)))
        sites.extend(contacts)
    poses = {
        "greet": {
            "left_shoulder": -63,
            "left_abduction": 23,
            "left_elbow": 36,
            "left_wrist_pitch": 7,
            "right_elbow": -49,
            "gaze": 6,
            **_fingers("left", "spread"),
            **_fingers("right", "wrap"),
        },
        "pinch": {
            "right_elbow": 28,
            "left_elbow": 28,
            "right_forearm_roll": 46,
            "left_forearm_roll": -46,
            "nod": 22,
            **_fingers("left", "pinch"),
            **_fingers("right", "pinch"),
        },
        "ready": _posture((), 35, 0),
        "melody": _posture(KEY_TOUCHES["melody"], 38, -18),
        "reply": _posture(KEY_TOUCHES["reply"], 38, 18),
        "interval": _posture(KEY_TOUCHES["interval"], 38, 0),
        "chord": _posture(KEY_TOUCHES["chord"], 35, 0),
        "reach": {
            "torso_lift": 115,
            "waist": -22,
            "right_shoulder": -40,
            "right_elbow": -28,
            "right_abduction": 10,
            "right_wrist_pitch": 10,
            **_fingers("right", "point"),
            "gaze": 14,
            "nod": 11,
        },
    }
    return robot(
        "humanoid_robots", "service", 44.9, tuple(_base()), links, sites, poses, mobile=True
    )
