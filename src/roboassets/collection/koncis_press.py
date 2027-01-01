"""KONCIS 305.781.94, a hinged garlic press with a pull-out strainer.

Dimensions in millimetres. +X is the direction of basket removal, +Y points
towards the head, +Z follows the two hinge pins. The assembly rests on its side.
"""

from dataclasses import replace
from functools import lru_cache
from types import MethodType

import numpy as np

from ..model import Asset, Joint, Part
from .forms import _join, _strip
from .tong_forms import Pair, _annulus, _closed, _punched

KONCIS = "ikea_30578194"
LENGTH = 159.0
CY = 129.15
FRONT = -25.3
DIE = 0.92
BORE = 0.98
INSIDE = 13.86
BASKET = 14.42
CLEARANCE = 0.46
SLEEVE = 15.96
MOUTH = 7.58
LIP = 8.32
HINGE = (1.82, 151.24)
KNUCKLE = (3.86, CY)
PLATE = FRONT + DIE + 0.28
PISTON = 12.86
STROKE = KNUCKLE[0] - PLATE
TRAVEL = np.deg2rad(166.0)
REMOVAL = 0.054
HOLES = (4, 10, 16, 22)
BANDS = (0.69, 3.59, 6.48, 9.36, 12.37)
PIN = 1.94
GRIP = 73.35
STEEL = "steel"


def _circle(n, phase=0.0):
    a = np.arange(n) * (2 * np.pi / n) + phase
    return np.column_stack((np.cos(a), np.sin(a)))


def _yz(x, points):
    return np.column_stack((np.full(len(points), x), points))


def _spin(profile, n=56):
    rim = _circle(n)
    return np.array([_yz(x, rim * r) for x, r in profile])


def _piece(profile, n=56):
    return _closed(*_strip(_spin(profile, n), ends=True))


def _move(mesh, pos, rotation=None):
    p, f = mesh
    return (p if rotation is None else p @ rotation.T) + pos, f


def _axis(direction):
    # Positive determinant for all three choices of turning axis.
    return np.roll(np.eye(3), direction, axis=0)


def _strip_at(x, y, points):
    return np.vstack((_yz(x, points), _yz(y, points)))


def _segments(steps):
    for a, b in zip(steps[:-1], steps[1:], strict=True):
        yield np.vstack((a, b))


def _wedges(section, n):
    rings = _spin(section, n)
    for i in range(n):
        yield np.vstack((rings[:, i - 1], rings[:, i]))


def outlets():
    """Die centers in the plane of the basket, before rotating to its rest pose."""
    return np.vstack(
        [0.5 * (BANDS[i] + BANDS[i + 1]) * _circle(n, np.pi / n) for i, n in enumerate(HOLES)]
    )


def _divisions(i, count):
    return np.arange(HOLES[i] * count) / (HOLES[i] * count)


def _sectors(count):
    # Register the sector edges of adjacent bands. Both sides get the same
    # intermediate vertices so the die and side wall can be welded exactly.
    for i, n in enumerate(HOLES):

        def boundary(neighbor, radius, index=i):
            angles = _divisions(index, count)
            if 0 <= neighbor < len(HOLES):
                angles = np.union1d(angles, _divisions(neighbor, count))
            a = np.r_[angles, 1.0]
            points = radius * np.column_stack((np.cos(2 * np.pi * a), np.sin(2 * np.pi * a)))
            return a, points

        lo, hi = BANDS[i : i + 2]
        inner, outer = boundary(i - 1, lo), boundary(i + 1, hi)
        for j, center in enumerate(_circle(n, np.pi / n) * ((lo + hi) * 0.5)):
            edges = [p[(t >= j / n) & (t <= (j + 1) / n)] for t, p in (inner, outer)]
            a, b = edges
            radials = np.linspace(a[[0, -1]], b[[0, -1]], count + 1)[1:-1]
            tile = np.vstack((b, radials[::-1, 1], a[::-1], radials[:, 0]))
            direction = tile - center
            yield tile, center, direction / np.linalg.norm(direction, axis=1, keepdims=True)


