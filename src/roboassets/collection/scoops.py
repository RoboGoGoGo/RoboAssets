"""IKEA IDEALISK scoop. Steel pressings and the pivoted release in assembly millimetres."""

from dataclasses import replace
from functools import lru_cache

import numpy as np

from ..model import Asset, Joint, Part, Site, Spring
from .forms import _strip
from .parts import Model

IDEALISK = "ikea_80584512"
UPPFYLLD = "ikea_80620341"
PIVOT = np.array([0.0, 55.4, 19.4])
ANGLE = 0.306
FOOT_ANGLE = 0.085
SCOOPS = (IDEALISK, UPPFYLLD)
LENGTH = 210.0
ROOT = np.array([0.0, LENGTH / 2, 0.0])


def _cup():
    """Hemispherical shell with a small flat and a rounded cutting lip."""
    t = np.linspace(FOOT_ANGLE, np.pi / 2, 41)
    v = np.linspace(0, np.pi, 11)[1:-1]
    r = np.r_[24 * np.sin(t), 23.52 + 0.48 * np.cos(v), 23.04 * np.sin(t[::-1])]
    z = np.r_[23.5 * (1 - np.cos(t)), 23.5 + 0.48 * np.sin(v), 23.5 - 22.5 * np.cos(t[::-1])]
    z[0] = 0
    phi = np.arange(112) * np.pi / 56
    return _strip(
        np.stack(
            (
                r[:, None] * np.cos(phi),
                24 + r[:, None] * np.sin(phi),
                np.broadcast_to(z[:, None], (len(r), 112)),
            ),
            axis=-1,
        ),
        ends=True,
    )


def _plate_height(x, y):
    return 23.5 - 22.5 * np.sqrt(1 - (x * x + (y - 24) ** 2) / (23.04**2))


def _plate():
    """Thin, dished ejector following the curve of the inside wall."""
    r = np.r_[np.linspace(0.28, 10.9, 28), 11.03, 11.08, 11.08, 11.03, np.linspace(10.9, 0.28, 28)]
    a = np.arange(72) * np.pi / 36
    x = r[:, None] * np.cos(a)
    y = 26.1 + r[:, None] * np.sin(a)
    z = _plate_height(x, y)
    z += np.r_[np.full(28, 0.52), 0.59, 0.7, 1.14, 1.23, np.full(28, 1.28)][:, None]
    return _strip(np.stack([x, y, z], axis=-1), ends=True)


