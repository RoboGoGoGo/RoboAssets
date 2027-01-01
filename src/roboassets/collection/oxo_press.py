"""OXO Good Grips 11107400 garlic press with a reversing cleaning comb.

Use millimetres, hinge at the origin and closed handles along -Y. Die coordinates
(u,v,z) measure distance along the pressing face, normal offset and pin axis.
The same coordinates rolled around the hinge describe the reverse cleaner.
"""

from dataclasses import replace
from functools import lru_cache
from itertools import pairwise

import numpy as np

from ..flatware import _curve
from ..model import Asset, Joint, Part
from .forms import _join, _strip
from .tong_forms import Pair, _closed, _punched, _round, rotate

OXO = "pbr_garlic_press"
MASS = 389
FACE = np.deg2rad(37.4)
BACK = np.deg2rad(104.45)
TRAVEL = 2 * np.pi - BACK + FACE
PITCH = 3.84
ACROSS = 3.72
FIRST = 13.5
HOLES = (6, 6, 6, 6, 6, 6, 4, 4)
BORE = 1.235
OUTER = -3.55
THICKNESS = 1.78
INSIDE = OUTER - THICKNESS
PLATE = INSIDE - 0.34
CLEAN = OUTER + 0.35
TOOTH = 3.61
CUP = 12.44
WALL = 13.72
CROWN = 36.62
ENTRY = 8.86
RED = "bc2026"
HOLD = 83.0
CHROME = "chrome"
RUBBER = "comfort_black"


def _orient(points, angle=FACE):
    return np.asarray(points) @ rotate(angle, 1).T


def _face(uv, v, angle=FACE):
    u, z = uv.T
    return _orient(np.column_stack((u, np.broadcast_to(v, u.shape), z)), angle)


def outlets():
    return np.array(
        [
            (FIRST + i * PITCH, (j - (n - 1) / 2) * ACROSS)
            for i, n in enumerate(HOLES)
            for j in range(n)
        ]
    )


def _square(half, r=0.31):
    # Four small radii, with long straight lands on all four sides.
    a = np.linspace(0, np.pi / 2, 5)
    p = np.column_stack((np.cos(a), np.sin(a))) * r + half - r
    return np.vstack(
        [p, np.column_stack((-p[:, 1], p[:, 0])), -p, np.column_stack((p[:, 1], -p[:, 0]))]
    )


def _d(lead, center, r, steps=48):
    a = np.linspace(-np.pi / 2, np.pi / 2, steps + 1)
    curve = np.column_stack((center + r * np.cos(a), r * np.sin(a)))
    return np.vstack(([lead, -r], curve, [lead, r]))


def _blank(profiles, angle=FACE):
    loops = [_face(_d(lead, c, r), v, angle) for v, lead, c, r in profiles]
    return _closed(*_strip(loops, ends=True))


def _edge(u):
    # Inset the grid corners where the chamber rounds towards the handle.
    return min(3 * ACROSS, np.sqrt(max(0, (CUP - 0.28) ** 2 - max(0, u - CROWN) ** 2)))


def _cell(i, j):
    # The two outer corners at the rounded end are solid.
    a = FIRST + (i - 0.5) * PITCH
    b = a + PITCH

    def z(x, col):
        return np.clip((col - 3) * ACROSS, -_edge(x), _edge(x))

    corners = np.array([(a, z(a, j)), (b, z(b, j)), (b, z(b, j + 1)), (a, z(a, j + 1))])
    # Five vertices straddling each corner, in the order of _square.
    corners = np.roll(corners, -2, axis=0)
    out = []
    for k, p in enumerate(corners):
        q = corners[(k + 1) % 4]
        out.extend(
            [
                p * 0.83 + corners[k - 1] * 0.17,
                p * 0.94 + corners[k - 1] * 0.06,
                p,
                p * 0.94 + q * 0.06,
                p * 0.83 + q * 0.17,
            ]
        )
    return np.array(out)


