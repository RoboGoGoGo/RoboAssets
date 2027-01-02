"""Pierced elastomer peeler grip with recessed sides between the flexible fins."""

from dataclasses import dataclass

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
POWER = 0.73


@dataclass(frozen=True)
class Mold:
    width: tuple
    height: tuple
    eye: float
    stamp: float
    fin_start: float
    pitch: float
    count: int
    heel: tuple
    land: tuple
    shoulder: tuple
    # Two points between the hole and the outer contour for the contact hull.
    chamfer: tuple
    taper: tuple
    floor: float
    bore: float = BORE


Y_GRIP = Mold(
    WIDTH,
    HEIGHT,
    EYE,
    80.16,
    57.5,
    2.19,
    15,
    (0, 0.09, 0.18, 0.43, 0.65, 0.88, 1.45, 2.04, 2.53, 3.4, 4.25, 5.73),
    (34, 38, 40, LAND, 53, 56),
    (90.91, 91.28, 91.5),
    ((10.25, 11.36), (13.41, 10.53)),
    (30, 40, LAND, 53, 57.5, 69, 78, 83, 87.1, 90, 91.5),
    -12.50,
)


def _section(a):
    return np.sign(a) * np.abs(a) ** POWER


def _rings(y, count, mold, *, fins):
    w = _curve(y, mold.width)[:, None]
    h = _curve(y, mold.height)[:, None]
    phi = np.arange(count) * 2 * np.pi / count
    u = np.sin(phi)
    x = w * _section(u)
    if fins:
        # Most of the recess opens up under each flange. Avoid pinching the central web.
        phase = np.clip((y - mold.fin_start) / mold.pitch, 0, mold.count)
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
    z += flat * (mold.floor - z)
    return np.stack([x, np.broadcast_to(y[:, None], x.shape), z], axis=2)


def handle(mold=Y_GRIP):
    """Close the molding around a recessed hanging eye, open through both faces."""
    y = np.r_[
        mold.heel,
        np.linspace(mold.eye - 11.8, mold.eye + 11.8, 17),
        mold.land,
        mold.fin_start
        + mold.pitch
        * (
            np.arange(mold.count)[:, None]
            + np.array([0, 0.14, 0.23, 0.30, 0.385, 0.615, 0.70, 0.77, 0.86])
        ).ravel(),
        mold.fin_start + mold.count * mold.pitch,
        mold.shoulder,
    ]

    def surface(x, y, side):
        u = (np.abs(x) / _curve(y, mold.width)) ** (2 / POWER)
        return side * _curve(y, mold.height) * (1 - u) ** (POWER / 2)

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
        _rings(y, 48, mold, fins=True),
        np.searchsorted(y, mold.eye - 11.8),
        mold.eye,
        mold.bore,
        bevel,
        surface,
        blends=8,
    )


def _taper(mold, y):
    rings = _rings(np.asarray(y), 20, mold, fins=False)
    for i in range(len(y) - 1):
        yield rings[i : i + 2]


def blocks(mold=Y_GRIP, *, pad=None):
    """Open peg passage and continuous pad contact across the fin crests."""
    yield from _taper(mold, [0, 0.18, 0.88, 2.53, 4.25, 7.1, 10, mold.eye - mold.bore])
    for side in (-1, 1):
        rings = []
        for a in np.linspace(-np.pi / 2, np.pi / 2, 13):
            y = mold.eye + mold.bore * np.sin(a)
            inside = mold.bore * np.cos(a)
            w = _curve(y, mold.width)
            top = [
                (inside, 8.46),
                *mold.chamfer,
                (0.88 * w, 7.81),
                (0.976 * w, 4.30),
                (w, 0),
            ]
            row = [(side * x, y, z) for x, z in top]
            rings.append(row + [(x, y, -z) for x, y, z in row[-2::-1]])
        rings = np.array(rings)
        for i in range(len(rings) - 1):
            yield rings[i : i + 2]
    for pair in _taper(mold, [mold.eye + mold.bore, *mold.taper]):
        if pad is None or not pair[0, 0, 1] < pad < pair[1, 0, 1]:
            yield pair
            continue
        # The straight grip has a uniform cross section across the palm.
        # Leave the flat underside continuous and subdivide just the sides
        # to distribute the load across the two 12 mm finger pads.
        bottom = pair.shape[1] // 2
        yield pair[:, bottom - 2 : bottom + 3]
        sides = np.concatenate((pair[:, : bottom - 1], pair[:, bottom + 2 :]), axis=1)
        previous = sides[0]
        for y in (pad - 6, pad - 3, pad, pad + 3):
            ring = previous.copy()
            ring[:, 1] = y
            yield np.stack((previous, ring))
            previous = ring
        yield np.stack((previous, sides[1]))


def emboss(index, mold=Y_GRIP):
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
    y += mold.stamp
    u = (np.abs(x) / _curve(y, mold.width)) ** (2 / POWER)
    z = _curve(y, mold.height) * (1 - u) ** (POWER / 2)
    rings = _wire(
        np.column_stack((x, y, z - 0.033)),
        0.28 if not index else 0.55,
        [0, 0, 1],
        False,
        closed=index < 3,
    )
    return _join((_strip(rings, ends=index >= 3),))
