"""OXO 28481. Formed channels, scalloped paddles and a sliding end lock.

The forming coordinates are in millimetres, with the pivot at the origin.
Positive Y runs from the eye towards the food. The channels nest at the pin.
"""

from dataclasses import replace
from functools import lru_cache
from itertools import pairwise

import numpy as np

from ..flatware import _curve
from ..model import Asset, Joint, Part, Site, Spring
from .forms import _strip, _turn
from .parts import Model

OXO = "pbr_serving_tongs"
MASS = 142
LAND = 88.0
HALF = 18.94
THICKNESS = 0.82
END = 221.8
PULL = 13.8
EYE = -46.8
ANGLE = np.deg2rad(16.2)
# Outside of the pressed channel. At the neck the back flattens into a paddle.
SPINE = (
    (-13.85, 9.22),
    (-12, 9.62),
    (-7, 10.04),
    (0, 10.60),
    (18, 11.6),
    (44, 12.81),
    (72, 14.25),
    (82, 14.84),
    (94, 15.40),
    (102, 15.98),
    (117, 17.32),
    (127, 18.07),
    (134, 18.91),
    (138, 18.94),
    (143, 18.19),
    (153, 16.24),
    (164, 14.28),
    (180, 11.79),
    (196, 9.26),
    (208, 7.31),
    (216, 5.30),
    (220, 4.12),
    (END, 3.51),
)
# Half of the pressed width. Five pairs of shallow scallops break up the lip.
WING = (
    (-13.85, 7.14),
    (-12.55, 8.34),
    (-10.8, 9.0),
    (3, 9.06),
    (18, 9.04),
    (31, 9.02),
    (62, 9.1),
    (94, 8.90),
    (120, 8.67),
    (127, 8.74),
    (132, 9.58),
    (136, 11.78),
    (141.5, 14.52),
    (147, 15.16),
    (150.5, 14.25),
    (155.5, 16.50),
    (159, 16.68),
    (162.59, 15.41),
    (168, 17.45),
    (171.5, 17.52),
    (174.62, 16.21),
    (180.7, 17.79),
    (184, 17.30),
    (186.58, 16.34),
    (192.1, 17.38),
    (196, 16.65),
    (198.67, 15.31),
    (204, 15.32),
    (209.2, 12.57),
    (211.43, 8.11),
    (213.75, 8.38),
    (217, 7.95),
    (219.42, 6.22),
    (220.96, 4.05),
    (221.64, 1.97),
    (END, 0.53),
)
# The two blade edges turn in towards one another. A slight gap remains when locked.
LIP = (
    (-13.85, 7.63),
    (-11, 7.22),
    (-3, 6.81),
    (4, 5.94),
    (11, 3.65),
    (17, 1.48),
    (21, 2.05),
    (47, 3.53),
    (83, 5.08),
    (108, 6.67),
    (129, 7.96),
    (134, 8.65),
    (140, 11.45),
    (144, 12.06),
    (154, 10.06),
    (168, 8.28),
    (186, 6.13),
    (202, 4.27),
    (212, 3.52),
    (218, 3.17),
    (END, 3.00),
)


def _closed(vertices, faces):
    # The left part is reflected after forming. Keep normals pointing out.
    a, b, c = vertices[faces].transpose(1, 0, 2)
    if np.sum(np.einsum("ij,ij->i", np.cross(a, b), c)) < 0:
        faces = faces[:, ::-1]
    return vertices, faces


def _seal(outer, inner):
    """Bridge a folded blank at the hem and at its two cut ends."""
    n = len(outer[0])
    points, faces = _strip(np.concatenate([outer, inner[:, ::-1]], axis=1))
    i = np.arange(n - 1)
    cross = np.vstack((np.c_[i, i + 1, 2 * n - 1 - i], np.c_[i + 1, 2 * n - 2 - i, 2 * n - 1 - i]))
    ends = np.vstack((cross[:, ::-1], cross + len(points) - 2 * n))
    return _closed(points, np.vstack((faces, ends)))


