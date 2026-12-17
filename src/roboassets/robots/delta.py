"""Three driven shoulders and six constant-length rods on a parallel picker.

URDF represents a tree. One lower rod carries the tool through a universal
joint. Five other rod tips have to follow their platform bearings. Use
delta_positions or the equivalent Studio Cartesian controller to close them.
"""

from dataclasses import replace
from math import acos, asin, atan2, cos, degrees, hypot, pi, sin

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from .bodywork import casing, panel
from .hardware import amber, coral, cyan, cylinder, pin, shell, slate, visor
from .kinematics import robot

# Three orthonormal radial/tangential frames. Units are m and radians.
_AZIMUTHS = (pi / 2, pi / 2 + 2 * pi / 3, pi / 2 - 2 * pi / 3)
_LIMITS = ((-0.12, 0.12), (-0.12, 0.12), (-0.1, 0.060))
_TARGETS = {
    "pickup": (-0.10, -0.055, -0.092),
    "lift": (-0.10, -0.055, 0.046),
    "transfer": (0.105, 0.055, 0.046),
    "release": (0.105, 0.055, -0.092),
}

_UPPER, _LOWER = 0.250, 0.480
_OFFSET, _DROP = 0.088, 0.534
_THETA, _PHI = atan2(0.150, 0.200), atan2(0.384, -0.288)


def delta_positions(offset):
    """Return the complete joint state for an XYZ tool displacement in metres."""
    x, y, z = offset
    if any(not lo <= v <= hi for (lo, hi), v in zip(_LIMITS, (x, y, z), strict=True)):
        raise ValueError("Delta displacement outside the supported workspace")
    result = {}
    for i, a in enumerate(_AZIMUTHS, 1):
        along = x * cos(a) + y * sin(a) - _OFFSET
        side = -x * sin(a) + y * cos(a)
        down = _DROP - z
        # Law of cosines in the vertical radial plane, with the lateral
        # component removed from the length of the lower rod.
        reach = hypot(along, down)
        ratio = (reach * reach + side * side + _UPPER**2 - _LOWER**2) / (2 * _UPPER * reach)
        theta = atan2(down, along) - acos(ratio)
        phi = atan2(down - _UPPER * sin(theta), along - _UPPER * cos(theta))
        beta = asin(side / _LOWER)
        result[f"drive_{i}"] = theta - _THETA
        for suffix in ("a", "b"):
            result[f"elbow_{i}{suffix}"] = phi - _PHI - result[f"drive_{i}"]
            result[f"swing_{i}{suffix}"] = beta
        if i == 1:
            result["level_roll"] = -beta
            result["level_pitch"] = _PHI - phi
    return result


def _base():
    yield panel(slate, 1185, 1074, 36, 0, 0, 18, 15)
    yield B(c.steel, 1157, 1040, 12, 0, 0, 36, "top")
    yield panel(visor, 549, 12, 24, 0, -534, 18, 5)
    yield panel(coral, 269, 6, 10, 0, -541, 18, 2)
    for s in (-1, 1):
        x = 527 * s
        yield panel(slate, 115, 439, 36, x, 106, 66, 15)
        yield panel(slate, 89, 142, 946, x, 106, 548, 20)
        yield panel(c.steel, 57, 18, 854, x, 33, 544, 8)
        yield from row(2, 31, panel(visor, 8, 7, 820, x, 23, 543, 3))
        yield panel(coral, 106, 204, 81, x, 106, 975, 18)
        yield panel(coral, 105, 164, 78, x, 106, 119, 18)
        yield from row(2, 367, rod(c.steel, "z", 14, 35, x, 106, 83), "y")
        yield from row(5, 119, rod(visor, "z", 3, 14, s * 395, -11, 48), "y")
    yield panel(slate, 1065, 156, 80, 0, 106, 1013, 22)
    yield panel(shell, 757, 10, 30, 0, 26, 1016, 4.8)
    yield rod(visor, "z", 46, 360, 0, 0, 959)
    yield rod(coral, "z", 51, 388, 0, 0, 923)
    yield rod(slate, "z", 94, 151, 0, 0, 998)
    yield rod(amber, "z", 36, 79, 0, 0, 1092)
    yield rod(visor, "z", 9, 85, 0, 0, 1128)
    for a in _AZIMUTHS:
        x, y = 160 * cos(a), 160 * sin(a)
        yield panel(slate, 89, 105, 96, x, y, 919, 20, yaw=degrees(a))
        yield casing(visor, "cylinder", (87, 87, 113), (x, y, 872), (-pi / 2, 0, a), 9, "")
        yield casing(c.steel, "cylinder", (68, 68, 120), (x, y, 872), (-pi / 2, 0, a), 7, "")


def _tip(a, side, radial, z):
    return radial * cos(a) - side * sin(a), radial * sin(a) + side * cos(a), z


def _ball(pos, name=""):
    return casing(c.steel, "ellipsoid", (24, 24, 24), pos, (0, 0, 0), 0, name)


