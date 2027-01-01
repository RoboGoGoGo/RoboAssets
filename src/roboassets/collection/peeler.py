"""Bent stainless potato peeler, dimensions in millimetres along the handle axis."""

from dataclasses import replace
from functools import lru_cache

import numpy as np

from ..model import Asset, Joint, Part, Site
from .forms import _strip, _turn
from .parts import Model

VARDAGEN = "ikea_00578322"
LENGTH = 180.0
ROOT = np.array([0, LENGTH / 2, -8.45])
# Bent loop, section width and clearance at the two necks.
HEEL = 16.32
NOSE = 97.26
HEEL_RAD = 13.66
END_RAD = 10.57
HALF = 8.45
STOCK = 0.36
SHAFT = 1.62
BORE = 1.88
GRIP = 75
PIVOT = np.array([0, 107.96, 0])
SLOT = (118.38, 168.38)
EDGE = 2.49
GAUGE = 0.64
ANGLE = np.deg2rad(25.0)
BLADE_CENTER = sum(SLOT) / 2


def _wall(tiles):
    """Two layers of a pressing with a closed lip at every unpaired edge."""
    pos = []
    faces = []
    index = {}
    border = {}
    for tile in tiles:
        tile = np.asarray(tile)
        ids = []
        for pair in tile:
            key = tuple(pair[0].round(6))
            if key not in index:
                index[key] = len(pos)
                pos.extend(pair)
            ids.append(index[key])
        for i in range(1, len(ids) - 1):
            j, k = ids[i : i + 2]
            faces.append((ids[0], j, k))
            faces.append((ids[0] + 1, k + 1, j + 1))
        for a, b in zip(ids, ids[1:] + ids[:1], strict=True):
            if (b, a) in border:
                del border[b, a]
            else:
                assert (a, b) not in border, (a, b)
                border[a, b] = True
    for a, b in border:
        faces.extend(((a, a + 1, b + 1), (a, b + 1, b)))
    return np.array(pos), np.array(faces)


def _tiles(grid):
    for row, next_row in zip(grid[:-1], grid[1:], strict=True):
        for j in range(len(row) - 1):
            yield np.stack((row[j], next_row[j], next_row[j + 1], row[j + 1]))


def curved_pressing(coarse, *, opening, shoulder, half_width, at_rest, pivot, normal, edge=EDGE):
    """Folded end bridges, rounded slot corners and two ground edges."""
    n = 3 if coarse else 11
    radius = 2.01

    def section(x, y, dr):
        crown = -2.95 + 8.36 * (1 - np.sqrt(1 - (0.89 * y / 7.22) ** 2))
        u = np.clip((abs(x) - (shoulder - 1.7)) / 3.07, 0, 1)
        z = crown + (-0.30 + 0.05 * (y / half_width) ** 2 - crown) * u * u * (3 - 2 * u)
        return np.array([[x, y, z], [x, y, z + 0.12 + 0.52 * min(1.0, dr / 0.91)]])

    def strip(x, a):
        w = half_width - 1.37 * (1 - np.sqrt(max(0, 1 - (max(0, abs(x) - shoulder) / 1.37) ** 2)))
        dist = max(0, abs(x) - opening)
        return [
            section(x, y, np.hypot(y - a, dist))
            for y in np.r_[a, a + 0.92, np.linspace(a + 1.32, w, n)]
        ]

    def end(x):
        a = edge - radius
        return [
            section(x, y, abs(x) - opening) for y in np.linspace(0, a, 2 if coarse else 4)
        ] + strip(x, a)[1:]

    corner = [
        strip(opening - radius * (1 - np.cos(t)), edge - radius + radius * np.sin(t))
        for t in np.linspace(0, np.pi / 2, n + 1)
    ]
    middle = [np.array(row) * [-1, 1, 1] for row in corner] + corner[::-1]
    flank = [
        end(x)
        for x in np.r_[
            np.linspace(opening, shoulder, n),
            shoulder + 1.37 * np.sin(np.linspace(0, np.pi / 2, n + 1)[1:]),
        ]
    ]

    def opposite(tile):
        return tile - 2 * ((tile - pivot) @ normal)[..., None] * normal

    for tile in _tiles(middle):
        yield at_rest(tile[::-1])
        yield opposite(at_rest(tile))
    for tile in _tiles(flank):
        for side in (-1, 1):
            for lip in (-1, 1):
                part = at_rest(tile[:: -side * lip] * [side, 1, 1])
                yield part if lip > 0 else opposite(part)


