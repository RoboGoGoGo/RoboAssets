"""Contoured tool handles with bored hanging eyes. Coordinates in millimetres."""

from dataclasses import dataclass

import numpy as np

from ..flatware import _curve
from . import soft_grip
from .forms import _join, _strip, _through_eye


def _power(x, p):
    return np.sign(x) * np.abs(x) ** p


@dataclass(frozen=True)
class Handle:
    # Stations along +Y from the butt, left and right margins, half thickness.
    profile: tuple
    exponent: float
    eye: float
    radius: float
    land: float

    def section(self, y):
        p = np.asarray(self.profile)
        return tuple(_curve(y, p[:, [0, i]]) for i in (1, 2, 3))

    def rings(self, y, n):
        y = np.asarray(y)[:, None]
        low_x, r, h = self.section(y)
        phase = np.arange(n) * (2 * np.pi / n)
        if n == 48:
            default = phase.copy()
            # Keep enough samples near the flat of the handle that the border
            # of a drilled hole does not become a visibly faceted polygon.
            for mid in (0, 24):
                t = np.arange(-8, 9) / 8
                s = np.sin(np.pi / 3) * _power(t, 1 / self.exponent)
                phase[(mid + np.arange(-8, 9)) % 48] = phase[mid] + np.arcsin(s)
            weight = np.clip((abs(y - self.eye) - 11) / 2, 0, 1)
            delta = (phase - default + np.pi) % (2 * np.pi) - np.pi
            phase = default + delta * (1 - weight)
        x = 0.5 * (low_x + r + (r - low_x) * _power(np.sin(phase), self.exponent))
        z = h * _power(np.cos(phase), self.exponent)
        return np.stack((x, np.broadcast_to(y, x.shape), z), axis=2)

    def skin(self, x, y, side):
        low_x, r, h = self.section(y)
        rel = np.abs((2 * x - low_x - r) / (r - low_x))
        return side * h * np.maximum(1 - rel ** (2 / self.exponent), 0) ** (self.exponent / 2)

    def surface(self, span, bevel, *, stamp=None):
        stations = np.asarray(self.profile)[:, 0]
        dense = np.unique(np.r_[stations, np.linspace(0, stations[-1], 118)])
        heel = dense[dense < self.eye - span]
        rest = dense[dense > self.eye + span]
        if stamp is not None:
            rest = np.r_[rest[rest < stamp - 9], stamp - 9, stamp + 9, rest[rest > stamp + 9]]
        y = np.r_[heel, self.eye + np.linspace(-span, span, 17), rest]
        rings = self.rings(y, 48)
        v, f = _through_eye(rings, len(heel), self.eye, self.radius, bevel, self.skin, blends=6)
        if stamp is None:
            return v, f
        from .green_peeler import _stamp

        # The same recessed cartouche appears on both UPPFYLLD moldings.
        # Remove two cells, matching the six points of its outer boundary.
        lo, hi = rings[np.searchsorted(y, [stamp - 9, stamp + 9])]
        edge = np.vstack((hi[[0, -1]], lo[[-1, 0, 1]], hi[[1]]))
        center = v[f].mean(axis=1)
        cut = (np.abs(center[:, 1] - stamp) < 9) & (abs(center[:, 0]) < 3) & (center[:, 2] > 0)
        if cut.sum() != 4:
            raise ValueError("Invalid stamp boundary")
        parts = []
        for points, faces in _stamp():
            x, y, z = points.T
            relief = self.skin(y, stamp - x, 1) + z - 7.1
            parts.append((np.c_[y, stamp - x, relief], faces))
        return _join(((v, f[~cut]), _strip([edge, parts[0][0][:6]]), *parts))

    def blocks(self):
        """The section on either side of the hole follows its circular wall."""
        y = np.asarray(self.profile)[:, 0]
        r = self.radius
        lo, hi = self.eye - r, self.eye + r
        for t in (np.r_[y[y < lo], lo], np.r_[hi, y[y > hi]]):
            rings = self.rings(t, 20)
            for i in range(len(t) - 1):
                yield rings[i : i + 2]
        for side in (-1, 1):
            rows = []
            for angle in np.linspace(-np.pi / 2, np.pi / 2, 13):
                t = self.eye + r * np.sin(angle)
                edge = self.section(t)[int(side > 0)]
                inner = side * r * np.cos(angle)
                x = inner + (edge - inner) * np.array([0, 0.45, 0.74, 0.9, 0.976, 1])
                z = self.skin(x, t, 1)
                top = np.column_stack((x, np.full(len(x), t), z))
                rows.append(np.vstack((top, top[-2::-1] * [1, 1, -1])))
            for i in range(len(rows) - 1):
                yield np.array(rows[i : i + 2])


# UPPFYLLD 205.782.60. The heel is semicircular and the heel, guard and
# cheeks form one polypropylene molding. The neck tapers almost linearly.
UPPFYLLD = Handle(
    (
        (0, -0.35, 0.35, 0.31),
        (0.17, -2.24, 2.24, 1.54),
        (0.6, -4.14, 4.14, 2.6),
        (1.8, -7.0, 7.0, 4.1),
        (3.8, -9.97, 9.97, 5.12),
        (6, -11.8, 11.8, 5.79),
        (9, -13.48, 13.48, 6.15),
        (14.3, -14.3, 14.3, 6.25),
        (24, -14.0, 14.0, 6.25),
        (40, -13.37, 13.37, 6.25),
        (56, -12.72, 12.72, 6.25),
        (71, -12.06, 12.06, 6.25),
        (94, -11.06, 11.06, 6.25),
        (96, -11.08, 11.08, 6.25),
        (98, -11.95, 11.95, 6.29),
        (99.15, -12.6, 12.6, 6.31),
    ),
    0.64,
    14.4,
    6.12,
    56,
)


