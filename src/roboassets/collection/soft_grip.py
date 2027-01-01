"""Pierced elastomer peeler grip with recessed sides between the flexible fins."""

import numpy as np

from ..flatware import _curve
from .forms import _join, _strip, _through_eye, _wire

BORE = 5.55
EYE = 18.40
LAND = 46.5
# Positions from the rounded butt, in mm. The flat land accepts a 12 mm pad.
WIDTH = (
    (0, 1.60),
    (0.18, 6.55),
    (0.88, 11.88),
    (2.53, 15.68),
    (4.25, 17.46),
    (7.1, 18.85),
    (10, 19.04),
    (31, 18.39),
    (40, 17.97),
    (53, 17.97),
    (57.5, 17.74),
    (69.6, 17.05),
    (78, 17.23),
    (83, 17.86),
    (87.1, 19.22),
    (90, 21.62),
    (91.3, 22.48),
    (91.5, 22.32),
)
HEIGHT = (
    (0, 1.25),
    (0.18, 3.54),
    (0.88, 6.58),
    (2.53, 9.22),
    (4.25, 10.84),
    (7.1, 11.86),
    (10, 12.34),
    (15, 12.46),
    (29.7, 12.50),
    (57.50, 12.50),
    (69, 12.06),
    (79, 11.66),
    (87, 11.53),
    (90.88, 11.48),
    (91.50, 11.14),
)
FIN_START = 57.5
PITCH = 2.19
COUNT = 15
POWER = 0.73


def _section(a):
    return np.sign(a) * np.abs(a) ** POWER


def _rings(y, count, *, fins):
    w = _curve(y, WIDTH)[:, None]
    h = _curve(y, HEIGHT)[:, None]
    phi = np.arange(count) * 2 * np.pi / count
    u = np.sin(phi)
    x = w * _section(u)
    if fins:
        # Most of the recess opens up under each flange. Avoid pinching the central web.
        phase = np.clip((y - FIN_START) / PITCH, 0, COUNT)
        recess = np.interp(
            phase % 1.0,
            [0.0, 0.14, 0.23, 0.30, 0.385, 0.615, 0.70, 0.77, 0.86, 1.0],
            [0, 0.055, 0.48, 2.95, 3.66, 3.66, 2.95, 0.48, 0.055, 0],
        )
        x -= recess[:, None] * np.sign(u) * np.maximum(0, (np.abs(u) - 0.55) / 0.45) ** 1.47
    z = h * _section(np.cos(phi))
    # A shallow flat beneath the palm stabilizes the wide head on a worktop.
    flat = np.interp(y, [31, 40, 69, 78], [0, 1, 1, 0])[:, None]
    flat = flat * np.clip((-np.cos(phi) - 0.85) / 0.088, 0, 1)
    z += flat * (-12.50 - z)
    return np.stack([x, np.broadcast_to(y[:, None], x.shape), z], axis=2)


def handle():
    """Close the molding around a recessed hanging eye, open through both faces."""
    y = np.r_[
        0,
        0.09,
        0.18,
        0.43,
        0.65,
        0.88,
        1.45,
        2.04,
        2.53,
        3.4,
        4.25,
        5.73,
        np.linspace(EYE - 11.8, EYE + 11.8, 17),
        34,
        38,
        40,
        LAND,
        53,
        56,
        FIN_START
        + PITCH
        * (
            np.arange(COUNT)[:, None]
            + np.array([0, 0.14, 0.23, 0.30, 0.385, 0.615, 0.70, 0.77, 0.86])
        ).ravel(),
        FIN_START + COUNT * PITCH,
        90.91,
        91.28,
        91.5,
    ]

    def surface(x, y, side):
        u = (np.abs(x) / _curve(y, WIDTH)) ** (2 / POWER)
        return side * _curve(y, HEIGHT) * (1 - u) ** (POWER / 2)

    bevel = (
        (4.7, 0),
        (4.26, 0.14),
        (4.02, 0.49),
        (3.81, 1.38),
        (3.54, 3.06),
        (3.14, 3.48),
        (0.8, 3.84),
        (0.25, 4.18),
        (0, 4.55),
        (0, 6.04),
    )
    return _through_eye(
        _rings(y, 48, fins=True),
        np.searchsorted(y, EYE - 11.8),
        EYE,
        BORE,
        bevel,
        surface,
        blends=8,
    )


def _taper(y):
    rings = _rings(np.asarray(y), 20, fins=False)
    for i in range(len(y) - 1):
        yield rings[i : i + 2]


def blocks():
    """Open peg passage and continuous pad contact across the fin crests."""
    yield from _taper([0, 0.18, 0.88, 2.53, 4.25, 7.1, 10, EYE - BORE])
    for side in (-1, 1):
        rings = []
        for a in np.linspace(-np.pi / 2, np.pi / 2, 13):
            y = EYE + BORE * np.sin(a)
            inside = BORE * np.cos(a)
            w = _curve(y, WIDTH)
            top = [
                (inside, 8.46),
                (10.25, 11.36),
                (13.41, 10.53),
                (0.88 * w, 7.81),
                (0.976 * w, 4.30),
                (w, 0),
            ]
            row = [(side * x, y, z) for x, z in top]
            rings.append(row + [(x, y, -z) for x, y, z in row[-2::-1]])
        rings = np.array(rings)
        for i in range(len(rings) - 1):
            yield rings[i : i + 2]
    yield from _taper([EYE + BORE, 30, 40, LAND, 53, 57.5, 69, 78, 83, 87.1, 90, 91.5])


def emboss(index):
    """Low relief on the thumb rest, following the molded surface."""
    if index < 3:
        a = np.linspace(0.0, 2 * np.pi, 89 if index == 0 else 41)
        x, y = (
            (6.55 * np.cos(a), 2.09 * np.sin(a))
            if index == 0
            else ((-2.82 if index == 1 else 2.82) + 1.07 * np.cos(a), 1.06 * np.sin(a))
        )
    else:
        x = np.linspace(-0.87, 0.87, 9)
        y = x * (1.14 if index == 3 else -1.14)
    y += 80.16
    u = (np.abs(x) / _curve(y, WIDTH)) ** (2 / POWER)
    z = _curve(y, HEIGHT) * (1 - u) ** (POWER / 2)
    rings = _wire(
        np.column_stack((x, y, z - 0.033)),
        0.28 if not index else 0.55,
        [0, 0, 1],
        False,
        closed=index < 3,
    )
    return _join((_strip(rings, ends=index >= 3),))
