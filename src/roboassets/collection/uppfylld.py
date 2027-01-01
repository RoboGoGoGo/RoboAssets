"""IKEA UPPFYLLD ice cream scoop. Millimetres, +Y along the grip."""

import numpy as np

from ..flatware import _curve
from .forms import _join, _strip
from .parts import Model
from .scoops import _with_grip

WIDTH = 48.6
HALF = WIDTH / 2
LENGTH = 180.0
HEAD = 32.4
HEIGHT = 31.8
EYE = 166.65
BORE = 4.86


def outline(angle):
    """The mouth has short straight sides tangent to round ends."""
    u, v = np.cos(angle), np.sin(angle)
    delta = HEAD - HALF
    r = delta * np.abs(v) + np.sqrt(HALF**2 - (delta * u) ** 2)
    # Inside the tangent points the end arc lies behind the straight side.
    r = np.where(np.abs(v) * HALF < np.abs(u) * delta, HALF / np.maximum(np.abs(u), 1e-10), r)
    return r * u, r * v


def _scallop(x, y):
    """Rows of shallow overlapping scales on the inside of the mould."""
    row = np.rint(y / 4.45)
    u = ((x + 5.05 * row + 5.05) % 10.1) - 5.05
    v = y - row * 4.45
    d = 1.38 - 2.34 * (u / 4.65) ** 2 - v
    w = np.clip((4.75 - np.abs(u)) / 0.85, 0, 1)
    return (
        w
        * (0.182 * np.exp(-((d / 0.4) ** 2)) - 0.124 * np.exp(-(((d - 0.63) / 0.56) ** 2)))
        * np.clip(2.3 - np.abs(v), 0, 1)
    )


def _bowl():
    a = np.arange(196) * np.pi / 98
    u, v = outline(a)
    t = np.linspace(0.042, np.pi / 2, 39)[:, None]
    z = HEIGHT * (1 - np.cos(t))
    z[0] = 0
    outer = np.stack(
        (u * np.sin(t), HEAD + v * np.sin(t), np.broadcast_to(z, (len(t), len(u)))), axis=-1
    )
    t = np.linspace(np.pi / 2, 0.015, 101)[:, None]
    wall = 2.45 - 1.45 * np.exp(-(((t - np.pi / 2) / 0.35) ** 2))
    x, y = (np.sin(t) * c * (1 - wall / b) for c, b in ((u, HALF), (v, HEAD)))
    z = HEIGHT - (HEIGHT - 2.7) * np.cos(t)
    detail = _scallop(u * t, v * t) * np.clip((1.35 - t) * 6, 0, 1) * np.clip(t * 8 - 0.42, 0, 1)
    inside = np.stack(
        (
            x - detail * np.sin(t) * np.cos(a),
            HEAD + y - detail * np.sin(t) * np.sin(a),
            z + detail * np.cos(t),
        ),
        axis=-1,
    )
    a = np.linspace(0, np.pi, 9)[1:-1, None]
    lip = outer[-1] + (inside[0] - outer[-1]) * (1 - np.cos(a))[:, :, None] / 2
    lip[:, :, 2] += 0.5 * np.sin(a)
    return _strip(np.concatenate([outer, lip, inside]), ends=True)


# Parameterize the handle by stations running from the blend to the open heel.
# Each quadrant transitions from a flat to a radiused side and a round back.
_N = 16
_SIDE = np.array(
    [
        (0.55, 1),
        (0.61, 0.994),
        (0.65, 0.981),
        (0.69, 0.957),
        (0.736, 0.915),
        (0.79, 0.844),
        (0.85, 0.738),
        (0.908, 0.588),
        (0.953, 0.412),
        (0.98, 0.253),
        (0.995, 0.092),
        (1, -0.038),
        (0.995, -0.184),
        (0.975, -0.331),
        (0.924, -0.5),
        (0.834, -0.681),
        (0.731, -0.834),
        (0.618, -0.94),
        (0.554, -0.983),
        (0.498, -0.997),
    ]
)
_STATIONS = np.r_[
    np.linspace(60.0, 77, 10),
    np.linspace(79, 151, 18),
    np.linspace(154, 159.65, 4),
    np.linspace(160.575, 174.45, _N),
    175,
    176,
    177,
    178,
    179,
    179.5,
    179.8,
    179.95,
    180,
]


def _height(y):
    z = _curve(
        y,
        [(60, 19.45), (68, 17.9), (79, 15.08), (90, 14.22), (138, 10.75), (165, 8.83), (180, 6.4)],
    )
    h = _curve(
        y,
        [
            (60, 9.45),
            (65, 8.77),
            (76, 8.07),
            (85, 8.94),
            (100, 9.27),
            (135, 8.18),
            (163, 7.52),
            (180, 6.4),
        ],
    )
    return z, h


