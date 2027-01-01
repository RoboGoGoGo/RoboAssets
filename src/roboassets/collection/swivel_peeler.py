"""OXO 20081. The single molded rail supports both ends of the axial blade."""

from dataclasses import replace
from functools import lru_cache

import numpy as np

from ..model import Asset, Joint, Part, Site
from . import soft_grip
from .forms import _strip, _turn, _walls
from .parts import Model
from .peeler import ANGLE, EDGE, _wall, curved_pressing

OXO = "pbr_swivel_peeler"
MASS = 82
ROOT = np.array([0, 95, -12.7])
LAND = 63.0
PIVOT = np.array([0, 143.2, 9.0])
PITCH = ANGLE / 2
OPEN = 26.04
LIP = 6.58
HEAD = OPEN + 2.65
GRIP = soft_grip.Mold(
    width=(
        (0, 1.0),
        (0.18, 3.74),
        (0.88, 7.2),
        (2.53, 10.95),
        (4.25, 12.87),
        (7.1, 14.80),
        (10, 15.44),
        (13.6, 15.8),
        (73, 15.8),
        (90, 15.61),
        (96, 15.37),
        (100, 15.2),
        (101.76, 14.72),
        (103, 13.19),
        (105, 11.9),
        (106.6, 10.7),
        (107, 10.32),
    ),
    height=(
        (0, 0.79),
        (0.18, 2.9),
        (0.88, 5.54),
        (2.53, 8.49),
        (4.25, 10.1),
        (7.1, 11.63),
        (11.5, 12.55),
        (14.5, 12.7),
        (72, 12.7),
        (90, 12.21),
        (97, 12.02),
        (102, 11.83),
        (105, 11.34),
        (107, 10.99),
    ),
    eye=19.88,
    stamp=99.25,
    fin_start=73.3,
    pitch=2.36,
    count=13,
    heel=(0, 0.09, 0.18, 0.39, 0.71, 0.88, 1.3, 1.95, 2.53, 3.2, 4.25, 5.4, 7.1),
    land=(34, 38, 40, 52, 56, LAND, 70, 72),
    shoulder=(104.76, 105.92, 106.46, 106.82, 107),
    chamfer=((10.25, 11.22), (12.23, 9.97)),
    # A single underside from 40 to 69 mm avoids duplicate floor contacts.
    taper=(30, 40, 69, 70, 72, 73, 85, 94, 100, 101.76, 103, 105, 107),
    floor=-12.7,
)


def _back(coarse):
    """Stiffening rib below the moving edge. The sleeve narrows at both ends."""
    dims = [
        (105.34, 11.11, -0.24, 10.63),
        (107, 10.18, -0.39, 10.32),
        (108.62, 9.03, -1.57, 9.05),
        (111.3, 7.83, -2.07, 7.73),
        (114, 7.01, -3.96, 5.57),
        (117, 6.84, -4.78, 4.58),
        (124, 6.55, -5.55, 3.30),
        (128, 6.53, -5.69, 3.22),
        (161, 6.53, -5.69, 3.22),
        (166, 6.53, -5.30, 3.72),
        (170, 6.48, -4.38, 4.68),
        (173.4, 6.48, -2.7, 5.62),
        (176, 6.42, -1.63, 6.2),
        (178.83, 5.93, -0.95, 5.46),
        (182.32, 4.23, 0.65, 4.72),
        (184.5, 2.1, 1.72, 2.88),
    ]
    return _stations(dims, coarse)


def _stations(dimensions, coarse):
    angle = np.linspace(0, 2 * np.pi, 16 if coarse else 48, endpoint=False)
    u = soft_grip._section(np.sin(angle))
    v = soft_grip._section(np.cos(angle))
    return np.array(
        [np.column_stack((w * u, np.full(len(u), y), z + h * v)) for y, w, z, h in dimensions]
    )


def _journal(sign, coarse):
    """Blind bearing seats, extended into the grip and into the nose."""
    y = PIVOT[1] + sign * (HEAD + 0.39)

    def section(s, w, z, h):
        return y + s * sign, w, z, h

    dims = [
        section(0, 5.75, 3.9, 7.63),
        section(0.36, 6.36, 3.9, 8.28),
        section(1.34, 6.48, 3.86, 8.43),
        section(3.38, 6.38, 3.64, 8.52),
        section(4.52, 6.21, 3.63, 8.40),
    ]
    if sign < 0:
        dims.extend([section(6.62, 8.31, 2.39, 9.58), section(9.8, 9.88, 0.54, 10.9)])
    outer = _stations(dims, coarse)
    turns = np.linspace(0, 2 * np.pi, len(outer[0]), endpoint=False)
    inner = np.array(
        [
            np.column_stack(
                [r * np.sin(turns), np.full(len(turns), y + s * sign), PIVOT[2] + r * np.cos(turns)]
            )
            for s, r in ((3.02, 1.65), (0.18, 1.65), (0, 1.81))
        ]
    )
    rings = np.concatenate((inner, outer))
    return rings if sign > 0 else rings[:, ::-1]