def _strainer():
    count = 4
    x0, x1 = FRONT, FRONT + DIE
    panels = []
    for outer, center, d in _sectors(count):
        edge = center + (BORE + 0.08) * d
        # Offset the two short bevels from the cylindrical land of the bore.
        panels.append(
            _strip(
                [
                    _yz(x0, outer),
                    _yz(x0, edge),
                    _yz(x0 + 0.08, center + BORE * d),
                    _yz(x1 - 0.08, center + BORE * d),
                    _yz(x1, edge),
                    _yz(x1, outer),
                ]
            )
        )
    # Cap the small solid center. Both upper and lower caps share their edges
    # with the four innermost sectors.
    circle = _circle(HOLES[0] * count) * BANDS[0]
    for sign, x in ((-1, x0), (1, x1)):
        n = len(circle)
        i = np.arange(n)
        f = np.column_stack((i, (i + 1) % n, np.full(n, n)))
        panels.append((_yz(x, np.vstack((circle, [0, 0]))), f[:, ::-sign]))
    panels.append(
        _strip(
            _spin(
                [
                    (x1, BANDS[-1]),
                    (x1, INSIDE - 0.53),
                    (x1 + 0.13, INSIDE - 0.20),
                    (x1 + 0.48, INSIDE - 0.02),
                    (x1 + 0.98, INSIDE),
                    (MOUTH - 0.52, INSIDE),
                    (MOUTH + 0.02, INSIDE + 0.03),
                    (LIP - 0.12, INSIDE + 0.30),
                    (LIP, INSIDE + 0.61),
                    (LIP, 15.13),
                    (LIP - 0.11, 15.32),
                    (MOUTH + 0.22, 15.36),
                    (MOUTH + 0.07, 15.23),
                    (MOUTH + 0.02, 14.68),
                    (MOUTH - 0.33, BASKET),
                    (x0 + 1.02, BASKET),
                    (x0 + 0.53, BASKET - 0.09),
                    (x0 + 0.17, BASKET - 0.36),
                    (x0, BASKET - 0.86),
                    (x0, BANDS[-1]),
                ],
                HOLES[-1] * count,
            )
        )
    )
    return _move(_closed(*_join(panels)), [0, CY, 0])


def _die_blocks():
    count = 2
    for outer, center, d in _sectors(count):
        inner = center + BORE * d
        for i in range(len(outer)):
            # A radial strip of the annulus. Split a reflex corner into two
            # triangular prisms so a contact hull cannot cover the opening.
            quad = np.array([outer[i - 1], outer[i], inner[i], inner[i - 1]])
            edges = quad - np.roll(quad, 1, axis=0)
            next_edges = np.roll(edges, -1, axis=0)
            turn = edges[:, 0] * next_edges[:, 1] - edges[:, 1] * next_edges[:, 0]
            if min(turn) < 0:
                j = int(np.argmin(turn))
                quad = np.roll(quad, -j, axis=0)
                yield _strip_at(FRONT, FRONT + DIE, quad[[0, 1, 2]])
                yield _strip_at(FRONT, FRONT + DIE, quad[[0, 2, 3]])
            else:
                yield _strip_at(FRONT, FRONT + DIE, quad)
    yield _strip_at(FRONT, FRONT + DIE, _circle(count * HOLES[0]) * BANDS[0])
    yield from _wedges(
        [(FRONT, BANDS[-1]), (FRONT, BASKET), (FRONT + DIE, BASKET), (FRONT + DIE, BANDS[-1])],
        count * HOLES[-1],
    )
    yield from _wedges(
        [(FRONT + DIE, INSIDE), (FRONT + DIE, BASKET), (MOUTH, BASKET), (MOUTH, INSIDE)], 64
    )
    yield from _wedges([(MOUTH, INSIDE), (MOUTH, 15.29), (LIP, 15.29), (LIP, INSIDE)], 64)


def _sleeve():
    inner = BASKET + CLEARANCE
    return _move(
        _annulus(
            _spin(
                [
                    (-24.88, 15.02),
                    (-24.83, 15.67),
                    (-24.70, 15.87),
                    (-24.42, SLEEVE),
                    (-24.0, SLEEVE),
                    (MOUTH - 0.52, SLEEVE),
                    (MOUTH - 0.19, SLEEVE - 0.02),
                    (MOUTH, 15.78),
                    (MOUTH, 15.02),
                    (MOUTH - 0.17, inner),
                    (MOUTH - 0.4, inner),
                    (-24.48, inner),
                    (-24.78, inner + 0.13),
                ],
                80,
            )
        ),
        [0, CY, 0],
    )


