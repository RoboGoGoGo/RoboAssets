"""OXO Good Grips 21081 Y peeler. Local dimensions in millimetres from the heel."""

from dataclasses import replace
from functools import lru_cache

import numpy as np

from ..construction import Block, Design, Stock
from ..flatware import _curve
from ..model import Asset, Joint, Part, Site
from . import soft_grip
from .forms import _strip, _turn, _walls
from .parts import Model
from .peeler import _tiles, _wall

OXO = "oxo_y_peeler"
ROOT = np.array([3.58, 63.5, -12.5])
# Register the farthest pitched edge at the nominal 127 mm end plane.
PIVOT = np.array([0, 120.03958336, -5.88])
EYE = np.array([35.67, 117.52, -5.52])
ANGLE = np.deg2rad(25.0)
# Start at one stop, half the travel either side of level.
PITCH = ANGLE / 2
EDGE = 2.49
LIP = 7.22
OPEN = 24.18
MASS = 64

# The molded yoke turns up at both ends. Outside a flat central band,
# successive sections follow the flaring shoulders and narrow toward the pivot.
# Each row gives x, y, center height, half-width, half-height and normal angle.
YOKE = [
    (0, 93.72, 0, 5.02, 11.28, 0),
    (8, 93.83, -0.08, 5.06, 10.99, 2.4),
    (14, 94.26, -0.27, 5.4, 10.48, 6.65),
    (19, 95.33, -0.75, 5.44, 9.79, 17.86),
    (23.45, 97.44, -1.62, 4.82, 9.23, 33.81),
    (26.55, 100.07, -2.74, 4.43, 8.58, 49.51),
    (28.77, 103.61, -4.38, 3.84, 7.51, 64.4),
    (30.19, 107.16, -5.17, 3.54, 6.89, 76.48),
    (30.85, 110.8, -5.76, 3.42, 6.23, 87.25),
    (30.94, 114.15, -5.88, 3.36, 5.72, 90),
]


def _power(t, q):
    return np.sign(t) * np.abs(t) ** q


def _arch(coarse):
    a = np.array(YOKE)
    if not coarse:
        u = np.linspace(0, len(a) - 1, 7 * (len(a) - 1) + 1)
        a = np.column_stack([_curve(u, np.c_[np.arange(len(a)), v]) for v in a.T])
    x, y, z, w, h, r = np.vstack([a[:0:-1] * [-1, 1, 1, 1, 1, -1], a]).T[:, :, None]
    t = np.arange(12 if coarse else 48) * 2 * np.pi / (12 if coarse else 48)
    across = w * _power(np.cos(t), 0.62)
    return np.stack(
        (
            x - across * np.sin(np.deg2rad(r)),
            y + across * np.cos(np.deg2rad(r)),
            z + h * _power(np.sin(t), 0.62),
        ),
        axis=-1,
    )


def _bearing(coarse):
    """Outer cheeks and a blind circular seat for each end of the spindle."""
    t = np.arange(16 if coarse else 52) * 2 * np.pi / (16 if coarse else 52)
    # Axis runs from the floor of the blind hole out to the inboard face and
    # returns along a crowned outer molding. Cross-sections are in the YZ plane.
    rings = []
    for x, r, d in [
        (31.87, 1.59, 1),
        (27.83, 1.59, 1),
        (27.52, 1.9, 1),
        (27.52, 5.64, 1.15),
        (27.61, 6.22, 1.19),
        (27.92, 6.38, 1.21),
        (28.55, 6.36, 1.22),
        (29.85, 6.11, 1.29),
        (31.04, 5.78, 1.38),
        (32.77, 4.97, 1.52),
        (33.94, 3.54, 1.78),
        (34.36, 2.15, 1.98),
        (34.42, 0.88, 2.1),
    ]:
        y = r * np.cos(t)
        rings.append(
            np.column_stack(
                (np.full_like(y, x), np.where(y < 0, y * d, y), r * np.sin(t) * min(1, 5.95 / r))
            )
        )
    return np.array(rings) + PIVOT


def _right_cheek(points):
    # The eyer replaces most of the outside cap behind this blind bore.
    points = points.copy()
    points[..., 0] -= 0.82 * np.maximum(0, points[..., 0] - 31.87)
    return points


