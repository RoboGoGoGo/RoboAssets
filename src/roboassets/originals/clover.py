"""Clover. A manual steam valve and sliding lance over a fixed barista pitcher."""

from math import cos, pi, sin

from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    blue = Finish((41, 75, 88), 0.27, 0.32)
    bronze = Finish((173, 104, 63), 0.29, 0.81, "brushed")
    stone = Finish((222, 219, 204), 0.32)
    b("shoe", RUBBER, (0, 3, 4), (237, 315, 8), 3.8, solid=True)
    b("base", blue, (0, 3, 24), (251, 333, 35), 12, solid=True)
    b("platform", NICKEL, (0, -47, 41), (231, 207, 6), 2.9, solid=True)
    for i in range(12):
        b(f"slot_{i}", BLACK, (0, -126 + 14 * i, 44), (208, 6, 1.5), 0.72)
    b("stand", blue, (0, 112, 204), (135, 99, 347), 27, solid=True)
    b("bead", bronze, (0, 112, 348), (138, 102, 7), 3.4)
    b("cowl", stone, (0, 84, 391), (161, 157, 81), 16, solid=True)
    b("screen", BLACK, (0, 6, 394), (137, 12, 53), 5)
    b("drive", NICKEL, (0, 48, 278), (64, 31, 152), 8, solid=True)
    b("guide", BLACK, (0, 30, 277), (28, 8, 151), 3.9)
    b("slider", bronze, (0, 15, 328), (55, 21, 41), 5, link="wand", grams=108)
    b("boom", blue, (0, -18, 330), (32, 63, 21), 8, link="wand", grams=103)
    b("gland", BRASS, (0, -49, 325), (21, 39), 5, link="wand", grams=67)
    b("handle", BLACK, (-38, -49, 330), (75, 26, 26), 6, axis="x", link="wand", grams=68)
    b("endcap", bronze, (-76, -49, 330), (9, 27, 27), 3.9, axis="x", link="wand", grams=27)
    b("lance", NICKEL, (0, -49, 250), (6, 135), 1.8, link="wand", grams=41)
    b("tip", BLACK, (0, -49, 185), (8, 23), 3, link="wand", grams=11)
    for i in range(3):
        b(f"jet_{i}", NICKEL, (0, -49, 180 + 5 * i), (8.25, 1.6), 0.72, link="wand")
    b("nest", RUBBER, (0, -49, 48), (65, 7), 2.9, solid=True)
    profile = [
        (0, 51),
        (56, 51),
        (61, 53),
        (63, 58),
        (58, 155),
        (58, 164),
        (60, 166),
        (60, 168),
        (59, 169),
        (55, 169),
        (54, 167),
        (54, 160),
        (59, 59),
        (56, 56),
        (0, 56),
    ]
    d.turn("pitcher", bronze, 0, -49, profile)
    b("bottom", bronze, (0, -49, 53), (57, 6), 1.95, solid=True)
    for i in range(24):
        a = i * pi / 12
        d.parts.append(
            Part(
                f"pitcher_arc_{i}",
                metres((58 * cos(a), -49 + 58 * sin(a), 112)),
                metres((12, 12, 111)),
                bronze,
                visible=False,
            )
        )
    for i, z in enumerate((76, 149)):
        b(f"pull_{i}", bronze, (81, -49, z), (56, 16, 15), 7.25, solid=True)
    b("grip", blue, (105, -49, 112), (19, 21, 84), 9, solid=True)
    b("bearing", NICKEL, (76, 108, 241), (37, 76, 76), 9, axis="x", solid=True)
    b("knob", blue, (116, 108, 241), (41, 77, 77), 8, axis="x", link="valve")
    d.round_contact("valve", blue, (116, 108, 241), 38.5, 41, 0, 135)
    for i in range(12):
        a = pi * i / 6
        b(
            f"ridge_{i}",
            bronze,
            (116, 108 + 37 * cos(a), 241 + 37 * sin(a)),
            (32, 7, 7),
            2,
            axis="x",
            link="valve",
        )
    b("position", stone, (137, 108, 259), (3, 6, 29), 1.47, link="valve")
    b("tag", bronze, (0, -164, 24), (137, 5, 26), 2.4)
    return Asset(
        "clover_steam_trainer",
        d.parts,
        [
            Joint("wand", (0, 0, -1), 0.089, (-0.075, -0.049, 0.33), damping=4, resistance=5.6),
            Joint(
                "valve",
                (1, 0, 0),
                pi * 0.75,
                (0.116, 0.108, 0.279),
                (0.116, 0.108, 0.241),
                damping=0.022,
                resistance=0.084,
            ),
        ],
        sites=[
            Site("lower", "handle", ("lower", "raise")),
            Site("adjust", "knob", ("turn",), (1, 0, 0)),
        ],
        markings=[
            Marking("reading", "screen", "---", "front", (0.89, 0.73), style="display"),
            Marking("maker", "tag", "CLOVER", "front", (0.84, 0.8), style="badge"),
        ],
    )


design = Original(
    "clover_steam_trainer",
    build,
    family="electronics",
    environment="cafe",
    interactions=("lower", "raise", "turn", "measure"),
    materials=("steel", "brass", "rubber"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    fine_turning=True,
    coated_parts=("stand", "base", "boom", "grip"),
    notes="Clover steam trainer. Lower the lance into the fixed vessel. Turn the valve to change the rate of an illustrative temperature rise. Lifting the lance closes the valve in Studio. No steam, dairy, physical temperature or pressure simulation. Native mechanics remain independent.",
)
