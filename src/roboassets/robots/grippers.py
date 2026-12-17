"""Two servo-driven grippers. All openings are measured between the pads."""

from math import asin, cos, degrees, pi, sin

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from .bodywork import casing, panel
from .coupling import carbon, ceramic, copper, end_effector, pad
from .hardware import amber, coral, cyan, pin, turquoise, visor

_FINGERS = ("front", "right", "left")


def gripper_positions(name, opening, *, offset=0.0):
    """Grasp a width or diameter in metres. Return joint displacements in SI.

    The parallel jaws can shift the grip center along tool X. The radial
    fingers keep all three pad faces parallel to tool Z. Use the resulting
    contact points to locate the object as their height varies with diameter.
    """
    if name == "servo_parallel_gripper":
        left, right = 0.056 - opening / 2 + offset, 0.056 - opening / 2 - offset
        if not all(-1e-14 <= j <= 0.054 + 1e-14 for j in (left, right)):
            raise ValueError("Opening and offset exceed the 54 mm travel of a jaw")
        return {"left_jaw": max(0, min(left, 0.054)), "right_jaw": max(0, min(right, 0.054))}
    if name == "three_finger_gripper":
        if offset != 0 or not 0.038 <= opening <= 0.120:
            raise ValueError("Expected a centered diameter between 38 and 120 mm")
        angle = asin((0.050 - opening / 2) / 0.055)
        return {
            key + suffix: value
            for key in _FINGERS
            for suffix, value in (("_knuckle", angle), ("_curl", -angle))
        }
    raise ValueError(f"No jaw opening control for {name}")


def _linear_drive():
    yield rod(carbon, "z", 14, 65, z=22)
    yield panel(carbon, 177, 62, 40, 0, 0, 51, 12)
    yield panel(coral, 169, 68, 35, 0, 0, 51, 11)
    yield panel(visor, 60, 5, 17, -13, -33, 51, 2)
    yield from row(5, 7, B(cyan, 4, 2, 7, -20, -35, 48))
    yield rod(c.steel, "y", 5, 11, 55, -33, 45.5)
    yield rod(carbon, "y", 2, 8, 55, -36, 47)
    for s in (-1, 1):
        yield from row(4, 6, panel(carbon, 3, 3, 14, s * 85, 0, 51, 1.2), "y")
    yield panel(c.iron, 168, 53, 9, 0, 0, 74, 4)
    yield from row(2, 21, rod(c.steel, "x", 161, 8, 0, 0, 77), "y")
    yield rod(carbon, "x", 160, 7, z=77)
    for s in (-1, 1):
        yield B(c.steel, 156, 5, 7, 0, s * 23, 76)
        for i in range(-7, 8):
            yield B(carbon, 1.2, 1, 5 if i % 2 else 3, i * 10, s * 25.5, 77)


def _jaw(key, s):
    x = 68 * s
    yield panel(carbon, 26, 43, 17, x, 0, 93.5, 4)
    yield panel(amber, 24, 4, 8, x, -21, 94, 1.8)
    yield panel(c.steel, 17, 37, 29, x + s, 0, 111, 3)
    yield from row(2, 11, rod(carbon, "y", 3, 6, x + s, -18, 108))
    yield panel(carbon, 14, 33, 56, x + s, 0, 143, 3)
    yield panel(pad, 6, 32, 44, x - 9 * s, 0, 149, 2.4, key + "_pad")
    yield panel(coral, 4, 18, 33, x + 8 * s, 0, 149, 1.7)
    for z in (137, 161):
        yield rod(c.iron, "x", 3, 7, x + s * 10, 0, z - 3.5)
        yield rod(c.steel, "x", 1, 4, x + s * 11.5, 0, z - 2)
    yield from row(5, 7, B(carbon, 3, 1.2, 2, x - 8 * s, -16, 148), "z")


def parallel():
    links, contacts = [], []
    for key, s in (("left", -1), ("right", 1)):
        links.append(
            (
                key + "_jaw",
                "base",
                "slide_x" if s < 0 else "slide_-x",
                (s * 68, 0, 85),
                (0, 54),
                0.153,
                115,
                0.22,
                tuple(_jaw(key, s)),
            )
        )
        contacts.append(pin(key + "_contact", key + "_pad", "grasp clamp", (-s, 0, 0)))
    examples = {}
    for title, width, dx in (("wide", 84, 0), ("block", 32, 0), ("offset", 32, 12), ("thin", 6, 0)):
        q = gripper_positions("servo_parallel_gripper", width / 1000, offset=dx / 1000)
        examples[title] = {key: value * 1000 for key, value in q.items()}
    return end_effector(0.72, _linear_drive(), links, contacts, examples)