def _press(y, side):
    """A round-cornered U section opening into a dished spoon."""
    y = np.asarray(y)[:, None]
    t = THICKNESS / 2
    back = _curve(y, SPINE) - t
    turn = _curve(y, LIP)
    half = _curve(y, WING) - t
    half += side * 0.70 * _curve(y, [(-14, 1), (13, 1), (23, 0)])
    # A short flat at the hinge leads to a 1.55 mm inside forming radius.
    r = np.minimum(1.96, (back - turn) * 0.75)
    r = np.maximum(0.12, r)
    phi = np.linspace(0, np.pi / 2, 9)[1:]

    def segment(a, b, n):
        return a + (b - a) * np.linspace(0, 1, n + 1)[1:]

    x = np.column_stack(
        [np.repeat(back, 5, axis=1), back - r + r * np.cos(phi), segment(back - r, turn, 5)]
    )
    z = np.column_stack(
        [(half - r) * np.linspace(0, 1, 5), half - r + r * np.sin(phi), np.repeat(half, 5, axis=1)]
    )
    # Preserve the bent shoulder while removing the folded sides at the head.
    blend = _curve(y, [(119, 0), (129, 0.21), (138, 0.82), (144, 1)])
    u = np.linspace(0, 1, x.shape[1])
    # Press the transverse curvature before trimming the scallops. A common
    # radius keeps the middle smooth as the width changes along the edge.
    bow = _curve(
        y,
        [
            (119, 0.046),
            (135, 0.036),
            (144, 0.0255),
            (157, 0.019),
            (174, 0.0157),
            (194, 0.0148),
            (208, 0.0126),
            (END, 0.0092),
        ],
    )
    x += blend * (back - bow * (half * u) ** 2 - x)
    z += blend * (half * u - z)
    x = np.column_stack([x[:, 1:][:, ::-1], x])
    z = np.column_stack([-z[:, 1:][:, ::-1], z])
    center = np.stack([x, np.broadcast_to(y, x.shape), z], axis=2)
    tangent = np.gradient(center, axis=1)
    norm = np.cross([0, 1, 0], tangent)
    delta = norm * (t / np.linalg.norm(norm, axis=2)[:, :, None])
    return center + delta, center - delta


def _arm(side):
    y = np.unique(
        np.r_[
            np.linspace(-13.85, 119, 32),
            np.linspace(119, END, 88),
            np.array(WING)[:, 0],
            np.array(SPINE)[:, 0],
            np.array(LIP)[:, 0],
        ]
    )
    return _seal(*_press(y, side))


def _pad(y):
    # Overmold is thicker around the thumb. The flatter forward section
    # establishes the two marked pickup sites on the locked tool.
    y = np.array(y)[:, None]
    x = _curve(
        y,
        [
            (-9.22, 11.94),
            (-7.91, 13.38),
            (-3.63, 14.61),
            (5, 15.51),
            (19, 16.85),
            (45, 18.24),
            (60, 19.13),
            (64, 19.0),
            (70, 18.42),
            (77, HALF),
            (96, HALF),
            (98.75, 18.85),
            (100.48, 18.48),
            (101.22, 17.94),
            (101.51, 17.12),
        ],
    )
    width = _curve(
        y,
        [
            (-9.22, 1.97),
            (-8.74, 4.81),
            (-7.2, 5.91),
            (1, 6.78),
            (32, 7.07),
            (73, 7.17),
            (94, 7.15),
            (96, 7.03),
            (98.75, 6.13),
            (100.53, 4.42),
            (101.28, 2.70),
            (101.51, 1.13),
        ],
    )
    inside = _curve(y, SPINE) - 0.25
    r = np.minimum(1.22, (x - inside) * 0.45)
    a = np.linspace(0, np.pi / 2, 6)
    skin = x - r + r * np.cos(a)
    edge = width - r + r * np.sin(a)
    xx = np.column_stack((inside, skin[:, ::-1], skin, inside))
    zz = np.column_stack((-width, -edge[:, ::-1], edge, width))
    return np.stack((xx, np.broadcast_to(y, xx.shape), zz), axis=2)


def _handle():
    return _closed(
        *_strip(
            _pad(
                np.r_[
                    -9.22,
                    -8.74,
                    -7.91,
                    np.linspace(-7.20, 94, 52),
                    96,
                    97.4,
                    98.75,
                    99.63,
                    100.48,
                    100.97,
                    101.28,
                    101.51,
                ]
            ),
            ends=True,
        )
    )


def _level(points, z):
    return np.column_stack((points, np.full(len(points), z)))


def _annulus(rings):
    from .forms import _join

    return _closed(*_join([_strip(np.array([*rings, rings[0]]))]))