def _grid():
    # A single welded skin. Each sector surrounds one through opening.
    perimeter = {}
    panels = []
    for i, n in enumerate(HOLES):
        for j in range(6):
            edge = _cell(i, j)
            for p, q in zip(edge, np.roll(edge, -1, axis=0), strict=True):
                u, v = tuple(np.round(p, 6)), tuple(np.round(q, 6))
                if (v, u) in perimeter:
                    del perimeter[v, u]
                else:
                    perimeter[u, v] = p
            if n == 4 and j in (0, 5):
                for side, v in [(1, OUTER), (-1, INSIDE)]:
                    k = np.arange(len(edge))
                    f = np.column_stack((k, np.roll(k, -1), np.full(len(k), len(k))))
                    panels.append((_face(np.vstack((edge, edge.mean(0))), v), f[:, ::side]))
                continue
            center = np.array([FIRST + i * PITCH, (j - 2.5) * ACROSS])
            levels = [_face(edge, OUTER)]
            for v, r in (
                (OUTER, 0.23),
                (OUTER, 0.15),
                (OUTER - 0.09, 0.025),
                (OUTER - 0.18, 0),
                (INSIDE + 0.16, 0),
                (INSIDE + 0.05, 0.045),
                (INSIDE, 0.16),
                (INSIDE, 0.23),
            ):
                levels.append(_face(_square(BORE + r, 0.24 + r) + center, v))
            panels.append(_strip([*levels, _face(edge, INSIDE)]))

    pairs = dict(perimeter.keys())
    start = x = next(iter(pairs))
    border = []
    while pairs:
        y = pairs.pop(x)
        border.append(perimeter[x, y])
        x = y
    assert x == start
    return panels, np.array(border)


def _outline(p, center, lead, r):
    # Cast from inside the die to match the round nose, straight sides and heel.
    x = p - center
    lo = np.ones(len(p))
    hi = np.full_like(lo, 3.0)
    for _ in range(36):
        t = (lo + hi) * 0.5
        u, z = (center + x * t[:, None]).T
        inside = (u >= lead) & (z * z + np.maximum(u - CROWN, 0) ** 2 <= r * r)
        lo = np.where(inside, t, lo)
        hi = np.where(inside, hi, t)
    return center + lo[:, None] * x


def _die():
    panels, inner = _grid()
    # Register the outline against the edge of the pierced region.
    rings = [_face(inner, INSIDE)]
    for pos, lead, r in [
        (INSIDE, ENTRY + 0.17, CUP - 0.22),
        (INSIDE, ENTRY + 0.04, WALL - 0.32),
        (INSIDE + 0.13, ENTRY, WALL - 0.08),
        (INSIDE + 0.26, ENTRY, WALL),
        (OUTER - 0.37, ENTRY, WALL),
        (OUTER - 0.17, ENTRY + 0.06, WALL - 0.045),
        (OUTER - 0.04, ENTRY + 0.2, WALL - 0.19),
        (OUTER, ENTRY + 0.32, WALL - 0.36),
        (OUTER, ENTRY + 0.58, WALL - 0.75),
    ]:
        edge = _outline(inner, [25.0, 0], lead, r)
        rings.append(_face(edge, pos))
    panels.append(_strip([*rings, _face(inner, OUTER)]))
    return _closed(*_join(panels))


def _lip(u):
    return -_curve(
        u,
        [
            (ENTRY, 8.57),
            (12, 12.7),
            (22, 23.8),
            (27, 29.16),
            (33, 35.55),
            (36.5, 37.74),
            (40, 34.48),
            (45, 28.23),
            (50, 24.16),
        ],
    )


def _rim():
    # Roll the two side walls into a round nose. The rim slopes up from
    # the pivot, leaving the mouth completely open when the ram swings out.
    side = np.linspace(ENTRY, CROWN, 26)[:-1]
    path = [(u, 0.0, -1.0) for u in side]
    path.extend((CROWN, np.cos(a), np.sin(a)) for a in np.linspace(-np.pi / 2, np.pi / 2, 49))
    path.extend((u, 0.0, 1.0) for u in side[::-1])
    rims = []
    for base, dx, z in path:
        u = base + dx * CUP
        height = _lip(u)
        rows = [
            (CUP + 0.19, INSIDE + 0.07),
            (CUP + 0.044, INSIDE - 0.14),
            (CUP, INSIDE - 0.41),
            (CUP, height + 0.45),
            (CUP + 0.05, height + 0.17),
            (CUP + 0.20, height + 0.043),
            (CUP + 0.41, height),
            (WALL - 0.4, height),
            (WALL - 0.18, height + 0.06),
            (WALL - 0.05, height + 0.2),
            (WALL, height + 0.4),
            (WALL, INSIDE - 0.12),
            (WALL - 0.14, INSIDE + 0.07),
        ]
        rims.append(_orient([(base + dx * r, v, z * r) for r, v in rows]))
    return _closed(*_strip(rims, ends=True))


