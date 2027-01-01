"""VARDAGEN beech dough whisk. All construction dimensions are millimetres."""

from dataclasses import replace
from functools import lru_cache

import numpy as np

from ..model import Site
from . import ladle_contact, ladles
from .forms import _join, _strip, _turn, _walls, _wire
from .parts import Model

VARDAGEN = "pbr_vardagen_dough_whisk"
LENGTH = 260
NECK = 121.25
GAUGE = 2.78
OFFSET = -4.02
RADIUS = 47.16
CY = LENGTH - RADIUS - GAUGE / 2
EYES = np.array([[-25.19, 200.00], [18.81, 190.98]])
EYE_RADIUS = 13.85
GRIP = 127.9
FERRULE_RADIUS = 10.04
PINS = (82.35, 102.8)

# The turned handle in this series shares the section and eyelet of the soup ladle.
_WOOD = replace(
    ladles.LADLES[ladles.VARDAGEN],
    length=NECK,
    grip_start=0,
    incline=0,
    eye=15.02,
    bore=4.95,
    grip_half=(
        (0, 10.84),
        (1, 10.92),
        (NECK - 108, 11.16),
        (28, 11.5),
        (68, 12.56),
        (91, 13.16),
        (103, 13.41),
        (110, 13.32),
    ),
)


def _handle_space(v):
    return v * [-1, -1, 1] + [0, NECK, 0]


def _hoop(coarse):
    theta = np.linspace(0, np.pi * 2, 193)
    p = np.column_stack((OFFSET + RADIUS * np.cos(theta), CY + RADIUS * np.sin(theta), theta * 0))
    return _wire(p, GAUGE, [0, 0, 1], coarse, closed=True)


def _clip(coarse):
    """The central return strand curls around the top of the hoop."""
    y = CY - np.sqrt(RADIUS**2 - OFFSET**2)
    r = GAUGE - 0.08
    t = np.linspace(0, np.pi, 13 if coarse else 33)
    path = np.column_stack((0 * t, y + r * np.sin(t), r * np.cos(t)))
    return _wire(np.vstack(([0, 132, r], path, [0, 132, -r])), GAUGE, [1, 0, 0], coarse)


def _leg(side, coarse):
    """From a ferrule socket to the bottom tangent of one spiral."""
    center = EYES[0 if side < 0 else 1]
    elbow = np.array([side * 1.85, 154.12])
    direction = elbow - center
    tangent = np.arctan2(direction[1], direction[0]) + side * np.arccos(
        EYE_RADIUS / np.linalg.norm(direction)
    )
    end = np.pi / 2 + np.arctan2(*(EYES[1] - EYES[0])[::-1])
    contact = center + EYE_RADIUS * np.array([np.cos(tangent), np.sin(tangent)])
    run = (contact - elbow) / np.linalg.norm(contact - elbow)
    # Round the two bends where the stem opens out to the sides.
    corner = 2.86
    t = np.linspace(0, 1, 5 if coarse else 11)[:, None]
    fillet = elbow + corner * ((t * t) * run - (1 - t) ** 2 * [0, 1])
    p = np.vstack(([elbow[0], 132.0], [elbow[0], 140.0], fillet))
    head = np.vstack((p, elbow + np.array([6.2, 9.5, 12.4, 14.0, 18.5])[:, None] * run))
    # The raised arms clear the hoop where the three strands cross in plan.
    f = np.clip((head[:, 1] - 154.6) / 7.2, 0, 1)
    arm = np.column_stack((head, 3.18 * f**2 * (3 - 2 * f)))
    # More than a full turn at each eye. The connecting bar passes over
    # the entry legs, leaving the centers of both loops open.
    span = (end - tangent) * side % (2 * np.pi) + 2 * np.pi
    u = np.linspace(0, 1, 39 if coarse else 105)
    theta = tangent + side * span * u
    coil = np.column_stack(
        (center + EYE_RADIUS * np.column_stack((np.cos(theta), np.sin(theta))), 3.18 + 4.62 * u)
    )
    return np.vstack((arm, coil))


def _coil(coarse):
    path = np.vstack((_leg(-1, coarse), _leg(1, coarse)[::-1]))
    return _wire(path, GAUGE, [0, 0, 1], coarse)


def _collar(coarse):
    rings = _turn(
        [
            (121.18, 9.9),
            (121.36, 9.98),
            (122.08, FERRULE_RADIUS),
            (131.63, FERRULE_RADIUS),
            (132.2, 9.90),
            (132.63, 9.42),
            (132.83, 8.92),
            (132.96, 5.5),
            (133.01, 4.26),
        ],
        20 if coarse else 64,
    )
    c, s = np.cos(np.pi / 48), np.sin(np.pi / 48)
    return rings @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])


def _pin(y):
    # Small, slightly crowned rivet heads on both sides of the through pins.
    r = ladles._radii(_WOOD, NECK - y)[0]
    level = np.array(
        [-r - 0.25, -r - 0.18, -r + 0.07, -r + 0.65, r - 0.65, r - 0.07, r + 0.18, r + 0.25]
    )
    rings = _turn(
        list(zip(level, [2.16, 2.54, 2.84, 2.84, 2.84, 2.84, 2.54, 2.16], strict=True)), 32
    )
    return rings[:, :, [0, 2, 1]] * [1, -1, 1] + [0, y, 0]


def _surfaces():
    v, f = ladles._grip(_WOOD)
    yield "oiled_beech", (_handle_space(v), f)
    yield "chrome", _strip(_collar(False), ends=True)
    for y in PINS:
        yield "pan_steel", _strip(_pin(y), ends=True)
    yield "chrome", _join((_strip(_hoop(False)),))
    yield "chrome", _strip(_clip(False), ends=True)
    yield "chrome", _strip(_coil(False), ends=True)


