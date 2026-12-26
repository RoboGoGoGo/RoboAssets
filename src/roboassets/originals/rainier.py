"""Rainier. Three open umbrella guides on a telescopic spine."""

from math import cos, pi, sin

from ..model import Asset, Finish, Joint, Part, Site
from .drawing import BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    tan = Finish((164, 104, 53), 0.36, 0, "oak_cross")
    green = Finish((43, 79, 70), 0.27, 0.36)
    lining = Finish((64, 66, 62), 0.71)
    b("ballast", green, (0, 36, 24), (687, 303, 37), 14, solid=True)
    for i, x in enumerate((-290, 290)):
        b(f"foot_{i}", RUBBER, (x, 35, 4), (46, 267, 8), 3.9, solid=True)
        b(f"track_{i}", NICKEL, (x, -5, 44), (18, 209, 6), 2.92, solid=True)
    for i, x in enumerate((-327, 327)):
        b(f"guide_{i}", tan, (x, -5, 59), (24, 225, 51), 7, solid=True)
    b("pan", green, (0, -6, 53), (623, 208, 11), 5, link="tray", grams=650)
    b("mat", lining, (0, -6, 59), (598, 184, 5), 2.2, link="tray", grams=153)
    for i, sign in enumerate((-1, 1)):
        b(f"side_{i}", green, (306 * sign, -6, 67), (10, 206, 31), 4.85, link="tray", grams=99)
        b(f"wall_{i}", green, (0, -6 + 99 * sign, 67), (609, 10, 31), 4.85, link="tray", grams=155)
        b(f"ear_{i}", BRASS, (sign * 57, -124, 68), (15, 39, 15), 4, link="tray", grams=38)
    b("pull", tan, (0, -144, 68), (148, 22, 22), 3, axis="x", link="tray", grams=66)
    b("plinth", tan, (0, 145, 64), (160, 82, 51), 9, solid=True)
    d.turn(
        "socket",
        green,
        0,
        144,
        [
            (38, 86),
            (39, 97),
            (34, 100),
            (24, 120),
            (24, 369),
            (27, 372),
            (27, 397),
            (18, 397),
            (18, 86),
            (38, 86),
        ],
    )
    for k, (a, c) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        d.parts.append(
            Part(
                f"socket_wall_{k}",
                metres((21 * a, 144 + 21 * c, 244)),
                metres((6, 24, 305) if a else (24, 6, 305)),
                green,
                visible=False,
            )
        )
    d.turn(
        "brim",
        BRASS,
        0,
        144,
        [(27, 381), (28, 384), (28, 392), (26, 394), (23, 392), (23, 381), (27, 381)],
    )
    b("rod", NICKEL, (0, 144, 275), (16, 328), 2, link="lift", grams=620)
    b("head", green, (0, 144, 431), (25, 41), 5, link="lift", grams=155)
    b("crossbar", tan, (0, 129, 444), (542, 39, 38), 9, link="lift", grams=486)
    b("grip", green, (0, 129, 470), (122, 31, 26), 10, link="lift", grams=76)
    for i, x in enumerate((-220, 0, 220)):
        b(f"neck_{i}", green, (x, 111, 444), (28, 34, 26), 6, link="lift", grams=92)
        path = [
            (92, 423),
            (101, 423),
            (102, 425),
            (102, 463),
            (100, 466),
            (93, 466),
            (90, 463),
            (90, 425),
            (92, 423),
        ]
        d.parts.append(
            Part.revolved(f"ring_{i}", [metres(p) for p in path], green, "lift", xy=metres((x, 0)))
        )
        edge = [(101, 453), (103, 454), (103, 459), (101, 460), (101, 453)]
        d.parts.append(
            Part.revolved(f"trim_{i}", [metres(p) for p in edge], BRASS, "lift", xy=metres((x, 0)))
        )
        for j in range(40):
            t = j * pi / 20
            d.parts.append(
                Part(
                    f"contact_{i}_{j}",
                    metres((x + 96 * cos(t), 96 * sin(t), 444)),
                    metres((16, 16, 40)),
                    green,
                    "lift",
                    0.007,
                    visible=False,
                )
            )
    joints = [
        Joint("lift", (0, 0, 1), 0.218, (0, 0.129, 0.482), damping=21, resistance=26),
        Joint("tray", (0, -1, 0), 0.086, (0, -0.155, 0.068), damping=8, resistance=2),
    ]
    sites = [
        Site("set_height", "grip", ("raise", "lower")),
        Site("drip_tray", "pull", ("pull", "push"), (0, -1, 0)),
    ]
    return Asset("rainier_umbrella_stand", d.parts, joints, sites=sites)


design = Original(
    "rainier_umbrella_stand",
    build,
    family="entryway",
    environment="hallway",
    interactions=("raise", "lower", "pull", "push", "store"),
    materials=("wood", "steel", "brass", "rubber"),
    mechanisms=("slide",),
    mapped=True,
    fine_turning=True,
    coated_parts=("crossbar", "plinth", "pull"),
    notes="Rainier umbrella stand. Adjust the guide height by the center grip. Insert a closed umbrella through one of three open rings. Remove contents before sliding the drip tray forward. The tray stays on the tracks. No umbrella or liquid included. Blocks approximate the ring contacts.",
)
