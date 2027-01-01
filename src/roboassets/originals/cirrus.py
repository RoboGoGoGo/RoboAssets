"""Cirrus. Round air diffuser with a sliding poppet and pivoting duct damper."""

from math import pi

import numpy as np

from ..model import Asset, Finish, Joint, Marking, Site
from ..surfaces import revolved
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original


def shells(asset):
    profiles = {
        "duct": [(90, -232), (95, -232), (96, -230), (96, 4), (94, 6), (90, 5), (90, -232)],
        "bell": [
            (91, -4),
            (107, -3),
            (129, 0),
            (135, 3),
            (136, 7),
            (133, 11),
            (118, 12),
            (102, 11),
            (93, 16),
            (85, 23),
            (79, 26),
            (75, 25),
            (72, 21),
            (75, 16),
            (81, 9),
            (90, 3),
            (91, -4),
        ],
        "cone": [
            (0, -23),
            (14, -23),
            (27, -21),
            (41, -18),
            (56, -12),
            (71, -4),
            (79, -3),
            (81, 0),
            (79, 3),
            (72, 4),
            (56, 2),
            (37, 0),
            (0, 0),
        ],
    }
    mat = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
    result = {}
    for p in asset.parts:
        if p.name not in profiles:
            continue
        shape = profiles[p.name]
        s = p.size[0] / (2 * max(r for r, z in shape))
        mid = (max(z for r, z in shape) + min(z for r, z in shape)) / 2
        v, f, n = revolved(tuple((r * s, (z - mid) * s) for r, z in shape), 120)
        result[p.name] = (v @ mat, f, n @ mat, p.finish)
    return result


def build():
    d = Drawing()
    b = d.block
    chalk = Finish((220, 217, 198), 0.31, 0.16)
    blue = Finish((56, 89, 100), 0.35, 0.22)
    zinc = Finish((159, 170, 171), 0.42, 0.72, "brushed")
    amber = Finish((231, 155, 59), 0.37)
    # The axial profile faces the room along -Y.
    b("duct", zinc, (0, 113, 136), (192, 238, 192), 3, axis="y")
    b("bell", chalk, (0, -11, 136), (272, 30, 272), 5, axis="y")
    for i, s in enumerate((-1, 1)):
        b(f"liner_{i}", zinc, (92.5 * s, 113, 136), (4.5, 217, 25), 2, solid=True)
        b(f"side_{i}", chalk, (116 * s, -5, 136), (24, 12, 58), 5, solid=True)
        b(f"edge_{i}", chalk, (0, -5, 136 + 116 * s), (58, 12, 24), 5, solid=True)
        b(f"brace_{i}", blue, (51 * s, 9, 136), (82, 15, 12), 5, solid=True)
        b(f"bolt_{i}", NICKEL, (118 * s, -13, 136), (12, 5, 12), 2.4, axis="y")
        b(f"slit_{i}", BLACK, (118 * s, -15.6, 136), (6, 1, 1.35), 0.45)
    b("guide", blue, (0, 14, 136), (36, 31, 36), 7, axis="y")
    b("rod", NICKEL, (0, -6, 136), (12, 108, 12), 3, axis="y", link="gap", grams=53)
    b("cone", chalk, (0, -21, 136), (162, 27, 162), 2, axis="y", link="gap")
    b("knob", blue, (0, -44, 136), (67, 34, 67), 9, axis="y", link="gap")
    d.round_contact("gap", blue, (0, -44, 136), 33, 34, 1, 147)
    b("disc", chalk, (0, -61, 136), (57, 6, 57), 2.7, axis="y", link="gap")
    b("button", chalk, (0, -64, 136), (41, 2, 11), 0.9, link="gap")
    b("valve", blue, (0, 142, 136), (166, 8, 166), 3.9, axis="y", link="angle")
    d.round_contact("angle", blue, (0, 142, 136), 83, 8, 1, 218)
    b("shaft", NICKEL, (0, 142, 136), (208, 14, 14), 5, axis="x", link="angle")
    b("collar", RUBBER, (96, 142, 136), (13, 42, 42), 6, axis="x")
    b("hub", blue, (108, 142, 136), (18, 33, 33), 6, axis="x", link="angle", grams=38)
    b("lever", amber, (115, 142, 161), (15, 17, 81), 7, link="angle", grams=49)
    b("screw", NICKEL, (122, 142, 136), (5, 11, 11), 2.4, axis="x", link="angle")
    return Asset(
        "cirrus_air_diffuser",
        d.parts,
        [
            Joint("gap", (0, -1, 0), 0.041, (0, -0.06, 0.136), resistance=2.3, damping=2.1),
            Joint(
                "angle",
                (1, 0, 0),
                pi / 2,
                (0.115, 0.142, 0.192),
                (0, 0.142, 0.136),
                resistance=0.091,
                damping=0.013,
            ),
        ],
        sites=[Site("regulate", "knob", ("pull", "push")), Site("throttle", "lever", ("turn",))],
        markings=[Marking("name", "button", "CIRRUS", style="badge")],
    )


design = Original(
    "cirrus_air_diffuser",
    build,
    "flow_controls",
    "home",
    ("regulate", "pull", "turn", "push"),
    ("steel", "polymer", "rubber"),
    ("hinge", "slide"),
    "Cirrus air diffuser. Pull the cone to vary the annular opening. Rotate the side lever to open the butterfly. Studio illustrates their combined restriction. Partial contacts on the shell and poppet. Fixed sleeve and guides. No airflow or duct pressure model.",
    mapped=True,
    coated_parts=("cone", "bell"),
    shells=shells,
)
