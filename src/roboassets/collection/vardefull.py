"""IKEA 365+ VÄRDEFULL 905.781.91. Dimensions in mm, measured from the heel."""

from dataclasses import replace
from functools import lru_cache

import numpy as np

from ..model import Asset, Joint, Part, Site
from .forms import _strip, _turn
from .parts import Model
from .peeler import ANGLE, EDGE, _wall, curved_pressing

VARDEFULL = "ikea_90578191"
MASS = 48
ROOT = np.array([0, 85, -10])
LAND = 67.0
PIVOT = np.array([-5.94, 132.02, 0.0])
PITCH = ANGLE / 2
OPEN = 21.86
LIP = 7.47
HEAD = 24.79
SEAT = HEAD + 0.31

# The elastomer swells under the thumb and steps back at the ferrule. X and Z
# shoulder heights are independent, leaving two shallow resting pads below.
PALM = (
    (0, -0.51, 1.56, 0.44),
    (0.1, -1.01, 2, 0.99),
    (0.54, -2.19, 2.6, 2.28),
    (1.28, -3.12, 3.56, 3.69),
    (2.21, -4.04, 4.29, 4.79),
    (3.64, -5.02, 4.81, 5.84),
    (5.24, -5.55, 5.31, 6.42),
    (7.42, -5.91, 5.84, 6.89),
    (11, -6.18, 6.53, 7.22),
    (16, -6.6, 7.5, 7.73),
    (22, -6.95, 8.4, 8.17),
    (30, -7.35, 9.43, 8.72),
    (38, -8.18, 10.25, 9.18),
    (46, -9.26, 11.07, 9.65),
    (53, -10.68, 11.62, 9.95),
    (58, -11.53, 11.93, 10),
    (63, -12.35, 12.21, 10),
    (65, -12.54, 12.51, 10),
    (LAND, -12.60, 12.60, 10),
    (69, -12.56, 12.54, 10),
    (71.36, -12.36, 12.47, 10),
    (73, -11.94, 12.51, 10),
    (75, -11.12, 12.53, 9.98),
    (77, -10.06, 12.55, 9.94),
    (79, -8.94, 12.56, 9.85),
    (80, -8.58, 12.57, 9.79),
    (82, -8.29, 12.59, 9.65),
    (87, -8.03, 12.60, 9.57),
    (91, -7.98, 12.59, 9.54),
    (96, -8.10, 12.52, 9.52),
    (98.5, -8.20, 12.55, 9.53),
    (99.39, -8.23, 12.6, 9.56),
    (99.83, -8.12, 12.48, 9.41),
    (100.1, -7.69, 12.09, 9.02),
)


def _ring(n, power=1):
    a = np.arange(n) * 2 * np.pi / n

    def rounded(v):
        return np.sign(v) * abs(v) ** power

    return rounded(np.sin(a)), rounded(np.cos(a))


def _grip(coarse):
    u, v = _ring(16 if coarse else 80, 0.81)
    ys, lo, hi, rz = np.array(PALM).T
    rows = []
    if coarse:
        stations = ys[[0, 2, 4, 6, 8, 11, 13, 15, 16, 18, 20, 22, 24, 26, 28, 30, 32, -1]]
    else:
        stations = np.unique(np.r_[ys, np.linspace(16, 24.6, 53)])
    for y in stations:
        left, right, h = (np.interp(y, ys, k) for k in (lo, hi, rz))
        x = left + (right - left) * (u + 1) / 2
        z = h * v
        # Shallow flat beneath the wide part of the asymmetric grip. Keep the
        # center of mass within the contact polygon on a level work surface.
        flat = np.clip((y - 40) / 13, 0, 1) * np.clip((99 - y) / 13, 0, 1)
        z = np.maximum(-10, z + 0.88 * flat * np.minimum(v, 0))
        # Very shallow circular mold impression near the tail.
        if not coarse and 16 < y < 24.6:
            d = np.hypot(y - 20.3, z - 0.45)
            x += (x < 0) * (
                0.092 * np.exp(-(((d - 3.40) / 0.184) ** 2))
                + 0.062 * (1 - np.tanh((d - 3.24) / 0.14)) / 2
            )
        rows.append(np.column_stack((x, np.full_like(x, y), z)))
    return np.array(rows)