def _ram():
    return _blank(
        [
            (PLATE, 10.17, 36.0, 11.28),
            (PLATE, 9.91, 36.0, 11.59),
            (PLATE - 0.058, 9.78, 36.0, 11.77),
            (PLATE - 0.26, 9.65, 36.0, 11.93),
            (PLATE - 0.55, 9.6, 36.0, 11.98),
            (PLATE - 1.61, 9.6, 36.0, 11.98),
            (PLATE - 1.84, 9.68, 36.0, 11.87),
            (PLATE - 1.93, 9.85, 35.92, 11.72),
            (PLATE - 1.96, 10.08, 35.9, 11.52),
        ]
    )


def _anvil():
    return _blank(
        [
            (-7.46, 9.96, 35.81, 11.35),
            (-7.91, 10.0, 35.83, 11.34),
            (-8.65, 10.1, 35.34, 11.31),
            (-11, 10.21, 33.05, 11.23),
            (-14, 10.58, 29.77, 10.91),
            (-17, 10.91, 26.8, 10.73),
            (-20, 11.22, 24.21, 10.63),
            (-24.17, 11.84, 21.64, 10.17),
            (-28.63, 12.14, 20.44, 9.4),
            (-32.26, 13.1, 19.17, 7.1),
            (-34.4, 14, 18, 5.3),
        ]
    )


def _pad():
    return _blank(
        [
            (CLEAN, 11.31, 38.12, 11.29),
            (CLEAN, 11.17, 38.3, 11.43),
            (CLEAN + 0.08, 11.03, 38.34, 11.62),
            (CLEAN + 0.33, 10.97, 38.36, 11.78),
            (CLEAN + 0.70, 10.93, 38.39, 11.92),
            (CLEAN + 1.52, 10.93, 38.39, 11.94),
            (CLEAN + 1.64, 10.98, 38.35, 11.76),
        ],
        BACK,
    )


def _bend(u, v):
    # Centre a tooth on the radial middle of its hole throughout reversal.
    return np.sqrt(u * u + (OUTER - 0.5 * THICKNESS) ** 2 - v * v)


def _comb():
    teeth = []
    for u, z in outlets():
        stack = []
        for depth, radius in [
            (-0.03, 0.912),
            (0.04, 0.87),
            (0.19, 0.81),
            (0.4, 0.79),
            (1.72, 0.75),
            (TOOTH - 0.36, 0.68),
            (TOOTH - 0.16, 0.65),
            (TOOTH - 0.05, 0.57),
            (TOOTH, 0.44),
        ]:
            v = CLEAN - depth
            uv = _square(radius, 0.19) + [_bend(u, v), z]
            stack.append(_face(uv, v, BACK))
        teeth.append(_closed(*_strip(stack, ends=True)))
    return _join(teeth)


def _carrier():
    return _blank(
        [
            (-1.64, 11.35, 38.85, 11.63),
            (-1.61, 11.18, 38.91, 11.8),
            (-1.54, 11.07, 39.15, 11.93),
            (-1.28, 10.98, 40.02, 12.04),
            (-0.15, 10.92, 41.45, 12.08),
            (1.05, 10.96, 43.72, 11.95),
            (3.22, 11.07, 45.81, 11.78),
            (5.06, 11.3, 45.82, 11.57),
            (6.5, 12.05, 45.08, 11.36),
            (7.97, 17.12, 44.75, 11.21),
            (9.2, 22.87, 44.55, 10.76),
            (10.51, 27.63, 44.14, 10.31),
            (12.75, 33.26, 44.0, 10.15),
            (13.83, 37.61, 43.4, 9.9),
            (14.24, 40.55, 42.65, 9.1),
        ],
        BACK,
    )


def _ear(fixed):
    # Two outer knuckles on the press, a central one on the reverse arm.
    if fixed:
        contour = [
            (9.17, -5.19),
            (9.53, -4.94),
            (9.76, -4.56),
            (9.83, -4.02),
            (9.59, -3.71),
            (8.31, -3.02),
            (7.31, -2.23),
            (6.28, -1.32),
            (5.54, 0.02),
        ]
        arc = np.linspace(5, 265, 49)
        r = 5.36
    else:
        contour = [
            (0.81, -6.66),
            (3.41, -11.89),
            (5.42, -12.91),
            (6.54, -12.50),
            (7.84, -11.36),
            (8.21, -9.77),
            (8.29, -8.04),
            (7.42, -6.44),
            (5.89, -4.93),
            (4.72, -3.33),
            (4.33, -2.65),
        ]
        arc = np.linspace(-23, 241, 49)
        r = 5.06
    rim = r * np.column_stack((np.cos(np.deg2rad(arc)), np.sin(np.deg2rad(arc))))
    # Subdivide the long tangents so the bore remains round.
    sketch = np.vstack((contour, rim, contour[0]))
    outer = np.vstack(
        [
            np.linspace(a, b, max(1, int(np.ceil(np.linalg.norm(b - a) / 0.85))), endpoint=False)
            for a, b in pairwise(sketch)
        ]
    )
    bore = 2.62 * outer / np.linalg.norm(outer, axis=1, keepdims=True)
    return outer, bore