@lru_cache
def _base_meshes():
    return tuple(_surfaces())


@lru_cache
def _rest():
    # Support on the two neighboring wooden facets at the shoulder
    # and on a third point of the offset hoop. Choose the stable face
    # whose triangle contains the projection of the center of mass.
    radius = float(ladles._radii(_WOOD, 2)[0])
    theta = np.pi / 24
    p = np.array([0, NECK - 2, -radius])
    q = np.array([-radius * np.sin(theta), NECK - 2, -radius * np.cos(theta)])
    a = 74 * np.pi / 96
    t = np.array([OFFSET + RADIUS * np.cos(a), CY + RADIUS * np.sin(a), -GAUGE * 0.5])
    up = np.cross(t - p, q - p)
    up /= np.linalg.norm(up)
    left = np.cross([0, 1, 0], up)
    left /= np.linalg.norm(left)
    frame = np.stack((left, np.cross(up, left), up))
    p = np.vstack([m[0] for _, m in _base_meshes()]) @ frame.T
    shift = (p.min(axis=0) + p.max(axis=0)) * 0.5
    shift[2] = p[:, 2].min()
    return frame, shift


def _place(p):
    frame, shift = _rest()
    return np.asarray(p) @ frame.T - shift


def _mesh(index):
    v, f = _base_meshes()[index][1]
    return _place(v), f


def blocks():
    front = tuple(
        (y, float(ladles._radii(_WOOD, y)[0]) - e)
        for y, e in [(0, 0.68), (0.3, 0.26), (0.9, 0.07), (2, 0)]
    )
    grip = replace(_WOOD, grip_half=front + _WOOD.grip_half[2:])
    for section in ladle_contact._grip(grip, collar=False):
        outer = section - [0, 0, ladles._root(grip)]
        if outer.shape[1] == 16:
            # Resolve the two angular facets of the wood that touch the counter.
            th = np.sort(np.r_[np.arange(16) * np.pi / 8, np.pi + np.array([-1, 1]) * np.pi / 24])
            r = outer[:, 0, 2, None]
            y = np.broadcast_to(outer[:, 0, 1, None], (2, len(th)))
            outer = np.stack((r * np.sin(th), y, r * np.cos(th)), axis=-1)
        origin = outer.mean(axis=(0, 1))
        if outer.shape[1] == 6:
            for n in range(6):
                face = outer[[0, 0, 1, 1], [n - 1, n, n, n - 1]]
                inside = origin + (face - origin) * 0.961
                yield _place(_handle_space(np.vstack((face, inside)))), 0
            continue
        if outer[:, :, 1].max() < 0.31 or outer[:, :, 1].min() >= NECK - 0.56:
            yield _place(_handle_space(outer.reshape(-1, 3))), 0
            continue
        # A uniform-density solver integrates hollow convex patches.
        # Keep 8.5% of the round section for beech relative to steel.
        inner = outer * [0.9565, 1, 0.9565]
        for patch in _walls(outer, inner):
            yield _place(_handle_space(patch.reshape(-1, 3))), 0
    # A narrow wooden core runs inside the ferrule. The full web at
    # its two ends closes the socket for the three steel strands.
    shell = _collar(True)
    inner = shell[1:-2].copy()
    inner[:, :, [0, 2]] *= 0.912
    for patch in _walls(shell[1:-2], inner):
        yield _place(patch.reshape(-1, 3)), 1
    yield _place(shell[:2].reshape(-1, 3)), 1
    for lo, hi in zip(shell[-3:-1], shell[-2:], strict=True):
        yield _place(np.vstack((lo, hi))), 1
    for i, y in enumerate(PINS):
        axis = _pin(y)
        yield _place(np.vstack((axis[2, ::4], axis[-3, ::4]))), 2 + i
    for i, wire in [(4, _hoop), (5, _clip), (6, _coil)]:
        rings = _place(wire(True))
        for a, b in zip(rings[:-1], rings[1:], strict=True):
            yield np.vstack((a, b)), i


def crown():
    return _place([OFFSET, LENGTH, 0])


def metadata(factor):
    return {
        "shape": "Twin spiral with an offset hoop and a turned beech grip",
        "materials": ["stainless steel", "oiled beech"],
        "wires": {
            "loops": 3,
            "diameter_mm": round(GAUGE * factor, 3),
            "length_mm": round(LENGTH * factor, 2),
            "crown_mm": (crown() * factor).round(3).tolist(),
            "axis": _rest()[0][:, 1].round(8).tolist(),
        },
    }


class DoughWhisk(Model):
    def __init__(self):
        super().__init__()
        self.mass = 91.0
        for i, (metal, _) in enumerate(_base_meshes()):
            self.sculpt(metal, _mesh, i)
        self.grasp(0)

    def asset(self, name, finish_override=None):
        a = super().asset(name, finish_override)
        grip = a.parts[2]
        x = FERRULE_RADIUS
        sites = []
        for sign, site in zip((-1, 1), a.sites, strict=True):
            pt = (_place([0, GRIP, 0]) + [sign * x, 0, 0]) * 0.001
            sites.append(
                replace(site, part=grip.name, offset=np.clip((pt - grip.center) / grip.half, -1, 1))
            )
        hoop = a.parts[5]
        tip = crown() * 0.001
        sites.append(
            Site("hoop", hoop.name, ("mix",), np.clip((tip - hoop.center) / hoop.half, -1, 1))
        )
        return replace(a, sites=tuple(sites))


@lru_cache
def recipe():
    return DoughWhisk()
