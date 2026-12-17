"""Exterior components for RG Mobile Duo, in the reference link frames (mm).

The two open chassis rails, shoulder sockets and stereo face follow the original
concept. Fingers are fixed to the tool flanges. No grasp joint is implied.
"""

from math import atan2, cos, pi, sin

from .. import construction as c
from .bodywork import casing
from .hardware import cyan, shell, slate, turquoise, visor


def bodywork(link, pose):
    """Map each housing center and orientation from link space into the rest model."""
    parts = []
    # The only nonzero joint rotations at home are about reference Y.
    pitch = atan2(-pose[2, 0], pose[2, 2])

    def add(stock, kind, size, xyz, edge, name="", tilt=0, roll=0):
        center = pose[:3, 3] * 1000 + pose[:3, :3] @ xyz
        angles = (roll, pitch + tilt, -pi / 2)
        parts.append(
            casing(
                stock,
                kind,
                size,
                tuple(center.tolist()),
                angles,
                edge,
                name or f"{link}_{len(parts)}",
            )
        )

    def box(stock, w, d, h, x, y, z, r=4, name=""):
        add(stock, "box", (w, d, h), (x, y, z), r, name)

    def oval(stock, w, d, h, x, y, z):
        add(stock, "ellipsoid", (w, d, h), (x, y, z), 0)

    def drum(stock, axis, length, diameter, x, y, z, name="", *, edge=4, tilt=0):
        add(
            stock,
            "cylinder",
            (diameter, diameter, length),
            (x, y, z),
            min(edge, 0.35 * min(length, diameter)),
            name,
            tilt + (pi / 2 if axis == "x" else 0),
            -pi / 2 if axis == "y" else 0,
        )

    if link == "base_link":
        # Forked frame. Leave the wheel wells open on both sides of the rails.
        box(slate, 218, 489, 166, -270, 0, 15, 30, "cross_member")
        box(shell, 215, 458, 67, -270, 0, 78, 26)
        box(visor, 9, 222, 63, -380, 0, 14, 4)
        for y in (-70, 70):
            box(c.red, 4, 55, 13, -385, y, 19, 1.8)
        for sign in (-1, 1):
            y = sign * 220
            box(slate, 747, 133, 172, 0, y, -20, 32)
            box(shell, 757, 139, 171, 0, y, 10, 34)
            box(visor, 748, 148, 35, 0, y, 69, 14)
            box(shell, 760, 202, 44, 0, sign * 269, 90, 20)
            box(slate, 735, 122, 13, 1, sign * 242, 110, 6)
            box(shell, 724, 112, 12, 1, sign * 242, 116, 5)
            box(slate, 195, 25, 92, 0, sign * 292, -25, 12)
            for i in range(-5, 6):
                box(visor, 7, 4, 48, i * 14, sign * 305, -25, 1.6)
            box(visor, 15, 113, 48, 378, y, 1, 7)
            box(turquoise, 8, 96, 25, 388, y, 1, 3)
            box(cyan, 4, 77, 8, 393, y, 5, 1.9)
            for x in (-250, 250):
                drum(slate, "z", 31, 97, x, sign * 350, 88)
                drum(c.steel, "z", 9, 83, x, sign * 350, 107)
                drum(shell, "z", 8, 72, x, sign * 350, 114)
        drum(slate, "z", 33, 231, -160, 0, 102)
        drum(c.steel, "z", 10, 209, -160, 0, 119)
    elif link.endswith("_steer"):
        sign = 1 if "_left_" in link else -1
        drum(slate, "z", 26, 87, 0, 0, 157)
        box(slate, 68, 100, 14, 0, -sign * 20, 151, 6)
        box(slate, 57, 15, 170, 0, -sign * 63, 69, 7)
        drum(c.steel, "y", 29, 63, 0, -sign * 57, 0)
    elif link.endswith("_wheel"):
        sign = 1 if "_left_" in link else -1
        drum(c.rubber, "y", 80, 280, 0, 0, 0, link + "_tire", edge=15)
        drum(visor, "y", 7, 221, 0, sign * 41, 0)
        drum(c.steel, "y", 9, 180, 0, sign * 46, 0)
        drum(slate, "y", 7, 154, 0, sign * 50, 0)
        drum(visor, "y", 10, 86, 0, sign * 56, 0)
        for i in range(6):
            theta = i * pi / 3
            drum(c.steel, "y", 4, 13, 59 * sin(theta), sign * 55, 59 * cos(theta))
        drum(shell, "y", 6, 55, 0, sign * 62, 0)
        box(turquoise, 9, 4, 31, 0, sign * 66, 8, 1.7)
    elif link == "torso_yaw":
        drum(shell, "z", 90, 237, 0, 0, 6, edge=17)
        drum(visor, "z", 12, 240, 0, 0, -34)
        drum(turquoise, "z", 7, 238, 0, 0, -25)
        drum(slate, "y", 202, 94, 0, 0, 0)
    elif link in ("torso_lower", "torso_upper"):
        d = 150 if link == "torso_lower" else 130
        drum(slate, "z", 373, d - 44, 0, 0, 217, edge=13)
        drum(shell, "z", 323, d, 0, 0, 222, edge=25)
        for z in (66, 377):
            drum(c.steel, "z", 9, d - 15, 0, 0, z)
        box(slate, 6, 32, 225, -d / 2, 0, 220, 2.8)
        if link == "torso_lower":
            drum(slate, "y", 189, 116, 0, 0, 440, edge=14)
            for sign in (-1, 1):
                drum(visor, "y", 11, 91, 0, sign * 97, 440)
                drum(c.steel, "y", 6, 71, 0, sign * 104, 440)
                drum(turquoise, "y", 5, 47, 0, sign * 109, 440)
        else:
            drum(slate, "y", 157, 108, 0, 0, 440, edge=12)
    elif link == "torso":
        oval(shell, 300, 520, 291, 0, 0, 116)
        box(slate, 18, 127, 25, 143, 0, 159, 8)
        box(turquoise, 7, 110, 14, 154, 0, 159, 3)
        box(cyan, 4, 64, 5, 159, 0, 159, 1.7)
        for i in range(-3, 4):
            box(slate, 5, 6, 27, -149 + abs(i), 14 * i, 130, 2)
        for sign in (-1, 1):
            drum(visor, "y", 88, 121, 0, sign * 223, 220, edge=11)
            drum(c.steel, "y", 18, 109, 0, sign * 258, 220)
            drum(slate, "y", 17, 98, 0, sign * 271, 220)
    elif link == "head_pan":
        drum(slate, "z", 42, 109, 0, 0, -119)
        drum(slate, "z", 124, 88, 0, 0, -68, edge=12)
        drum(c.steel, "z", 13, 96, 0, 0, -81)
    elif link == "head":
        oval(shell, 190, 260, 180, 0, 0, 0)
        box(visor, 35, 174, 54, 78, 0, 0, 17)
        for side, sign in (("left", 1), ("right", -1)):
            drum(c.steel, "y", 13, 68, 0, sign * 125, 0)
            drum(visor, "y", 9, 54, 0, sign * 133, 0)
            drum(turquoise, "y", 4, 21, 0, sign * 139, 0)
            drum(slate, "x", 8, 36, 97, 32 * sign, 0)
            drum(c.glass, "x", 8, 24, 105, 32 * sign, 0, side + "_head_lens", tilt=0.6981317008)
            drum(cyan, "x", 4, 7, 97, 69 * sign, 0)
    elif link.startswith(("left_", "right_")):
        side, joint = link.split("_", 1)
        sign = 1 if side == "left" else -1
        _arm(side, sign, joint, box, oval, drum)
    return parts