def _punched(outside, inside, z, t):
    """Thin stamped steel. Small lands keep the edge highlight local to the cut."""
    rings = []
    for side in (-1, 1):
        f = [outside, 0.959 * outside + 0.041 * inside, 0.048 * outside + 0.952 * inside, inside]
        rings.extend(_level(p, z + t * side / 2) for p in (f if side == -1 else f[::-1]))
    return _annulus(rings)


def _radial(anchors, phi):
    xy = np.asarray(anchors)
    keys = np.arctan2(xy[:, 1], xy[:, 0]) % (2 * np.pi)
    ks = sorted(zip(keys, np.linalg.norm(xy, axis=1), strict=True))
    ks = [(ks[-1][0] - 2 * np.pi, ks[-1][1]), *ks, (ks[0][0] + 2 * np.pi, ks[0][1])]
    return _curve(phi, ks)[:, None] * np.column_stack((np.cos(phi), np.sin(phi)))


def _ear(side, face):
    phi = np.arange(96) * np.pi / 48
    boundary = _radial(
        [
            (8.49, 0),
            (8.18, 9.9),
            (6.26, 16.68),
            (4.48, 18.22),
            (2.4, 18.4),
            (-1.68, 13.03),
            (-4.18, 6.23),
            (-5.47, 1.32),
            (-5.73, -1.17),
            (-5.12, -5.22),
            (-3.24, -9.35),
            (-1.53, -12.08),
            (0.45, -13.25),
            (3.20, -13.4),
            (5.86, -12.81),
            (7.64, -10.25),
            (8.22, -5.64),
        ],
        phi,
    )
    return _punched(
        boundary,
        2.39 * np.column_stack([np.cos(phi), np.sin(phi)]),
        face * (8.74 + side * 0.70),
        0.78,
    )


def _round(profile):
    rings = _turn(profile, 48)
    return _closed(*_strip(rings[:, :, [0, 2, 1]], ends=True))


def _pin():
    cap = [
        (9.96, 2.09),
        (10.01, 2.24),
        (10.04, 3.04),
        (10.16, 3.19),
        (10.43, 3.13),
        (10.68, 2.63),
        (10.81, 1.56),
        (10.81, 1.04),
        (10.69, 0.84),
        (10.54, 0.71),
    ]
    return _round([(-z, r) for z, r in cap[::-1]] + cap)


def _lever():
    # Drawn shoulders block the steel heels only when the eye is pulled out.
    points = [
        (-38.0, 2.12),
        (-36.0, 4.74),
        (-33.0, 4.84),
        (-31.35, 3.74),
        (-30.50, 3.61),
        (-29.46, 3.65),
        (-27.0, 3.83),
        (-24.0, 4.23),
        (-20.0, 4.89),
        (-16.7, 5.6),
        (-14.54, 6.88),
        (-13.43, 8.04),
        (-12.75, 8.61),
        (-11.04, 8.64),
        (-9.4, 8.14),
        (-6.37, 6.58),
        (-5.22, 6.33),
        (3.35, 6.41),
        (5.68, 7.46),
        (7.39, 7.12),
        (9.13, 6.03),
        (10.55, 4.42),
        (11.49, 2.73),
        (11.89, 1.01),
    ]
    h = 2.41
    steps = np.unique(np.r_[np.linspace(-38, 11.89, 84), np.array(points)[:, 0], -PULL, 0])
    out = np.column_stack((_curve(steps, points), steps))
    # Capsule ends of the pin slot. Short shared straight sides guide the slide.
    a = np.interp(steps, [-38, -17.0, -PULL, 0, 3.73, 11.89], [-1.528, -1.13, 0, 0, 1.16, 1.528])
    inside = np.column_stack((h * np.cos(a), np.clip(steps, -PULL, 0) + h * np.sin(a)))

    def both(half):
        return np.vstack([half, half[::-1] * [-1, 1]])

    return _punched(both(out), both(inside), 0, 1.8)


def _eye_contour(n=80):
    phi = np.arange(n) * 2 * np.pi / n
    outer = _radial(
        [
            (12.67, 0),
            (12.46, 3.8),
            (10.04, 11.53),
            (8.37, 15.69),
            (6.61, 16.31),
            (0, 16.37),
            (-6.61, 16.31),
            (-8.37, 15.69),
            (-10.04, 11.53),
            (-12.46, 3.8),
            (-12.67, 0),
            (-11.67, -4.47),
            (-9.17, -7.53),
            (-5.82, -9.45),
            (0, -10.8),
            (5.82, -9.45),
            (9.17, -7.53),
            (11.67, -4.47),
        ],
        phi,
    )
    bore = np.column_stack((np.cos(phi), np.sin(phi)))
    return outer, bore