def _eye(fixed, z, width):
    outer, bore = _ear(fixed)
    p, f = _punched(outer, bore, z, width)
    return _orient(p), f


def _heel():
    # Cross brace in the narrow angular gap between the two hinge stops.
    side = np.array(
        [
            (5.35, -3.33),
            (6.75, -4.44),
            (8.74, -5.29),
            (9.31, -5.29),
            (9.31, -3.63),
            (7.96, -3.34),
            (6.02, -2.87),
            (5.45, -2.89),
            (5.29, -3.09),
        ]
    )
    sections = []
    for z, f in [(-8.12, 0.96), (-8.1, 1.0), (-7.96, 1.0), (7.96, 1.0), (8.1, 1.0), (8.12, 0.96)]:
        sections.append(
            _orient(
                np.column_stack((side * f + (1 - f) * side.mean(axis=0), np.full(len(side), z)))
            )
        )
    return _closed(*_strip(sections, ends=True))


def _pin():
    profile = [
        (8.5, 2.46),
        (13.55, 2.46),
        (13.67, 2.49),
        (13.70, 2.59),
        (13.70, 2.94),
        (13.74, 3.09),
        (13.81, 3.12),
        (13.90, 3.08),
        (14.05, 2.88),
        (14.16, 2.33),
        (14.22, 1.96),
    ]
    p, f = _round([(-x, r) for x, r in profile[::-1]] + profile)
    return p, f


# Distance below the pin, inner and outer X, half thickness at the seam.
GRIPS = {
    -1: [
        (61.2, 0.34, -18.84, 10.85),
        (62.2, 0.54, -19.72, 11.42),
        (69, 0.61, -20.22, 11.68),
        (78, 0.66, -20.95, 12.12),
        (92, 0.73, -21.57, 12.57),
        (108, 0.89, -21.84, 12.82),
        (123, 1.06, -21.27, 12.73),
        (135, 1.08, -19.84, 12.4),
        (144, 0.88, -18.15, 11.77),
        (152, 0.66, -15.92, 10.87),
        (162, 0.33, -12.97, 9.81),
        (168, 0.21, -11.19, 8.25),
        (169.7, 0.16, -10.59, 7.14),
        (170.12, 0.08, -10.31, 6.43),
        (171.25, -1.03, -9.13, 4.9),
        (172.18, -2.69, -7.25, 2.49),
        (172.36, -4.02, -5.9, 1.25),
    ],
    1: [
        (62.4, 2.9, 21.67, 10.9),
        (63.4, 2.62, 22.46, 11.35),
        (70, 2.64, 22.85, 11.74),
        (79, 2.67, 23.54, 12.04),
        (93, 2.84, 24.65, 12.45),
        (108, 2.94, 25.42, 12.76),
        (118, 2.91, 25.71, 12.87),
        (127, 2.68, 25.63, 12.73),
        (140, 2.44, 24.47, 12.42),
        (149, 2.36, 22.58, 11.73),
        (158, 2.54, 20.36, 10.77),
        (165, 2.66, 17.68, 9.42),
        (169, 2.83, 16.12, 8.25),
        (170.4, 3.36, 15.21, 6.67),
        (171.4, 4.69, 14.09, 5.11),
        (172.25, 6.48, 12.23, 3.11),
        (172.49, 8.15, 10.44, 1.47),
    ],
}
NECKS = {
    -1: [
        (41.0, -1.81, -11.17, 9.64),
        (44.0, -0.29, -12.54, 10.67),
        (48.0, 0.47, -14.52, 11.13),
        (53.0, 0.68, -16.58, 11.44),
        (58.0, 0.49, -18.02, 11.45),
        (61.94, 0.21, -18.56, 10.99),
    ],
    1: [
        (39.12, 30.42, 32.76, 6.4),
        (42.0, 25.94, 29.84, 9.33),
        (44.0, 22.46, 28.27, 10.84),
        (46.0, 17.61, 26.72, 11.47),
        (48.0, 11.35, 25.44, 11.88),
        (50.0, 7.46, 24.32, 11.89),
        (53.0, 5.23, 22.91, 11.83),
        (59.0, 3.53, 22.52, 11.48),
        (63.24, 2.82, 21.62, 10.96),
    ],
}