# Each station defines the two ends of an oblique section and its thickness.
# The web of the casting narrows to the right of the blade. The last sections
# turn across the shaft and terminate at the angled eye-removal edge.
CAST = (
    (-7.34, 98.97, 11.83, 98.97, 8.78),
    (-7.98, 99.61, 12.27, 99.61, 9.12),
    (-8.02, 100.33, 12.29, 100.33, 9.13),
    (-8.01, 102.60, 12.21, 102.60, 9.08),
    (-7.70, 103.24, 12.18, 103.24, 8.99),
    (-6.46, 103.47, 12.16, 103.47, 8.94),
    (-3.71, 103.79, 12.15, 103.79, 8.79),
    (-1.55, 104.43, 12.11, 104.43, 8.65),
    (0.10, 105.32, 12.05, 105.32, 8.47),
    (1.59, 106.55, 12.03, 106.55, 8.22),
    (2.68, 108.28, 11.99, 108.28, 7.96),
    (3.29, 110.48, 11.94, 110.48, 7.73),
    (3.64, 114.14, 11.83, 114.14, 7.55),
    (3.82, 122.02, 11.57, 122.02, 7.38),
    (3.69, 132.06, 11.25, 132.06, 7.38),
    (3.31, 140.11, 10.94, 140.11, 7.49),
    (2.76, 146.71, 10.65, 146.71, 7.64),
    (2.13, 150.88, 10.53, 149.04, 7.78),
    (0.85, 154.27, 10.44, 150.69, 8.02),
    (-1.25, 156.67, 10.36, 151.44, 8.19),
    (-3.30, 158.18, 10.32, 151.87, 8.37),
    (-5.93, 159.73, 10.30, 152.22, 8.51),
    (-8.38, 161.18, 10.27, 152.53, 8.58),
    (-8.83, 161.88, 10.25, 152.84, 8.61),
    (-8.91, 162.51, 10.21, 153.17, 8.55),
    (-9.01, 165.79, 10.11, 153.55, 8.45),
    (-9.13, 169.61, 9.87, 153.97, 8.29),
    (-9.14, 169.92, 9.75, 154.20, 8.22),
    (-9.07, 170, 9.59, 154.27, 8.09),
)


def _casting(coarse):
    u, v = _ring(20 if coarse else 72)
    rows = []
    for left, y0, right, y1, h in CAST:
        t = (u + 1) * 0.5
        rows.append(np.column_stack((left + (right - left) * t, y0 + (y1 - y0) * t, h * v)))
    left, y0, right, y1, h = CAST[-1]
    # Concave spoon within the diagonal rim, open at the tip.
    for f in (
        [0.95, 0.84, 0.62, 0.38, 0.18]
        if coarse
        else [0.974, 0.951, 0.928, 0.891, 0.83, 0.76, 0.664, 0.553, 0.427, 0.28, 0.13, 0.04]
    ):
        t = (f * u + 1) * 0.5
        sink = 0.11 + 2.21 * (1 - (min(1, f / 0.95)) ** 2) ** 0.72
        rows.append(
            np.column_stack((left + (right - left) * t, y0 + (y1 - y0) * t - sink, h * f * v))
        )
    return np.array(rows)


def _sleeve(sign, coarse):
    # The narrow ends of the casting carry two blind pivot seats.
    profile = [
        (1.58, 1.31),
        (0.147, 1.31),
        (0, 1.41),
        (0, 1.54),
        (0.2, 1.64),
        (1.75, 1.67),
        (2.64, 1.88),
        (3.15, 1.99),
        (4.69 if sign < 0 else 3.53, 2.06),
    ]
    return (
        _turn([(SEAT + y, r) for y, r in profile], 12 if coarse else 48) * [sign, sign, 1] + PIVOT
    )


def _pin(sign, coarse):
    return (
        _turn(
            [(HEAD - 0.67, 0.83), (HEAD - 0.35, 1.047), (HEAD + 1.39, 1.047), (HEAD + 1.51, 0.953)],
            12 if coarse else 44,
        )
        * [sign, sign, 1]
        + PIVOT
    )