def _eyer(coarse):
    """Tapered cupped potato eyer, with a rounded back and thin scooping rim."""
    # Turn the axis from Y to Z.
    rings = _turn(
        [
            (-5.27, 1.67),
            (-4.89, 3.27),
            (-4.11, 4.13),
            (-2.80, 5.09),
            (-1.12, 5.91),
            (0.12, 5.85),
            (1.52, 5.52),
            (2.95, 5.26),
            (3.54, 5.11),
            (3.63, 4.99),
            (3.61, 4.74),
            (3.44, 4.59),
            (2.51, 4.48),
            (0.36, 4.05),
            (-0.73, 3.7),
            (-1.51, 3.13),
            (-2.04, 2.14),
            (-2.19, 0.78),
        ],
        16 if coarse else 56,
    )
    rings[..., 0] = np.maximum(rings[..., 0], 0.661 * rings[..., 0])
    return rings[..., [0, 2, 1]] * [1, -1.167, 1] + EYE


def _pin(coarse):
    rings = _turn(
        [
            (25.77, 1.14),
            (25.85, 1.39),
            (26.72, 1.4),
            (26.83, 1.62),
            (26.91, 1.83),
            (27.2, 1.83),
            (27.3, 1.38),
            (31.43, 1.38),
            (31.51, 1.23),
        ],
        12 if coarse else 48,
    )
    return rings[..., [1, 0, 2]] * [1, -1, 1] + PIVOT


def at_rest(points):
    c, s = np.cos(PITCH), np.sin(PITCH)
    return np.asarray(points) @ np.array([[1, 0, 0], [0, c, s], [0, -s, c]]) + PIVOT


def _opposite(tile):
    normal = np.array([0, np.cos(PITCH), np.sin(PITCH)])
    return tile - 2 * ((tile - PIVOT) @ normal)[..., None] * normal


def _blade(coarse):
    """Folded end bridges, rounded slot corners and two ground edges."""
    n = 3 if coarse else 11
    radius = 2.01

    def section(x, y, dr):
        crown = -2.95 + 8.36 * (1 - np.sqrt(1 - (0.89 * y / LIP) ** 2))
        u = np.clip((abs(x) - 23.76) / 3.07, 0, 1)
        z = crown + (-0.30 + 0.05 * (y / LIP) ** 2 - crown) * u * u * (3 - 2 * u)
        return at_rest([[x, y, z], [x, y, z + 0.12 + 0.52 * min(1.0, dr / 0.91)]])

    def strip(x, a):
        w = LIP - 1.37 * (1 - np.sqrt(max(0, 1 - (max(0, abs(x) - 25.46) / 1.37) ** 2)))
        dist = max(0, abs(x) - OPEN)
        return [
            section(x, y, np.hypot(y - a, dist))
            for y in np.r_[a, a + 0.92, np.linspace(a + 1.32, w, n)]
        ]

    def end(x):
        a = EDGE - radius
        return [
            section(x, y, abs(x) - OPEN) for y in np.linspace(0, a, 2 if coarse else 4)
        ] + strip(x, a)[1:]

    corner = [
        strip(OPEN - radius * (1 - np.cos(t)), EDGE - radius + radius * np.sin(t))
        for t in np.linspace(0, np.pi / 2, n + 1)
    ]
    middle = [np.array(row) * [-1, 1, 1] for row in corner] + corner[::-1]
    flank = [
        end(x)
        for x in np.r_[
            np.linspace(OPEN, 25.46, n), 25.46 + 1.37 * np.sin(np.linspace(0, np.pi / 2, n + 1)[1:])
        ]
    ]
    for tile in _tiles(middle):
        yield tile[::-1]
        yield _opposite(tile)
    for tile in _tiles(flank):
        for side in (-1, 1):
            for lip in (-1, 1):
                part = tile[:: -side * lip] * [side, 1, 1]
                yield part if lip > 0 else _opposite(part)


