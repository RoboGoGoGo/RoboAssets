"""Stamped cheese planes. Positions run in millimetres from the grip end to the nose."""

from dataclasses import dataclass, replace
from functools import lru_cache

import numpy as np

from ..construction import Block, Design, Stock
from ..flatware import _curve
from ..model import Site
from .forms import _strip
from .parts import Model
from .scoops import _with_grip

FRANMARA = "cheese_plane"
KONCIS = "pbr_koncis_cheese_plane"


@dataclass(frozen=True)
class Plane:
    length: float
    neck: float
    slot_start: float
    blade: float
    opening: float
    cutting_width: float
    gauge: float
    drop: float
    grip: float
    grams: float
    tube: bool = False

    def metadata(self, factor):
        """Blade coordinates from the model origin, with +Z up."""
        return {
            "shape": (
                "Rounded nose and cylindrical grip with rolled ends"
                if self.tube
                else "Twin picking points and an oval swaged grip"
            ),
            "materials": ["stainless steel"],
            "blade": {
                "width_mm": round(self.cutting_width * factor, 2),
                "drop_mm": round(self.drop * factor, 2),
                "slot_mm": [
                    round(n * factor, 2) for n in (self.opening, self.blade - self.slot_start)
                ],
                "center_mm": [0, round((self.blade - self.length / 2) * factor, 3), 0],
                "pull_axis": [0, -1, 0],
            },
        }


PLANES = {
    FRANMARA: Plane(215.9, 119.6, 156.25, 159.65, 53.2, 45.6, 1.08, 2.12, 115.8, 71.0),
    KONCIS: Plane(230.0, 119.0, 164.35, 170.05, 56.8, 47.8, 0.6, 2.32, 114.0, 54.0, True),
}


# KONCIS has a sealed cylinder with a rolled bead on each end. The
# handle rises toward the neck while resting on the heel and blade.
_SLOPE = np.deg2rad(4.8)
_C, _S = np.cos(_SLOPE), np.sin(_SLOPE)
_BARREL = np.array(
    [
        (0.0, 9.53),
        (0.04, 9.73),
        (0.11, 9.94),
        (0.27, 10.08),
        (0.46, 10.11),
        (0.67, 10.18),
        (0.93, 10.36),
        (1.14, 10.46),
        (1.34, 10.4),
        (1.47, 10.18),
        (1.64, 10.14),
        (1.77, 10.27),
        (1.93, 10.32),
        (120.65, 10.32),
        (120.9, 10.24),
        (121.04, 10.13),
        (121.21, 10.23),
        (121.38, 10.42),
        (121.6, 10.46),
        (121.87, 10.38),
        (122.05, 10.19),
        (122.17, 9.95),
        (122.22, 9.56),
    ]
)
_Y0 = np.max(_BARREL[:, 1] * _S - _BARREL[:, 0] * _C)
_Z0 = np.max(_BARREL[:, 1] * _C - _BARREL[:, 0] * _S)


def _barrel(path, sides):
    t, r = np.asarray(path)[:, :, None].transpose(1, 0, 2)
    angle = np.arange(sides) * 2 * np.pi / sides
    h = -r * np.sin(angle)
    return np.stack([r * np.cos(angle), _Y0 + t * _C - h * _S, _Z0 + t * _S + h * _C], axis=2)


def _smooth(v):
    t = np.clip(v, 0, 1)
    return t * t * (3 - 2 * t)


def _profile(d, y):
    """Half-width and centre height along the hollow grip."""
    if d.tube:
        return 10.32, _Z0 + (y - _Y0) * _S / _C
    radius = _curve(
        y,
        [
            (0, 1.8),
            (0.08, 2.93),
            (0.35, 4.98),
            (1.1, 6.98),
            (2.7, 8.6),
            (5, 9.9),
            (9, 11.07),
            (16, 11.58),
            (34, 11.91),
            (53, 12.0),
            (65, 11.89),
            (81, 11.20),
            (89, 10.61),
            (99, 9.62),
            (106, 8.53),
            (109.7, 7.84),
            (115.8, 7.68),
            (121.9, 7.52),
            (124.5, 6.22),
            (124.83, 6.08),
            (125.0, 5.72),
        ],
    )
    z = _curve(
        y,
        [
            (0, 9.8),
            (12, 9.45),
            (34, 9.21),
            (53, 9.24),
            (65, 9.35),
            (95, 10.2),
            (112, 10.84),
            (125, 11.14),
        ],
    )
    return radius, np.maximum(z, 0.77 * radius)