def _turnback(tip, coarse):
    """Half of a pressed return. Preserve the pierced journal on the axis."""
    r, center, inner = (END_RAD, NOSE, 6.18) if tip else (HEEL_RAD, HEEL, 9.56)
    sweep = np.arccos(1 - (r - inner) / (r - 4.38))
    direction = 1 if tip else -1
    rc = r - 4.38
    x0, z0 = 3.52, 3.61

    def arc(a, b):
        # The two surface layers use the same angle outside the pivot bore.
        v = np.array([0, STOCK])
        rho = r - rc * (1 - np.cos(b)) - v * np.cos(b)
        return np.column_stack(
            (rho * np.sin(a), center + direction * rho * np.cos(a), (HALF - v) * np.sin(b))
        )

    def drill(t):
        x, z = BORE * np.array([np.cos(t), np.sin(t)])
        v = np.array([0, STOCK])
        b = np.arcsin(z / (HALF - v))
        rho = r - rc * (1 - np.cos(b)) - v * np.cos(b)
        return np.column_stack(
            (np.full(2, x), center + direction * np.sqrt(rho**2 - x * x), np.full(2, z))
        )

    # Square patch in angular coordinates around the circular bearing.
    n = 2 if coarse else 7
    a0, b0 = np.arcsin(x0 / r), np.arcsin(z0 / HALF)
    aa = np.linspace(0, a0, n + 1)
    bb = np.linspace(0, b0, n + 1)
    aa2 = np.linspace(a0, np.pi / 2, 6 if coarse else 25)
    bb2 = np.linspace(b0, sweep, 3 if coarse else 8)
    for a, b in ((aa2, np.r_[bb, bb2[1:]]), (aa, bb2)):
        yield from _tiles([[arc(u, v) for v in b] for u in a])
    # Fan from the bore to the square. The bore goes all the way through both walls.
    corner = [arc(a0, v) for v in bb] + [arc(u, b0) for u in aa[-2::-1]]
    hole = [drill(t) for t in np.linspace(0, np.pi / 2, 2 * n + 1)]
    yield from _tiles([hole, corner])


def _width(y):
    t = (y - HEEL) / (NOSE - HEEL)
    return HEEL_RAD + (END_RAD - HEEL_RAD) * t


def _roll(y):
    if y <= 26.12:
        t = np.clip((y - HEEL) / (26.12 - HEEL), 0, 1)
        inset = 4.38 + (9.56 - 4.38) * np.sqrt(max(0, 1 - t * t))
    elif y >= 93.31:
        t = np.clip((NOSE - y) / (NOSE - 93.31), 0, 1)
        inset = 4.38 + (6.18 - 4.38) * np.sqrt(max(0, 1 - t * t))
    else:
        inset = 4.38
    r = _width(y)
    return np.arccos(np.clip((inset - 4.38) / (r - 4.38), 0, 1))


def _rail(coarse):
    t = np.sin(np.linspace(0, np.pi * 0.5, 5 if coarse else 15)) ** 0.75
    y = np.r_[HEEL + (26.12 - HEEL) * t, 50.0, GRIP, NOSE - (NOSE - 93.31) * t[::-1]]
    f = np.arange(3 if coarse else 8) / (2 if coarse else 7)
    r = np.array([0, STOCK])
    rows = []
    for s in y:
        w = _width(s) - 4.38
        half = np.arcsin(3.61 / HALF)
        angles = np.r_[f * half, half + f[1:] * (_roll(s) - half)]
        rows.append(
            [
                np.column_stack((4.38 + (w - r) * np.cos(a), np.full(2, s), (HALF - r) * np.sin(a)))
                for a in angles
            ]
        )
    yield from _tiles(rows)


def _handle(coarse):
    # Quarter panels share seams exactly at both openings, including their bore rims.
    for patches, order in (
        (_turnback(False, coarse), 1),
        (_rail(coarse), 1),
        (_turnback(True, coarse), -1),
    ):
        for tile in patches:
            for x in (-1, 1):
                for z in (-1, 1):
                    yield tile[:: order * x * z] * [x, 1, z]


