"""Keel. Reversible board carrier with an axial friction brake."""

from math import cos, pi, sin

from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original


def build():
    d = Drawing()
    b = d.block
    blue = Finish((43, 75, 87), 0.39, 0.45, "brushed")
    coral = Finish((200, 75, 41), 0.34)
    mask = Finish((54, 113, 77), 0.38)
    track = Finish((73, 149, 96), 0.32, 0.18)
    for j, s in enumerate((-1, 1)):
        x = s * 129
        b(f"foot_{j}", RUBBER, (x, 0, 4), (49, 166, 8), 3.96, solid=True)
        b(f"skid_{j}", blue, (x, 0, 14), (43, 173, 15), 7.46, solid=True)
        b(f"post_{j}", blue, (x, 0, 64), (19, 39, 102), 9, solid=True)
        b(f"boss_{j}", blue, (x, 0, 113), (23, 52, 52), 7, axis="x", solid=True)
        b(f"pin_{j}", NICKEL, (x, 0, 113), (53, 14, 14), 2, axis="x", link="turn")
        b(f"edge_{j}", BLACK, (94 * s, 0, 113), (12, 122, 16), 5, link="turn", grams=47)
        b(f"block_{j}", blue, (100 * s, 0, 113), (10, 54, 29), 4, link="turn", grams=46)
        b(f"rod_{j}", NICKEL, (0, s * 56, 16), (248, 12, 12), 3, axis="x", solid=True)
        for k, y in enumerate((-43, 43)):
            b(f"plug_{j}_{k}", BRASS, (s * 94, y, 121), (4, 3), 1.42, link="turn")
            b(f"slot_{j}_{k}", BLACK, (s * 94, y, 122.5), (5, 1.4, 0.5), 0.23, link="turn")
    b("wheel", BLACK, (-154, 0, 113), (20, 65, 65), 6, axis="x", link="turn", grams=89)
    b("insert", coral, (-164, 0, 113), (3, 45, 45), 1.3, axis="x", link="turn")
    for j in range(18):
        a = j * pi / 9
        b(
            f"rib_{j}",
            BLACK,
            (-154, 32 * cos(a), 113 + 32 * sin(a)),
            (15, 4, 4),
            1.9,
            axis="x",
            link="turn",
        )
    b("rotor", NICKEL, (111, 0, 113), (8, 92, 92), 2.6, axis="x", link="turn")
    d.round_contact("turn", NICKEL, (111, 0, 113), 46, 8, 0, 176)
    b("bridge", blue, (129, -48, 50), (18, 25, 72), 8, solid=True)
    b("track", blue, (129, -42, 87), (18, 24, 17), 6, solid=True)
    b("heel", RUBBER, (127, -36, 110), (8, 15, 23), 3.72, link="brake", grams=16)
    b("bar", NICKEL, (147, -36, 110), (36, 10, 10), 2, axis="x", link="brake", grams=38)
    b("slide", coral, (167, -36, 110), (17, 26, 30), 7.4, link="brake", grams=33)
    b("groove", BLACK, (175, -36, 110), (2, 15, 19), 0.96, link="brake")
    b("tongue", blue, (137, -36, 97), (20, 17, 3), 1.34, link="brake", grams=13)
    # An eight-way header, two chips, decouplers and plated solder pads.
    b("board", mask, (0, 0, 113), (177, 114, 3), 1.44, link="turn", grams=112)
    b("socket", BLACK, (-57, 12, 118), (19, 74, 8), 2.9, link="turn", grams=18)
    for j in range(8):
        y = -16 + 8 * j
        b(f"terminal_{j}", BRASS, (-57, y, 127), (3, 3, 14), 0.82, link="turn", grams=1.2)
        b(f"via_{j}", NICKEL, (-57, y, 111.3), (2.3, 2), 0.92, link="turn")
        b(f"line_{j}", track, (-31, y, 111.48), (49, 1.5, 0.32), 0.15, link="turn")
    marks = []
    for i, x in enumerate((-10, 47)):
        b(f"chip_{i}", BLACK, (x, 4, 119), (33, 41, 8), 2.6, link="turn", grams=24)
        b(f"plate_{i}", BLACK, (x, 4, 123), (26, 14, 1), 0.48, link="turn")
        marks.append(Marking(f"id_{i}", f"plate_{i}", f"U{i + 1}", "top", style="key"))
        for j in range(6):
            y = -11 + j * 6
            for k, s in enumerate((-1, 1)):
                u = x + s * 19
                b(f"lead_{i}_{j}_{k}", NICKEL, (u, y, 116), (10, 2, 3), 0.89, link="turn")
                b(f"bead_{i}_{j}_{k}", NICKEL, (u, y, 111.12), (2.3, 2.5), 1.1, link="turn")
        b(f"path_{i}", track, (x + 19, 5, 111.46), (1.5, 81, 0.4), 0.18, link="turn")
        b(f"can_{i}", blue, (x + 13, 39, 124), (9, 20), 1.93, link="turn", grams=8)
        b(f"end_{i}", NICKEL, (x + 13, 39, 134), (7.5, 0.8), 0.38, link="turn")
        b(f"cap_{i}", coral, (x, -34, 118), (22, 8, 8), 3, link="turn", grams=3)
        b(f"via_out_{i}", BRASS, (x + 19, 45, 111.3), (2, 2), 0.85, link="turn")
    b("plaque", BLACK, (0, -62, 16), (87, 4, 14), 1.95)
    marks.append(Marking("brand", "plaque", "KEEL", style="key"))
    return Asset(
        "keel_board_carrier",
        d.parts,
        [
            Joint(
                "turn",
                (1, 0, 0),
                pi,
                (-0.154, -0.03, 0.113),
                (0, 0, 0.113),
                damping=0.031,
                resistance=0.083,
            ),
            Joint("brake", (-1, 0, 0), 0.008, (0.174, -0.036, 0.110), damping=1.13, resistance=1.5),
        ],
        sites=[Site("flip", "wheel", ("turn",)), Site("lock", "slide", ("push", "pull"))],
        markings=marks,
    )


design = Original(
    "keel_board_carrier",
    build,
    family="workshop_tools",
    environment="assembly",
    interactions=("turn", "lock", "inspect", "pull", "push"),
    materials=("steel", "polymer", "rubber"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    coated_parts=("post_0", "post_1", "board"),
    notes="Keel board carrier. Rotate the board from component to solder side and push the brake at any angle. Studio locks the wheel with the brake seated. The native slide and shaft move independently. Board and components are captive. Screws, leads and pads are fixed, with no electrical behavior.",
)