def at_rest(points):
    # The cutting face opens to the left of the upright tool. Once the tool
    # rolls a quarter turn, the steel slot faces down toward the produce.
    # Curl the outer wings back toward the web. Leave the ground edges and
    # the folded ends of both tabs flat so that the pins seat squarely.
    sheet = np.array(points, dtype=float)
    run = np.clip((np.abs(sheet[..., 1]) - 4.6) / (LIP - 4.6), 0, 1)
    sheet[..., 2] += 1.73 * run**2 * np.clip((HEAD - np.abs(sheet[..., 0])) / 3.5, 0, 1)
    c, s = np.cos(PITCH), np.sin(PITCH)
    return sheet @ np.array([[0, -1, 0], [s, 0, -c], [c, 0, s]]) + PIVOT


def _blade(coarse):
    return curved_pressing(
        coarse,
        opening=OPEN,
        shoulder=HEAD - 1.37,
        half_width=LIP,
        at_rest=at_rest,
        pivot=PIVOT,
        normal=np.array([np.sin(PITCH), 0, -np.cos(PITCH)]),
    )


COATS = ("comfort_black", "steel", "pan_steel", "pan_steel", "chrome", "chrome", "chrome")
BLADE = 5


@lru_cache
def _mesh(i):
    if i == 0:
        v, f = _strip(_grip(False), ends=True)
    elif i == 1:
        v, f = _strip(_casting(False), ends=True)
    elif i in (2, 3):
        v, f = _strip(_sleeve(-1 if i == 2 else 1, False), ends=True)
    elif i == BLADE:
        v, f = _wall(_blade(False))
    else:
        v, f = _strip(_pin(-1 if i == 4 else 1, False), ends=True)
    return v - ROOT, f


class OffsetPeeler(Model):
    def __init__(self):
        super().__init__()
        self.mass = MASS
        for i, mat in enumerate(COATS):
            self.sculpt(mat, _mesh, i)
        self.grasp(0)

    def asset(self, name, finish_override=None):
        a = super().asset(name, finish_override)
        sites = []
        for i, key, action, point in [
            (0, "left_side", "grasp", [-12.6, LAND, 0]),
            (0, "right_side", "grasp", [12.6, LAND, 0]),
            (BLADE, "edge", "peel", at_rest([0, EDGE, -2.55])),
            (1, "eyer", "core", [-9.07, 170, 0]),
        ]:
            part = a.parts[i + 1]
            p = (point - ROOT) * 0.001
            sites.append(
                Site(key, part.name, (action,), np.clip((p - part.center) / part.half, -1, 1))
            )
        return replace(a, sites=tuple(sites))


@lru_cache
def recipe():
    return OffsetPeeler()


def _segments(rings):
    for a, b in zip(rings[:-1], rings[1:], strict=True):
        yield np.vstack((a, b))


def _radial(front, back):
    """Triangle prisms between two concentric contours, preserving a hollow."""

    def quad(rings, i, j):
        return np.array([rings[i, j - 1], rings[i, j], rings[i + 1, j], rings[i + 1, j - 1]])

    for i in range(len(front) - 1):
        for j in range(front.shape[1]):
            a, b = quad(front, i, j), quad(back, i, j)
            for t in ([0, 1, 2], [0, 2, 3]):
                yield np.vstack((a[t], b[t]))


def _frame_blocks():
    rows = _casting(True)
    start = len(CAST) - 5
    yield from _segments(rows[: start + 1])
    surface = rows[len(CAST) - 1 :]
    base = rows[start]
    center = base.mean(axis=0)
    floor = np.array([center + f * (base - center) for f in [1.0, 0.95, 0.84, 0.62, 0.38, 0.18]])
    yield from _radial(surface, floor)
    yield np.vstack((surface[-1], floor[-1]))


def _bearing_blocks(sign):
    rows = _sleeve(sign, True)
    bore = rows[2::-1]
    wall = rows[3:6].copy()
    wall[:, :, 1] = bore[:, :, 1]
    yield from _radial(bore, wall)
    yield from _segments(np.concatenate([wall[2:], rows[6:]]))