def _spindle(coarse):
    # Axial rivet with an upset cap, slim central pin and rolled sleeve at the blade.
    profile = [
        (0, 1.18),
        (0.12, 1.77),
        (0.31, 2.01),
        (0.66, 2.21),
        (1.33, 2.32),
        (2.08, 2.29),
        (2.28, 2.08),
        (2.37, 1.84),
        (2.37, SHAFT),
        (93.5, SHAFT),
        (93.5, 2.28),
        (93.91, 2.5),
        (106.41, 2.5),
        (106.78, 2.25),
        (106.78, SHAFT),
        (110.18, SHAFT),
    ]
    return _turn(profile, 12 if coarse else 48)


def _blade(coarse):
    """Slightly dished carrier, two opposed cutting lips and a tapered eye remover."""
    lower, upper = SLOT
    n = 3 if coarse else 10
    radius = 0.67
    t = np.linspace(0, np.pi / 2, n + 1)

    def profile(y):
        if y < 114:
            u = (y - 108.39) / (114 - 108.39)
            return 1.88 + (7.22 - 1.88) * np.sin(u * np.pi / 2)
        if y <= 166.9:
            return 7.22
        return max(0.15, 7.22 * np.sqrt(max(0, 1 - ((y - 166.9) / 13.1) ** 1.62)))

    def section(y, x, dr):
        f = np.clip((y - 108.39) / 6, 0, 1)
        f = f * f * (3 - 2 * f)
        w = profile(y)
        g = np.sqrt(1 - (0.89 * x / 7.22) ** 2) - 1
        # Grind the cavity face towards the outer edge of the section.
        z = -0.37 + f * (-2.58 - 8.36 * g)
        z += 0.06 * (1 - f) * (x / w) ** 2
        return np.array([[x, y, z], [x, y, z + 0.12 + (GAUGE - 0.12) * min(1.0, dr / 0.91)]])

    # The lip runs to the radiused corners on the short bridges.
    def strip(y, slot):
        a = min(w := profile(y), slot)
        d = max(0, lower - y, y - upper)
        h = min(1, (w - a) * 0.4)
        return [
            section(y, x, np.hypot(x - a, d))
            for x in np.r_[a, a + 0.92 * h, np.linspace(a + 1.32 * h, w, 3 if coarse else 11)]
        ]

    def end(y):
        a = min(EDGE - radius, profile(y) * 0.55)
        d = max(0, lower - y, y - upper)
        return [section(y, x, d) for x in np.linspace(0, a, 2 if coarse else 7)] + strip(y, a)[1:]

    cap = np.linspace(0, 1, 5 if coarse else 14)
    butt = [end(y) for y in np.r_[108.39 + cap * 5.61, lower - 1, lower]]
    tail = [end(y) for y in np.r_[upper, upper + 1, 169.5 + 10.5 * np.sin(np.pi * 0.5 * cap)]]
    radiused = [
        strip(lower + radius * (1 - np.cos(a)), EDGE - radius + radius * np.sin(a)) for a in t
    ]
    radiused += [
        strip(upper - radius * (1 - np.cos(a)), EDGE - radius + radius * np.sin(a)) for a in t[::-1]
    ]
    for area in (butt, radiused, tail):
        for panel in _tiles(area):
            yield panel
            yield panel[::-1] * [-1, 1, 1]


def _block(tile):
    # Triangular panels preserve the bends without covering the opening.
    for order in ((0, 1, 2), (2, 3, 0)):
        yield tile[list(order)].transpose(1, 0, 2).reshape(-1, 3) - ROOT


def blocks():
    for a in _handle(True):
        yield from ((p, 0) for p in _block(a))
    spindle = _spindle(True)
    for first, last in zip(spindle[:-1], spindle[1:], strict=True):
        if last[0, 1] > first[0, 1]:
            yield np.vstack([first, last]) - ROOT, 1
    for a in _blade(True):
        yield from ((p, 2) for p in _block(a))


@lru_cache
def _mesh(i):
    if i == 0:
        v, f = _wall(_handle(False))
    elif i == 1:
        v, f = _strip(_spindle(False), ends=True)
    else:
        v, f = _wall(_blade(False))
    return v - ROOT, f