def _sleeve():
    outside, bore = _eye_contour()
    lower = [
        (0, 0.0),
        (0, 2.84),
        (0.026, 3.50),
        (0.12, 4.24),
        (0.26, 4.65),
        (0.47, 4.78),
        (0.76, 4.64),
        (0.87, 4.5),
        (0.96, 4.02),
        (1, 3.41),
        (1, 2.5),
    ]
    half = [_level((1 - t) * outside + t * 5.9 * bore, z) for t, z in lower]
    part = _annulus(half + [p * [1, 1, -1] for p in half[:0:-1]])
    return part[0] + [0, EYE, 0], part[1]


def _bushing():
    _, circle = _eye_contour()
    wall = [(5.52, 0), (5.52, 2.31), (5.62, 2.62), (5.78, 2.77), (6.12, 2.77), (6.12, 2.2)]
    face = [_level(r * circle, z) for r, z in wall]
    part = _annulus(face + [p * [1, 1, -1] for p in face[:0:-1]])
    return part[0] + [0, EYE, 0], part[1]


COATS = ("chrome", "scoop_satin", "comfort_black", "chrome") + (
    "steel",
    "comfort_black",
    "steel",
    "steel",
) * 2
MEMBERS = ("fixed", "release", "release", "release") + ("left",) * 4 + ("right",) * 4


@lru_cache
def sections():
    """In the forming frame, before giving the free tool its resting angle."""
    pieces = [_pin(), _lever(), _sleeve(), _bushing()]
    for side in (-1, 1):
        for v, f in (_arm(side), _handle(), _ear(side, -1), _ear(side, 1)):
            pieces.append(_closed(v * [side, 1, 1], f))
    return pieces


def rotate(angle, side):
    c, s = np.cos(angle), side * np.sin(angle)
    return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])


def released(index, angle, slide):
    v, f = sections()[index]
    if MEMBERS[index] == "release":
        v = v + [0, slide, 0]
    if MEMBERS[index] in ("left", "right"):
        v = v @ rotate(angle, -1 if MEMBERS[index] == "left" else 1).T
    return v, f


@lru_cache
def base():
    # The free tool touches a table at the pivot cap and one scallop on
    # each jaw. Place all three on the same plane without moving the hinge.
    body = sections()[4][0]
    wing = body[body[:, 1] > 120]
    tilt = np.max((-10.81 - wing[:, 2]) / (wing[:, 1] + 1.56))
    c = 1 / np.hypot(1, tilt)
    s = tilt * c
    rot = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    points = np.vstack([v for v, f in sections()]) @ rot.T
    root = (points.min(axis=0) + points.max(axis=0)) / 2
    root[2] = points[:, 2].min()
    return rot, root


def place(points):
    rotation, root = base()
    return np.asarray(points) @ rotation.T - root


@lru_cache
def _mesh(i):
    v, f = sections()[i]
    return place(v), f


class Tongs(Model):
    def __init__(self):
        super().__init__()
        self.mass = MASS
        for i, coat in enumerate(COATS):
            self.sculpt(coat, _mesh, i)
        self.grasp(5)

    def asset(self, name, finish_override=None):
        a = super().asset(name, finish_override)
        sites = []
        edge = _press([204], 1)[1][0, -1]
        for i, key, action, point in (
            (5, "left_side", "grasp", [-HALF, LAND, 0]),
            (9, "right_side", "grasp", [HALF, LAND, 0]),
            (2, "eye", "unlock", [0, -57.6, 0]),
            (4, "left_jaw", "pinch", edge * [-1, 1, 1]),
            (8, "right_jaw", "pinch", edge),
        ):
            part = a.parts[i + 1]
            rel = (place(point) * 0.001 - part.center) / part.half
            sites.append(Site(key, part.name, (action,), np.clip(rel, -1, 1)))
        return replace(a, sites=tuple(sites))


@lru_cache
def recipe():
    return Tongs()


def _panels(levels, side, lanes):
    outer, inner = _press(levels, side)
    for a, b in pairwise(lanes):
        faces = np.stack([outer[:, a], outer[:, b], inner[:, b], inner[:, a]], axis=1)
        for i in range(len(levels) - 1):
            yield faces[i : i + 2].reshape(-1, 3)


def _bridge(rings):
    for i in range(len(rings) - 1):
        yield rings[i : i + 2].reshape(-1, 3)