def _eyer(coarse):
    """A scooped polymer tip with a thin rim and a blind concave face."""
    sections = [
        (2.43, 4.20, 3.1, 182.5),
        (3.42, 5.1, 4.9, 182.6),
        (5.92, 5.74, 6.15, 182.61),
        (9.33, 5.96, 6.82, 182.92),
        (10.82, 5.91, 7.0, 183.0),
        (11.42, 5.82, 6.94, 183.06),
        (11.55, 5.38, 6.47, 183.0),
        (11.28, 5.01, 5.98, 183.11),
        (10.73, 4.89, 5.79, 183.13),
        (8.94, 4.46, 5.07, 183.3),
        (7.39, 3.45, 4.04, 183.35),
        (6.45, 2.00, 2.2, 183.41),
        (6.16, 0.54, 0.62, 183.46),
    ]
    a = np.linspace(0, 2 * np.pi, 16 if coarse else 56, endpoint=False)
    return np.array(
        [
            np.column_stack(
                [
                    w * np.cos(a) * (1 - 0.17 * np.sin(a)),
                    cy + r * np.sin(a),
                    z + np.cos(a) ** 2 * (0 if coarse else 0.24) - 0.58 * np.sin(a),
                ]
            )
            for z, w, r, cy in sections
        ]
    )


def _pin(sign, coarse):
    profile = [
        (HEAD - 1.21, 1.01),
        (HEAD - 0.72, 1.25),
        (HEAD - 0.35, 1.36),
        (HEAD + 2.86, 1.36),
        (HEAD + 3.11, 1.16),
    ]
    rings = _turn(profile, 12 if coarse else 48)
    return rings * [sign, sign, 1] + PIVOT


def at_rest(points):
    # The polished face points up at rest. u runs down the tool and v
    # across the edge. Rotate the whole tool half a turn to use the blade.
    c, s = np.cos(PITCH), np.sin(PITCH)
    return np.asarray(points) @ np.array([[0, -1, 0], [-c, 0, -s], [s, 0, -c]]) + PIVOT


def _blade(coarse):
    return curved_pressing(
        coarse,
        opening=OPEN,
        shoulder=HEAD - 1.37,
        half_width=LIP,
        at_rest=at_rest,
        pivot=PIVOT,
        normal=np.array([np.cos(PITCH), 0, np.sin(PITCH)]),
    )


@lru_cache
def _mesh(i):
    if i == 0:
        v, f = soft_grip.handle(GRIP)
    elif i >= 8:
        v, f = soft_grip.emboss(i - 8, GRIP)
    elif i == 6:
        v, f = _wall(_blade(False))
    else:
        if i == 1:
            rings = _back(False)
        elif i in (2, 3):
            rings = _journal(-1 if i == 2 else 1, False)
        elif i == 4:
            rings = _eyer(False)
        else:
            rings = _pin(-1 if i == 5 else 1, False)
        v, f = _strip(rings, ends=True)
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


class SwivelPeeler(Model):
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
            (0, "left_side", "grasp", [-15.8, LAND, 0]),
            (0, "right_side", "grasp", [15.8, LAND, 0]),
            (6, "edge", "peel", at_rest([0, EDGE, -2.55])),
            (4, "eyer", "core", [0, 190, 10.24]),
        ]:
            part = a.parts[i + 1]
            p = (point - ROOT) * 0.001
            sites.append(
                Site(key, part.name, (action,), np.clip((p - part.center) / part.half, -1, 1))
            )
        return replace(a, sites=tuple(sites))


@lru_cache
def recipe():
    return SwivelPeeler()


def _collars(sign):
    # Triangulate the annulus around each blind pin seat. Preserve the axial
    # clearance at the end of the pocket as the blade moves.
    journal = _journal(sign, True)
    outer = journal[3:7]
    inner = np.repeat(journal[1:2], len(outer), axis=0)
    inner[:, :, 1] = outer[:, :, 1]
    for q in _walls(outer, inner):
        # Reorder along the shaft, two triangular prisms per angular segment.
        q = np.stack((q[0, [0, 3]], q[0, [1, 2]], q[1, [1, 2]], q[1, [0, 3]]))
        for t in ([0, 1, 3], [2, 3, 1]):
            yield q[t].transpose(1, 0, 2).reshape(-1, 3)
    for i in range(6, len(journal) - 1):
        yield journal[i : i + 2].reshape(-1, 3)