def _x(side, y):
    return 16.80 + 0.006 * y if side == 1 else -10.02 - 0.017 * y


def _handle(points, side):
    x, y, z = points.T
    return np.column_stack((_x(side, y) + z, y, -x))


def _drawn(profile, side):
    rings = _spin(profile, 72)[:, :, [1, 0, 2]]
    return np.array([_handle(row, side) for row in rings])


def _tube(side):
    y = 113.36 if side == 1 else 110.24
    rows = _drawn(
        [
            (2.16, 7.70),
            (2.32, 7.75),
            (2.75, 7.76),
            (y - 0.74, 7.76),
            (y, 7.76),
            (y, 7.31),
            (y - 0.74, 7.31),
            (2.41, 7.31),
            (2.16, 7.38),
        ],
        side,
    )
    return _annulus(rows)


def _plug(side):
    return _closed(
        *_strip(
            _drawn(
                [
                    (0, 6.74),
                    (0.04, 7.45),
                    (0.22, 7.73),
                    (0.49, 7.91),
                    (0.75, 7.96),
                    (1.79, 7.96),
                    (2.02, 7.90),
                    (2.16, 7.68),
                    (2.16, 7.20),
                    (4.18, 7.13),
                    (4.35, 6.60),
                    (0.55, 6.57),
                    (0.49, 6.10),
                ],
                side,
            ),
            ends=True,
        )
    )


def _shank():
    return _closed(
        *_strip(
            _drawn(
                [
                    (158.15, 6.67),
                    (158.06, 7.19),
                    (113.6, 7.19),
                    (113.36, 7.26),
                    (113.36, 7.52),
                    (113.42, 7.78),
                    (113.59, 7.97),
                    (113.99, 8.04),
                    (157.8, 8.04),
                    (158.5, 8.01),
                    (158.86, 7.79),
                    (LENGTH, 7.22),
                    (LENGTH, 6.72),
                ],
                1,
            ),
            ends=True,
        )
    )


def _collar():
    # Flare the edge onto the transverse barrel, with an actual saddle seam.
    rows = _drawn(
        [
            (110.24, 7.76),
            (110.73, 7.82),
            (111.22, 8.01),
            (111.66, 8.32),
            (112, 8.84),
            (112.23, 9.25),
            (112.43, 9.37),
            (112.43, 7.31),
            (110.24, 7.31),
        ],
        -1,
    )
    for i, f in enumerate((0, 0.10, 0.27, 0.56, 0.8, 0.96, 1.0, 1.0, 0)):
        layer = rows[i]
        z = layer[:, 2]
        dy = f * (CY - np.sqrt(SLEEVE**2 - z**2) - 112.48)
        layer[:, 1] += dy
        layer[:, 0] -= 0.017 * dy
    return _annulus(rows)


def _eye(center, arc, feet, bore, z, t):
    phi = np.linspace(*np.deg2rad(arc[:2]), 22)
    outline = np.vstack([arc[2] * np.column_stack((np.cos(phi), np.sin(phi))), feet])
    mid = np.array(center)
    # Add vertices along each long edge. Each vector from the pin center
    # terminates at the matching point on the inner bore.
    boundary = []
    for a, b in zip(np.roll(outline, 1, axis=0), outline, strict=True):
        count = max(1, int(np.ceil(np.linalg.norm(a - b) / 0.68)))
        boundary.extend(np.linspace(a, b, count + 1)[1:])
    boundary = np.array(boundary)
    hole = boundary * (bore / np.linalg.norm(boundary, axis=1))[:, None]
    return _punched(boundary + mid, hole + mid, z, t)


def _pin(center, r, z):
    end = [
        (z - 0.48, r),
        (z - 0.27, r + 0.11),
        (z - 0.22, r + 0.27),
        (z - 0.13, r + 0.31),
        (z - 0.05, r + 0.26),
        (z, r + 0.11),
        (z, r - 0.26),
    ]
    return _move(_piece([(-x, y) for x, y in reversed(end)] + end, 40), [*center, 0], _axis(2))