def _rings(stations, steps=None, sides=56):
    curve = np.asarray(stations)
    if steps is None:
        steps = curve[:, 0]
    inside, outside, half = [_curve(np.asarray(steps), curve[:, (0, i)]) for i in (1, 2, 3)]
    a = np.arange(sides) * 2 * np.pi / sides

    def profile(s):
        return np.sign(s) * np.abs(s) ** 0.862

    x, z = profile(np.cos(a)), profile(np.sin(a))
    return np.array(
        [
            np.column_stack(((lo + hi) / 2 + abs(hi - lo) * x / 2, np.full(sides, -d), r * z))
            for d, lo, hi, r in zip(steps, inside, outside, half, strict=True)
        ]
    )


def _soft(stations):
    steps = np.unique(
        np.r_[np.linspace(stations[0][0], stations[-1][0], 54), np.array(stations)[:, 0]]
    )
    return _closed(*_strip(_rings(stations, steps), ends=True))


@lru_cache
def surfaces():
    return (
        ("lever", RUBBER, _soft(GRIPS[-1])),
        ("fixed", RUBBER, _soft(GRIPS[1])),
        ("lever", CHROME, _soft(NECKS[-1])),
        ("fixed", CHROME, _soft(NECKS[1])),
        ("fixed", CHROME, _die()),
        ("fixed", CHROME, _rim()),
        ("lever", "steel", _ram()),
        ("lever", CHROME, _anvil()),
        ("lever", CHROME, _carrier()),
        ("lever", RED, _pad()),
        ("lever", RED, _comb()),
        ("fixed", CHROME, _eye(True, -10.35, 6.7)),
        ("fixed", CHROME, _eye(True, 10.35, 6.7)),
        ("lever", CHROME, _eye(False, 0.0, 13.78)),
        ("fixed", "steel", _pin()),
        ("fixed", CHROME, _heel()),
    )


@lru_cache
def rest():
    # Set the three-point rest on the two grip bellies and the low edge
    # of the head. The crown can stand slightly proud of the pin here.
    support = [surfaces()[i][2][0] for i in (0, 1)]
    support.append(np.vstack([surfaces()[i][2][0] for i in (5, 14)]))
    up = np.array([0.0, 0.012, 1.0])
    for _ in range(12):
        a, b, c = [v[np.argmin(v @ up)] for v in support]
        d = np.cross(b - a, c - a)
        up = d / np.linalg.norm(d)
    y = np.cross(up, [1, 0, 0])
    y /= np.linalg.norm(y)
    frame = np.stack([np.cross(y, up), y, up])
    points = np.vstack([m[2][0] for m in surfaces()]) @ frame.T
    shift = (points.max(axis=0) + points.min(axis=0)) * 0.5
    shift[2] = points[:, 2].min()
    return frame, shift


def place(points):
    frame, shift = rest()
    return np.asarray(points) @ frame.T - shift


@lru_cache
def _mesh(i):
    v, f = surfaces()[i][2]
    return place(v), f


def grip(side):
    # The hinge does not lie on the tool's centreline. After it settles,
    # cast a horizontal line through the two slightly rolled grip meshes.
    frame, shift = rest()
    y, z = place([0.0, -HOLD, 0.0])[1:]
    points, faces = _mesh(0 if side < 0 else 1)
    a, b, c = points[faces].transpose(1, 0, 2)
    u, v = b - a, c - a
    det = u[:, 1] * v[:, 2] - u[:, 2] * v[:, 1]
    keep = np.abs(det) > 1e-10
    a, u, v, det = [x[keep] for x in (a, u, v, det)]
    h, k = y - a[:, 1], z - a[:, 2]
    alpha = (h * v[:, 2] - k * v[:, 1]) / det
    beta = (u[:, 1] * k - u[:, 2] * h) / det
    hits = (alpha >= -1e-9) & (beta >= -1e-9) & (alpha + beta <= 1 + 1e-9)
    x = a[:, 0] + alpha * u[:, 0] + beta * v[:, 0]
    return (np.array([side * max(side * x[hits]), y, z]) + shift) @ frame


@lru_cache
def recipe():
    return Pair(
        MASS,
        [m[1] for m in surfaces()],
        _mesh,
        place,
        [
            (0, "left_side", "grasp", grip(-1)),
            (1, "right_side", "grasp", grip(1)),
            (0, "arm", "press", grip(-1)),
            (6, "plate", "press", _orient([26.0, PLATE, 0])),
            (9, "cleaner", "clean", _orient([46.0, CLEAN, 0], BACK)),
            (4, "outlet", "press", _orient([11.76, OUTER, 0])),
        ],
    )