def _oval_rows(d):
    return np.unique(
        np.r_[
            np.linspace(0, 2.0, 15) ** 2,
            np.arange(4, 12, 0.72),
            np.arange(12, 109, 2.16),
            43.6,
            65.92,
            np.arange(109, 124, 0.72),
            16,
            34,
            53,
            65,
            81,
            89,
            99,
            106,
            109.7,
            d.grip,
            121.9,
            124.5,
            np.linspace(124.0, 125.0, 10),
        ].round(7)
    )


def _grip(d):
    """Closed stainless grip, oval and swaged or cylindrical with rolled ends."""
    if d.tube:
        return _strip(_barrel(_BARREL, 72), ends=True)
    y = _oval_rows(d)[:, None]
    r, z = _profile(d, y)
    phi = np.arange(64) * np.pi / 32
    return _strip(
        np.stack(
            [r * np.cos(phi), np.broadcast_to(y, (len(y), len(phi))), z - 0.77 * r * np.sin(phi)],
            axis=2,
        ),
        ends=True,
    )


def _stations(d, coarse):
    if d.tube:
        rows = [
            d.neck,
            124,
            134,
            138,
            141,
            143,
            148,
            155,
            158.5,
            161.7,
            d.slot_start,
            167.0,
            d.blade,
            171.4,
            173.0,
            176.0,
            185.0,
            199.0,
            211.0,
            220.0,
            223.0,
            225.0,
            227.0,
            229.0,
            230.0,
        ]
        if not coarse:
            rows = np.r_[
                rows,
                np.arange(122, 137, 1.0),
                np.arange(137, 144, 0.5),
                np.arange(144, 155, 1.0),
                np.arange(155, 161.7, 0.6),
                np.arange(161.7, 169, 0.28),
                np.arange(169, 173, 0.2),
                165.0,
                np.arange(173, 219, 2.4),
                np.arange(219, 229.6, 0.32),
                230 - np.linspace(0, 0.63, 14) ** 2,
            ]
        return np.unique(np.round(rows, 6))
    rows = [
        d.neck,
        125,
        132,
        138,
        141,
        143.4,
        144.9,
        145.7,
        146.25,
        147,
        147.8,
        149,
        151,
        154,
        d.slot_start,
        157.5,
        d.blade,
        162.45,
        165,
        171,
        183,
        199.0,
        205.0,
        210.0,
        212.5,
    ]
    if not coarse:
        rows = np.r_[
            rows,
            np.arange(121, 142, 1.05),
            np.arange(142, 149, 0.23),
            np.arange(149, d.slot_start, 0.6),
            np.linspace(d.slot_start, d.blade, 8),
            np.linspace(d.blade, 165.0, 19),
            np.arange(166, 211, 2.4),
            np.linspace(211, 212.5, 12),
        ]
    return np.unique(np.round(rows, 6))