def _leg(i, a):
    tangent = ("revolute", (-sin(a), cos(a), 0))
    normal = ("revolute", (0.8 * cos(a), 0.8 * sin(a), -0.6))
    root = f"drive_{i}"
    # Forked upper arm. Each side mounts just outside the drive housing.
    yield (
        root,
        "base",
        tangent,
        _tip(a, 0, 160, 872),
        (-36, 68),
        0.63,
        36,
        5.4,
        (
            *(
                casing(
                    coral,
                    "cylinder",
                    (79, 79, 17),
                    _tip(a, s * 69, 160, 872),
                    (-pi / 2, 0, a),
                    5,
                    "",
                )
                for s in (-1, 1)
            ),
            *(
                casing(
                    c.steel,
                    "cylinder",
                    (39, 39, 10),
                    _tip(a, s * 81, 160, 872),
                    (-pi / 2, 0, a),
                    3,
                    "",
                )
                for s in (-1, 1)
            ),
            *(
                casing(
                    coral, "box", (246, 16, 58), _tip(a, s * 79, 260, 797), (0, _THETA, a), 7, ""
                )
                for s in (-1, 1)
            ),
            casing(coral, "box", (153, 149, 39), _tip(a, 0, 278, 783.5), (0, _THETA, a), 16, ""),
            casing(visor, "box", (120, 92, 22), _tip(a, 0, 285, 800), (0, _THETA, a), 10, ""),
            casing(slate, "cylinder", (24, 24, 173), _tip(a, 0, 360, 722), (-pi / 2, 0, a), 7, ""),
        ),
    )
    for suffix, s in (("a", -1), ("b", 1)):
        key = f"{i}{suffix}"
        elbow = _tip(a, s * 47, 360, 722)
        yield (
            "elbow_" + key,
            root,
            tangent,
            elbow,
            (-86, 34),
            0.029,
            2,
            9,
            (_ball(elbow, "bearing_" + key),),
        )

        def shaft(stock, diameter, start, end, name="", s=s):
            t = (start + end) / 2
            return casing(
                stock,
                "cylinder",
                (diameter, diameter, end - start),
                _tip(a, s * 47, 360 - 0.6 * t, 722 - 0.8 * t),
                (0, pi / 2 + _PHI, a),
                1.8,
                name,
            )

        yield (
            "swing_" + key,
            "elbow_" + key,
            normal,
            elbow,
            (-25, 25),
            0.17,
            2,
            9,
            (
                shaft(c.steel, 13, 15.5, 468, "rod_" + key),
                shaft(visor, 17, 24, 68),
                shaft(coral, 18, 64, 79),
                shaft(visor, 17, 406, 454),
                shaft(coral, 18, 393, 408),
            ),
        )


def _platform():
    # Reverse the first rod's swing and radial pitch at its lower bearing.
    p = _tip(_AZIMUTHS[0], -47, 72, 338)
    yield (
        "level_roll",
        "swing_1a",
        ("revolute", (0, 0.8, -0.6)),
        p,
        (-25, 25),
        0.02,
        2,
        9,
        (_ball(p, "socket_1a"),),
    )
    bearings = []
    for i, a in enumerate(_AZIMUTHS, 1):
        bearings.append(
            casing(slate, "cylinder", (17, 17, 96), _tip(a, 0, 72, 338), (-pi / 2, 0, a), 3, "")
        )
        bearings.append(casing(slate, "box", (34, 42, 22), _tip(a, 0, 59, 338), (0, 0, a), 9, ""))
        for suffix, s in (("a", -1), ("b", 1)):
            if (i, suffix) != (1, "a"):
                bearings.append(_ball(_tip(a, 47 * s, 72, 338), f"socket_{i}{suffix}"))
    yield (
        "level_pitch",
        "level_roll",
        "-x",
        p,
        (-32, 41),
        0.91,
        3,
        9,
        (
            *bearings,
            rod(coral, "z", 39, 122, 0, 0, 319),
            rod(visor, "z", 14, 105, 0, 0, 305),
            rod(c.steel, "z", 47, 61, 0, 0, 258),
            rod(cyan, "z", 9, 63, 0, 0, 269),
            rod(slate, "z", 27, 47, 0, 0, 233),
            rod(c.brass, "z", 34, 22, 0, 0, 200),
            rod(visor, "z", 14, 16, 0, 0, 188),
            cylinder("cup", c.rubber, "z", 11, 17, 0, 0, 178),
        ),
    )


def delta():
    links = [link for i, a in enumerate(_AZIMUTHS, 1) for link in _leg(i, a)]
    poses = {k: {n: degrees(q) for n, q in delta_positions(v).items()} for k, v in _TARGETS.items()}
    design = robot(
        "robot_arms",
        "production",
        86,
        tuple(_base()),
        (*links, *_platform()),
        (pin("suction", "cup", "pick transfer release", (0, 0, -1)),),
        poses,
    )
    return replace(
        design,
        controller={
            "kind": "delta",
            "limits": _LIMITS,
            "targets": _TARGETS,
            "azimuths": _AZIMUTHS,
            "upper": _UPPER,
            "lower": _LOWER,
            "drop": _DROP,
            "offset": _OFFSET,
            "theta": _THETA,
            "phi": _PHI,
        },
    )