@lru_cache
def _mesh(i):
    if i == 0:
        v, f = soft_grip.handle()
    elif i >= 8:
        v, f = soft_grip.emboss(i - 8)
    elif i == 6:
        v, f = _wall(_blade(False))
    else:
        rings = (None, _arch, _bearing, _bearing, _eyer, _pin, None, _pin)[i](False)
        if i == 3:
            rings = _right_cheek(rings)
        v, f = _strip(rings, ends=True)
        if i in (2, 5):
            v = v * [-1, 1, 1]
            f = f[:, ::-1]
    return v - ROOT, f


COATS = (
    "comfort_black",
    "yoke_black",
    "yoke_black",
    "yoke_black",
    "yoke_black",
    "chrome",
    "scoop_satin",
    "chrome",
) + ("comfort_black",) * 5


class YPeeler(Model):
    def __init__(self):
        super().__init__()
        self.mass = MASS
        for i, mat in enumerate(COATS):
            self.sculpt(mat, _mesh, i)
        self.grasp(0)

    def asset(self, name, finish_override=None):
        a = super().asset(name, finish_override)
        half = float(_curve(soft_grip.LAND, soft_grip.WIDTH))
        sites = []
        for i, k, action, p in [
            (0, "grasp_left", "grasp", [-half, soft_grip.LAND, 0.0]),
            (0, "grasp_right", "grasp", [half, soft_grip.LAND, 0.0]),
            (6, "edge", "peel", at_rest([0, EDGE, -2.55])),
            (4, "eyer", "core", EYE + [5.0, 0, 3.59]),
        ]:
            part = a.parts[i + 1]
            pt = (p - ROOT) * 0.001
            sites.append(
                Site(k, part.name, (action,), np.clip((pt - part.center) / part.half, -1, 1))
            )
        return replace(a, sites=tuple(sites))


@lru_cache
def recipe():
    return YPeeler()


def design(grams, dimensions):
    """Retain the consumer catalog entry and its existing grip names."""
    tool = recipe()
    a = tool.asset(OXO)
    if grams != tool.mass or not np.allclose(np.asarray(a.parts[0].size) * 1000, dimensions):
        raise ValueError("Y peeler dimensions differ from the consumer catalog")
    blocks = []
    for i, p in enumerate(a.parts[1:]):
        kind, mu = (
            ("rubber", 0.89)
            if i == 0 or i >= 8
            else ("polymer", 0.46)
            if i < 5
            else ("steel", 0.39)
        )
        stock = Stock(kind, p.finish, mu)
        x, y, z = tool.shapes[i].center
        w, d, h = tool.shapes[i].size
        blocks.append(Block(stock, w, d, h, x, y, z - h / 2, name=p.name))
    return Design(
        "prep_utensils",
        "kitchen",
        ("grasp", "place", "peel", "core"),
        MASS,
        tuple(blocks),
        (),
        None,
        sites=a.sites,
    )


def _fans(rings):
    """Triangular cross-sections follow the changes in the sweep plane."""
    for a, b in zip(rings[:-1], rings[1:], strict=True):
        for i in range(len(a)):
            yield np.vstack((a.mean(0), a[i - 1], a[i], b.mean(0), b[i - 1], b[i]))


def _cup():
    rows = _eyer(True)
    for i in range(4):
        yield rows[i : i + 2].reshape(-1, 3)
    # Different taper on the inside. Leave the working face open.
    for p in _walls(rows[[4, 6, 9]], rows[[15, 13, 10]]):
        for t in ([0, 1, 2], [0, 2, 3]):
            yield p[:, t].reshape(-1, 3)


def _seat():
    rings = _bearing(True)
    outer = rings[[3, 6, 8, 9]].copy()
    inner = []
    for section in outer:
        inside = rings[0].copy()
        inside[:, 0] = section[0, 0]
        inner.append(inside)
    for q in _walls(outer, np.array(inner)):
        # Triangulate the annular faces perpendicular to the shaft.
        q = np.stack((q[0, [0, 3]], q[0, [1, 2]], q[1, [1, 2]], q[1, [0, 3]]))
        for t in ([0, 1, 3], [2, 3, 1]):
            yield q[t].transpose(1, 0, 2).reshape(-1, 3)
    for i in range(9, len(rings) - 1):
        yield rings[i : i + 2].reshape(-1, 3)