def _plan(d, u, v):
    """Tapered nose with two shallow prongs for picking up a slice."""
    if d.tube:
        w = _curve(
            v,
            [
                (119, 6.86),
                (131, 6.84),
                (136, 7.06),
                (138, 7.56),
                (140, 8.9),
                (142, 11.25),
                (145, 15.58),
                (150, 23.45),
                (155, 31.42),
                (158.5, 35.87),
                (161.7, 37.49),
                (165, 38.32),
                (168, 38.13),
                (171, 37.35),
                (181, 34.0),
                (221, 20.86),
                (224, 19.42),
                (225, 18.33),
                (226, 16.8),
                (227, 14.39),
                (228, 11.41),
                (229, 7.78),
                (229.7, 4.45),
                (230, 2.10),
            ],
        )
        t = np.abs(u)
        blend = _smooth((v - 151) / 10.7) * _smooth((186 - v) / 15)
        inner = 0.7 * w + blend * (d.opening / 2 - 0.7 * w)
        x = np.sign(u) * (inner * np.minimum(t, 1) + (w - inner) * np.maximum(0, t - 1))
        # Two short round reliefs terminate the ground strip.
        side = _smooth((1.36 - t) / 0.36)
        round_end = side * _smooth((t - 0.935) / 0.065)
        lip = side * _smooth((t - 0.843) / 0.091)
        y = v + 1.65 * round_end * _smooth((v - 155) / (d.slot_start - 155)) * _smooth(
            (d.blade - v) / (d.blade - d.slot_start)
        )
        y += (
            (1.37 * lip - 1.95 * round_end)
            * _smooth((v - d.slot_start) / (d.blade - d.slot_start))
            * _smooth((180 - v) / (180 - d.blade))
        )
        return x, y
    w = _curve(
        v,
        [
            (d.neck, 5.83),
            (128, 5.96),
            (138, 5.92),
            (140, 6.02),
            (142, 6.8),
            (143.4, 8.12),
            (144.9, 11.35),
            (145.7, 17.6),
            (146.25, 25.4),
            (147, 30.55),
            (147.8, 32.8),
            (149, 34.95),
            (151, 37.04),
            (154, 38.75),
            (157.5, 39.35),
            (160, 39.16),
            (165, 37.76),
            (178, 33.21),
            (193, 27.84),
            (204, 23.78),
            (212.5, 20.74),
        ],
    )
    # The inner row stays straight through the slot. Blend the two bands
    # back together before the shoulders and at the nose.
    blend = _smooth((v - 146.25) / 6.5) * _smooth((175 - v) / 10)
    inner = 0.7 * w + blend * (d.opening / 2 - 0.7 * w)
    t = np.abs(u)
    span = inner * np.minimum(t, 1) + (w - inner) * np.maximum(0, t - 1)
    x = span * np.sign(u)
    toe = _smooth((v - 197) / 15.5)
    prong = _smooth((t - 1.37) / 0.33) * (1 - 0.077 * _smooth((t - 1.94) / 0.06))
    y = v + 3.4 * toe * prong
    # Continue the converging edges along the prongs without pinching
    # or reversing the transverse order of the sheet.
    x = x * (1 - 0.357 * (y - v) / w)
    # Curved relief at either end of the sharpened part of the slot.
    cut = _smooth((t - d.cutting_width / d.opening) / 0.106)
    corner = _smooth((t - 0.952) / 0.048)
    side = _smooth((1.42 - t) / 0.42)
    relief = (2.55 * cut - 0.82 * corner) * side
    y = y + relief * _smooth((v - d.slot_start) / (d.blade - d.slot_start)) * _smooth(
        (171.0 - v) / (171.0 - d.blade)
    )
    y = y + 0.55 * side * corner * _smooth((v - 153.2) / 3.05) * _smooth(
        (d.blade - v) / (d.blade - d.slot_start)
    )
    return x, y


