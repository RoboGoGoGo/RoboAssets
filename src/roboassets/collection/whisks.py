"""Nested balloon whisk wires and turned handles in millimetres."""

from dataclasses import dataclass, replace
from functools import lru_cache

import numpy as np

from ..flatware import _curve
from ..model import Site
from .forms import _strip, _walls
from .parts import Model

OXO = "pbr_balloon_whisk"
KONCIS = "pbr_koncis_whisk"


@dataclass(frozen=True)
class Balloon:
    length: float
    ferrule: float
    root: float
    shoulder: float
    radius: float
    gauge: float
    tiers: tuple[float, ...]
    grip: float
    grams: float
    soft: bool = False

    @property
    def count(self):
        return len(self.tiers)

    def metadata(self, factor):
        return {
            "shape": "Teardrop grip with a flared cage"
            if self.soft
            else "Rolled steel handle with a long balloon cage",
            "materials": ["stainless steel", "rubber"] if self.soft else ["stainless steel"],
            "wires": {
                "loops": self.count,
                "diameter_mm": round(self.gauge * factor, 3),
                "length_mm": round(self.length * factor, 2),
                "crown_mm": (_crown(self) * factor).round(3).tolist(),
                "axis": _rest(self)[0][:, 1].round(8).tolist(),
            },
        }


# Clearance between nested crowns allows each wire to continue to its opposite
# socket. The two legs lie in a single plane through the shaft.
WHISKS = {
    OXO: Balloon(
        279.4,
        114,
        8.35,
        239.8,
        32.88,
        1.21,
        (3.3, 27.3, 23.2, 9.9, 0, 13.1, 5.2, 16.2, 20.1, 7.3),
        103.6,
        94,
        True,
    ),
    KONCIS: Balloon(
        304.8, 124.2, 8.24, 247.7, 37.63, 1.52, (26.1, 16.9, 20.6, 0, 4.7, 1.85, 8.8), 112.5, 78
    ),
}

# The soft overmold swells in the palm and narrows at the thumb. Give the two
# metal edges a hairline reveal where the ferrule covers the end of the grip.
_SOFT = (
    (0, 0.7),
    (0.06, 1.6),
    (0.25, 2.9),
    (0.55, 4.1),
    (1.1, 5.3),
    (2, 6.45),
    (4, 7.95),
    (7, 9.71),
    (12, 11.85),
    (18, 13.37),
    (24, 14.35),
    (31, 14.97),
    (36.5, 15.08),
    (44, 14.63),
    (50, 13.87),
    (55, 12.95),
    (60, 11.84),
    (64, 10.83),
    (67, 10.50),
    (72, 10.56),
    (80, 10.90),
    (90, 11.33),
    (94, 11.41),
    (94.6, 11.26),
    (95, 10.90),
    (95.38, 10.31),
    (95.62, 9.88),
)
_BAND = (
    (95.51, 10.27),
    (95.62, 10.52),
    (95.92, 10.76),
    (96.3, 10.86),
    (112.2, 10.86),
    (112.6, 10.74),
    (112.77, 10.48),
    (112.86, 9.87),
    (112.93, 9.69),
    (113.10, 9.65),
    (113.19, 9.86),
    (113.45, 9.86),
    (113.87, 9.63),
    (114, 9.31),
)


# A closed cap with a bead at the heel. The neck steps in to a second rolled
# lip around the wire sockets. All stations run along the same shaft axis.
_TUBE = (
    (0, 8.65),
    (0.07, 9.24),
    (0.28, 9.59),
    (0.61, 9.84),
    (0.91, 9.94),
    (1.45, 9.94),
    (1.65, 9.78),
    (1.76, 9.49),
    (1.92, 9.42),
    (2.03, 9.65),
    (2.3, 9.78),
    (121.45, 9.78),
    (121.7, 9.69),
    (122.1, 9.40),
    (122.32, 9.27),
)
_PLUG = ((122.24, 9.19), (122.5, 9.42), (123.28, 9.42), (123.86, 9.21), (124.2, 9.04))


def _turn(profile, sides):
    y, r = np.asarray(profile).T
    phase = np.arange(sides) * (2 * np.pi / sides)
    x = r[:, None] * np.cos(phase)
    return np.stack((x, np.broadcast_to(y[:, None], x.shape), -r[:, None] * np.sin(phase)), axis=-1)


