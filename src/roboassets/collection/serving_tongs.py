"""IKEA TILLÄMPAD 905.782.09. One implement from the two-pack, in millimetres."""

from functools import lru_cache
from itertools import pairwise

import numpy as np

from ..flatware import _curve
from ..model import Joint, Part, Spring
from .forms import _turn
from .tong_forms import (
    Pair,
    _annulus,
    _bridge,
    _closed,
    _level,
    _punched,
    _radial,
    _round,
    _seal,
    mounted,
    opening,
    rotate,
)

TILLAMPAD = "pbr_tillampad_grill_tongs"
MASS = 25
LAND = 64.0
HALF = 10.15
ANGLE = np.deg2rad(18.12)
END = 172.35
WIRE = 0.98
RING = 85.65
PULL = RING - 2.76
HEIGHT = 7.21
EDGE = 11.57
FILLET = 2.12
GAUGE = 0.34

# The grips are folded sheet with the opening towards the other arm.
# Offset the webs at the pivot so the two cheeks nest.
OUTLINE = (
    (-7.21, 8.18),
    (0, 8.48),
    (13, 8.99),
    (18.4, 9.08),
    (22.5, 9.13),
    (48, 9.89),
    (57.0, HALF),
    (72.0, HALF),
    (84.9, 10.48),
    (101, 10.50),
    (107, 10.56),
)


def _channel(levels, sign):
    y = np.asarray(levels)[:, None]
    t = GAUGE / 2
    x = _curve(y, OUTLINE) - t
    height = _curve(y, [(-7.21, 4.93), (16.04, 4.93), (22.6, 4.40), (107, 4.41)]) - t
    height += sign * 0.30 * _curve(y, [(-7.21, 1), (14, 1), (22.7, 0)])
    lip = _curve(
        y, [(-7.21, 0.55), (13, 0.55), (17, 1.2), (19.64, 2.85), (23.20, 4.74), (107, 4.77)]
    )
    r = _curve(y, [(-7.21, 0.47), (15, 0.47), (23.0, 1.54), (107, 1.54)])
    phi = np.linspace(0, np.pi / 2, 8)[1:]
    xx = np.column_stack(
        (
            np.repeat(x, 4, axis=1),
            x - r + r * np.cos(phi),
            x - r + (r - lip) * np.linspace(0, 1, 5)[1:],
        )
    )
    zz = np.column_stack(
        (
            (height - r) * np.linspace(0, 1, 4),
            height - r + r * np.sin(phi),
            np.repeat(height, 4, axis=1),
        )
    )
    xx = np.column_stack((xx[:, 1:][:, ::-1], xx))
    zz = np.column_stack((-zz[:, 1:][:, ::-1], zz))
    pts = np.stack((xx, np.broadcast_to(y, xx.shape), zz), axis=2)
    outward = np.cross([0.0, 1.0, 0.0], np.gradient(pts, axis=1))
    delta = outward * (t / np.linalg.norm(outward, axis=2)[:, :, None])
    return pts + delta, pts - delta


def _cheek(sign, face):
    phi = np.linspace(0, 2 * np.pi, 120, endpoint=False)
    p = _radial(
        [
            (8.25, 0),
            (8.54, 9.1),
            (8.76, 15.93),
            (8.47, 19.58),
            (6.78, 18.96),
            (0.41, 16.62),
            (-6.53, 8.85),
            (-6.98, 7.70),
            (-6.88, 6.37),
            (-5.54, -3.78),
            (-4.41, -6.48),
            (-0.6, -7.41),
            (3.6, -7.65),
            (7.86, -7.02),
            (8.04, -5.74),
        ],
        phi,
    )
    p[:, 0] = np.minimum(p[:, 0], _curve(p[:, 1], OUTLINE) - 0.16)
    bore = 1.64 * np.column_stack([np.cos(phi), np.sin(phi)])
    return _punched(p, bore, face * (4.89 + sign * 0.30), 0.40)