def _plunger():
    # Smooth, shallow dished stamping on the current article. Older presses
    # had clearing pins that went through the basket floor.
    x = PLATE
    return _move(
        _piece(
            [
                (x, 11.7),
                (x, 12.41),
                (x + 0.06, 12.70),
                (x + 0.24, PISTON),
                (x + 1.02, PISTON),
                (x + 1.20, 12.65),
                (x + 1.27, 11.82),
                (x + 1.40, 7.97),
                (x + 1.78, 4.36),
                (x + 2.28, 3.26),
                (x + 3.37, 2.69),
                (x + 4.21, 2.62),
                (-1.12, 2.62),
                (-0.85, 2.61),
                (-0.72, 2.54),
            ],
            72,
        ),
        [0, CY, 0],
    )


@lru_cache
def surfaces():
    """Members in the fully pressed position. Keep faces, pins and tubes separate."""
    return (
        ("fixed", STEEL, _tube(-1)),
        ("lever", STEEL, _tube(1)),
        ("fixed", "chrome", _plug(-1)),
        ("lever", "chrome", _plug(1)),
        ("fixed", STEEL, _collar()),
        ("fixed", STEEL, _sleeve()),
        ("lever", STEEL, _shank()),
        ("basket", STEEL, _strainer()),
        *(
            (
                "fixed",
                STEEL,
                _eye(HINGE, (13, 167, 3.82), [(-5.02, -6.61), (5.39, -6.61)], 2.01, z, 2.26),
            )
            for z in (-3.12, 3.12)
        ),
        (
            "lever",
            STEEL,
            _eye(HINGE, (114, 244, 3.45), [(8.58, -3.36), (8.58, 7.52)], 2.01, 0, 3.79),
        ),
        ("fixed", "chrome", _pin(HINGE, PIN, 4.58)),
        *(
            (
                "lever",
                STEEL,
                _eye(KNUCKLE, (108, 252, 3.64), [(7.04, -5.02), (7.04, 5.02)], 1.84, z, 2.18),
            )
            for z in (-3.66, 3.66)
        ),
        ("lever", "chrome", _pin(KNUCKLE, 1.76, 5.12)),
        (
            "piston",
            STEEL,
            _eye(KNUCKLE, (-90, 90, 3.56), [(-4.75, 3.36), (-4.75, -3.36)], 1.84, 0, 4.90),
        ),
        ("piston", "chrome", _plunger()),
    )


def _rotation(q):
    c, s = np.cos(q), np.sin(q)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def pin(q):
    """Position of the driven pivot on the moving handle."""
    return np.r_[HINGE, 0.0] + _rotation(q) @ np.r_[np.subtract(KNUCKLE, HINGE), 0.0]


def _aligned(q):
    y = pin(q)[1] - CY
    return np.arcsin(y / STROKE)


def tilt(q):
    """Guide the free piston along the sleeve, then swing it clear of the rim."""
    start, end = np.deg2rad([80.0, 123.0])
    if q <= start:
        return _aligned(q)
    if q >= end:
        return q - np.deg2rad(16.0)
    a = _aligned(start)
    b = end - np.deg2rad(16.0)
    speed = (pin(start)[0] - HINGE[0]) / (STROKE * np.cos(a))
    t = (q - start) / (end - start)
    return a + (b - a) * t * t * (3 - 2 * t) + (end - start) * t * (1 - t) * (speed * (1 - t) - t)


def pose(link, q=0, travel=0):
    """Transforms in the tool frame, with the slide distance in millimetres."""
    r = np.eye(3)
    if link == "lever":
        r = _rotation(q)
        p = np.r_[HINGE, 0.0]
        return r, p - r @ p
    if link == "piston":
        r = _rotation(tilt(q))
        return r, pin(q) - r @ np.r_[KNUCKLE, 0.0]
    return r, np.array([travel if link == "basket" else 0, 0.0, 0.0])


@lru_cache
def rest():
    # The large sleeve and both flush plugs must share a supporting plane.
    parts = surfaces()
    sleeve = parts[5][2][0]
    plug = parts[2][2][0]
    low, high = 0.0, 0.14
    for _ in range(46):
        a = 0.5 * (low + high)
        up = np.array([0, np.sin(a), np.cos(a)])
        if (sleeve @ up).min() < (plug @ up).min():
            low = a
        else:
            high = a
    frame = np.stack(([1, 0, 0], np.cross(up, [1, 0, 0]), up))
    all_points = np.vstack([v for _, _, (v, _) in parts]) @ frame.T
    shift = 0.5 * (all_points.min(axis=0) + all_points.max(axis=0))
    shift[2] = all_points[:, 2].min()
    return frame, shift