def _patch(p, lo, hi, angle=FACE):
    return np.vstack([_face(p, lo, angle), _face(p, hi, angle)])


def _web():
    # Strips between rows and columns terminate at the square openings.
    # The half-round end is divided into trapezoids inside the side wall.
    def width(x):
        return np.sqrt(CUP**2 - max(0, x - CROWN) ** 2)

    def strip(a, b, i, j):
        u = min(width(a), i) if i > 0 else max(-width(a), i)
        v = min(width(a), j) if j > 0 else max(-width(a), j)
        w = min(width(b), j) if j > 0 else max(-width(b), j)
        x = min(width(b), i) if i > 0 else max(-width(b), i)
        return _patch(np.array([(a, u), (a, v), (b, w), (b, x)]), INSIDE, OUTER)

    prev = ENTRY
    for k, n in enumerate(HOLES):
        mid = FIRST + k * PITCH
        a, b = mid - BORE, mid + BORE
        yield strip(prev, a, -CUP, CUP)
        edge = -CUP
        for j in range(n):
            center = (j - (n - 1) * 0.5) * ACROSS
            yield strip(a, b, edge, center - BORE)
            edge = center + BORE
        yield strip(a, b, edge, CUP)
        prev = b
    for a, b in pairwise(np.linspace(prev, CROWN + CUP - 0.04, 10)):
        yield strip(a, b, -CUP, CUP)


def _rim_sections():
    # Sweep along the two sides and around the round nose. Keep a small
    # clearance between the bowed wall and the narrower moving ram.
    a = np.linspace(ENTRY, CROWN, 15)
    for u0, u1 in pairwise(a):
        v0, v1 = _lip(np.array([u0, u1])) + 0.40
        face = [(u0, INSIDE), (u1, INSIDE), (u1, v1), (u0, v0)]
        for sign in (-1, 1):
            yield _orient([(u, v, sign * z) for z in (CUP, WALL) for u, v in face])
    for f, g in pairwise(np.linspace(-np.pi / 2, np.pi / 2, 27)):
        x = np.array(
            [
                [CROWN + r * np.cos(phi), r * np.sin(phi)]
                for r, phi in [(CUP, f), (WALL, f), (WALL, g), (CUP, g)]
            ]
        )
        yield _patch(x, max(_lip(x[:, 0])) + 0.40, INSIDE)


def _pin_sections():
    # Cover the turning bearing and slightly domed heads.
    a = np.linspace(0, 2 * np.pi, 32, endpoint=False)
    yield np.array([(2.46 * np.cos(t), 2.46 * np.sin(t), z) for z in (-13.7, 13.7) for t in a])
    for s in (-1, 1):
        yield np.array(
            [
                (r * np.cos(t), r * np.sin(t), z * s)
                for z, r in [(13.7, 3.04), (14.22, 1.96)]
                for t in a
            ]
        )


def _outline_xy(p):
    # Monotone chain for thin castings and tapered shafts.
    xy = np.unique(p[:, :2].round(6), axis=0)

    def walk(pts):
        h = []
        for a in pts:
            while len(h) > 1:
                u, v = h[-1] - h[-2]
                dx, dy = a - h[-1]
                if u * dy > v * dx + 1e-4:
                    break
                h.pop()
            h.append(a)
        return h[:-1]

    return np.array(walk(xy) + walk(xy[::-1]))


def _eye_section(i):
    p = surfaces()[i][2][0]
    outline = _outline_xy(p)
    return np.array([(*x, z) for z in (p[:, 2].min(), p[:, 2].max()) for x in outline])