def _width(y):
    return _curve(
        y,
        [
            (60, 12.51),
            (64.35, 11.68),
            (80, 12.6),
            (96, 13.38),
            (132, 15.31),
            (162, 16.97),
            (169, 17.08),
            (180, 16.19),
        ],
    )


def _handle_rings(u, side, inside):
    t = _STATIONS[inside * 4 :, None]
    roll = _curve(t, [(60, 0), (179, 0), (179.5, 0.1), (179.8, 0.34), (179.95, 0.67), (180, 1.01)])
    inset = 2.42 - roll if inside else roll
    x = (_width(t) - inset) * u
    z, h = _height(t)
    height = z + (h - inset) * side
    # Round the end in plan and set the lower edge back slightly.
    heel = np.clip((t - 154) / 26, 0, 1) ** 1.7
    trim = 9.2 * np.abs(u) ** 4.5 + 2.78 * ((1 - side) / 2) ** 1.3
    y = t - trim * heel
    if not inside:
        # The socket terminates under the outer skin without intruding into
        # the interior of the bowl. Blend the shoulder in section as well as plan.
        f = np.sqrt(1 - ((height[0] - HEIGHT) / HEIGHT) ** 2)
        root = HEAD + (HEAD - HALF) * f + np.sqrt((HALF * f) ** 2 - x[0] ** 2) - 0.60
        y += np.clip((74 - t) / 14, 0, 1) ** 2 * (root - 60.0)
    return np.stack((x, y, height), axis=-1)


def _handle():
    flat = np.c_[np.linspace(-0.45, 0.45, _N + 1), np.ones(_N + 1)]
    profile = np.vstack((flat, _SIDE, -flat, _SIDE[::-1] * [-1, 1]))
    top = _handle_rings(*profile.T, False)
    bottom = _handle_rings(*profile.T, True)
    # Rest the rounded, open heel on the same plane as the bowl.
    gap = top[:, :, 2].min()
    for layer in (top, bottom):
        layer[:, :, 2] -= gap * np.clip((_STATIONS[-len(layer) :, None] - 175) / 4, 0, 1)
    v, f = _strip(np.vstack((top, bottom[::-1])), ends=True)
    grid = np.arange(top.shape[1] * (len(top) + len(bottom))).reshape(-1, len(profile))
    patches = []
    # Both faces have a real aperture into the hollow extrusion. Join each
    # rectangular patch to a filleted circular bore through that face only.
    for start, sign in ((0, 1), (_N + 1 + len(_SIDE), -1)):
        outlines = []
        for ids in [grid[: len(top)], grid[len(top) :][::-1]]:
            i = np.flatnonzero(_STATIONS[-len(ids) :] == EYE - 7)[0]
            patch = ids[i : i + _N + 1, start : start + _N + 1]
            cut = np.zeros(len(v), bool)
            cut[patch] = True
            f = f[~cut[f].all(axis=1)]
            outlines.append(np.r_[patch[0, :-1], patch[:-1, -1], patch[-1, :0:-1], patch[:0:-1, 0]])
        outer, inner = (v[outline] for outline in outlines)
        direction = outer[:, :2] - [0, EYE]
        direction /= np.linalg.norm(direction, axis=1)[:, None]
        transition = [outer]
        for radius, depth in [
            (BORE + 0.53, 0),
            (BORE + 0.22, 0.06),
            (BORE + 0.055, 0.22),
            (BORE, 0.5),
            (BORE, 1.92),
            (BORE + 0.08, 2.27),
            (BORE + 0.32, 2.42),
        ]:
            x, y = ([0, EYE] + direction * radius).T
            z, h = _height(y)
            transition.append(np.c_[x, y, z + sign * (h - depth)])
        patches.append(_strip([*transition, inner]))
    used, ix = np.unique(f, return_inverse=True)
    return _join([(v[used], ix.reshape(-1, 3)), *patches])


class Uppfylld(Model):
    def __init__(self):
        super().__init__()
        self.mass = 48
        self.sculpt("turquoise_bowl", _bowl)
        self.grasp(self.sculpt("turquoise_abs", _handle))

    def asset(self, name, finish_override=None):
        a = super().asset(name, finish_override)
        y = _STATIONS[np.argmin(abs(_STATIONS - 83))]
        z, h = _height(y)
        return _with_grip(a, a.parts[2], y, z - 0.038 * h, _width(y))