def _rail(path, offset=0):
    """Swept strip with a small round on both sides of each fold."""
    p = np.asarray(path, float)
    y, z, w, h = p.T
    d = np.diff(p[:, :2], axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    tangent = np.vstack((d[0], d)) + np.vstack((d, d[-1]))
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    a = np.arange(24) * np.pi / 12
    rx = np.cos(a)
    rz = np.sin(a)

    def bend(v):
        return np.sign(v) * np.abs(np.where(np.abs(v) < 1e-8, 0, v)) ** 0.38

    x = w[:, None] * bend(rx)
    dh = h[:, None] * bend(rz)
    return _strip(
        np.stack(
            (
                offset + x,
                y[:, None] - tangent[:, 1, None] * dh,
                z[:, None] + tangent[:, 0, None] * dh,
            ),
            axis=-1,
        )[:, ::-1],
        ends=True,
    )


def _tube(start, end, radius):
    a = np.asarray(start, float)
    b = np.asarray(end, float)
    axis = b - a
    axis /= np.linalg.norm(axis)
    normal = np.cross(axis, [1.0, 0.0, 0.0])
    phi = np.arange(64) * np.pi / 32
    t = np.array(
        [
            0.0,
            0.08,
            0.3,
            np.linalg.norm(b - a) - 0.3,
            np.linalg.norm(b - a) - 0.08,
            np.linalg.norm(b - a),
        ]
    )
    profile = np.array([radius - 0.3, radius - 0.08, radius, radius, radius - 0.08, radius - 0.3])
    cross = np.outer(np.cos(phi), [1.0, 0.0, 0.0]) + np.outer(np.sin(phi), normal)
    return _strip(a + t[:, None, None] * axis + profile[:, None, None] * cross, ends=True)


def _ring(path, center, radius, sides=16):
    """Wire through a path parallel to the worktop."""
    p = np.asarray(path, float)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    phi = np.arange(sides) * np.pi * 2 / sides
    r = radius * np.cos(phi)
    z = np.broadcast_to(center + radius * np.sin(phi), (len(p), sides))
    return _strip(
        np.stack(
            (p[:, 0, None] - d[:, 1, None] * r, p[:, 1, None] + d[:, 0, None] * r, z), axis=-1
        ),
        ends=True,
    )


def _tail():
    theta = np.linspace(0, np.pi / 2, 13)
    one = np.c_[2.6 + 3 * np.cos(theta), 205.9 + 3 * np.sin(theta)]
    return np.vstack([[5.6, 194.4], one, one[::-1] * [-1, 1], [-5.6, 194.4]])


class Idealisk(Model):
    def __init__(self):
        super().__init__()
        self.mass = 96
        self.sculpt("pan_steel", _cup)
        # Stiff rolled shoulders straddle the pivot, then disappear into the handle.
        for sign in [-1, 1]:
            self.sculpt(
                "steel",
                _rail,
                [
                    (45.9, 19.3, 0.5, 2.65),
                    (48, 19.3, 0.63, 3.62),
                    (52, 19.4, 0.65, 3.75),
                    (67, 17.72, 0.65, 3.82),
                    (82, 14.92, 0.65, 4.1),
                ],
                sign * 6.45,
            )
        self.sculpt(
            "steel",
            _rail,
            [
                (46.1, 16.9, 5.15, 0.36),
                (49, 15.98, 6.32, 0.47),
                (65, 14.45, 6.32, 0.46),
                (82, 11.1, 6.32, 0.56),
            ],
        )
        self.sculpt("steel", _tube, [0, 79.35, 14.03], [0, 80.85, 13.97], 10.27)
        self.grasp(self.sculpt("pan_steel", _tube, [0, 80.5, 13.98], [0, 194.55, 9.35], 9.35))
        self.sculpt("pan_steel", _ring, _tail(), 9.35, 1.1)
        self.cylinder("steel", *PIVOT, 1.32, 15.62, axis="x")
        for x in [-7.76, 7.76]:
            self.cylinder("pan_steel", x, *PIVOT[1:], 2.1, 1.07, axis="x")
        self.sculpt("e1e0db", _tube, [0, 78.95, 14.06], [0, 79.84, 14.02], 9.45)
        self.first = len(self.shapes)
        self.ring("space_gray", *PIVOT, 2.52, 10.0, 1.54, axis="x")
        self.sculpt("scoop_satin", _plate)
        self.sculpt(
            "steel",
            _rail,
            [
                (34.8, 5.39, 4.82, 0.36),
                (36.5, 6.23, 4.85, 0.42),
                (38.25, 7.63, 4.85, 0.46),
                (40, 9.10, 4.85, 0.48),
                (42.2, 11.67, 4.8, 0.48),
                (43.5, 14.3, 4.71, 0.48),
                (44.56, 17.25, 4.63, 0.49),
                (45.11, 20.45, 4.6, 0.48),
                (45.4, 23.53, 4.6, 0.48),
                (46.1, 24.95, 4.61, 0.5),
                (47.3, 25.47, 4.65, 0.54),
                (48.6, 25.47, 4.76, 0.54),
                (50.2, 25.88, 4.82, 0.58),
                (52, 26.45, 5.0, 0.61),
                (55.4, 28.0, 5.1, 0.69),
                (60, 30.52, 5.2, 0.79),
                (64, 33.5, 5.65, 0.82),
                (66.1, 34.16, 6.6, 0.71),
            ],
        )
        for s in [-1, 1]:
            self.sculpt(
                "steel",
                _rail,
                [
                    (55.4, 21.38, 0.53, 1.35),
                    (55.6, 23.1, 0.55, 2.65),
                    (55.39, 26.8, 0.55, 4.1),
                    (55.28, 27.67, 0.44, 3.51),
                ],
                4.55 * s,
            )
        self.sculpt(
            "pan_steel",
            _rail,
            [
                (60.2, 30.84, 4.64, 0.47),
                (62.4, 32.45, 6.54, 1.04),
                (64.65, 34.0, 8.89, 1.32),
                (66.56, 34.2, 9.41, 1.51),
                (80.62, 34.64, 9.49, 1.55),
                (83.31, 34.7, 9.13, 1.49),
                (84.63, 34.72, 8.22, 1.46),
                (85.37, 34.74, 6.5, 1.19),
                (85.83, 34.74, 4.41, 0.42),
            ],
        )

    def asset(self, name, finish_override=None):
        a = super().asset(name, finish_override)
        part = next(p for p in a.parts if p.name == a.sites[0].part)
        # Keep 12 mm pads clear of the raised collar while minimizing the
        # lever arm from the grip to the bowl-heavy center of mass.
        y = 89.5
        z = 13.98 + (9.35 - 13.98) * (y - 80.5) / (194.55 - 80.5)
        return _with_grip(a, part, y, z, 9.35)


def _with_grip(a, part, y, z, half):
    sites = []
    for site, sign in zip(a.sites, (-1, 1), strict=True):
        pt = np.array([sign * half, y - 500 * a.parts[0].size[1], z]) * 0.001
        sites.append(replace(site, offset=np.clip((pt - part.center) / part.half, -1, 1)))
    return replace(a, sites=sites)


@lru_cache(maxsize=2)
def recipe(name):
    if name == IDEALISK:
        return Idealisk()
    if name == UPPFYLLD:
        from .uppfylld import Uppfylld

        return Uppfylld()
    raise KeyError(name)


@lru_cache(maxsize=1)
def release_rig():
    """Hold the handle fixed. A press moves the dish and the two cheeks together."""
    model = recipe(IDEALISK)
    free = model.asset(IDEALISK)
    parts = [
        replace(p, link="fixed" if i < model.first else "eject")
        for i, p in enumerate(free.parts[1:])
    ]

    # Keep a clear path through the hollow cup. This fixture has separate
    # contact regions on the handle, thumb pad, bearing and lifting dish.
    def contact(label, index, c, size, g=0):
        owner = parts[index]
        parts.append(
            Part(
                label,
                (np.asarray(c) - ROOT) * 0.001,
                np.asarray(size) * 0.001,
                owner.finish,
                owner.link,
                mass=g * 0.001,
                visible=False,
            )
        )

    contact("grip", 5, (0, 137.5, 11.6), (18.7, 111, 18.7))
    contact("heel", 0, (0, 24, 0.49), (7, 0.98))
    # A ring of short upright pins per band approximates the rising wall in
    # the primitive-only fixture solver. Leave the entire plate path open.
    for i, (z0, z1, r, n) in enumerate(
        (
            (1, 4.4, 13.85, 32),
            (4.4, 7.6, 16.6, 40),
            (7.6, 11.8, 19.84, 44),
            (11.8, 17, 22.00, 52),
            (17, 23.9, 22.8, 56),
        )
    ):
        for j, a in enumerate(np.arange(n) * 2 * np.pi / n):
            contact(
                f"wall_{i}_{j}",
                0,
                (r * np.cos(a), 24 + r * np.sin(a), (z0 + z1) / 2),
                (1.2, z1 - z0),
            )
    contact("bearing", model.first, PIVOT, (10, 4.6, 4.6), 7)
    contact("pusher", model.first + 1, (0, 26.1, 1.97), (3.6, 0.8), 0.45)
    # Reproduce the dished face so a ball stays near the centre rather
    # than rolling along a flat plate into the rear lip during the stroke.
    for band, (r, n) in enumerate(((5.05, 16), (9.06, 28))):
        for j, a in enumerate(np.arange(n) * 2 * np.pi / n):
            x, y = r * np.cos(a), 26.1 + r * np.sin(a)
            z = _plate_height(x, y) + 1.28
            contact(f"face_{band}_{j}", model.first + 1, (x, y, z - 0.57), (0.60,), 2.55 / 44)
    contact("button", len(model.shapes) - 1, (0, 74.5, 34.48), (18, 19, 3), 6)
    j = Joint(
        "eject",
        (-1, 0, 0),
        ANGLE,
        (0, -0.0305, 0.03598),
        tuple((PIVOT - ROOT) * 0.001),
        damping=0.00028,
        resistance=0.00004,
        spring=Spring(0.11, rest=-0.025, damping=0.0018),
    )
    return Asset(
        IDEALISK,
        parts,
        [j],
        behavior="ejector",
        sites=[
            Site("thumb", "button", ("press",), (0, 0, 1)),
            Site("disc", "pusher", ("lift",), (0, 0, 1)),
        ],
    )


def scoop_info(name, factor):
    """Describe the catalog tool and the mechanism available at its original size."""
    if name == UPPFYLLD:
        from .uppfylld import BORE

        return {
            "shape": "Scalloped oval bowl and flared hollow grip",
            "materials": ["ABS plastic"],
            "eye_mm": round(2 * BORE * factor, 2),
        }
    info = {
        "shape": "Round steel cup with a pivoting ejector and a wire hanging loop",
        "materials": ["stainless steel", "polypropylene"],
        "eye_mm": round(9.0 * factor, 2),
    }
    if factor == 1:
        from ..scene import Place

        rig = release_rig()
        j = rig.joints[0]
        rest = Place("tool", rig).interaction_points()["disc"]
        pressed = j.transform(j.travel) @ np.r_[rest, 1]
        info["mechanism"] = {
            "joint": j.name,
            "fidelity": "L2",
            "travel_rad": j.travel,
            "lift_mm": round(float(pressed[2] - rest[2]) * 1000, 2),
            "spring_return": True,
        }
    return info