def _rivet():
    section = [
        (5.56, 1.45),
        (5.62, 2.26),
        (5.69, 2.35),
        (5.83, 2.36),
        (6.05, 2.22),
        (6.21, 1.95),
        (6.37, 1.44),
        (6.45, 0.63),
    ]
    return _round([(-z, r) for z, r in section[::-1]] + section)


def _loop(n, sides):
    # Centreline around the arms. A closed loop leaves clear air between
    # the rails and slides towards the pin as the stored pair is released.
    phi = (np.arange(sides) * 2 * np.pi / sides)[None, :]
    bends = []
    for i, (x, z) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        corner = (i + np.linspace(0, 1, n + 1))[:, None] * np.pi / 2
        radius = FILLET + WIRE * np.cos(phi)
        xx = x * (EDGE - FILLET) + radius * np.cos(corner)
        zz = z * (HEIGHT - FILLET) + radius * np.sin(corner)
        yy = np.broadcast_to(RING + WIRE * np.sin(phi), xx.shape)
        bends.extend(np.stack((xx, yy, zz), axis=2))
    return bends


def _collar():
    rings = _loop(11, 20)
    return _annulus(rings)


# Polyamide neck, crown and toe. The radiused bead is interrupted by the
# scallops at the food end. The dark groove is molded into the outside face.
NECK = 99.60
WIDTH = (
    (NECK, 4.68),
    (99.84, 5.45),
    (100.36, 5.9),
    (101.04, 6.08),
    (112.42, 6.08),
    (114.72, 6.35),
    (117.42, 7.7),
    (120.75, 8.87),
    (126, 9.63),
    (135, 10.35),
    (142, 10.51),
    (149, 10.28),
    (155, 9.37),
    (161, 8.16),
    (166.22, 6.46),
    (169.54, 4.60),
    (171.37, 2.91),
    (172.18, 1.5),
    (END, 0.51),
)
BACK = (
    (NECK, 11.14),
    (99.81, 11.66),
    (100.52, 12.09),
    (102.21, 12.32),
    (111.30, 12.36),
    (116.1, 12.35),
    (125.5, 12.03),
    (137.3, 11.07),
    (148.46, 9.54),
    (158.54, 7.43),
    (164.4, 5.57),
    (169.7, 3.64),
    (171.84, 2.77),
    (END, 2.29),
)
RIM = (
    (NECK, 5.69),
    (99.86, 5.19),
    (100.83, 4.91),
    (111, 5.25),
    (114.0, 5.61),
    (116.9, 6.33),
    (121.0, 6.13),
    (130, 5.12),
    (138, 4.17),
    (147, 3.32),
    (157.54, 2.32),
    (164.99, 1.77),
    (169.65, 1.37),
    (171.83, 0.92),
    (END, 0.81),
)
BOW = (
    (NECK, 0.31),
    (111.0, 0.32),
    (116.0, 2.82),
    (119.0, 3.18),
    (128.0, 3.46),
    (137, 3.18),
    (147.0, 2.79),
    (156, 2.08),
    (164.0, 1.35),
    (170.0, 0.44),
    (END, 0.10),
)


