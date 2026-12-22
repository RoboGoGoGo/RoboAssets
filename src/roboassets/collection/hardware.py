"""Machine elements with visual bores, raised helices, races and teeth."""

from math import cos, pi, sin

from .parts import orbit


def build(m, key):
    s, k, d, g = "steel", "blackmetal", "iron", "brass"

    def helix(mat, rad, wire, z, pitch, count):
        a = [i * 2 * pi / 24 for i in range(24 * count + 1)]
        return m.tube(
            mat, wire, *((rad * cos(u), rad * sin(u), z + pitch * u / (2 * pi)) for u in a), sides=8
        )

    def thread(rad, z, pitch, count):
        helix(s, rad, pitch * 0.31, z, pitch, count)

    if key == "hex_bolt":
        m.mass = 170
        m.cylinder(s, 0, 0, 5, 13.6, 10, sides=6)
        m.cylinder("chrome", 0, 0, 10, 11, 1.4)
        m.cylinder(s, 0, 0, 54, 7.6, 88)
        thread(7.64, 48, 2.31, 21)
    elif key == "socket_screw":
        m.mass = 2
        m.ring(k, 0, 0, 1.6, 2.86, 3.2, 1.55)
        m.cylinder(d, 0, 0, 2.85, 1.62, 0.72)
        m.ring(k, 0, 0, 1.67, 1.69, 2.9, 1.13, sides=6)
        m.cylinder(d, 0, 0, 8.5, 1.58, 11.2)
        helix(k, 1.6, 0.21, 3.5, 0.79, 13)
    elif key == "wing_nut":
        m.mass = 9
        m.ring(s, 0, 0, 4, 6, 8, 3.2)
        thread(3.24, 0.5, 1.2, 5)
        for a in (-1, 1):
            m.tube(s, [2.8, 3, 1.8], (a * 5, 0, 3), (a * 10, 0, 8), (a * 15, 0, 15))
            m.oval(s, 11 * a, 0, 11, 10, 4, 13, tilt=a * 0.64)
    elif key == "locknut":
        m.mass = 13
        m.ring(s, 0, 0, 3.5, 8.45, 7, 4.79, sides=6)
        m.ring(s, 0, 0, 7.6, 7.4, 2.5, 5.5)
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
        for a in (-1, 1):
            m.ring(g, 0, 0, 4 * a, 22.1, 1, 16.4)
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
        m.ring(s, 0, 0, 0, 13, 13, 6.35)
        m.cylinder(k, 0, -11, 0, 3.5, 6, "y")
        m.cylinder("iron", 0, -14, 0, 2, 1, "y", 6)
    elif key == "flexible_coupling":
        m.mass = 59
        for z in (-15, 15):
            m.ring(s, 0, 0, z, 15, 10, 5.5)
            m.cylinder(k, 0, -13, z, 2.8, 6, "y")
            m.box("iron", 11, 0, z, 8, 0.7, 10)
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
        if key == "bevel_gear":
            m.turn(
                mat,
                0,
                0,
                0,
                [(bore, 0), (rad, 0), (rad, 0.8), (rad * 0.73, h), (bore, h), (bore, 0)],
                sides=8 * count,
                teeth=count,
            )
        else:
            m.ring(mat, 0, 0, h / 2, rad, h, bore, sides=count * 8, teeth=count)
        m.ring(mat, 0, 0, h * 1.35, max(rad * 0.47, bore * 1.6), h * 0.78, bore)
        if key == "timing_pulley":
            for z in (0, h):
                m.ring(s, 0, 0, z, rad + 1, 1, bore)
        if key == "chain_sprocket":
            for x, y in orbit(6, 40):
                m.cylinder("blackmetal", x, y, h, 7, 1)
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
            for z in (-11, 195):
                m.loop(d, 12, 0, z, 23, 24, 2, "y")
        else:
            m.mass = 18
            helix(s, 6, 0.94, 0, 1.98, 14)
            m.tube(s, 0.94, (6, 0, 0), (6, 32, 0))
            m.tube(s, 0.94, (6, 0, 27.72), (6, -31, 28))
    elif key == "retaining_ring":
        m.mass = 1.7
        m.tube(d, 0.95, *((8 * cos(0.13 * j), 8 * sin(0.13 * j), 0) for j in range(3, 46)))
        for y in (-3.3, 3.3):
            m.ring(d, 8, y, 0, 1.9, 1.7, 0.83)
    elif key == "cotter_pin":
        m.mass = 9
        m.loop(s, 0, 0, 0, 8, 11, 1.53)
        for a in (-1, 1):
            m.tube(s, 1.54, (a * 3, -3, 0), (a * 1.5, -6, 0), (a * 1.5, -30 + a * 2, 0))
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
        m.cylinder(g, 0, 0, 18, 10, 22)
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
        for i in range(6):
            m.ring("gold", 0, 0, 25 + 2 * i, 12.45, 0.8, 11)
        m.ring(k, 0, 0, 38, 8, 2, 5.7)