def place(points):
    frame, shift = rest()
    return np.asarray(points) @ frame.T - shift


@lru_cache
def _mesh(i):
    v, f = surfaces()[i][2]
    return place(v), f


@lru_cache
def recipe():
    points = [
        (0, "left_side", "grasp", [_x(-1, GRIP) - 7.76, GRIP, 0]),
        (1, "right_side", "grasp", [_x(1, GRIP) + 7.76, GRIP, 0]),
        (1, "handle", "press", [_x(1, 38), 38, 7.76]),
        (7, "lip", "remove", [LIP, CY, 15.13]),
        (16, "disk", "press", [PLATE, CY, 0]),
    ]
    return Pair(122, [s[1] for s in surfaces()], _mesh, place, points)


def _cheek(i):
    # Both bores are filled by the retained rivets. Use the convex outline
    # on the contact side and keep the exposed heads as separate caps.
    v, _ = surfaces()[i][2]
    points = np.unique(v[:, :2], axis=0)

    def support(path):
        hull = []
        for p in path:
            while len(hull) >= 2:
                dx, dy = hull[-1] - hull[-2]
                x, y = p - hull[-1]
                if dx * y - dy * x > 1e-6:
                    break
                hull.pop()
            hull.append(p)
        return hull[:-1]

    hull = support(points) + support(points[::-1])
    return _strip_at(min(v[:, 2]), max(v[:, 2]), hull)[:, [1, 2, 0]]


def sections():
    """Convex patches, in the unpitched engineering frame, indexed by mesh."""
    for index, side, stop in ((0, -1, 110.24), (1, 1, 113.36)):
        yield _drawn([(2.16, 7.76), (stop, 7.76)], side).reshape(-1, 3), index
        yield _drawn([(0.10, 7.66), (0.75, 7.96)], side).reshape(-1, 3), index + 2
        yield _drawn([(0.75, 7.96), (2.16, 7.90)], side).reshape(-1, 3), index + 2
    yield _drawn([(110.24, 7.76), (113.22, 9.21)], -1).reshape(-1, 3), 4
    inner = BASKET + CLEARANCE
    for b in _wedges([(-24.84, inner), (-24.84, SLEEVE), (MOUTH, SLEEVE), (MOUTH, inner)], 80):
        yield b + [0, CY, 0], 5
    yield _drawn([(113.36, 8.04), (LENGTH, 8.04)], 1).reshape(-1, 3), 6
    for b in _die_blocks():
        yield b + [0, CY, 0], 7
    for i in (8, 9, 10, 12, 13, 15):
        yield _cheek(i), i
    for i, (x, y), z, r in ((11, HINGE, 4.25, PIN), (14, KNUCKLE, 4.75, 1.76)):
        for s in (-1, 1):
            yield (
                _strip_at(z, z + 0.31, _circle(20) * (r + 0.25))[:, [1, 2, 0]] * [1, 1, s]
                + [x, y, 0],
                i,
            )
    for p in _segments(
        _spin(
            [
                (PLATE, PISTON),
                (PLATE + 1.23, PISTON),
                (PLATE + 1.9, 3.84),
                (PLATE + 3.6, 2.62),
                (-0.72, 2.62),
            ],
            48,
        )
    ):
        yield p + [0, CY, 0], 16


def blocks():
    for p, i in sections():
        yield place(p), i


# The pin on the moving handle travels along an arc. The disk swivels
# up to 34.04 degrees relative to the parent. Reserve a little margin.
SWIVEL = np.deg2rad(35.0)
REMOVE_AT = np.deg2rad(158.0)


def coordinates(angle, slide=0.0):
    """Physical hinge and slide positions for a nested URDF or MJCF in SI."""
    if not 0 <= angle <= TRAVEL or not 0 <= slide <= REMOVAL:
        raise ValueError("Press outside travel")
    if slide and angle < REMOVE_AT:
        raise ValueError("Open the press before withdrawing the basket")
    return {"lever": float(angle), "piston": float(angle - tilt(angle)), "basket": float(slide)}