def _triangles(tiles):
    for tile in tiles:
        for t in ([0, 1, 2], [0, 2, 3]):
            yield tile[t].transpose(1, 0, 2).reshape(-1, 3)


def blocks():
    """Keep the grip hole, blade slot and eyer open at the working fidelity."""
    for group in soft_grip.blocks(GRIP, pad=LAND):
        yield group.reshape(-1, 3) - ROOT, 0
    rail = _back(True)
    for i in range(len(rail) - 1):
        yield rail[i : i + 2].reshape(-1, 3) - ROOT, 1
    for s, i in ((-1, 2), (1, 3)):
        for patch in _collars(s):
            yield patch - ROOT, i
    cup = _eyer(True)
    for i in (0, 1):
        yield cup[i : i + 2].reshape(-1, 3) - ROOT, 4
    for patch in _triangles(q.transpose(1, 0, 2) for q in _walls(cup[[2, 3, 5]], cup[[12, 9, 7]])):
        yield patch - ROOT, 4
    for s, i in ((-1, 5), (1, 7)):
        pin = _pin(s, True)
        for j in range(len(pin) - 1):
            yield pin[j : j + 2].reshape(-1, 3) - ROOT, i
    for piece in _triangles(_blade(True)):
        yield piece - ROOT, 6


def swivel_rig():
    """Fixed palm with passive longitudinal pin joint. SI units at the boundary."""
    free = recipe().asset(OXO)
    parts = [
        replace(p, link="swivel" if 5 <= i <= 7 else "fixed") for i, p in enumerate(free.parts[1:])
    ]

    def contact(key, index, center, size, grams=0):
        p = parts[index]
        parts.append(
            Part(
                key,
                (center - ROOT) * 0.001,
                np.array(size) * 0.001,
                p.finish,
                p.link,
                mass=grams * 0.001,
                friction=p.friction,
                visible=False,
            )
        )

    contact("butt", 0, [0, 7, 0], [24, 10, 18])
    contact("land", 0, [0, 63, 0], [31.6, 70, 23.51])
    contact("rib", 1, [0, 144, -5.48], [12.85, 59, 6.15])
    contact("neck", 2, [0, 107, 1.59], [14, 12, 20.4])
    contact("nose", 3, [0, 174.67, 3.84], [12.1, 4.5, 16.14])
    contact("spoon", 4, [0, 182, 4.65], [8.64, 9.31, 2.9])
    for s, label in ((-1, "left"), (1, "right")):
        contact(f"loop_{label}", 0, [s * 11.58, 19.8, 0], [8.31, 19, 17.46])
        contact(
            f"pin_{label}", 5 if s < 0 else 7, PIVOT + [0, s * 29.58, 0], [2.53, 3.71, 2.53], 0.19
        )
        contact(f"bridge_{label}", 6, at_rest([s * 27.27, 0, -0.97]), [10.32, 2.33, 0.76], 0.16)
        contact(
            f"edge_{label}", 6, at_rest([0, s * (EDGE + 0.46), -2.26]), [0.92, 51.9, 0.52], 0.28
        )
        contact(f"flank_{label}", 6, at_rest([0, s * 4.3, -1.4]), [1.72, 51.9, 0.65], 0.41)
        contact(f"wing_{label}", 6, at_rest([0, s * 5.91, -0.12]), [1.37, 51.9, 0.83], 0.46)
    j = Joint(
        "swivel",
        (0, 1, 0),
        float(ANGLE),
        tuple((at_rest([0, 5.91, -0.12]) - ROOT) * 0.001),
        tuple((PIVOT - ROOT) * 0.001),
        damping=0.000012,
        resistance=0.000001,
    )
    return Asset(OXO, parts, [j], behavior="swivel", sites=free.sites)


def metadata(factor):
    """Barrel, pull direction and blade features relative to the upright tool."""

    def size(x):
        return round(float(x) * factor, 3)

    result = {
        "shape": "Straight swivel peeler with a backed blade and a cupped potato eyer",
        "materials": ["elastomer", "rigid polymer", "stainless steel"],
        "eye_mm": size(soft_grip.BORE * 2),
        "blade": {
            "width_mm": size(2 * LIP),
            "slot_mm": [size(2 * EDGE), size(2 * OPEN)],
            "center_mm": [size(x) for x in at_rest([0, EDGE, -2.55]) - ROOT],
            "pull_axis": [1, 0, 0],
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