def _cup(levels):
    y = np.array(levels)[:, None]
    # Soft edge transition around the thumb of each scallop.
    wave = np.cos((y - 119.8) * (2 * np.pi / 7.82))
    flank = (
        (1 - wave)
        * 0.5
        * _curve(
            y, [(113.0, 0), (119.0, 0.90), (139.0, 1.0), (156.0, 0.89), (169.0, 0.35), (171.0, 0)]
        )
    )
    width = _curve(y, WIDTH) - 1.00 * flank
    r = np.minimum(_curve(y, [(NECK, 0.63), (161, 0.63), (171.0, 0.37), (END, 0.28)]), 0.33 * width)
    # Keep rings on both shoulders of the embossed rib as the cup narrows.
    half = width - r
    extent = np.clip(2.08 + 0.017 * (y - 140.9), 0.6, None)
    center = 0.33
    radius = np.minimum(extent, 0.47 * half)
    ribs = [0.30, 0.5, 0.65, 0.77, 0.83, 0.885, 0.935, 0.98, 1.025, 1.055, 1.085, 1.15]
    lanes = np.r_[ribs, np.linspace(0.0, 1.0, 6)[1:] + 1.15]

    def row(sign):
        shoulder = radius * np.minimum(lanes, 1.15)
        flank = (half - sign * center - 1.15 * radius) * np.maximum(0.0, lanes - 1.15)
        target = center + sign * (shoulder + flank)
        weight = _curve(y, [(117, 0), (123, 1), (158, 1), (165, 0)])
        return (1.0 - weight) * np.arange(1.0, 18.0) / 17.0 * half * sign + weight * target

    # Keep the nominal contact point on the equator.
    middle = np.column_stack((row(-1)[:, ::-1], np.zeros_like(y), row(1)))
    edge = np.sin(np.linspace(0, np.pi / 2, 5)[1:])
    z = np.column_stack((-width + r - r * edge[::-1], middle, width - r + r * edge))
    chamfer = (
        r
        * np.r_[
            1 - np.sqrt(1 - edge[::-1] ** 2), np.zeros(middle.shape[1]), 1 - np.sqrt(1 - edge**2)
        ]
    )
    u = z / width
    x0 = _curve(y, BACK)
    bow = _curve(y, BOW)
    outer = x0 - bow * u**2
    mid = x0 - _curve(
        y,
        [
            (NECK, 5.63),
            (100.4, 7.15),
            (104.0, 7.13),
            (110.0, 6.99),
            (115.0, 3.73),
            (119, 2.88),
            (129.0, 2.34),
            (160, 2.14),
            (170, 1.7),
            (END, 1.42),
        ],
    )
    # Turn the lip more tightly near the heel than at the tip.
    lip = _curve(y, RIM) + 0.72 * flank
    inner = mid + (lip - mid) * u**2
    # Rounded tapered emboss, recessed on the metal-facing back.
    groove = ((y - 140.9) / 16.49) ** 8 + ((z - center) / extent) ** 4
    basin = _curve(groove, [(0, 1), (0.43, 0.96), (0.96, 0.35), (1.34, 0)])
    inner -= 0.63 * basin
    outer -= 1.36 * basin
    outer -= chamfer
    inner += chamfer
    yy = np.broadcast_to(y, outer.shape)
    return np.stack((outer, yy, z), axis=2), np.stack((inner, yy, z), axis=2)


def _pad():
    levels = np.unique(
        np.concatenate(
            [
                np.linspace(NECK, END, 143),
                np.linspace(122.45, 126.42, 15),
                np.linspace(155.42, 159.41, 15),
                *(np.array(s)[:, 0] for s in (WIDTH, BACK, RIM, BOW)),
            ]
        )
    )
    return _seal(*_cup(levels))


MEMBERS = ("fixed", "release") + ("left",) * 4 + ("right",) * 4
COATS = ("pan_steel", "pan_steel") + ("steel", "black", "steel", "steel") * 2


@lru_cache
def sections():
    parts = [_rivet(), _collar()]
    for side in (-1, 1):
        levels = np.unique(
            np.r_[np.linspace(-7.21, 24, 29), np.linspace(24, 107, 22), np.array(OUTLINE)[:, 0]]
        )
        for v, f in (_seal(*_channel(levels, side)), _pad(), _cheek(side, -1), _cheek(side, 1)):
            parts.append(_closed(v * [side, 1, 1], f))
    return parts


def released(index, angle, slide):
    v, f = sections()[index]
    label = MEMBERS[index]
    if label == "release":
        v = v - [0.0, slide, 0.0]
    if label in ("left", "right"):
        v = v @ rotate(angle, -1 if label == "left" else 1).T
    return v, f