class Piston(Joint):
    """Native guide parameter is proportional to lever travel, in radians."""

    def transform(self, q):
        if not -1e-9 <= q <= self.travel + 1e-9:
            raise ValueError("Joint outside range")
        angle = q * TRAVEL / self.travel
        r = rest()[0]
        m = np.eye(4)
        m[:3, :3] = r @ _rotation(tilt(angle)) @ r.T
        m[:3, 3] = place(pin(angle)) * 0.001 - m[:3, :3] @ self.pivot
        return m


def guided_joint(**kwargs):
    kind = Piston if kwargs["name"] == "piston" else Joint
    return kind(**kwargs)


@lru_cache
def linkage():
    frame = rest()[0]
    axis = frame[:, 2]
    return (
        Joint(
            "lever",
            axis,
            TRAVEL,
            place([_x(1, 38), 38, 7.76]) * 0.001,
            place([*HINGE, 0]) * 0.001,
            damping=0.002,
            resistance=0.004,
        ),
        Piston(
            "piston",
            -axis,
            SWIVEL,
            place([PLATE, CY, 0]) * 0.001,
            place([*KNUCKLE, 0]) * 0.001,
            damping=0.0,
            resistance=0.0,
        ),
        Joint(
            "basket",
            frame[:, 0],
            REMOVAL,
            place([LIP, CY, 15.13]) * 0.001,
            damping=0.26,
            resistance=0.09,
        ),
    )


def metadata(factor):
    info = {
        "shape": "Hinged press with tubular handles and a removable strainer",
        "materials": ["stainless steel"],
        "die": {
            "hole_count": sum(HOLES),
            "bore_mm": round(BORE * 2 * factor, 3),
            "inside_mm": round(INSIDE * 2 * factor, 3),
            "thickness_mm": round(DIE * factor, 3),
        },
    }
    if factor == 1:
        lever, piston, basket = linkage()
        info["mechanism"] = {
            "joint": lever.name,
            "paired_with": piston.name,
            "travel_rad": lever.travel,
            "basket_travel_mm": round(basket.travel * 1000, 2),
            "withdrawal_deg": round(np.rad2deg(REMOVE_AT)),
            "axis": list(lever.axis),
            "pivot_mm": [round(x * 1000, 3) for x in lever.pivot],
            "fidelity": "L2",
            "spring_return": False,
        }
    return info


def guide_fixture(fixture, root):
    """Map the native guide to the moving pivot, including point velocity.

    World serializes exact Fixture instances. Supply the kinematics on this
    fixture only. Step staging may pass an explicit trial coordinate.
    """
    rotation = root[:3, :3]
    shift = root[:3, 3]
    lever, guide, _ = linkage()
    pivot = rotation @ lever.pivot + shift

    def transform(self, q=None):
        local = guide.transform(self.q if q is None else q)
        r = rotation @ local[:3, :3] @ rotation.T
        return rotation @ local[:3, 3] + shift - r @ shift, r

    def jacobian(self, point):
        angle = self.q * TRAVEL / SWIVEL
        eps = 1e-6
        speed = (tilt(angle + eps) - tilt(angle - eps)) / (2 * eps)
        center = rotation @ place(pin(angle)) * 0.001 + shift
        return np.cross(-self.axis, center - pivot + speed * (point - center)) * (TRAVEL / SWIVEL)

    fixture.transform = MethodType(transform, fixture)
    fixture.jacobian = MethodType(jacobian, fixture)


def basket_guide(basket, opened):
    """Keep the strainer in until clear, and hold the lever while sliding."""
    from robophysics.functional import Latch

    def prepare(self, step):
        Latch._prepare(self, step)
        slide = step.joint(self.joint)
        # Change only the staged interval. Keep the initial catch engaged
        # for a simultaneous close and withdraw command at the seat.
        lever = step.joint(self.release.sensor)
        if slide.q > 1e-10 or (slide.limits[1] > 0 and (slide.effort > 0 or slide.v > 0)):
            lever.limits = np.array([min(lever.q, REMOVE_AT), lever.limits[1]])

    gate = Latch(basket, opened)
    gate._prepare = MethodType(prepare, gate)
    return gate