def sections():
    """Convex external contact patches in the unpitched engineering frame."""
    for i, profile in enumerate((GRIPS[-1], GRIPS[1], NECKS[-1], NECKS[1])):
        nodes = [p[0] for p in profile]
        if i < 2:
            # Include the precise lowest ring for stable contact at rest.
            j = np.argmin(_mesh(i)[0][:, 2])
            nodes.append(-surfaces()[i][2][0][j, 1])
        rings = _rings(profile, np.unique(nodes), 32)
        for a, b in pairwise(rings):
            yield np.vstack([a, b]), i
    for p in _web():
        yield p, 4
    for p in _rim_sections():
        yield p, 5
    yield _patch(_d(9.82, 36.0, 11.94, 28), PLATE - 1.97, PLATE), 6
    # Neck down from the back of the ram towards the centre of the handle.
    for (a, end1), (b, end2) in pairwise(
        [(-7.64, 47.04), (-13.0, 41.08), (-21.0, 34.26), (-28.0, 30.1)]
    ):
        yield (
            np.vstack(
                [_face(_d(13.9, end - 10.0, 10.0, 18), v) for v, end in ((a, end1), (b, end2))]
            ),
            7,
        )
    yield _patch(_d(11.0, 38.45, 11.83, 22), CLEAN + 1.64, 4.0, BACK), 8
    yield _patch(_d(11.2, 38.36, 11.66, 22), CLEAN, CLEAN + 1.64, BACK), 9
    for u, z in outlets():
        levels = []
        for v, r in [(CLEAN, 0.84), (CLEAN - 1.8, 0.74), (CLEAN - TOOTH, 0.65)]:
            xy = np.array([[-r, -r], [r, -r], [r, r], [-r, r]]) + [_bend(u, v), z]
            levels.append(_face(xy, v, BACK))
        for a, b in pairwise(levels):
            yield np.vstack([a, b]), 10
    for i, z, width in [(11, -10.35, 6.7), (12, 10.35, 6.7), (13, 0.0, 13.78)]:
        outer, bore = _ear(i != 13)
        for j in range(len(outer)):
            section = [outer[j - 1], outer[j], bore[j], bore[j - 1]]
            yield (
                _orient([(*p, depth) for depth in (z - width / 2, z + width / 2) for p in section]),
                i,
            )
    yield _eye_section(15), 15
    for p in _pin_sections():
        yield p, 14


def blocks():
    for p, i in sections():
        yield place(p), i


@lru_cache
def linkage():
    return Joint(
        "lever",
        -rest()[0][:, 2],
        TRAVEL,
        place(grip(-1)) * 0.001,
        place([0, 0, 0]) * 0.001,
        damping=0.0032,
        resistance=0.012,
    )


def _bands(points, member, pitch, inset=0.12, outline=None):
    """Inscribed boxes in an XY outline. Slice at both ends of each
    interval so a box corner can't cut across the opposing jaw.
    """
    a = _outline_xy(points) if outline is None else outline
    b = np.roll(a, -1, axis=0)
    along = b[:, 1] - a[:, 1]
    other = b[:, 0] - a[:, 0]
    bottom, top = points[:, 2].min() + inset, points[:, 2].max() - inset
    lo = a[:, 1].min()
    hi = a[:, 1].max()
    edges = np.linspace(lo + 0.03, hi - 0.03, max(4, 1 + int(np.ceil((hi - lo) / pitch))))
    ok = abs(along) > 1e-9
    t = (edges[:, None] - a[ok, 1]) / along[ok]
    hits = np.where((t >= 0) & (t <= 1), a[ok, 0] + t * other[ok], np.nan)
    lower = np.nanmin(hits, axis=1)
    upper = np.nanmax(hits, axis=1)
    for i, (y0, y1) in enumerate(pairwise(edges)):
        x0 = max(lower[i : i + 2])
        x1 = min(upper[i : i + 2])
        if x1 > x0 + 0.07:
            yield member, np.array([(x0, y0, bottom), (x1, y1, top)])


def _cup_boxes():
    # A continuous row on each flat cheek. On the round end the width
    # available to the ram decreases smoothly towards both cheeks.
    for sign in (-1, 1):
        side = np.array(
            [
                (ENTRY, INSIDE),
                (CROWN, INSIDE),
                (CROWN, _lip(CROWN) + 0.5),
                (ENTRY, _lip(ENTRY) + 0.5),
            ]
        )
        points = np.vstack([np.c_[side, np.full(len(side), sign * z)] for z in (CUP, WALL)])
        yield from _bands(place(_orient(points)), 5, 1.65, 0.24)
    for z0, z1 in pairwise([0.0, 3.6, 6.5, 8.6, 10.0, 11.16, 11.92, 12.49]):
        u = CROWN + np.sqrt(CUP**2 - z0**2) + 0.68
        lo = float(_lip(u)) + 0.4
        for v in np.arange(lo + 0.46, INSIDE, 0.96):
            for sign in (-1, 1):
                center = place(_orient([u, v, sign * (z0 + z1) / 2]))
                half = np.array([0.505, 0.505, (z1 - z0) / 2])
                yield 5, np.stack((center - half, center + half))