def _palm(side):
    # Contact at the spine and two folded lips. Retain both open channels.
    yield from _panels(
        [-13.85, -12, -8, 0, 10, 17, 28, 62, 94, 119], side, [0, 5, 9, 12, 22, 25, 29, 34]
    )
    y = [
        119,
        127,
        132,
        136,
        141.5,
        147,
        150.5,
        155.5,
        162.59,
        168,
        174.62,
        180.7,
        186.58,
        192.1,
        198.67,
        204,
        209.2,
        211.43,
        216,
        219.42,
        220.96,
        END,
    ]
    yield from _panels(y, side, [0, 5, 11, 17, 23, 29, 34])


def _eye_blocks(n):
    outside, circle = _eye_contour(n)
    for i in range(n):
        a, b = outside[[i - 1, i]]
        c, d = circle[[i, i - 1]] * 5.52
        p = np.array([a, b, c, d])
        yield np.vstack((_level(p, -4), _level(p, 4))) + [0, EYE, 0]


def _heel():
    # Keep the moving slot clear of the pivot even at the end stops.
    for sign in (-1, 1):
        for y0, y1, x0, x1 in [
            (-34, -30.5, 4.82, 3.61),
            (-30.5, -25, 3.61, 4.03),
            (-25, -16.7, 4.03, 5.6),
            (-16.7, -13.43, 5.6, 8.04),
            (-13.43, -12.75, 8.04, 8.61),
            (-12.75, -11.04, 8.61, 8.64),
            (-11.04, -6.37, 8.64, 6.58),
            (-6.37, 3.35, 6.58, 6.41),
            (3.35, 5.99, 6.41, 7.35),
            (5.99, 9.13, 7.35, 6.03),
            (9.13, 11.65, 6.03, 2.01),
        ]:
            core = 0 if y1 <= -16.7 or y0 >= 3.35 else 2.41
            p = np.array([[core, y0], [x0, y0], [x1, y1], [core, y1]])
            yield np.vstack([_level(p, z) for z in (-0.90, 0.90)]) * [sign, 1, 1]


def blocks():
    """Convex panels along each wall retain the slot, hanging eye and jaw opening."""
    for pts in _bridge(
        _turn(
            [
                (-10.81, 1.56),
                (-10.38, 3.14),
                (-10.04, 3.04),
                (-9.96, 2.09),
                (9.96, 2.09),
                (10.04, 3.04),
                (10.38, 3.14),
                (10.81, 1.56),
            ],
            24,
        )
    ):
        yield place(pts[:, [0, 2, 1]]), 0
    for pts in _heel():
        yield place(pts), 1
    for pts in _eye_blocks(24):
        yield place(pts), 2
    for side, arm in [(-1, 4), (1, 8)]:
        for pts in _palm(side):
            yield place(pts * [side, 1, 1]), arm
        for pts in _bridge(
            _pad(
                [
                    -9.22,
                    -7.91,
                    -3.63,
                    5,
                    19,
                    45,
                    60,
                    70,
                    77,
                    82,
                    85,
                    88,
                    91,
                    94,
                    96,
                    98.75,
                    100.48,
                    101.51,
                ]
            )
        ):
            yield place(pts * [side, 1, 1]), arm + 1
        for offset, face in enumerate((-1, 1)):
            z = face * (8.74 + side * 0.70)
            p = np.array(
                [
                    [-3.0, -10],
                    [-0.4, -12.60],
                    [5.1, -12.32],
                    [8.1, -8.6],
                    [8.25, 7],
                    [5.47, 17.52],
                    [2.74, 17.8],
                    [-3.89, 7.03],
                    [-5.21, 0.01],
                ]
            )
            inner = 2.43 * p / np.linalg.norm(p, axis=1)[:, None]
            for i in range(len(p)):
                uv = np.array([p[i - 1], p[i], inner[i], inner[i - 1]])
                yield (
                    place(np.vstack([_level(uv, z - 0.39), _level(uv, z + 0.39)]) * [side, 1, 1]),
                    arm + 2 + offset,
                )


def jaw_gap(angle):
    """Clear distance between the nearest lip points, in forming millimetres."""
    if not 0 <= angle <= ANGLE:
        raise ValueError("Angle outside the jaw stops")
    points = sections()[8][0]
    food = points[points[:, 1] >= 144]
    return float(2 * np.min(food @ rotate(angle, 1)[0]))


