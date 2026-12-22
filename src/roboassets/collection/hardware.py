"""Machine elements with visual bores, raised helices, races and teeth."""

from math import cos, pi, sin

import numpy as np

from .forms import _join, _strip
from .parts import orbit


def _ridge(rad, z, pitch, count, inward):
    """Sweep a flat-crested thread. Fade both runouts into the shank."""
    rings = []
    for t in np.linspace(0, count, count * 36 + 1):
        a = 2 * pi * t
        depth = min(1, t * 2, (count - t) * 2)
        rings.append(
            [
                (
                    (rad + pitch * d * depth * inward - 0.045 * pitch * inward) * cos(a),
                    (rad + pitch * d * depth * inward - 0.045 * pitch * inward) * sin(a),
                    z + pitch * (t + h),
                )
                for d, h in [
                    (-0.05, -0.41),
                    (-0.05, 0.41),
                    (0.43 * depth + 0.02, 0.08),
                    (0.43 * depth + 0.02, -0.08),
                ]
            ]
        )
    return _strip(rings[1:-1] if inward == 1 else np.asarray(rings[1:-1])[:, ::-1], ends=True)


def _teeth(kind, count, r, h, bore):
    """Chamfer both faces of each tooth, taper bevels and skew worm teeth."""
    fraction = np.tile([0, 0.13, 0.24, 0.32, 0.41, 0.59, 0.68, 0.76, 0.87], count)
    a = 2 * pi * (fraction + np.repeat(np.arange(count), 9)) / count
    profile = (
        [0, 0.06, 0.22, 0.57, 1, 1, 0.57, 0.22, 0.06]
        if kind == "chain_sprocket"
        else [0, 0, 0.08, 0.64, 1, 1, 0.64, 0.08, 0]
    )
    outer = r * (1 - 2.1 / count * (1 - np.tile(profile, count)))
    e = min(0.04 * h, 0.018 * r)
    rings = []
    for z, d in [(0, -e), (e, 0), (h - e, 0), (h, -e)]:
        angle = a + (0.063 * z / h if kind == "worm_gear" else 0)
        radius = outer * (1 - 0.27 * z / h if kind == "bevel_gear" else 1) + d
        rings.append(np.c_[radius * np.cos(angle), radius * np.sin(angle), np.full_like(a, z)])
    for z, d in [(h, e), (h - e, 0), (e, 0), (0, e)]:
        rings.append(np.c_[(bore + d) * np.cos(a), (bore + d) * np.sin(a), np.full_like(a, z)])
    return _join([_strip(rings + [rings[0]])])


def _split(r, inside, z, h, gap):
    a = np.linspace(gap, 2 * pi - gap, 97)
    profile = [(inside, -0.5), (inside, 0.5), (r, 0.5), (r, -0.5)]
    return _strip([[(w * cos(t), w * sin(t), z + h * q) for w, q in profile] for t in a], ends=True)