def _fixture_boxes():
    # Keep the sloping web, flat ram and comb separate. These are small
    # native fixtures. MJCF and the hand-held body use the convex patches.
    for points, i in blocks():
        if i < 3:
            yield i, points
            continue
        if i != 4:
            continue
        original = (points + rest()[1]) @ rest()[0] @ rotate(FACE, 1)
        low = original.min(0)
        high = original.max(0)
        n = max(1, int(np.ceil((high[0] - low[0]) / 0.94)))
        size = (high[0] - low[0]) / n
        for j in range(n):
            center = place(
                _orient((low[0] + (j + 0.5) * size, (low[1] + high[1]) / 2, (low[2] + high[2]) / 2))
            )
            h = max(0.045, min(0.84 * size, 0.83))
            half = np.array([h, h, max(0.09, high[2] - low[2] - 0.23)]) * 0.5
            yield i, np.stack((center - half, center + half))
    for a, b in pairwise(_rings(NECKS[1])):
        yield from _bands(place(np.vstack([a, b[::-1]])), 3, 1.5, 0.15)

    yield from _cup_boxes()
    for i, angle, v, lead, c, r, h in [
        (6, FACE, PLATE - 0.89, 9.9, 36.0, 11.92, 1.78),
        (9, BACK, CLEAN + 0.8, 11.2, 38.34, 11.7, 1.6),
    ]:
        for u in np.arange(lead + 0.55, c + r - 0.55, 0.94):
            span = np.sqrt(r * r - max(0, u - c + 0.62) ** 2)
            center = place(_orient([u, v, 0], angle))
            half = np.array([h * 0.318, h * 0.318, span - 0.17])
            yield i, np.stack((center - half, center + half))
    for u, z in outlets():
        for depth in (0.5, 1.4, 2.3, 3.14):
            v = CLEAN - depth
            center = place(_orient([_bend(u, v), v, z], BACK))
            half = np.array([0.46, 0.46, 0.62])
            yield 10, np.stack((center - half, center + half))

    # Fitted pads for the back of the ram and the metal carrier behind
    # the red comb. The hinge pin is covered by the knuckles in between caps.
    for i in (7, 8):
        points = surfaces()[i][2][0]
        yield from _bands(place(points[abs(points[:, 2]) >= 8.4]), i, 1.18, 1.04)
    for i, z, width in [(11, -10.35, 6.7), (12, 10.35, 6.7), (13, 0, 13.78)]:
        contour, _ = _ear(i != 13)
        p = _orient([(*point, d) for d in (z - width / 2, z + width / 2) for point in contour])
        yield from _bands(place(p), i, 0.57, 0.27, outline=place(p[: len(contour)])[:, :2])
    for p in list(_pin_sections())[1:]:
        yield 14, place(p)
    yield from _bands(place(_eye_section(15)), 15, 0.4)


@lru_cache
def press_rig():
    """Hold the lower grip. The upper grip drives the press and reverse cleaner."""
    free = recipe().asset(OXO)
    parts = [replace(p, link=f[0]) for p, f in zip(free.parts[1:], surfaces(), strict=True)]
    weights = []
    for _, coat, (v, f) in surfaces():
        a, b, c = v[f].transpose(1, 0, 2)
        weights.append((np.cross(a, b) * c).sum() / 6 * (1.15 if coat in (RED, RUBBER) else 6.6))
    sections = []
    volumes = {}
    for i, p in _fixture_boxes():
        lo, hi = p.min(0), p.max(0)
        volume = np.prod(hi - lo)
        volumes[i] = volumes.get(i, 0) + volume
        sections.append((i, (lo + hi) / 2, hi - lo, volume))
    for n, (i, c, size, volume) in enumerate(sections):
        member = parts[i]
        mass = 0 if member.link == "fixed" else MASS * 0.001 * weights[i] / sum(weights)
        parts.append(
            Part(
                f"contact_{n}",
                c * 0.001,
                size * 0.001,
                member.finish,
                member.link,
                mass=mass * volume / volumes[i],
                friction=0.88 if i < 2 else 0.4,
                visible=False,
            )
        )
    sites = tuple(
        replace(site, actions=("press",)) if "grasp" in site.actions else site
        for site in free.sites
    )
    return Asset(OXO, parts, (linkage(),), sites=sites)


def metadata(factor):
    info = {
        "materials": ["die-cast zinc", "non-slip elastomer", "polymer cleaner"],
        "shape": "Reversible press with a D-shaped chamber and square cleaning teeth",
        "die": {
            "hole_count": sum(HOLES),
            "square_mm": round(2 * BORE * factor, 3),
            "inside_mm": round(2 * CUP * factor, 3),
            "thickness_mm": round(THICKNESS * factor, 3),
            "cleaner_teeth": sum(HOLES),
        },
    }
    if factor == 1:
        drive = linkage()
        info["mechanism"] = {
            "joint": drive.name,
            "travel_rad": drive.travel,
            "axis": list(drive.axis),
            "pivot_mm": [round(x * 1000, 3) for x in drive.pivot],
            "fidelity": "L2",
            "spring_return": False,
        }
    return info