def coordinates(slide, angle):
    """Safe symmetric motion. Press the ring in before opening either arm."""
    stop = linkage()[0].travel
    # The decimal metre value and the converted millimetres can differ by one ulp.
    if abs(slide - stop) <= 1e-12:
        slide = stop
    if not (0 <= slide <= stop and 0 <= angle <= ANGLE) or (angle and slide < stop):
        raise ValueError("Close both jaws before moving the lock")
    return {"release": slide, "left": angle, "right": angle}


@lru_cache
def linkage():
    rotation, _ = base()
    pivot = place([0, 0, 0]) * 0.001
    lock = Joint(
        "release",
        rotation[:, 1],
        PULL * 0.001,
        place([0, -55.96, 0]) * 0.001,
        damping=2.0,
        resistance=2.65,
    )
    jaws = tuple(
        Joint(
            k,
            -sign * rotation[:, 2],
            float(ANGLE),
            place([sign * HALF, LAND, 0]) * 0.001,
            pivot,
            damping=0.002,
            resistance=0.0003,
            spring=Spring(0.224, rest=float(ANGLE + 0.011), damping=0.013),
        )
        for k, sign in (("left", -1), ("right", 1))
    )
    return (lock, *jaws)


def _fixtures(parts):
    """Boxes and masses for primitive-only engines. Retain the passage at the eye."""

    def section(key, index, point, size, grams=0):
        p = parts[index]
        return Part(
            key,
            place(point) * 0.001,
            np.array(size) * 0.001,
            p.finish,
            p.link,
            mass=grams * 0.001,
            friction=0.88 if COATS[index] == "comfort_black" else 0.43,
            visible=False,
        )

    yield section("pivot", 0, [0, 0, 0], [4.1, 4.1, 21.2])
    yield section("tail", 2, [0, -54.9, 0], [15.15, 4.2, 6], 1.5)
    yield section("throat", 2, [0, -35.87, 0], [15.1, 8.45, 7.3], 2.7)
    for i, sign in [(4, -1), (8, 1)]:
        label = MEMBERS[i]

        def slab(key, x, y, size, grams, part=i, label=label, sign=sign):
            return section(label + "_" + key, part, [sign * x, y, 0], size, grams)

        yield slab("eye", 9, -46.0, [5.71, 12.6, 7.6], 1.4, 2)
        yield slab("slide", 4.34, -10.75, [3.76, 40.5, 1.8], 4.5, 1)
        yield slab("heel", 9.17, -6, [1.28, 12.0, 16.6], 4.0)
        yield slab("channel", 8.08, 12.46, [6.6, 24.83, 16.06], 6)
        yield slab("palm", 11.04, 45.97, [12.16, 42.0, 16.31], 14)
        yield slab("rubber", 14.69, 84.0, [8.5, 30.0, 12.54], 10, i + 1)
        yield slab("ferrule", 12.1, 114.0, [7.61, 29.82, 16.21], 8)
        yield slab("shoulder", 14.37, 137.0, [6.76, 16.12, 16.31], 4)
        for j, y in enumerate([151, 163, 175, 187, 199, 211]):
            depth = float(_curve(y, SPINE))
            w = float(_curve(y, WING))
            yield slab(f"lip_{j}", depth - 2.04, y, [3.16, 11.98, 2 * w - 1.1], 2.5)


@lru_cache
def squeeze_rig():
    """Immobilize the central pin. Both arms and the lock remain movable."""
    a = recipe().asset(OXO)
    parts = [replace(p, link=k) for p, k in zip(a.parts[1:], MEMBERS, strict=True)]
    parts.extend(_fixtures(parts))
    sites = tuple(replace(s, actions=("squeeze",)) if "grasp" in s.actions else s for s in a.sites)
    return Asset(OXO, parts, linkage(), behavior="locking_tongs", sites=sites)


def metadata(factor):
    def mm(n):
        return round(float(n * factor), 3)

    result = {
        "shape": "Scalloped locking tongs with a pull ring and nested steel channels",
        "materials": ["stainless steel", "elastomer"],
        "eye_mm": mm(11.04),
        "jaw_gap_mm": mm(jaw_gap(0)),
    }
    if factor == 1:
        result["mechanism"] = {
            "joint": "release",
            "fidelity": "L2",
            "travel_mm": mm(PULL),
            "open_gap_mm": mm(jaw_gap(ANGLE)),
            "arms": ["left", "right"],
            "travel_rad": float(ANGLE),
            "spring_return": True,
        }
    return result