def _handle(d, coarse):
    if not d.soft:
        yield "steel", _turn(_TUBE, 16 if coarse else 64)
        yield "pan_steel", _turn(_PLUG, 16 if coarse else 64)
        return
    fine = np.arange(0.5, 95, 1.2)
    y = (
        np.array(
            [0, 0.55, 1.1, 2, 4, 7, 12, 18, 24, 28.1, 31, 36.5, 44, 55, 64, 67, 72, 90, 94.6, 95.62]
        )
        if coarse
        else np.unique(np.r_[np.array(_SOFT)[:, 0], fine])
    )
    profile = np.c_[y, _curve(y, _SOFT)]
    handle = _turn(profile, 16 if coarse else 56)
    if not coarse:
        # Shallow oval deboss in the rubber just below the collar.
        x, h, z = handle.transpose(2, 0, 1)
        distance = np.hypot(x / 6.7, (h - 88.3) / 3.36)
        mark = 0.14 * np.exp(-(((distance - 1) / 0.128) ** 2)) + 0.072 * np.clip(
            4 * (1 - distance), 0, 1
        )
        handle[:, :, [0, 2]] *= (1 - mark / np.hypot(x, z))[:, :, None]
    yield "rubber", handle
    yield "pan_steel", _turn(_BAND, 16 if coarse else 56)


def _wire(d, index, coarse):
    """Sweep a round wire in the plane of its continuously tangent bow."""
    # The legs flare gently, with an elliptical arch above the shoulder.
    R = d.radius
    h = d.length - d.gauge / 2 - d.tiers[index] - d.shoulder
    neck = d.ferrule - 1.45
    t = np.linspace(0, 1, 29)[:-1]
    if coarse:
        t = t[[0, 2, 4, 7, 11, 15, 19, 22, 24, 25, 26, 27]]
    omt = 1 - t
    arc = np.linspace(0, np.pi / 2, 13 if coarse else 33)
    y = np.r_[neck + (d.shoulder - neck) * t, d.shoulder + h * np.sin(arc)]
    # KONCIS has a longer, straighter neck before the bulb.
    rise, waist = (0.10, 0.38) if d.soft else (0.30, 1.42)
    flank = t**2 * (3 - 2 * t) + t * omt**2 * (rise - waist * t)
    slope = 6 * t * omt + rise * omt * (1 - 3 * t) - 2 * waist * t * omt * (1 - 2 * t)
    r = np.r_[d.root + (R - d.root) * flank, R * np.cos(arc)]
    dy = np.r_[np.full_like(t, d.shoulder - neck), h * np.cos(arc)]
    dr = np.r_[(R - d.root) * slope, -R * np.sin(arc)]
    # Reflect across the axis and reverse the parameter on the return leg.
    y, r = np.r_[y, y[-2::-1]], np.r_[r, -r[-2::-1]]
    dy, dr = np.r_[dy, -dy[-2::-1]], np.r_[dr, dr[-2::-1]]
    norm = np.hypot(dy, dr)
    radius = d.gauge * 0.5
    phase = (index + (0.5 if d.count % 2 == 0 else 0.0)) * np.pi / d.count
    u = np.linspace(0, 2 * np.pi, 8 if coarse else 12, endpoint=False)
    # Two orthogonal normals, in-plane first, then normal to the wire plane.
    a = r[:, None] + (dy / norm)[:, None] * radius * np.cos(u)
    b = radius * np.sin(u)
    c, s = np.cos(phase), np.sin(phase)
    return np.stack(
        (c * a + s * b, y[:, None] - (dr / norm)[:, None] * radius * np.cos(u), s * a - c * b),
        axis=-1,
    )


def _pieces(d, coarse):
    yield from _handle(d, coarse)
    for index in range(d.count):
        yield "chrome", _wire(d, index, coarse)