def blocks():
    for i, blocks in enumerate(
        (_segments(_grip(True)), _frame_blocks(), _bearing_blocks(-1), _bearing_blocks(1))
    ):
        for points in blocks:
            yield points - ROOT, i
    for sign, index in ((-1, 4), (1, 6)):
        for points in _segments(_pin(sign, True)):
            yield points - ROOT, index
    for tile in _blade(True):
        for t in ([0, 1, 2], [0, 2, 3]):
            yield tile[t].transpose(1, 0, 2).reshape(-1, 3) - ROOT, BLADE


def swivel_rig():
    """Hold the offset frame still and let both pins turn on the blade axis."""
    free = recipe().asset(VARDEFULL)
    parts = [replace(p, link="swivel" if i >= 4 else "fixed") for i, p in enumerate(free.parts[1:])]

    def pad(key, index, point, size, g=0):
        p = parts[index]
        parts.append(
            Part(
                key,
                (point - ROOT) * 0.001,
                np.array(size) * 0.001,
                p.finish,
                p.link,
                mass=g * 0.001,
                friction=p.friction,
                visible=False,
            )
        )

    pad("heel", 0, [0.54, 14.6, 0], [11.33, 22.52, 11.93])
    pad("taper", 0, [0.9, 36, 0], [17.4, 24.25, 16.54])
    pad("rest", 0, [0, 61.62, 0], [25.2, 26.92, 19.88])
    pad("neck", 0, [1.65, 87.1, 0], [19.71, 24.73, 18.91])
    pad("casting", 1, [2.08, 101.57, 0], [19.96, 4.3, 17.44])
    pad("web", 1, [7.64, 128.39, 0], [7.63, 50.8, 14.21])
    pad("nose", 1, [-0.64, 159.62, 0], [14.73, 5.03, 15.02])
    pad("spoon", 1, [-7.14, 165.45, 0], [3.82, 8.87, 6.44])
    for s, label in ((-1, "heel"), (1, "point")):
        pad(
            f"socket_{label}",
            2 if s < 0 else 3,
            PIVOT + [0, s * (SEAT + 1.57), 0],
            [3.41, 3.13, 3.41],
        )
        pad(
            f"pin_{label}",
            4 if s < 0 else 6,
            PIVOT + [0, s * (HEAD + 0.46), 0],
            [2.02, 2.08, 2.02],
            0.066,
        )
        pad(f"tab_{label}", 5, at_rest([s * (HEAD - 1.39), 0, -0.66]), [1.07, 2.63, 11.15], 0.151)
        pad(f"edge_{label}", 5, at_rest([0, s * (EDGE + 0.46), -2.26]), [0.51, 43.39, 0.92], 0.25)
        pad(f"flank_{label}", 5, at_rest([0, s * 4.43, -1.28]), [0.71, 43.42, 1.97], 0.42)
        pad(f"wing_{label}", 5, at_rest([0, s * 6.46, 0.98]), [2.19, 43.46, 1.24], 0.35)
    j = Joint(
        "swivel",
        (0, 1, 0),
        float(ANGLE),
        tuple((at_rest([0, 6.46, 0.98]) - ROOT) * 0.001),
        tuple((PIVOT - ROOT) * 0.001),
        damping=0.000012,
        resistance=0.000001,
    )
    return Asset(VARDEFULL, parts, [j], behavior="swivel", sites=free.sites)


def metadata(factor):
    def size(x):
        return round(float(x) * factor, 3)

    result = {
        "shape": "Side-facing swivel blade with a pointed scoop and a swept grip",
        "materials": [
            "thermoplastic elastomer",
            "polypropylene",
            "chrome-plated aluminium",
            "stainless steel",
        ],
        "blade": {
            "width_mm": size(2 * LIP),
            "slot_mm": [size(EDGE * 2), size(OPEN * 2)],
            "center_mm": [size(x) for x in at_rest([0, EDGE, -2.55]) - ROOT],
            "pull_axis": [0, 0, 1],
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
