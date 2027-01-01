"""Cicada. Crossing request practice fixture with a tactile direction arrow."""

from math import cos, pi, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, Drawing, Original, metres


def shells(asset):
    p = next(v for v in asset.parts if v.name == "arrow")
    # One raised arrow with its relief fixed to the moving disk.
    outline = np.array([[-32, -6], [3, -6], [3, -19], [32, 0], [3, 19], [3, 6], [-32, 6]])
    vs, ns, fs = [], [], []
    for s in (-1, 1):
        start = len(vs)
        vs.extend((x, s * 2, z) for x, z in outline)
        ns.extend([(0, s, 0)] * 7)
        for tri in ((0, 1, 5), (5, 6, 0), (2, 3, 1), (1, 3, 5), (5, 3, 4)):
            fs.append([start + k for k in (tri if s < 0 else tri[::-1])])
    for i, (x, z) in enumerate(outline):
        u, v = outline[(i + 1) % 7]
        normal = np.array([v - z, 0, x - u])
        start = len(vs)
        vs.extend(((x, -2, z), (x, 2, z), (u, 2, v), (u, -2, v)))
        ns.extend([normal / np.linalg.norm(normal)] * 4)
        fs.extend(((start, start + 1, start + 2), (start, start + 2, start + 3)))
    return {p.name: (np.asarray(vs) * p.size[0] / 64, np.asarray(fs), np.asarray(ns), p.finish)}


def build():
    d = Drawing()
    b = d.block
    dark = Finish((46, 49, 55), 0.43, 0.32)
    amber = Finish((232, 163, 31), 0.31, 0.16)
    ivory = Finish((236, 231, 207), 0.42)
    green = Finish((80, 172, 124), 0.29)
    b("plate", dark, (0, 56, 176), (98, 16, 352), 7, solid=True)
    for j, z in enumerate((16, 336)):
        b(f"washer_{j}", BLACK, (0, 49, z), (27, 5, 27), 2, axis="y")
        b(f"bolt_{j}", NICKEL, (0, 44, z), (17, 9, 17), 4, axis="y")
        b(f"slot_{j}", BLACK, (0, 39, z), (12, 2, 2), 0.86)
    b("spine", dark, (0, 31, 175), (123, 42, 271), 17, solid=True)
    b("body", amber, (0, -16, 179), (159, 89, 264), 34, solid=True)
    b("face", BLACK, (0, -54, 178), (134, 26, 230), 12, solid=True)
    b("bezel", dark, (0, -67, 140), (127, 18, 127), 7, axis="y")
    b("bead", NICKEL, (0, -77, 140), (113, 7, 113), 3.45, axis="y")
    b("key", BLACK, (0, -87, 140), (98, 21, 98), 10, axis="y", link="request", grams=128)
    b("arrow", ivory, (0, -99, 140), (64, 4, 38), link="request")
    for i in range(20):
        a = i * pi / 10
        b(
            f"pip_{i}",
            dark,
            (38 * cos(a), -97, 140 + 38 * sin(a)),
            (3, 3, 3),
            1.38,
            axis="y",
            link="request",
        )
    b("screen", BLACK, (0, -68, 249), (109, 5, 45), 2.43)
    b("lamp", green, (0, -68, 213), (89, 7, 10), 3.47)
    b("badge", dark, (0, -68, 71), (71, 6, 16), 2.92)
    for j, x in enumerate((-56, 56)):
        b(f"cheek_{j}", amber, (x, -65, 253), (10, 40, 64), 4.93)
        for i in range(6):
            b(f"ridge_{j}_{i}", dark, (x * 1.41, -17, 149 + i * 11), (4, 29, 5), 1.93)
    b("hood", amber, (0, -68, 285), (128, 52, 13), 6)
    b("bearing", dark, (0, -20, 51), (27, 18), 5, solid=True)
    profile = [(0, 6), (9, 6), (12, 9), (19, 36), (19, 40), (0, 40)]
    d.parts.append(
        Part.revolved("cone", [metres(v) for v in profile], BLACK, "turn", xy=(0, -0.02))
    )
    d.round_contact("turn", BLACK, (0, -20, 24), 11, 31, 2, 32)
    b("axle", NICKEL, (0, -20, 42), (9, 12), 2, link="turn")
    for j in range(10):
        a = j * pi / 5
        for k in range(4):
            r = 12 + 1.63 * k
            b(
                f"nub_{j}_{k}",
                amber if j == 7 else dark,
                (r * cos(a), r * sin(a) - 20, 13 + 6 * k),
                (2.56, 8),
                1.21,
                link="turn",
            )
    return Asset(
        "cicada_crossing_button",
        d.parts,
        [
            Joint(
                "request",
                (0, 1, 0),
                0.005,
                (0, -0.097, 0.140),
                spring=Spring(850, rest=-0.001),
                damping=2.2,
                resistance=0.38,
            ),
            Joint(
                "turn",
                (0, 0, 1),
                2 * pi,
                (0.008, -0.02, 0.019),
                (0, -0.02, 0.02),
                damping=0.002,
                resistance=0.003,
            ),
        ],
        sites=[
            Site("press", "key", ("press", "release"), (0, -1, 0)),
            Site("feel", "cone", ("turn",)),
        ],
        markings=[
            Marking("state", "screen", "STOP", style="display"),
            Marking("name", "badge", "CICADA", style="key"),
        ],
    )


design = Original(
    "cicada_crossing_button",
    build,
    family="electronics",
    environment="street",
    interactions=("request", "wait", "signal", "press", "release", "turn"),
    materials=("steel", "polymer"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    shells=shells,
    fine_turning=True,
    coated_parts=("plate", "body", "hood"),
    notes="Cicada crossing button. Press the raised arrow. After a three-second wait the walk lamp and tactile cone run for seven seconds. Extra presses do not restart the timer. Fixed mounting strip and hood. Studio exercise only, no traffic control, vibration or sound.",
)