def _base():
    yield rod(carbon, "z", 26, 70, z=22)
    yield rod(cyan, "z", 4, 71, z=30)
    yield rod(turquoise, "z", 25, 104, z=38)
    yield rod(carbon, "z", 7, 100, z=62)
    yield rod(c.steel, "z", 3, 61, z=69)
    yield rod(visor, "z", 6, 51, z=72)
    yield rod(cyan, "z", 1, 24, z=78)
    yield rod(visor, "z", 2, 19, z=78)
    for i in range(6):
        a = i * pi / 3
        x, y = 39 * cos(a), 39 * sin(a)
        yield rod(c.steel, "z", 2, 7, x, y, 69)
        yield rod(c.iron, "z", 1, 3, x, y, 71)


def _radial_digit(key, angle):
    u, v = cos(angle), sin(angle)
    axis = ("revolute", (v, -u, 0))

    def shell(stock, w, d, h, r, z, edge, name=""):
        return panel(stock, w, d, h, u * r, v * r, z, edge, name, yaw=degrees(angle))

    def shaft(stock, length, diameter, z, side=0):
        return casing(
            stock,
            "cylinder",
            (diameter, diameter, length),
            (61 * u - side * v, 61 * v + side * u, z),
            (-pi / 2, 0, angle),
            min(2, length * 0.3),
            "",
        )

    def pivot(z):
        yield shaft(carbon, 33, 27, z)
        for s in (-1, 1):
            yield shaft(c.steel, 3, 20, z, 17 * s)
            yield shaft(copper, 1, 11, z, 19 * s)
            yield shaft(carbon, 1, 6, z, 20 * s)

    base = [
        shell(turquoise, 37, 35, 29, 46, 54, 10),
        rod(carbon, "z", 30, 50, 61 * u, 61 * v, 39),
        rod(turquoise, "z", 23, 52, 61 * u, 61 * v, 43),
        rod(copper, "z", 2, 48, 61 * u, 61 * v, 69),
        shell(carbon, 29, 32, 8, 61, 68.5, 3),
    ]
    proximal = (
        key + "_knuckle",
        "base",
        axis,
        (61 * u, 61 * v, 86),
        (-25, 46),
        0.123,
        3.2,
        2.6,
        (
            *pivot(86),
            shell(ceramic, 24, 30, 46, 61, 113.5, 9),
            shell(turquoise, 4, 16, 31, 72, 113.5, 1.9),
            shell(pad, 5, 22, 31, 49, 113.5, 2.4),
            *pivot(141),
        ),
    )
    patch = shell(pad, 6, 26, 37, 53, 174, 2.8, key + "_pad")
    # A site uses the world-aligned envelope of the rotated pad. Put it on
    # the middle of its true inward face, 3 mm from the pad's center.
    face = (-6 * u / patch.width, -6 * v / patch.depth, 0)
    tip = (
        key + "_curl",
        key + "_knuckle",
        axis,
        (61 * u, 61 * v, 141),
        (-50, 78),
        0.084,
        2.1,
        3.8,
        (
            shell(ceramic, 16, 28, 49, 64, 169, 7),
            shell(carbon, 5, 20, 26, 71, 173, 2.3),
            patch,
            *(shell(turquoise, 2, 11, 3, 73, z, 0.9) for z in (167, 173, 179)),
        ),
    )
    return base, (proximal, tip), pin(key + "_contact", key + "_pad", "grasp center", face)


def radial():
    base, links, sites = list(_base()), [], []
    for i, name in enumerate(_FINGERS):
        mount, finger, contact = _radial_digit(name, 2 * pi * i / 3 - pi / 3)
        base.extend(mount)
        links.extend(finger)
        sites.append(contact)
    poses = {}
    for title, diameter in (("spread", 120), ("drum", 64), ("bottle", 44)):
        q = gripper_positions("three_finger_gripper", diameter / 1000)
        poses[title] = {key: degrees(value) for key, value in q.items()}
    # Tip normals converge at the center of a 60 mm sphere 32° below the pads.
    tilt = 32 * pi / 180
    a = degrees(asin((61 - 33 * sin(tilt) - (11 + 30) * cos(tilt)) / 55))
    poses["cradle"] = {
        key + suffix: angle
        for key in _FINGERS
        for suffix, angle in (("_knuckle", a), ("_curl", 32 - a))
    }
    return end_effector(0.68, base, links, sites, poses)


GRIPPERS = {"servo_parallel_gripper": parallel(), "three_finger_gripper": radial()}