def _section(d, y, u, v):
    """The leading sole rides on the cheese. The cutting lip projects below it."""
    radius = np.abs(u)
    if d.tube:
        gauge = _curve(v, [(119, 2.2), (132, 1.96), (145, 0.93), (157, d.gauge)])
        bottom = _curve(
            v,
            [
                (119, 18.79),
                (125, 18.77),
                (135, 15.13),
                (143, 9.38),
                (151, 4.96),
                (158.5, d.drop),
                (d.slot_start, d.drop),
                (d.blade, 0),
                (175, 0.27),
                (182, 0.17),
                (194, 0),
                (207, 0),
                (224, 0.46),
                (230, 0.89),
            ],
        )
        # Fold the sides up as the narrow shank flares out into the web.
        bottom += (
            1.04
            * _smooth((v - 121) / 10)
            * _smooth((155 - v) / 21)
            * _smooth((radius - 1.08) / 0.92)
        )
    else:
        gauge = _curve(
            v, [(d.neck, 4.12), (130, 2.96), (140, 1.92), (149, d.gauge), (212.5, d.gauge)]
        )
        bottom = _curve(
            v,
            [
                (d.neck, 8.88),
                (125, 9.06),
                (129, 8.16),
                (137, 5.02),
                (146.25, 2.69),
                (152, d.drop),
                (d.slot_start, d.drop),
                (d.blade, 0),
                (166, 0.26),
                (176, 0.2),
                (185, 0),
                (198, 0),
                (208, 0.4),
                (212.5, 0.77),
            ],
        )
    # Flatter regions at the cutting edge and under the toe locate the
    # steel on the table. Emboss the neck where it carries the load.
    bottom = bottom + 0.67 * _smooth((radius - 0.77) / 0.38) * _smooth(
        (v - d.slot_start) / (d.blade - d.slot_start)
    ) * _smooth((d.blade + 8.35 - v) / 8.35)
    if not d.tube:
        bottom = bottom + 0.34 * _smooth((y - 210) / 5.9)
    bevel = _smooth((y - d.blade) / 2.12)
    blade = (v >= d.blade) * (1 - _smooth((radius - 0.85) / 0.1))
    top = bottom + gauge * (1 - blade * (1 - bevel) * 0.91)
    top += 0.55 * _smooth((141 - v) / 10) * (1 - (radius / 2) ** 2)
    roll = np.minimum((top - bottom) * 0.35, 0.20) * _smooth((radius - 1.956) / 0.044)
    return bottom + roll, top - roll


def _grid(d, coarse=False):
    """Grid lines follow the throat, so no triangles cross the opening."""
    y = _stations(d, coarse)
    t = np.array([0, d.cutting_width / d.opening, 1.0, 1.72, 2.0])
    if not coarse:
        t = np.unique(
            np.r_[
                t,
                np.arange(0, 0.84, 0.21),
                0.77,
                0.81,
                np.linspace(0.84, 1, 13),
                np.linspace(1, 1.42, 9),
                np.linspace(1.46, 1.7, 3 if d.tube else 8),
                1.84,
                1.94,
                1.95,
                1.971,
                1.98,
                1.99,
                1.996,
            ]
        )
    u = np.r_[-t[:0:-1], t]
    a, b = np.meshgrid(u, y)
    x, v = _plan(d, a, b)
    low, high = _section(d, v, a, b)
    grid = np.arange(x.size).reshape(x.shape)
    keep = ~(
        (b[:-1, :-1] >= d.slot_start)
        & (b[:-1, :-1] < d.blade)
        & (a[:-1, :-1] >= -1)
        & (a[:-1, :-1] < 1)
    )
    i, j, k, end = (g[keep] for g in (grid[:-1, :-1], grid[:-1, 1:], grid[1:, 1:], grid[1:, :-1]))
    pairs = np.vstack([np.c_[i, j, k], np.c_[i, k, end]])
    xy = np.c_[x.ravel(), v.ravel()]
    return np.c_[xy, low.ravel()], np.c_[xy, high.ravel()], pairs


def _sheet(d):
    lo, hi, f = _grid(d)
    n = len(lo)
    # Close both the outside of the blank and the inside of the slot.
    all_edges = np.vstack((f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]))
    _, index, count = np.unique(
        np.sort(all_edges, axis=1), axis=0, return_index=True, return_counts=True
    )
    a, b = all_edges[index[count == 1]].T
    faces = np.vstack((f[:, ::-1], f + n, np.c_[a, b, b + n], np.c_[a, b + n, a + n]))
    ids, inverse = np.unique(faces, return_inverse=True)
    return np.vstack((lo, hi))[ids], inverse.reshape((-1, 3))