def _arm(side, sign, joint, box, oval, drum):
    if joint == "waist":
        oval(shell, 160, 168, 176, 0, 0, 0)
        drum(slate, "y", 12, 80, 0, 81 * sign, 0)
        drum(c.steel, "y", 6, 63, 0, 89 * sign, 0)
        drum(shell, "y", 5, 48, 0, 94 * sign, 0)
    elif joint == "upper_roll":
        drum(slate, "x", 99, 99, 115, 0, 0, edge=10)
        drum(c.steel, "x", 13, 105, 97, 0, 0)
        drum(visor, "x", 46, 103, 129, 0, 0)
        drum(turquoise, "x", 6, 104, 146, 0, 0)
        drum(c.steel, "x", 10, 88, 162, 0, 0)
    elif joint == "shoulder":
        drum(slate, "x", 125, 72, 225, 0, 0)
        drum(shell, "x", 101, 112, 219, 0, 0, edge=15)
        drum(c.steel, "x", 9, 89, 268, 0, 0)
        box(slate, 48, 5, 17, 222, sign * 55, 0, 2)
        for i in (-1, 0, 1):
            box(c.steel, 4, 3, 10, 222 + i * 11, sign * 59, 0, 1)
        drum(slate, "y", 118, 99, 320, 0, 0, edge=11)
        drum(visor, "y", 21, 105, 320, sign * 60, 0)
        drum(c.steel, "y", 8, 91, 320, sign * 73, 0)
        drum(shell, "y", 7, 73, 320, sign * 79, 0)
        drum(turquoise, "y", 6, 25, 320, sign * 84, 0)
    elif joint == "elbow":
        drum(slate, "x", 220, 57, 153, 0, 0)
        drum(c.steel, "x", 14, 77, 67, 0, 0)
        drum(shell, "x", 138, 96, 140, 0, 0, edge=16)
        drum(c.steel, "x", 9, 82, 212, 0, 0)
        drum(visor, "x", 53, 79, 242, 0, 0, edge=7)
        drum(turquoise, "x", 5, 81, 257, 0, 0)
        drum(c.steel, "x", 13, 67, 274, 0, 0)
        box(slate, 74, 7, 12, 142, 0, 47, 3)
    elif joint == "wrist_roll":
        drum(slate, "x", 35, 58, 16, 0, 0)
        drum(shell, "y", 85, 71, 55, 0, 0, edge=11)
        drum(c.steel, "y", 10, 59, 55, sign * 45, 0)
        drum(visor, "y", 9, 47, 55, sign * 53, 0)
        drum(turquoise, "y", 3, 23, 55, sign * 59, 0)
    elif joint == "wrist_pitch":
        drum(slate, "x", 70, 48, 65, 0, 0)
        drum(c.steel, "x", 15, 56, 46, 0, 0)
        drum(shell, "x", 38, 66, 73, 0, 0, edge=9)
        drum(visor, "x", 8, 58, 96, 0, 0)
    elif joint == "tool_roll":
        drum(slate, "x", 114, 61, 55, 0, 0, edge=8)
        drum(shell, "x", 63, 76, 34, 0, 0, edge=12)
        drum(c.steel, "x", 15, 66, 72, 0, 0)
        drum(visor, "x", 25, 67, 95, 0, 0)
        drum(turquoise, "x", 5, 67, 106, 0, 0)
    elif joint == "tool":
        drum(c.steel, "x", 18, 70, -9, 0, 0, side + "_flange")
        box(visor, 63, 76, 49, 30, 0, 0, 11)
        box(slate, 31, 39, 66, 3, 0, 38, 8)
        box(visor, 40, 51, 36, -16, 0, 80, 9)
        drum(c.steel, "x", 8, 33, -6, 0, 82, tilt=pi / 9)
        drum(c.glass, "x", 8, 23, 0, 0, 80, side + "_wrist_lens", tilt=pi / 9)
        for i in (-1, 1):
            box(c.steel, 60, 12, 32, 90, i * 25, 0, 4)
            box(c.rubber, 51, 5, 26, 92, i * 17, 0, 2)