def _floor():
    """Inscribe horizontal strips between the 52 holes for the native fixture."""
    centers = place(_yz(FRONT, outlets() + [CY, 0]))[:, 1:]
    x, y, z = place([FRONT, CY, 0])
    steps = np.linspace(-INSIDE, INSIDE, 49)
    for a, b in zip(steps[:-1], steps[1:], strict=True):
        width = np.sqrt(max(0, INSIDE**2 - max(abs(a), abs(b)) ** 2))
        dz = np.maximum(centers[:, 1] - z - b, z + a - centers[:, 1]).clip(min=0)
        skip = np.sqrt(np.maximum(0, BORE**2 - dz**2))
        first = y - width
        for mid, r in sorted(zip(centers[:, 0], skip, strict=True)):
            if not r:
                continue
            if mid - r > first + 0.07:
                yield np.array([[x, first, z + a], [x + DIE, mid - r, z + b]])
            first = max(first, mid + r)
        if first + 0.07 < y + width:
            yield np.array([[x, first, z + a], [x + DIE, y + width, z + b]])


def _bands(x1, x2, inner, outer, n):
    """Inscribed boxes for an annulus. Work out from each cardinal axis.

    Bounding a whole arc overfills the narrow gap between piston and basket.
    Slice each octant on its shorter coordinate. Mirror at the diagonal and
    the two centre planes. The disk centre only needs two half planes.
    """
    center = place([0, CY, 0])
    if not inner:
        steps = np.linspace(-outer, outer, 2 * n + 1)
        for a, b in zip(steps[:-1], steps[1:], strict=True):
            h = np.sqrt(max(0, outer**2 - max(abs(a), abs(b)) ** 2))
            if h:
                yield center + [[x1, a, -h], [x2, b, h]]
        return
    for j in range(n):
        a, b = np.array([j, j + 1]) * (outer / (np.sqrt(2) * n))
        lo = np.sqrt(max(0, inner**2 - a * a))
        hi = np.sqrt(max(0, outer**2 - b * b))
        if hi <= lo:
            continue
        for y in (-1, 1):
            for z in (-1, 1):
                yield center + [[x1, y * a, z * lo], [x2, y * b, z * hi]]
                yield center + [[x1, y * lo, z * a], [x2, y * hi, z * b]]


def _pads():
    # Native fixtures use boxes. L1 and nested MJCF use convex hulls.
    for i in (0, 1, 2, 3, 4, 6, 8, 9, 10, 11, 12, 13, 14, 15):
        yield i, _mesh(i)[0]
    for i, section in [
        (5, (-24.86, MOUTH, BASKET + CLEARANCE, SLEEVE, 16)),
        (7, (FRONT, MOUTH, INSIDE, BASKET, 28)),
        (7, (MOUTH, LIP, INSIDE + 0.26, 15.28, 12)),
        (16, (PLATE, PLATE + 1.22, 0, PISTON, 18)),
        (16, (PLATE + 1.22, PLATE + 2.23, 0, 3.2, 6)),
        (16, (PLATE + 2.23, -0.72, 0, 2.62, 5)),
    ]:
        for part in _bands(*section):
            yield i, part
    for p in _floor():
        yield 7, p


@lru_cache
def press_rig():
    """Hold the lower tube while the lever, piston and basket move."""
    free = recipe().asset(KONCIS)
    parts = [
        replace(p, link=member)
        for p, (member, _, _) in zip(free.parts[1:], surfaces(), strict=True)
    ]
    pads = []
    total = {}
    for i, points in _pads():
        lo, hi = points.min(axis=0), points.max(axis=0)
        volume = float(np.prod(hi - lo))
        pads.append((i, (lo + hi) / 2, hi - lo, volume))
        total[i] = total.get(i, 0.0) + volume
    masses = []
    for _, _, (v, f) in surfaces():
        a, b, c = v[f].transpose(1, 0, 2)
        masses.append(float((np.cross(a, b) * c).sum() / 6))
    for j, (i, center, size, volume) in enumerate(pads):
        member = parts[i]
        mass_kg = 0.0 if member.link == "fixed" else free.parts[0].mass * masses[i] / sum(masses)
        parts.append(
            Part(
                f"contact_{j}",
                center * 0.001,
                size * 0.001,
                member.finish,
                member.link,
                mass=mass_kg * volume / total[i],
                visible=False,
            )
        )
    sites = tuple(replace(s, actions=("press",)) if "grasp" in s.actions else s for s in free.sites)
    return Asset(KONCIS, parts, linkage(), behavior="garlic_press", sites=sites)