class Peeler(Model):
    def __init__(self):
        super().__init__()
        self.mass = 26
        for i, material in enumerate(("steel", "chrome", "scoop_satin")):
            self.sculpt(material, _mesh, i)
        self.grasp(0)

    def asset(self, name, finish_override=None):
        a = super().asset(name, finish_override)
        grip = a.parts[1]
        sites = []
        for sign, site in zip((-1, 1), a.sites, strict=True):
            pt = (np.array([sign * _width(GRIP), GRIP, 0]) - ROOT) * 0.001
            sites.append(
                replace(site, part=grip.name, offset=np.clip((pt - grip.center) / grip.half, -1, 1))
            )
        blade = a.parts[3]
        for k, xyz, action in [
            ("edge", [EDGE, BLADE_CENTER, -2.55], "peel"),
            ("tip", [0, 180, -2.61], "core"),
        ]:
            pt = (np.array(xyz) - ROOT) * 0.001
            sites.append(
                Site(k, blade.name, (action,), np.clip((pt - blade.center) / blade.half, -1, 1))
            )
        return replace(a, sites=tuple(sites))


@lru_cache
def recipe():
    return Peeler()


def swivel_rig():
    """Fixed grip and passive blade, limited to one working direction in this fixture."""
    free = recipe().asset(VARDAGEN)
    parts = [replace(p, link="fixed" if i == 0 else "swivel") for i, p in enumerate(free.parts[1:])]

    def pad(key, i, pos, size, g=0.0):
        p = parts[i]
        parts.append(
            Part(
                key,
                (np.asarray(pos) - ROOT) * 0.001,
                np.asarray(size) * 0.001,
                p.finish,
                p.link,
                mass=g * 0.001,
                visible=False,
            )
        )

    # Primitive contacts leave the handle loop and the blade slot open.
    for sign, side in ((-1, "left"), (1, "right")):
        pad(f"rail_{side}", 0, (sign * 10.85, 56, 0), (2.4, 82, 15.5))
        pad(f"edge_{side}", 2, (sign * (EDGE + 0.46), BLADE_CENTER, -2.26), (0.92, 50, 0.52), 0.36)
        pad(f"flank_{side}", 2, (sign * 4.3, BLADE_CENTER, -1.4), (1.7, 50, 0.65), 0.56)
        pad(f"wing_{side}", 2, (sign * 6.15, BLADE_CENTER, 0.3), (1.9, 50, 0.83), 0.56)
    pad("heel", 0, (0, 4.6, 0), (13, 3.2, 9.3))
    pad("neck", 0, (0, 106.6, 0), (12, 2, 10))
    pad("spindle", 1, (0, 54.8, 0), (3.24, 109.6, 3.24), 8.5)
    pad("root", 2, (0, 114.1, -1.35), (10, 8.56, 1.4), 0.27)
    pad("point", 2, (0, 174.19, -2.47), (5.4, 11.62, 0.76), 0.27)
    # Off-axis handle on the raised wing leaves the cutting edge free.
    j = Joint(
        "swivel",
        (0, 1, 0),
        float(ANGLE),
        tuple((np.array([6.15, BLADE_CENTER, 0.3]) - ROOT) * 0.001),
        tuple((PIVOT - ROOT) * 0.001),
        damping=0.000012,
        resistance=0.000001,
    )
    return Asset(VARDAGEN, parts, [j], behavior="swivel", sites=free.sites)


def metadata(factor):
    """Reference-size spindle and edge dimensions in the catalog coordinate system."""
    info = {
        "shape": "Slotted swivel blade with a tapered tip and a folded steel handle",
        "materials": ["stainless steel"],
        "blade": {
            "width_mm": round(14.44 * factor, 2),
            "slot_mm": [round(v * factor, 2) for v in (EDGE * 2, SLOT[1] - SLOT[0])],
            "center_mm": [
                round(float(v) * factor, 3) for v in (EDGE, BLADE_CENTER - ROOT[1], -2.55 - ROOT[2])
            ],
            "pull_axis": [-1, 0, 0],
        },
    }
    if factor == 1:
        j = swivel_rig().joints[0]
        info["mechanism"] = {
            "joint": j.name,
            "fidelity": "L2",
            "axis": list(j.axis),
            "pivot_mm": [round(1000 * x, 3) for x in j.pivot],
            "travel_rad": j.travel,
            "spring_return": False,
        }
    return info
