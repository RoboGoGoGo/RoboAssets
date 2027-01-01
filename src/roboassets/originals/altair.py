"""Altair. Fork-mounted bottle dynamo and an aimable bullet headlamp."""

from math import cos, pi, sin

import numpy as np

from ..model import Asset, Finish, Joint, Marking, Site
from ..surfaces import revolved
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original


def shells(asset):
    profiles = {
        "bullet": [
            (0, -48),
            (6, -47),
            (15, -44),
            (23, -38),
            (29, -30),
            (33, -20),
            (35, -6),
            (35, 7),
            (33, 10),
            (0, 10),
        ],
        "rim": [
            (27, -7),
            (35, -7),
            (37, -5),
            (37, 1),
            (35, 5),
            (31, 7),
            (28, 6),
            (27, 4),
            (27, -7),
        ],
        "lens": [
            (0, -4),
            (29, -4),
            (29, 0),
            (27, 1),
            (26, 3.4),
            (25.3, 3.4),
            (25, 0.8),
            (21.5, 3.6),
            (20.8, 3.6),
            (20.4, 1),
            (17.4, 3.8),
            (16.6, 3.8),
            (16.1, 1.2),
            (13.1, 3.9),
            (12.4, 3.9),
            (12, 1.3),
            (9, 3.9),
            (8.4, 3.9),
            (8, 1.4),
            (6, 2.7),
            (4, 3.6),
            (0, 4),
        ],
    }
    rotation = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
    out = {}
    for p in asset.parts:
        if p.name not in profiles:
            continue
        profile = profiles[p.name]
        mid = (min(z for r, z in profile) + max(z for r, z in profile)) / 2
        scale = p.size[0] / (2 * max(r for r, z in profile))
        v, f, n = revolved(tuple((r * scale, (z - mid) * scale) for r, z in profile), 96)
        out[p.name] = (v @ rotation, f, n @ rotation, p.finish)
    return out


def build():
    d = Drawing()
    b = d.block
    moss = Finish((49, 78, 65), 0.23, 0.37)
    shell = Finish((180, 186, 181), 0.34, 0.76, "brushed")
    glass = Finish((211, 207, 161), 0.15, 0.26)
    orange = Finish((201, 88, 42), 0.29)
    # The bracket fits against the fork. The generator is on the outer flank.
    b("clip", shell, (-18, 20, 34), (14, 43, 68), 6, solid=True)
    b("pad", RUBBER, (-12, 21, 34), (6, 35, 61), 2.9, solid=True)
    b("stay", moss, (-21, -5, 53), (14, 76, 24), 6, solid=True)
    b("bearing", BLACK, (-18, -31, 61), (19, 26, 26), 6, axis="x", solid=True)
    b("pivot", NICKEL, (-10, -31, 61), (31, 12, 12), 4, axis="x", link="aim")
    b("nut", NICKEL, (-29, -31, 61), (7, 16, 16), 3, axis="x")
    for i, z in enumerate((14, 51)):
        b(f"fastener_{i}", BLACK, (-26, 34, z), (7, 10, 10), 3, axis="x")
    d.turn(
        "generator",
        moss,
        -48,
        10,
        [(0, 12), (15, 12), (20, 16), (22, 26), (22, 76), (19, 88), (14, 95), (12, 101), (0, 101)],
    )
    b("core", moss, (-48, 10, 52), (29, 29, 64), 9, solid=True)
    for j, z in enumerate((27, 69, 76)):
        b(f"band_{j}", shell, (-48, 10, z), (46, 46, 4), 1.9, axis="z")
    b("neck", BLACK, (-48, 10, 100), (27, 27, 10), 3, axis="z")
    b("axle", NICKEL, (-48, 10, 111), (9, 9, 21), 2, axis="z")
    b("roller", RUBBER, (-48, 10, 121), (29, 29, 28), 4, axis="z", link="spin")
    d.round_contact("spin", RUBBER, (-48, 10, 121), 14.4, 28, 2, 47)
    for j in range(22):
        a = j * pi / 11
        b(
            f"knurl_{j}",
            RUBBER,
            (-48 + 14 * cos(a), 10 + 14 * sin(a), 121),
            (2, 2, 21),
            0.95,
            axis="z",
            link="spin",
        )
    b("button", shell, (-48, 10, 135), (16, 16, 4), 1.9, axis="z", link="spin")
    b("stripe", orange, (-48, 3, 135), (4, 12, 2), 0.9, link="spin")
    b("badge", BLACK, (-48, -10, 84), (31, 9, 10), 2.4)
    b("track", BLACK, (-48, -11, 41), (23, 7, 23), 3)
    b("switch", orange, (-48, -17, 36), (16, 10, 10), 4, link="power", grams=11)
    b("bullet", moss, (31, -21, 61), (70, 58, 70), 3, axis="y", link="aim")
    b("rim", NICKEL, (31, -52, 61), (74, 14, 74), 3, axis="y", link="aim")
    b("lens", glass, (31, -57, 61), (58, 8, 58), 3, axis="y", link="aim")
    d.round_contact("aim", moss, (31, -29, 61), 33.5, 40, 1, 185)
    b("dock", moss, (0, -31, 61), (15, 19, 19), 5, axis="x", link="aim", grams=27)
    b("crest", shell, (31, -28, 95), (9, 28, 5), 2.49, link="aim")
    b("tag", orange, (31, -39, 97), (6, 10, 3), 1.4, link="aim")
    return Asset(
        "altair_dynamo_light",
        d.parts,
        [
            Joint("power", (0, 0, 1), 0.01, (-0.048, -0.021, 0.036), damping=1, resistance=1.6),
            Joint(
                "spin",
                (0, 0, 1),
                2 * pi,
                (-0.048, -0.003, 0.121),
                (-0.048, 0.01, 0.121),
                damping=0.002,
                resistance=0.024,
            ),
            Joint(
                "aim",
                (1, 0, 0),
                pi / 6,
                (0.031, -0.048, 0.061),
                (0.031, -0.031, 0.061),
                damping=0.013,
                resistance=0.13,
            ),
        ],
        sites=[
            Site("enable", "switch", ("slide",)),
            Site("generate", "roller", ("turn",)),
            Site("dip", "rim", ("tilt",)),
        ],
        markings=[Marking("brand", "badge", "ALTAIR", style="key")],
    )


design = Original(
    "altair_dynamo_light",
    build,
    "electronics",
    "workshop",
    ("generate", "switch", "aim", "stop", "slide", "tilt", "turn"),
    ("steel", "rubber", "glass"),
    ("slide", "hinge"),
    "Altair dynamo light. Turn the bottle roller and slide the power switch. Lamp brightness follows the coasting speed in Studio. Tilt the reflector to dip the beam. Fixed mount, no wheel, wiring, scene lighting or electrical simulation. Partial round contacts.",
    mapped=True,
    fine_turning=True,
    shells=shells,
)