@lru_cache
def base():
    # The pivot cap and the two lower scallops support the free tool.
    ring = sections()[0][0]
    pad = sections()[3][0]
    s = 0.0
    for _ in range(4):
        x = ring[np.argmin(ring[:, 2] + s * ring[:, 1])]
        s = float(np.max((x[2] - pad[:, 2]) / (pad[:, 1] - x[1])))
    c = 1 / np.hypot(1, s)
    rot = np.array([[1.0, 0, 0], [0, c, -s * c], [0, s * c, c]])
    p = np.vstack([v for v, f in sections()]) @ rot.T
    root = (p.min(axis=0) + p.max(axis=0)) / 2
    root[2] = p[:, 2].min()
    return rot, root


def place(points):
    rotation, root = base()
    return np.asarray(points) @ rotation.T - root


@lru_cache
def _mesh(i):
    v, f = sections()[i]
    return place(v), f


def _bands(skins, lanes):
    outer, inner = skins
    for a, b in pairwise(lanes):
        yield from _bridge(np.stack((outer[:, a], outer[:, b], inner[:, b], inner[:, a]), axis=1))


def _pad_levels():
    # Capture every valley as well as every lobe, including the two points
    # that support the resting pair.
    v = sections()[3][0]
    low = v[np.argmin(place(v)[:, 2]), 1]
    levels = np.unique(
        np.r_[
            NECK,
            100.52,
            104,
            110,
            113,
            116.0,
            119.8 + 3.91 * np.arange(13),
            low,
            169.6,
            171.37,
            172.18,
            END,
        ]
    )
    return levels


def blocks():
    """Open rails, a sliding wire loop and concave fluted tips."""
    pin = _turn(
        [
            (-6.45, 0.63),
            (-6.18, 2.03),
            (-5.76, 2.36),
            (-5.59, 1.45),
            (5.59, 1.45),
            (5.76, 2.36),
            (6.18, 2.03),
            (6.45, 0.63),
        ],
        24,
    )
    for pts in _bridge(pin):
        yield place(pts[:, [0, 2, 1]]), 0
    band = _loop(4, 12)
    for pts in _bridge(np.array([*band, band[0]])):
        yield place(pts), 1
    for sign, idx in [(-1, 2), (1, 6)]:
        levels = [-7.21, 0, 5, 11, 15, 17, 19.64, 23.2, 38, 48, 57.0, 64.0, 72.0, 84.9, 99.0, 107]
        for pts in _bands(_channel(levels, sign), [0, 4, 7, 11, 14, 17, 21, 24, 28]):
            yield place(pts * [sign, 1, 1]), idx
        for pts in _bands(
            _cup(_pad_levels()), [0, 2, 4, 6, 8, 10, 16, 21, 26, 32, 34, 36, 38, 40, 42]
        ):
            yield place(pts * [sign, 1, 1]), idx + 1
        for face in (-1, 1):
            z = face * (4.89 + sign * 0.30)
            edge = np.array(
                [
                    [-6.6, 7.15],
                    [-4.38, -6.20],
                    [2.53, -7.42],
                    [7.65, -6.81],
                    [8.12, 0],
                    [8.64, 8.95],
                    [8.63, 18.91],
                    [0.56, 16.21],
                ]
            )
            inner = 1.84 * edge / np.linalg.norm(edge, axis=1)[:, None]
            for i in range(len(edge)):
                p = np.array([edge[i - 1], edge[i], inner[i], inner[i - 1]])
                yield (
                    place(np.vstack([_level(p, z - 0.20), _level(p, z + 0.20)]) * [sign, 1, 1]),
                    idx + (2 if face < 0 else 3),
                )


def jaw_gap(angle):
    """Minimum opening between tips measured past the sleeve."""
    if not 0 <= angle <= ANGLE:
        raise ValueError("Angle outside jaw stops")
    v = sections()[7][0]
    return float(2 * np.min(v[v[:, 1] >= 116.0] @ rotate(angle, 1)[0]))