class CheesePlane(Model):
    def __init__(self, d):
        super().__init__()
        self.spec = d
        self.mass = d.grams
        # Inventory lookups need the bounds and sites but not the mesh. Sample
        # the extrema of the grip and the pressing at the same stations as
        # the visual builder. Keep the full triangulation lazy.
        if d.tube:
            points = _barrel(_BARREL, 4).reshape(-1, 3)
            lo, hi = points.min(0), points.max(0)
        else:
            y = _oval_rows(d)
            r, z = _profile(d, y)
            lo = np.array([-r.max(), y.min(), (z - 0.77 * r).min()])
            hi = np.array([r.max(), y.max(), (z + 0.77 * r).max()])
        self.grasp(self.add("pan_steel", (lo + hi) / 2, hi - lo, "sculpt", _grip, (d,)))
        u, v = np.meshgrid([0.0, 1.0, 1.72, 2.0], _stations(d, False))
        x, y = _plan(d, u, v)
        lower, upper = _section(d, y, u, v)
        lo = np.array([-x.max(), y.min(), lower.min()])
        hi = np.array([x.max(), y.max(), upper.max()])
        self.add("steel", (lo + hi) / 2, hi - lo, "sculpt", _sheet, (d,))

    def asset(self, name, finish_override=None):
        a = super().asset(name, finish_override)
        d = self.spec
        half, z = _profile(d, d.grip)
        a = _with_grip(a, a.parts[1], d.grip, z, half)
        head = a.parts[2]
        point = np.array([0, d.blade - d.length / 2, 0.0]) * 0.001
        slide = Site(
            "blade", head.name, ("slide",), np.clip((point - head.center) / head.half, -1, 1)
        )
        return replace(a, sites=(*a.sites, slide))


@lru_cache
def recipe(name):
    return CheesePlane(PLANES[name])


def design(name):
    """Keep the cutlery entry point and build its envelope from the pressing."""
    tool = recipe(name)
    m = tool.asset(name)
    blocks = []
    for i, p in enumerate(m.parts[1:]):
        stock = Stock("steel", p.finish, p.friction)
        x, y, z = tool.shapes[i].center
        w, length, h = tool.shapes[i].size
        blocks.append(Block(stock, w, length, h, x, y, z - h / 2, name=p.name))
    return Design(
        "cutlery", "kitchen", ("slide", "grasp"), tool.mass, tuple(blocks), (), None, sites=m.sites
    )


def _grip_contact(d):
    """A drawn hollow grip with closed ends. Match the mass distribution."""
    if d.tube:
        end = 122.22
        yield _barrel([(0, 9.53), (0.45, 10.11)], 16)
        yield _barrel([(end - 0.45, 10.41), (end, 9.56)], 16)
        stations = [
            (0.45, 10.11),
            (1.14, 10.46),
            (1.93, 10.32),
            (120.65, 10.32),
            (end - 0.45, 10.41),
        ]
        outer = _barrel(stations, 16)
        inside = _barrel([(y, r - 0.43) for y, r in stations], 16)
        yield from _walls(outer, inside)
        return
    y = np.array(
        [0, 0.35, 1.1, 2.7, 5, 9, 16, 34, 53, 65, 81, 89, 99, 106, 109.7, d.grip, 121.9, 124.5, 125]
    )
    phi = np.arange(16) * np.pi / 8
    r, z = _profile(d, y)

    def rings(wall):
        size = (r - wall)[:, None]
        return np.stack(
            [
                size * np.cos(phi),
                np.broadcast_to(y[:, None], (len(y), len(phi))),
                z[:, None] - 0.77 * size * np.sin(phi),
            ],
            axis=2,
        )

    outside, inside = rings(0), rings(0.63)
    yield outside[:2]
    yield outside[-2:]
    yield from _walls(outside[1:-1], inside[1:-1])


def _walls(outside, inside):
    for i in range(1, len(outside)):
        for j in range(outside.shape[1]):
            yield np.stack(
                [
                    np.stack((a[j - 1], a[j], b[j], b[j - 1]))
                    for a, b in zip(outside[i - 1 : i + 1], inside[i - 1 : i + 1], strict=True)
                ]
            )


def blocks(name):
    """Each triangle retains its top and underside. Keep the slot open."""
    d = PLANES[name]
    origin = np.array([0, d.length / 2, 0])
    for q in _grip_contact(d):
        yield q.reshape(-1, 3) - origin, 0
    lo, hi, f = _grid(d, True)
    for i in f:
        yield np.vstack((lo[i], hi[i])) - origin, 1
