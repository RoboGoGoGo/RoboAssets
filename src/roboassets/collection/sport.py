"""Sports and outdoor inventory. Cords, straps and strings retain their rest shapes."""

from math import cos, pi, sin

import numpy as np

from .footwear import shoe
from .forms import _join, _strip
from .parts import orbit


def _helmet_shell():
    angle = np.arange(96) * pi / 48
    rings = []
    # A deep rear skirt and a shorter eyebrow leave the inside accessible.
    for height, inset in [
        (-25, 0),
        (-16, 0),
        (6, 0),
        (29, 0),
        (34, 1),
        (34, 10),
        (31, 13),
        (8, 13),
        (-18, 13),
        (-25, 11),
    ]:
        h = height + 14 * np.sin(angle) * (height + 25) / 59
        radial = np.sqrt(1 - ((h + 27) / 109) ** 2)
        rings.append(
            np.c_[(110 * radial - inset) * np.cos(angle), (138 * radial - inset) * np.sin(angle), h]
        )
    return _join([_strip(rings + [rings[0]])])


def _cuff():
    a = np.arange(64) * pi / 32
    rings = []
    for y, w, h in [
        (-116, 56, 42),
        (-110, 60, 46),
        (-81, 61, 46),
        (-44, 62, 47),
        (-12, 60, 42),
        (-6, 44, 29),
        (-105, 44, 29),
        (-116, 47, 34),
    ]:
        rings.append(np.c_[w * np.cos(a), np.full_like(a, y), -h * np.sin(a)])
    return _join([_strip(rings + [rings[0]])])


def _helmet_rib(index):
    rings = []
    for angle in np.linspace(-1.39, 1.39, 45):
        radius = cos(angle)
        x = index * 31
        rings.append(
            [
                (
                    (x + dx * 1.25) * radius,
                    132 * sin(angle),
                    -27 + (109 * (1 - ((x + dx * 1.25) / 110) ** 2) ** 0.5 + dz) * radius,
                )
                for dx, dz in [
                    (-10, -8),
                    (-10, 0),
                    (-6, 3),
                    (6, 3),
                    (10, 0),
                    (10, -8),
                    (7, -12),
                    (-7, -12),
                ]
            ]
        )
    return _strip(rings, ends=True)