@lru_cache
def _rest(d):
    """Rest the heel and two neighboring wires on the same work surface."""
    pieces = [rings.reshape(-1, 3) for _, rings in _pieces(d, False)]
    grip, cage = pieces[0], np.vstack(pieces[2:])
    a, b = 0, 0.28
    for _ in range(34):
        slope = (a + b) / 2
        if (grip[:, 2] + slope * grip[:, 1]).min() > (cage[:, 2] + slope * cage[:, 1]).min():
            a = slope
        else:
            b = slope
    c = 1 / np.hypot(1, slope)
    s = slope * c
    matrix = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    points = np.vstack(pieces) @ matrix.T
    offset = (points.min(axis=0) + points.max(axis=0)) * 0.5
    offset[2] = points[:, 2].min()
    return matrix, offset


def _placed(d, points):
    r, shift = _rest(d)
    return points @ r.T - shift


def _surface(d, i):
    rings = _wire(d, i - 2, False) if i >= 2 else list(_handle(d, False))[i][1]
    return _strip(_placed(d, rings), ends=True)


def _shell(rings, gauge, first, end):
    # The native solid integrates moments at uniform density. Use a thinner
    # equivalent wall for the rubber grip and retain the exterior contacts.
    for i in range(first):
        yield rings[i : i + 2].reshape(-1, 3)
    inside = rings[first : end + 1].copy()
    radius = np.hypot(inside[:, :, 0], inside[:, :, 2])
    inside[:, :, [0, 2]] *= (1 - gauge / radius)[:, :, None]
    yield from (patch.reshape(-1, 3) for patch in _walls(rings[first : end + 1], inside))
    for i in range(end, len(rings) - 1):
        yield rings[i : i + 2].reshape(-1, 3)


def blocks(name):
    """Use a separate convex section between each consecutive pair of rings."""
    d = WHISKS[name]
    if d.soft:
        rubber = next(_handle(d, True))[1]
        ferrule = _turn([*_BAND[:4], (99.5, 10.86), (107.7, 10.86), *_BAND[4:6], _BAND[-1]], 16)
        groups = (
            _shell(rubber, 0.92, 4, len(rubber) - 2),
            _shell(ferrule, 0.8, 2, len(ferrule) - 2),
        )
    else:
        barrel = _turn(
            [_TUBE[i] for i in (0, 3, 4, 5, 7, 10)]
            + [(108, 9.78), (117, 9.78), _TUBE[11], _TUBE[-1]],
            16,
        )
        groups = (
            _shell(barrel, 0.50, 1, len(barrel) - 2),
            (_turn([_PLUG[0], _PLUG[-1]], 16).reshape(-1, 3),),
        )
    for i, sections in enumerate(groups):
        for group in sections:
            yield _placed(d, group), i
    for index in range(d.count):
        curve = _placed(d, _wire(d, index, True))
        for lower, upper in zip(curve[:-1], curve[1:], strict=True):
            yield np.vstack((lower, upper)), index + 2


def _grip(d, y):
    profile = (_BAND if y >= _BAND[0][0] else _SOFT) if d.soft else _TUBE
    return _placed(d, np.array([_curve(y, profile), y, 0]))


def _crown(d):
    return _placed(d, np.array([0, d.length, 0]))


class Whisk(Model):
    def __init__(self, d):
        super().__init__()
        self.spec = d
        self.mass = d.grams
        for i, (mat, rings) in enumerate(_pieces(d, False)):
            points = _placed(d, rings).reshape(-1, 3)
            lo, hi = points.min(axis=0), points.max(axis=0)
            self.add(mat, (lo + hi) / 2, hi - lo, "sculpt", _surface, (d, i))
        self.grasp(0)

    def asset(self, name, finish_override=None):
        a = super().asset(name, finish_override)
        d = self.spec
        grip = _grip(d, d.grip)
        handle = a.parts[2 if d.soft else 1]
        sites = []
        for sign, site in zip((-1, 1), a.sites, strict=True):
            pt = grip * [sign, 1, 1] * 0.001
            sites.append(replace(site, part=handle.name, offset=(pt - handle.center) / handle.half))
        loop = a.parts[3 + d.tiers.index(0)]
        tip = _crown(d) * 0.001
        sites.append(
            Site("crown", loop.name, ("whisk",), np.clip((tip - loop.center) / loop.half, -1, 1))
        )
        return replace(a, sites=tuple(sites))


@lru_cache
def recipe(name):
    return Whisk(WHISKS[name])