def build(m, key):
    s, k, d, g = "steel", "blackmetal", "iron", "brass"

    def helix(mat, rad, wire, z, pitch, count):
        a = [i * 2 * pi / 24 for i in range(24 * count + 1)]
        return m.tube(
            mat, wire, *((rad * cos(u), rad * sin(u), z + pitch * u / (2 * pi)) for u in a), sides=8
        )

    def thread(rad, z, pitch, count):
        m.sculpt(s, _ridge, rad, z, pitch, count, -1)

    if key == "hex_bolt":
        m.mass = 170
        m.turn(
            s, 0, 0, 0, [(0, 0), (11.6, 0), (13.6, 1.3), (13.6, 9.2), (12.4, 10), (0, 10)], sides=6
        )
        m.cylinder("chrome", 0, 0, 10, 11, 1.4)
        m.cylinder(s, 0, 0, 54, 7.6, 88)
        m.sculpt(s, _ridge, 7.6, 48, 2.31, 21, 1)
    elif key == "socket_screw":
        m.mass = 2
        m.ring(k, 0, 0, 1.6, 2.86, 3.2, 1.55)
        m.cylinder(d, 0, 0, 2.85, 1.62, 0.72)
        m.ring(k, 0, 0, 1.67, 1.69, 2.9, 1.13, sides=6)
        m.cylinder(d, 0, 0, 8.5, 1.58, 11.2)
        m.sculpt(k, _ridge, 1.58, 3.5, 0.79, 13, 1)
    elif key == "wing_nut":
        m.mass = 9
        m.ring(s, 0, 0, 4, 6, 8, 3.2)
        thread(3.24, 0.5, 1.2, 5)
        for a in (-1, 1):
            m.plate(
                s,
                [
                    (a * x, y)
                    for x, y in [(4, 1), (7, 1), (14, 9), (16, 15), (15, 17), (12, 17), (5, 8)]
                ],
                0,
                4,
                edge=0.79,
                side=True,
            )
            for side in (-1, 1):
                m.hose(
                    s, 0.51, (6 * a, side * 2, 5), (11 * a, side * 2, 10), (14 * a, side * 2, 15)
                )
    elif key == "locknut":
        m.mass = 13
        m.ring(s, 0, 0, 3.5, 8.45, 7, 4.79, sides=6)
        m.turn(
            s,
            0,
            0,
            6,
            [(5.4, 0), (7.35, 0), (7.35, 1.3), (7, 2.2), (6.6, 2.65), (5.4, 2.65), (5.4, 0)],
        )
        m.ring("e1dece", 0, 0, 8.6, 5.62, 1.7, 4.56)
        thread(4.76, 0.7, 1.58, 4)
    elif key == "spring_washer":
        m.mass = 6
        m.add(s, (0, 0, 0), (22.7, 22.7, 6.42), "washer")
    elif key in ("ball_bearing", "tapered_bearing", "flange_bearing"):
        taper = key == "tapered_bearing"
        flange = key == "flange_bearing"
        h = 16 if taper else 15
        m.mass = 1560 if flange else 154 if taper else 128
        m.ring(s, 0, 0, 0, 26, h, 22)
        m.ring("chrome", 0, 0, 0, 16.5, h + 1, 12.5)
        for x, y in orbit(14 if taper else 11, 19.25):
            if taper:
                m.turn("chrome", x, y, -6, [(0, 0), (2.2, 0), (2.9, 12), (0, 12)], sides=16)
            else:
                m.oval("chrome", x, y, 0, 6.6, 6.6, 6.6)
        # Retainer posts sit between balls, leaving the rolling surfaces exposed.
        count = 14 if taper else 11
        for x, y in orbit(count, 19.25, pi / count):
            m.cylinder(g, x, y, 0, 1.75, 13 if taper else 7.6, sides=12)
        for a in (-1, 1):
            for radius in (17.7, 21.9):
                m.ring(g, 0, 0, (6.25 if taper else 3.4) * a, radius, 0.84, radius - 1.18)
            m.ring(s, 0, 0, (h / 2 + 0.04) * a, 25, 0.14, 24.7)
        if flange:
            m.ring("314453", 0, 0, -2, 39, 23, 25)
            for x in (-38, 38):
                for y in (-38, 38):
                    m.ring("314453", x, y, -7, 11, 12, 6.3)
                m.box("314453", x, 0, -7, 20, 56, 12, 3)
                m.box("314453", 0, x, -7, 56, 20, 12, 3)
            m.ring(s, 0, 0, 15, 18, 18, 12.5)
            m.cylinder(d, 0, -17, 15, 4, 5, "y", 6)
    elif key == "shaft_collar":
        m.mass = 40
        m.sculpt(s, _split, 13, 6.35, 0, 13, 0.032)
        m.cylinder(k, 9.15, 0, 0, 1.5, 13, "y")
        m.cylinder(k, 0, -11, 0, 3.5, 6, "y")
        m.cylinder("iron", 0, -14, 0, 2, 1, "y", 6)
    elif key == "flexible_coupling":
        m.mass = 59
        for z in (-15, 15):
            m.sculpt(s, _split, 15, 5.5, z, 10, 0.026)
            m.cylinder(k, 0, -13, z, 2.8, 6, "y")
            m.cylinder(k, 10, 0, z, 1.45, 17, "y")
        for rad in (9, 11, 13):
            helix(s, rad, 1.79, -10, 4, 5)
    elif key in ("spur_gear", "bevel_gear", "worm_gear", "timing_pulley", "chain_sprocket"):
        count, rad, h, bore, mat, m.mass = {
            "spur_gear": (20, 22, 8, 5, s, 72),
            "bevel_gear": (20, 13.5, 6, 4, d, 34),
            "worm_gear": (60, 31, 13, 7, g, 283),
            "timing_pulley": (15, 5.2, 10, 2.38, s, 6),
            "chain_sprocket": (19, 62, 11, 9.5, d, 740),
        }[key]
        open_web = key == "chain_sprocket"
        m.sculpt(mat, _teeth, key, count, rad, h, 46 if open_web else bore)
        if open_web:
            m.ring(mat, 0, 0, h / 2, 26, h, bore)
            for i in range(6):
                a = pi * i / 3
                m.plate(
                    mat,
                    [
                        (x * cos(a) - y * sin(a), x * sin(a) + y * cos(a))
                        for x, y in [
                            (23, -10),
                            (32, -7),
                            (40, -7),
                            (47, -11),
                            (47, 11),
                            (40, 7),
                            (32, 7),
                            (23, 10),
                        ]
                    ],
                    h / 2,
                    h - 0.6,
                    edge=0.75,
                )
        m.ring(mat, 0, 0, h * 1.35, max(rad * 0.47, bore * 1.6), h * 0.78, bore)
        if key == "timing_pulley":
            for z in (0, h):
                m.ring(s, 0, 0, z, rad + 1, 1, bore)
        m.ring(mat, 0, 0, h * 1.73, max(rad * 0.42, bore * 1.5), h * 0.09, bore)
    elif key in ("compression_spring", "extension_spring", "torsion_spring"):
        if key == "compression_spring":
            m.mass = 12

            def coil(j):
                u = j / 48
                # Close the pitch at each seat without crossing the previous turn.
                z = 1.48 * u + 4.4 * max(0, min(u - 1, 8))
                return 4.85 * cos(2 * pi * u), 4.85 * sin(2 * pi * u), z

            m.tube(s, 0.7, *(coil(j) for j in range(481)), sides=16)
        elif key == "extension_spring":
            m.mass = 510
            helix(d, 12, 1.9, 0, 4, 46)
            for z, a in [(0, -1), (184, 1)]:
                m.hose(d, 1.9, (12, 0, z), (12, 0, z + 5 * a), (6, 0, z + 8 * a), (0, 0, z + 9 * a))
                m.loop(d, 0, 0, z + a * 20, 22, 22, 1.9, "y", n=60)
        else:
            m.mass = 18
            helix(s, 6, 0.94, 0, 1.98, 14)
            for a, z in [(-1, 0), (1, 27.72)]:
                m.hose(
                    s, 0.94, (6, 0, z), (6, 31 * a, z), (4, 33 * a, z), (-2, 33 * a, z), sides=16
                )
    elif key == "retaining_ring":
        m.mass = 1.7
        m.sculpt(d, _split, 8.95, 7.05, 0, 1.7, 0.51)
        for y in (-3.3, 3.3):
            m.ring(d, 8, y, 0, 1.9, 1.7, 0.83)
    elif key == "cotter_pin":
        m.mass = 9
        m.loop(s, 0, 0, 0, 8, 11, 1.53)
        for a in (-1, 1):
            m.hose(
                s,
                1.49,
                (a * 3, -3, 0),
                (a * 1.51, -6, 0),
                (a * 1.51, -23, 0),
                (a * 2.8, -30 + a * 2, 0),
                sides=20,
            )
    elif key == "door_hinge":
        m.mass = 188
        for a in (-1, 1):
            size = (38, 89, 3.2)
            holes = [(4 * a, -29), (-6 * a, 0), (4 * a, 29)]
            m.add(s, (22 * a, 0, 0), size, "drilled", size, 1, 3, holes, 2.65, 2.45)
        for i in range(5):
            y = i * 17.8 - 35.6
            m.ring(s, 0, y, 3.45, 5.08, 17.5, 2.9, "y", 64)
            m.box(s, 3 * (-1) ** i, y, 0, 6, 17.5, 3.2, 0.23)
        m.cylinder("chrome", 0, 0, 3.45, 2.8, 90, "y")
        for end in (-1, 1):
            m.cylinder("chrome", 0, 45.25 * end, 3.45, 5.22, 1.7, "y")
    elif key == "swivel_caster":
        m.mass = 860
        m.cylinder("rubber", 26, 0, 51, 51, 32, "y")
        m.cylinder(s, 26, 0, 51, 32, 34, "y")
        m.cylinder(d, 26, 0, 51, 9, 56, "y", 6)
        for sign in (-1, 1):
            m.tube(s, 7, (26, 25 * sign, 51), (1, 25 * sign, 106), (0, 9 * sign, 112))
        m.cylinder(s, 0, 0, 116, 34, 16)
        size = (91, 65, 5)
        holes = [(x, y) for y in (-23, 23) for x in (-35, 35)]
        m.add(s, (0, 0, 126), size, "drilled", size, 2, 2, holes, 4.2, 0.35)
    elif key == "ball_valve":
        m.mass = 264
        m.ring(g, 0, 0, 0, 16, 48, 7, "x")
        for a in (-1, 1):
            m.ring(g, a * 26, 0, 0, 14, 19, 8, "x", 6)
            m.ring(g, a * 21, 0, 0, 16.7, 3, 13, "x")
            m.ring(g, a * 35, 0, 0, 12, 2.5, 8, "x")
        m.cylinder(g, 0, 0, 18, 10, 22)
        m.cylinder(g, 0, 0, 25, 12, 6, sides=6)
        m.ring(s, 0, 0, 33, 8, 2, 5)
        m.box(s, 30, 0, 31, 82, 14, 4)
        m.grasp(m.box("d92e1b", 70, 0, 32, 65, 16, 9, 3), "y")
        m.cylinder(s, 0, 0, 36, 6, 8, sides=6)
    elif key == "pipe_elbow":
        m.mass = 54
        m.add("copper", (13.5, 0, 13.5), (41, 16, 41), "elbow")
        for axis, x, z in (("z", 26, -18), ("x", -18, 26)):
            m.turn(
                "copper",
                x,
                0,
                z,
                [
                    (8, 0),
                    (9.2, 0),
                    (9.4, 0.24),
                    (9.4, 11),
                    (9.2, 12),
                    (8.2, 13.5),
                    (7.8, 13.5),
                    (7.8, 11),
                    (8, 10.8),
                    (8, 0),
                ],
                axis,
                72,
            )
    elif key == "quick_connect":
        m.mass = 105
        m.ring(g, 0, 0, 0, 11, 21, 5.7, sides=6)
        m.ring(g, 0, 0, 17, 9, 15, 5.7)
        m.ring(g, 0, 0, 30, 12, 19, 5.7)
        m.ring(g, 0, 0, 30, 12.75, 11, 11, sides=192, teeth=48)
        for z in (23, 37):
            m.ring("gold", 0, 0, z, 12.45, 0.85, 11)
        for x, y in orbit(6, 5.75):
            m.oval("chrome", x, y, 36, 2, 2, 2)
        m.ring(k, 0, 0, 38, 8, 2, 5.7)