def build(m, key):
    s, k, g, w = "steel", "black", "rubber", "white"
    if key in (
        "basketball",
        "soccer_ball",
        "baseball",
        "tennis_ball",
        "rugby_ball",
        "medicine_ball",
    ):
        rad, mat, m.mass = {
            "basketball": (120, "basketball", 620),
            "soccer_ball": (110, "football", 430),
            "baseball": (36.5, "baseball", 145),
            "tennis_ball": (33, "felt", 58),
            "rugby_ball": (95, w, 440),
            "medicine_ball": (178, "hide", 6360),
        }[key]
        length = 148 if key == "rugby_ball" else rad
        m.oval(mat, 0, 0, 0, length * 2, rad * 2, rad * 2)
        if key == "soccer_ball":
            # Each face of the football follows the great-circle seams.
            # The small valve is an independent part.
            m.cylinder("black", 0, 0, -109, 4, 3)
        elif key == "basketball":
            m.cylinder("rubber", 0, -119.6, 0, 3, 1.3, "y")
        elif key == "baseball":
            # Each pair of threads crosses from punctures on adjacent leather panels.
            def stitch(u, offset):
                phi = 0.91 * sin(2 * u) + offset / rad
                return (rad * cos(phi) * cos(u), rad * cos(phi) * sin(u), rad * sin(phi))

            for j in range(108):
                u = j * pi / 54
                for side in (-1, 1):
                    m.tube(
                        "b3272f",
                        0.39,
                        stitch(u, 2.05 * side),
                        stitch(u + 0.022, 0.97 * side),
                        stitch(u + 0.026, 0),
                        sides=7,
                    )
        elif key != "tennis_ball":
            band = "0b365c" if key == "rugby_ball" else g
            for axis in ("z", "y"):
                m.loop(
                    band,
                    0,
                    0,
                    0,
                    2 * length if axis == "z" else 2 * rad,
                    2 * rad if axis == "z" else 2 * length,
                    rad * 0.016,
                    axis,
                    n=64,
                )
            if key == "medicine_ball":
                m.loop("mesh", 0, 0, 0, 355, 355, 4, "x")
                m.oval("canvas", 0, -176, 0, 95, 11, 62)
                m.badge("canvas", (0, -181, 0), (58, 2, 29), "14 LB")
                for a in (-1, 1):
                    m.loop(g, a * 100, 0, 0, 294, 294, 2.6, "x", n=80)
            if key == "rugby_ball":
                for x in range(-32, 33, 8):
                    h = 95 * (1 - (x / 148) ** 2) ** 0.5
                    m.hose(
                        "navy",
                        1.8,
                        (x, -13, h - 2),
                        (x, -7, h + 2),
                        (x, 7, h + 2),
                        (x, 13, h - 2),
                        steps=2,
                    )
                for x in (-92, 92):
                    m.loop("navy", x, 0, 0, 148, 148, 5, "x", n=72)
                m.cylinder(g, 0, -95, 0, 4, 2, "y")
    elif key in ("tennis_racket", "badminton_racket"):
        badminton = key == "badminton_racket"
        mat = "174c3e" if not badminton else "da4c20"
        W, D, grip, m.mass = (198, 247, 11, 85) if badminton else (276, 334, 16, 305)
        m.loop(mat, 0, 0, 0, W, D, 5 if badminton else 11, n=64)
        for axis, count in [("x", 22 if badminton else 19), ("y", 21 if badminton else 16)]:
            span, length = (D, W) if axis == "x" else (W, D)
            for j in range(count):
                offset = (j - (count - 1) / 2) * span / (count + 1)
                reach = length * 0.5 * (1 - (2 * offset / span) ** 2) ** 0.5
                z = 0.41 if axis == "x" else -0.41
                m.cylinder(
                    "canvas",
                    0 if axis == "x" else offset,
                    offset if axis == "x" else 0,
                    z,
                    0.43 if badminton else 0.68,
                    2 * reach,
                    axis,
                    8,
                )
                for a in (-1, 1):
                    end = a * (reach - (4 if badminton else 9))
                    m.cylinder(
                        k,
                        end if axis == "x" else offset,
                        offset if axis == "x" else end,
                        z,
                        1.65 if badminton else 2.3,
                        6,
                        axis,
                        8,
                    )
        if badminton:
            m.cylinder(k, 0, -238, 0, 4, 244, "y")
        else:
            for a in (-1, 1):
                m.hose(mat, 10, (a * 83, -131, 0), (a * 62, -200, 0), (a * 9, -292, 0))
        start = 345 if badminton else 275
        m.grasp(m.cylinder("hide", 0, -start - 70, 0, grip, 156, "y", 8))
        m.tube(
            g,
            0.92,
            *[
                (grip * cos(a), -start - 2.48 * a, grip * sin(a))
                for a in np.linspace(0, 18 * pi, 225)
            ],
            sides=7,
        )
        m.cylinder(mat, 0, -start, 0, grip + 1, 13, "y")
        m.cylinder(k, 0, -start - 149, 0, grip + 3, 7, "y")
    elif key == "baseball_bat":
        m.mass = 890
        m.grasp(
            m.turn(
                "maple",
                0,
                0,
                0,
                [
                    (0, 0),
                    (23, 0),
                    (25, 6),
                    (24, 11),
                    (14, 16),
                    (13, 242),
                    (17, 420),
                    (31, 610),
                    (34, 758),
                    (33, 823),
                    (28, 838),
                    (23, 838),
                    (21, 836),
                    (19, 829),
                    (14, 825),
                    (0, 823),
                ],
            )
        )
        m.cylinder("walnut", 0, 0, 17, 14.5, 3)
        m.cylinder("walnut", 0, 0, 653, 33, 12)
        m.cylinder("walnut", 0, 0, 672, 34, 4)
    elif key == "golf_club":
        m.mass = 330
        m.tube("blackmetal", [6, 8], (0, 0, 30), (-142, 0, 1115))
        m.grasp(m.tube(g, [11, 14], (-116, 0, 914), (-146, 0, 1143)))
        m.oval("blackmetal", 44, 0, 33, 124, 109, 71)
        m.plate(
            s,
            [(-5, 17), (11, 8), (84, 10), (98, 22), (94, 45), (78, 57), (9, 54), (-5, 43)],
            -46,
            19,
            side=True,
            edge=4,
        )
        m.tube(s, [11, 8], (-2, 0, 44), (-7, 0, 95))
        for j in range(8):
            m.box("iron", 47, -55.6, 19 + j * 4, 69, 0.65, 1)
    elif key == "hockey_stick":
        m.mass = 385
        m.tube(k, [16, 15, 14], (0, 0, 40), (-130, 0, 1035), (-191, 0, 1598))
        m.plate(
            "hide",
            [
                (-14, 7),
                (1, 0),
                (209, 0),
                (242, 4),
                (255, 19),
                (255, 48),
                (248, 65),
                (230, 69),
                (90, 62),
                (39, 70),
                (12, 110),
                (-8, 87),
            ],
            0,
            19,
            side=True,
            edge=4,
        )
        m.tube("mesh", 18, (-175, 0, 1445), (-191, 0, 1598))
        for i in range(8):
            m.box(g, 137 + 13 * i, 0, 33, 11, 20, 65)
    elif key == "kettlebell":
        m.mass = 16000
        m.oval("iron", 0, 0, 92, 194, 164, 178)
        m.cylinder("iron", 0, 0, 11, 55, 22)
        m.grasp(
            m.hose(
                "iron",
                18,
                (-68, 0, 136),
                (-89, 0, 209),
                (-80, 0, 236),
                (-55, 0, 250),
                (55, 0, 250),
                (80, 0, 236),
                (89, 0, 209),
                (68, 0, 136),
            ),
            "y",
        )
        m.cylinder(k, 0, -79, 98, 34, 8, "y")
        m.badge(k, (0, -83, 98), (44, 1.2, 25), "16 KG")
        for x in (-87, 87):
            m.cylinder("f6c32a", x, 0, 214, 19, 10)
    elif key == "foam_roller":
        m.mass = 530
        m.ring(g, 0, 0, 0, 76, 454, 51, "x", 96)
        for x in range(-200, 201, 40):
            m.ring(g, x, 0, 0, 79, 33, 75, "x", 96, teeth=24)
        for x in (-225, 225):
            m.ring(k, x, 0, 0, 73, 7, 50, "x", 96)
            m.loop("iron", x * 1.02, 0, 0, 124, 124, 1.5, "x")
    elif key == "yoga_block":
        m.mass = 196
        for a in (-1, 1):
            m.box("foam", 0, 0, 26 * a, 228, 152, 50, 8)
            m.box("674779", 0, 0, 7 * a, 227, 151, 11, 4)
        m.box("9162a0", 0, 0, 0, 228.4, 152.4, 8, 3)
    elif key == "ab_roller":
        m.mass = 608
        m.cylinder(s, 0, 0, 0, 14, 314, "x")
        m.ring(g, 0, 0, 0, 91, 74, 60, "x")
        for a in (-1, 1):
            m.grasp(m.cylinder(k, 101 * a, 0, 0, 19, 111, "x"), "y")
            for i in range(7):
                m.cylinder(g, a * (60 + i * 14), 0, 0, 20, 6, "x")
        m.ring(k, 0, 0, 0, 29, 81, 13, "x")
        for x in range(-30, 31, 15):
            m.ring(g, x, 0, 0, 93, 9, 89, "x", 64)
        for x, y in orbit(8, 62):
            m.tube("iron", 8, (0, 0, 0), (0, x, y))
    elif key == "bicycle_helmet":
        m.mass = 266
        m.loop("iron", 0, 0, -24, 201, 266, 11, n=96)
        for i in range(-3, 4):
            m.sculpt(w, _helmet_rib, i)
        m.sculpt(w, _helmet_shell)
        for a in (-1, 1):
            m.hose(k, 5, (a * 87, -49, -28), (a * 51, 0, -140), (a * 84, 73, -28))
        m.hose(k, 4, (-56, 0, -115), (-35, 0, -144), (35, 0, -144), (56, 0, -115))
        m.box(k, 12, 0, -142, 28, 17, 12)
    elif key == "boxing_glove":
        m.mass = 397
        m.oval("glove", 0, 39, 0, 146, 173, 121, 2, 0.04)
        m.oval("glove", -58, 4, 12, 61, 114, 68, tilt=-0.3)
        m.sculpt("hide", _cuff)
        m.hose("hide", 2, (-56, -11, 23), (-45, 14, 49), (0, 15, 60), (45, 14, 49), (57, -11, 23))
        m.printed(w, (0, -79, 44), (61, 31, 5), "BOX")
        m.loop(k, 0, -114, 0, 102, 76, 5, "y")
    elif key == "swim_goggles":
        m.mass = 47
        for a in (-1, 1):
            m.loop(g, a * 33, 0, 0, 57, 37, 6)
            m.oval("smoke", a * 33, 0, 4, 56, 36, 13)
            m.loop(k, a * 33, 0, 5, 55, 35, 2.5)
            m.box(k, a * 66, 0, 0, 13, 16, 9, 4)
        m.box(k, 0, 0, 0, 19, 9, 6)
        m.hose(
            "rubber",
            3,
            (-65, 0, 0),
            (-81, 0, -66),
            (-56, 0, -154),
            (0, 0, -172),
            (56, 0, -154),
            (81, 0, -66),
            (65, 0, 0),
        )
    elif key == "roller_skate":
        m.mass = 1340
        shoe(m, "skate")
        for x in (-84, 84):
            m.box("chrome", x, 0, 72, 52, 56, 9, 4)
            m.cylinder("iron", x, 0, 57, 13, 29)
            m.cylinder(s, x, 0, 35, 9, 151, "y")
            for a in (-1, 1):
                m.ring("83cfcd", x, a * 55, 35, 35, 34, 14, "y")
                m.ring("chrome", x, a * 55, 35, 14.4, 34, 8.6, "y")
                m.cylinder("iron", x, a * 73, 35, 11, 6, "y", 6)
        m.cylinder(s, 126, 0, 61, 10, 25)
        m.cylinder("rubber", 126, 0, 44, 21, 22)
    elif key == "carabiner":
        m.mass = 94
        m.hose(
            s,
            6,
            (10, 0, -29),
            (4, 0, -42),
            (-22, 0, -38),
            (-30, 0, -18),
            (-30, 0, 32),
            (-20, 0, 51),
            (10, 0, 53),
            (26, 0, 46),
            (32, 0, 30),
            sides=24,
        )
        m.hose(s, 5, (10, 0, -29), (32, 0, 30), steps=0)
        m.cylinder(k, 10, 0, -29, 3, 14, "y")
        m.grasp(m.hose("brass", 10, (15, 0, -15), (27, 0, 17), steps=0, sides=24), "y")
        for z in range(-10, 15, 5):
            m.hose(
                k,
                10.5,
                (20.6 + 0.375 * z, 0, z),
                (21.25 + 0.375 * z, 0, z + 1.7),
                steps=0,
                sides=24,
            )
    elif key == "camping_mug":
        m.mass = 90
        m.turn("163863", 0, 0, 0, [(0, 0), (30, 0), (32, 3), (32, 57), (30, 57), (30, 4), (0, 4)])
        m.loop(w, 0, 0, 56, 63, 63, 2)
        m.hose(
            "163863", 4, (30, 0, 48), (56, 0, 48), (62, 0, 43), (60, 0, 21), (32, 0, 11), sides=20
        )
        m.ring("163863", 0, 0, 1, 30, 4, 28)
    elif key == "hiking_boot":
        m.mass = 496
        shoe(m, "boot")
    elif key == "trekking_pole":
        m.mass = 246
        for z, rad, h, mat in [
            (63, 5, 126, "iron"),
            (264, 7, 341, s),
            (620, 8, 397, "cb4f22"),
            (950, 9, 331, k),
        ]:
            m.cylinder(mat, 0, 0, z, rad, h)
        m.grasp(m.cylinder("rubber", 0, 0, 1177, 17, 159))
        for z in (427, 800):
            m.cylinder(k, 0, 0, z, 13, 40)
            m.box(g, 12, 0, z, 15, 18, 32)
        m.cylinder(g, 0, 0, 91, 28, 5)
        m.hose(
            "mesh", 5, (10, 0, 1241), (82, 0, 1201), (109, 0, 1053), (68, 0, 1048), (14, 0, 1223)
        )
        for z in (427, 800):
            m.cylinder(s, 13, 0, z, 5, 22, "y")
            m.box(k, 18, 0, z - 15, 8, 19, 51, 3)
        m.cylinder(k, 0, 0, 1254, 20, 12)
    elif key == "binoculars":
        m.mass = 585
        m.box(k, 0, 0, 0, 105, 72, 28)
        for a in (-1, 1):
            m.cylinder(g, a * 36, 0, 0, 29, 125, "y")
            m.cylinder("screen", a * 36, -63, 0, 24, 4, "y")
            m.ring(k, a * 36, -67, 0, 29, 14, 23, "y")
            m.ring("iron", a * 36, -67, 0, 23, 4, 21, "y")
            m.oval("183142", a * 36, -65, 0, 42, 5, 42)
            m.cylinder("screen", a * 36, 93, 0, 14, 3, "y")
            m.ring(g, a * 36, 94, 0, 20, 10, 13, "y")
            m.cylinder(k, a * 36, 76, 0, 19, 33, "y")
            for z in (63, 70, 77, 84):
                m.cylinder(g, a * 36, z, 0, 20, 4, "y")
        m.cylinder("iron", 0, 33, 0, 15, 28, "y")
    elif key == "gas_canister":
        m.mass = 375
        m.turn(
            "bd2622",
            0,
            0,
            0,
            [(0, 0), (54, 0), (55, 5), (55, 63), (52, 71), (42, 78), (18, 86), (0, 86)],
        )
        m.loop(s, 0, 0, 3, 110, 110, 2)
        m.cylinder(s, 0, 0, 87, 18, 7)
        m.cylinder("brass", 0, 0, 94, 7, 9)
        m.cylinder(w, 0, 0, 29, 55.35, 6)
        m.ring(s, 0, 0, 93, 9, 8, 6, sides=6)
        m.ring("brass", 0, 0, 99, 6, 3, 3)
        m.cylinder(k, 0, 0, 99, 2, 2)
        m.badge("bd2622", (0, -55, 48), (41, 1, 18), "FUEL")