@lru_cache
def recipe():
    edge = _cup([139.35])[1][0, 21]
    return Pair(
        MASS,
        COATS,
        _mesh,
        place,
        (
            (2, "left_side", "grasp", [-HALF, LAND, 0]),
            (6, "right_side", "grasp", [HALF, LAND, 0]),
            (1, "collar", "unlock", [0, RING + WIRE, HEIGHT]),
            (3, "left_jaw", "pinch", edge * [-1, 1, 1]),
            (7, "right_jaw", "pinch", edge),
        ),
    )


def coordinates(slide, angle):
    """Move the wire collar to the hinge before opening either arm."""
    return opening(linkage()[0].travel, ANGLE, slide, angle)


@lru_cache
def linkage():
    rotation, _ = base()
    pivot = place([0, 0, 0]) * 0.001
    release = Joint(
        "release",
        -rotation[:, 1],
        PULL * 0.001,
        place([0, RING + WIRE, HEIGHT]) * 0.001,
        damping=0.23,
        resistance=0.43,
    )
    jaws = tuple(
        Joint(
            key,
            -s * rotation[:, 2],
            float(ANGLE),
            place([s * HALF, LAND, 0]) * 0.001,
            pivot,
            damping=0.00044,
            resistance=0.00016,
            spring=Spring(0.092, rest=float(ANGLE + 0.012), damping=0.0025),
        )
        for key, s in (("left", -1), ("right", 1))
    )
    return release, *jaws


def _fixtures(parts):
    """Primitive-only contacts and mass estimates for the fixed-pin rig."""

    def piece(key, n, center, size, grams=0):
        p = parts[n]
        return Part(
            key,
            place(center) * 0.001,
            np.array(size) * 0.001,
            p.finish,
            p.link,
            mass=grams * 0.001,
            friction=0.55 if n in (3, 7) else 0.34,
            visible=False,
        )

    yield piece("axle", 0, [0, 0, 0], [2.89, 2.89, 12.5])
    for sign, n in [(-1, 2), (1, 6)]:
        key = MEMBERS[n] + "_"
        yield piece(key + "bar", 1, [0, RING, sign * HEIGHT], [19.0, 2 * WIRE, 2 * WIRE], 0.53)
        yield piece(key + "bend", 1, [sign * EDGE, RING, 0], [2 * WIRE, 2 * WIRE, 12.44], 0.33)
        yield piece(key + "heel", n, [8.28 * sign, 4.9, 0], [1.03, 24.19, 9.06], 2.75)
        for i, y in enumerate((29.95, 56.0, 84.0)):
            yield piece(
                key + str(i),
                n,
                [sign * ((HALF if i == 1 else _curve(y, OUTLINE)) - 2.13), y, 0],
                [4.26, (24.7, 27.29, 27.93)[i], 8.65],
                1.15,
            )
        yield piece(key + "sleeve", n + 1, [sign * 8.68, 107.1, 0], [6.65, 14.4, 10.87], 1.38)
        for i, y in enumerate((120, 131.54, 143.0, 154.0, 164.65)):
            x = _curve(y, BACK)
            yield piece(
                key + "tip_" + str(i),
                n + 1,
                [sign * (x - 1.72), y, 0],
                [2.8, 10.49, 2 * _curve(y, WIDTH) - 1.71],
                0.73,
            )


@lru_cache
def squeeze_rig():
    return mounted(recipe().asset(TILLAMPAD), MEMBERS, _fixtures, linkage())


def metadata(factor):
    result = {
        "shape": "Serving tongs with a sliding wire collar and scalloped tips",
        "materials": ["stainless steel", "polyamide"],
        "units_per_pack": 2,
        "jaw_gap_mm": round(jaw_gap(0) * factor, 3),
    }
    if factor == 1:
        result["mechanism"] = {
            "joint": "release",
            "fidelity": "L2",
            "travel_mm": round(PULL, 3),
            "open_gap_mm": round(jaw_gap(ANGLE), 3),
            "arms": ["left", "right"],
            "travel_rad": float(ANGLE),
            "spring_return": True,
        }
    return result