# The visible beech scales wrap a curved tang. The right margin continues
# in a single arc while the left margin turns back into a finger recess.
HAVSTULPAN = Handle(
    (
        (0, -1.48, 0.97, 5.62),
        (0.28, -2.64, 2.13, 7.14),
        (1.2, -5.75, 4.54, 8.29),
        (3.9, -13.55, 6.59, 9.18),
        (5.72, -15.80, 7.94, 9.36),
        (8.82, -16.86, 9.71, 9.5),
        (12, -16.16, 11.44, 9.52),
        (17, -13.24, 13.90, 9.63),
        (25, -8.45, 17.56, 9.68),
        (30, -5.56, 19.64, 9.77),
        (40, -0.64, 23.56, 9.82),
        (55, 4.1, 28.06, 9.87),
        (63, 4.83, 29.96, 9.93),
        (71, 4.52, 31.66, 9.99),
        (78, 3.28, 32.86, 10.0),
        (85, 1.68, 33.79, 10.0),
        (90, 2.18, 34.24, 10.0),
        (96.3, 5.9, 34.46, 10.0),
        (101, 9.59, 34.49, 10.0),
        (104, 10.06, 34.42, 10.0),
        (108, 9.31, 34.19, 10.0),
        (111, 5.79, 33.9, 10.0),
        (114, 3.11, 33.27, 9.99),
        (117, 2.48, 32.74, 9.84),
        (119.5, 2.61, 32.08, 9.25),
        (120.6, 2.94, 31.41, 8.48),
    ),
    0.35,
    13.5,
    3.61,
    71.0,
)


def beech_tip(points):
    """Seat the butt of the steel guard in the end grain."""
    x, y, z = np.asarray(points).T
    bow = 174 - np.sqrt(53.42**2 - x * x) - 120.6
    return np.stack((x, y + bow * np.clip((y - 111) / 9.6, 0, 1), z), axis=1)


def beech():
    lip = ((0.74, 0), (0.36, 0.045), (0.12, 0.16), (0, 0.38), (0, 1.02))
    v, f = HAVSTULPAN.surface(6.65, lip)
    return beech_tip(v), f


def beech_blocks():
    for pair in HAVSTULPAN.blocks():
        if pair[1, 0, 1] <= 111:
            yield pair
            continue
        # Split only the curved seat into radial sectors to keep both ends
        # of each contact patch planar.
        a = np.array([beech_tip(np.vstack((row.mean(0), row))) for row in pair])
        for j in range(pair.shape[1]):
            yield a[:, [0, j + 1, (j + 1) % pair.shape[1] + 1]]


# OXO 26681. The fin pitch, flare and end overhang differ from the peelers.
# Work in the elastomer mold's depth units, then stretch the core and
# countersink together along Z. The transverse rib spacing stays unchanged.
OXO = soft_grip.Mold(
    width=(
        (0, 1.1),
        (0.18, 4.7),
        (0.88, 8.36),
        (2.53, 12.64),
        (4.25, 15.46),
        (7.1, 18.69),
        (10, 20.22),
        (12.1, 20.28),
        (18.75, 19.32),
        (26, 18.61),
        (39, 18.07),
        (78, 18.07),
        (87, 18.11),
        (96, 17.99),
        (104.5, 17.86),
        (113, 17.94),
        (117.7, 18.21),
        (121.5, 18.86),
        (122.0, 18.65),
    ),
    height=(
        (0, 1.16),
        (0.18, 3.5),
        (0.88, 6.23),
        (2.53, 8.9),
        (4.25, 10.21),
        (7.1, 11.42),
        (10, 12.03),
        (16.7, 12.47),
        (35, 12.50),
        (74, 12.50),
        (89, 12.38),
        (106, 12.12),
        (119, 11.77),
        (122, 11.42),
    ),
    bore=4.69,
    eye=19.35,
    stamp=116.4,
    fin_start=88.9,
    pitch=2.49,
    count=13,
    heel=(0, 0.09, 0.18, 0.45, 0.88, 1.38, 2.05, 2.53, 3.14, 4.25, 5.87, 7.1),
    land=(33, 36, 39, 53, 57, 60, 64, 68, 72, 78, 84),
    shoulder=(121.49, 121.7, 122),
    chamfer=((10.17, 11.66), (13.55, 10.28)),
    taper=(27, 34, 39, 40, 69, 78, 87, 96, 106, 113, 117.7, 121.5, 122),
    floor=-12.5,
)


def rubber(points):
    xyz = points.copy()
    xyz[..., 0] -= 3.1 * np.clip((39 - xyz[..., 1]) / 12, 0, 1)
    xyz[..., 2] *= 1.36
    return xyz


def oxo_grip():
    v, f = soft_grip.handle(OXO)
    yield "wheel_grip", (rubber(v), f), tuple(rubber(a) for a in soft_grip.blocks(OXO, pad=60))
    for i in range(5):
        v, f = soft_grip.emboss(i, OXO)
        yield "wheel_grip", (rubber(v), f), ()