def blocks():
    """Closed convex sections for placement and grasping with an open cross-blade."""
    for group in soft_grip.blocks():
        yield group.reshape(-1, 3) - ROOT, 0
    for a in _fans(_arch(True)):
        yield a - ROOT, 1
    for q in _seat():
        yield q * [-1, 1, 1] - ROOT, 2
        yield _right_cheek(q) - ROOT, 3
    for q in _cup():
        yield q - ROOT, 4
    pin = _pin(True)
    for i in range(len(pin) - 1):
        q = pin[i : i + 2].reshape(-1, 3)
        yield q * [-1, 1, 1] - ROOT, 5
        yield q - ROOT, 7
    for tile in _blade(True):
        for t in ([0, 1, 2], [0, 2, 3]):
            yield tile[t].transpose(1, 0, 2).reshape(-1, 3) - ROOT, 6


def swivel_rig():
    """Clamp the grip. The passive blade starts at the first stop."""
    free = design(MASS, [76, 127, 25]).build(OXO)
    parts = [
        replace(p, link="swivel" if 5 <= i <= 7 else "fixed") for i, p in enumerate(free.parts[1:])
    ]

    def contact(key, index, center, size, grams=0.0):
        p = parts[index]
        parts.append(
            Part(
                key,
                (center - ROOT) * 0.001,
                np.asarray(size) * 0.001,
                p.finish,
                p.link,
                mass=grams * 0.001,
                friction=p.friction,
                visible=False,
            )
        )

    contact("land", 0, [0, 58, 0], [34, 56, 22.8])
    contact("butt", 0, [0, 6.62, 0], [29, 10, 16])
    contact("bridge", 1, [0, 92.4, 0], [42, 9.63, 19.5])
    for s, label in ((-1, "left"), (1, "right")):
        contact(f"loop_{label}", 0, [s * 12.32, 20.8, 0], [10, 20, 16.6])
        contact(f"arm_{label}", 1, [s * 25.0, 100, -2.84], [7, 11, 14.2])
        contact(f"ear_{label}", 2, [s * 31, 109, -5.21], [5.52, 11, 10.91])
        contact(f"cheek_{label}", 2, [s * 32.12, 119.7, -5.88], [0.44, 9, 6.5])
        contact(f"pin_{label}", 5, PIVOT + [s * 29, 0, 0], [4.84, 2.78, 2.78], 0.21)
        contact(f"web_{label}", 6, at_rest([s * 25.42, 0, -0.97]), [2.45, 11, 0.76], 0.16)
        contact(
            f"edge_{label}", 6, at_rest([0, s * (EDGE + 0.46), -2.26]), [47.95, 0.92, 0.52], 0.28
        )
        contact(f"flank_{label}", 6, at_rest([0, s * 4.3, -1.4]), [47.95, 1.72, 0.65], 0.41)
        contact(f"wing_{label}", 6, at_rest([0, s * 6.15, 0.3]), [47.95, 1.90, 0.83], 0.46)
    j = Joint(
        "swivel",
        (-1, 0, 0),
        float(ANGLE),
        tuple((at_rest([0, 6.15, 0.3]) - ROOT) * 0.001),
        tuple((PIVOT - ROOT) * 0.001),
        damping=0.000012,
        resistance=0.000001,
    )
    return Asset(OXO, parts, [j], behavior="swivel", sites=free.sites)


def metadata(factor):
    """Model coordinates for the leading lip, transverse bearings and eyer."""

    def size(x):
        return round(float(x) * factor, 3)

    result = {
        "shape": "Y-shaped peeler with a transverse swivel blade and a cupped potato eyer",
        "materials": ["elastomer", "rigid polymer", "stainless steel"],
        "eye_mm": size(soft_grip.BORE * 2),
        "blade": {
            "width_mm": size(2 * LIP),
            "slot_mm": [size(2 * EDGE), size(2 * OPEN)],
            "center_mm": [size(x) for x in at_rest([0, EDGE, -2.55]) - ROOT],
            "pull_axis": [0, -1, 0],
        },
    }
    if factor == 1:
        j = swivel_rig().joints[0]
        result["mechanism"] = {
            "joint": j.name,
            "fidelity": "L2",
            "axis": list(j.axis),
            "pivot_mm": [size(1000 * x) for x in j.pivot],
            "travel_rad": j.travel,
            "spring_return": False,
        }
    return result
