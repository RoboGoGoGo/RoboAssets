"""Pippin. A twin-column lift for bringing a captive bottle up to a crimping bell."""

from math import cos, pi, sin

from ..model import Finish, Part
from ..originals.drawing import metres
from .bench import Bench, DrawingReview, brass, ink, ivory, red, rubber, steel, yellow

review = DrawingReview(
    "Pippin bottle capper",
    "Raise the front grip to seat the practice crown in the stationary bell. Lower the bottle to inspect the rim. The bottle and cap stay on the lift. No cap deformation, seal or liquid is simulated.",
    "hopfen_crown_capper",
    "A guided elevator raises the bottle and crown into a fixed die between two columns. Hopfen slides the bottle horizontally under a descending ram. Vireo rotates a threaded closure.",
    ("steel", "rubber", "brass", "glass"),
)


def build():
    d = Bench()
    b = d.part
    d.feet(80, 53, 6, 24)
    b("bed", ink, (0, 0, 15), (202, 146, 18), 8, solid=True)
    b("buffer", rubber, (0, 0, 27), (77, 77, 6), 2, "z", solid=True)
    for i, sign in enumerate((-1, 1)):
        x = sign * 78
        b(f"pedestal_{i}", yellow, (x, 0, 34), (39, 62, 27), 6, solid=True)
        b(f"post_{i}", steel, (x, 0, 183), (20, 26, 285), 3, solid=True)
        b(f"channel_{i}", ink, (x, -13, 194), (9, 2, 211), 0.8)
        b(f"stud_{i}", brass, (x, 0, 346), (20, 20, 9), 2, "z", solid=True)
        b(f"slot_{i}", ink, (x, 0, 350.5), (13, 2, 1), 0.4)
        for k in (-1, 1):
            b(f"anchor_{i}_{k + 1}", steel, (x, 22 * k, 48), (10, 10, 4), 1, "z")
        # C shoes straddle both faces of each post and stay above the pedestals.
        b(f"shoe_{i}", red, (sign * 58, 0, 68), (18, 46, 37), 4, link="lift", mass=61)
        for j, y in enumerate((-21, 21)):
            b(f"lip_{i}_{j}", red, (sign * 76, y, 68), (34, 11, 37), 3, link="lift", mass=32)
            for k in range(2):
                b(
                    f"rivet_{i}_{j}_{k}",
                    brass,
                    (sign * 81, y * 1.29, 59 + 18 * k),
                    (8, 3, 8),
                    1,
                    "y",
                    "lift",
                )
        b(f"arm_{i}", yellow, (sign * 51, 0, 49), (12, 34, 35), 4, link="lift", mass=55)
        b(f"yoke_{i}", steel, (sign * 52, -58, 49), (12, 95, 14), 3, link="lift", mass=48)
        b(f"collar_{i}", brass, (sign * 48, -103, 49), (9, 26, 26), 2, "x", "lift", 11)
    b("crosshead", yellow, (0, 0, 328), (196, 53, 31), 7, solid=True)
    b("inset", ink, (0, -26, 328), (105, 4, 15), 1.9)
    for j in range(3):
        b(f"indicator_{j}", ivory, (0, -28, 324 + 4 * j), (12 + 9 * j, 2, 2), 0.9)
    b("socket", ink, (0, 0, 311), (60, 60, 12), 4, "z", solid=True)
    d.turn(
        "bell",
        steel,
        0,
        0,
        [
            (19, 283),
            (27, 283),
            (29, 285),
            (29, 291),
            (26, 295),
            (23, 300),
            (23, 308),
            (18, 308),
            (18, 296),
            (18, 286),
            (19, 283),
        ],
    )
    d.sleeve("die", steel, 18, 25, 286, 296)
    b("seat", steel, (0, 0, 302), (36, 36, 12), 0.4, "z", solid=True)
    b("handle", ink, (0, -103, 49), (88, 25, 25), 6, "x", "lift", 54)
    for j in range(7):
        b(f"rib_{j}", rubber, (10 * j - 30, -103, 49), (4, 26, 26), 1.7, "x", "lift")
    b("elevator", red, (0, 0, 39), (116, 72, 16), 6, link="lift", mass=168)
    b("cup", steel, (0, 0, 47), (81, 81, 9), 3, "z", "lift", 62)
    b("mat", rubber, (0, 0, 52), (73, 73, 5), 2, "z", "lift", 12)
    green = Finish((24, 78, 55), 0.17, 0.08)
    profile = [
        (0, 54),
        (29, 54),
        (32, 55),
        (34, 58),
        (34, 65),
        (33, 68),
        (33, 143),
        (32, 152),
        (29, 161),
        (19, 175),
        (15, 186),
        (13, 207),
        (13, 221),
        (15, 222),
        (15, 225),
        (13, 226),
        (13, 232),
        (15, 233),
        (15, 237),
        (0, 237),
    ]
    d.parts.append(Part.revolved("bottle", [metres(p) for p in profile], green, "lift"))
    b("core", green, (0, 0, 103), (64, 64, 97), 5, "z", "lift", 194)
    b("neck", green, (0, 0, 194), (25, 25, 86), 3, "z", "lift", 80)
    b("label", ivory, (0, 0, 108), (67, 67, 54), 1, "z", "lift")
    for j, z in enumerate((85, 131)):
        b(f"rule_{j}", red, (0, 0, z), (68, 68, 2), 0.8, "z", "lift")
    b("seal", red, (0, -32, 108), (31, 6, 31), 2.5, "y", "lift")
    b("pip", yellow, (0, -35, 108), (15, 3, 15), 1, "y", "lift")
    b("crown", brass, (0, 0, 240), (32, 32, 8), 2, "z", "lift")
    d.round_contact("lift", brass, (0, 0, 240), 16, 8, 2, 4)
    for i in range(21):
        angle = 2 * pi * i / 21
        b(
            f"pleat_{i}",
            brass,
            (15.9 * sin(angle), 15.9 * cos(angle), 238.5),
            (2.5, 2.5, 6),
            1,
            "z",
            "lift",
        )
    d.motion("lift", "handle", (0, 0, 1), 52, ("raise", "lower"), friction=11)
    return d.model("pippin_bottle_capper")
