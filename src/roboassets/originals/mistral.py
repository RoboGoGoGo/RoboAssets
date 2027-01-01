"""Mistral. Table humidifier with a float gauge and hinged mist chimney."""

from math import pi

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..refrigerators import GLASS
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    glaze = Finish((203, 218, 210), 0.22, 0.09)
    plum = Finish((76, 60, 79), 0.33, 0.12)
    berry = Finish((222, 105, 61), 0.35)
    mint = Finish((107, 216, 179), 0.19)
    b("foot", RUBBER, (0, 0, 4), (154, 154, 8), 3.6, axis="z")
    d.turn(
        "base",
        plum,
        0,
        0,
        [
            (0, 6),
            (73, 6),
            (79, 8),
            (87, 14),
            (92, 23),
            (94, 36),
            (93, 48),
            (89, 58),
            (81, 64),
            (78, 65),
            (0, 65),
        ],
    )
    b("core", plum, (0, 0, 32), (102, 106, 64), 18, solid=True)
    b("seat", BRASS, (0, 0, 65), (165, 165, 3), 1.4, axis="z")
    d.turn(
        "bowl",
        GLASS,
        0,
        0,
        [
            (0, 66),
            (77, 66),
            (81, 71),
            (83, 79),
            (83, 84),
            (78, 147),
            (74, 179),
            (70, 188),
            (66, 189),
            (65, 185),
            (69, 178),
            (73, 147),
            (78, 84),
            (78, 78),
            (76, 73),
            (0, 73),
        ],
    )
    b("well", glaze, (0, 0, 73), (147, 147, 10), 4.8, axis="z")
    b("bed", glaze, (0, 0, 70), (98, 98, 14), 6, solid=True)
    for i, x in enumerate((-71, 71)):
        b(f"guard_{i}", plum, (x, 0, 125), (5, 34, 107), 2.4, solid=True)
        b(f"tie_{i}", BRASS, (x, 0, 124), (8, 9, 130), 3.9)
    d.turn(
        "lip",
        plum,
        0,
        0,
        [
            (66, 178),
            (74, 178),
            (75, 182),
            (75, 188),
            (73, 191),
            (64, 191),
            (63, 188),
            (64, 180),
            (66, 178),
        ],
    )
    b("spine", plum, (0, 75, 121), (48, 25, 108), 12, solid=True)
    b("hinge", plum, (0, 83, 182), (47, 9, 32), 4.4, solid=True)
    b("barrel", NICKEL, (0, 81, 198), (60, 9, 9), 3, axis="x")
    b("transducer", plum, (0, 4, 82), (88, 88, 12), 5, axis="z")
    b("wafer", NICKEL, (0, 4, 88), (36, 36, 4), 1.9, axis="z")
    for j in range(3):
        d.turn(
            f"wave_{j}",
            glaze,
            0,
            4,
            [
                (21 + 7 * j, 87),
                (25 + 7 * j, 87),
                (24 + 7 * j, 90),
                (22 + 7 * j, 90),
                (21 + 7 * j, 87),
            ],
        )
    b("guide", BRASS, (0, -54, 132), (5, 5, 108), 2, axis="z")
    b("stop", plum, (0, -54, 184), (14, 14, 6), 2.8, axis="z")
    b("bob", berry, (0, -54, 91), (22, 22, 16), 5, axis="z", grams=6, link="level")
    b("stripe", glaze, (0, -54, 91), (23, 23, 4), 1.9, axis="z", link="level")
    for j in range(6):
        b(
            f"tick_{j}",
            plum,
            (0, -(83, 82, 81, 80, 78.6, 76.5)[j], 89 + 15 * j),
            (22 if j in (0, 5) else 11, 2, 1.6),
            0.7,
        )
    # The steam port and the cover tilt together on the far side of the lip.
    for name, mat, path in [
        (
            "hood",
            glaze,
            [
                (70, 192),
                (74, 193),
                (76, 196),
                (74, 202),
                (67, 208),
                (57, 214),
                (43, 219),
                (31, 225),
                (25, 231),
                (23, 238),
                (21, 246),
                (19, 248),
                (13, 248),
                (12, 245),
                (14, 236),
                (19, 224),
                (26, 219),
                (39, 214),
                (51, 210),
                (62, 205),
                (67, 201),
                (68, 193),
                (70, 192),
            ],
        ),
        (
            "rim",
            BRASS,
            [(14, 245), (21, 245), (22, 247), (21, 250), (14, 250), (13, 249), (14, 245)],
        ),
    ]:
        d.parts.append(Part.revolved(name, [metres(q) for q in path], mat, link="cover"))
    for i, s in enumerate((-1, 1)):
        b(f"lug_{i}", glaze, (33 * s, 69, 199), (13, 39, 13), 6.4, link="cover", grams=8)
        b(f"pin_{i}", BRASS, (33 * s, 81, 198), (15, 12, 12), 2, axis="x", link="cover")
        b(f"rail_{i}", glaze, (61 * s, 0, 200), (10, 62, 11), 4.8, link="cover", grams=42)
    b("tab", plum, (0, -75, 198), (49, 30, 11), 5, link="cover", grams=16)
    b("panel", plum, (0, -84, 34), (97, 28, 46), 13)
    b("dial", BLACK, (-19, -98, 34), (48, 5, 29), 2.4)
    b("lamp", mint, (-19, -99, 18), (27, 4, 3), 1.42)
    b("socket", BLACK, (23, -97, 34), (33, 11, 33), 4, axis="y")
    b("switch", glaze, (23, -106, 34), (27, 12, 27), 5, axis="y", link="mist", grams=12)
    b("label", plum, (0, -96, 55), (56, 8, 13), 3)
    marks = [
        Marking("rate", "dial", "OFF", style="display"),
        Marking("model", "label", "MISTRAL", style="key"),
        Marking("key", "switch", "MIST", size=(0.77, 0.32), style="badge"),
    ]
    joints = [
        Joint(
            "cover",
            (-1, 0, 0),
            pi * 0.56,
            (0, -0.086, 0.198),
            (0, 0.081, 0.198),
            damping=0.016,
            resistance=0.17,
        ),
        Joint("level", (0, 0, 1), 0.074, (0, -0.054, 0.096), damping=0.23, resistance=0.09),
        Joint(
            "mist",
            (0, 1, 0),
            0.003,
            (0.023, -0.112, 0.034),
            spring=Spring(570, rest=-0.0006),
            damping=0.84,
            resistance=0.13,
        ),
    ]
    return Asset(
        "mistral_table_humidifier",
        d.parts,
        joints,
        sites=[
            Site("open", "tab", ("pull",)),
            Site("gauge", "bob", ("slide",)),
            Site("press", "switch", ("press",), (0, -1, 0)),
        ],
        markings=marks,
    )


design = Original(
    "mistral_table_humidifier",
    build,
    "electronics",
    "home",
    ("refill", "open", "mist", "stop", "press", "pull", "slide"),
    ("glass", "ceramic", "steel", "polymer"),
    ("hinge", "slide"),
    "Mistral table humidifier. Raise the mist hood, fill the bowl and close it. Press Mist to cycle low, high and off. Float tracks remaining capacity. Opening the hood or running dry stops the cycle in Studio. Partial shell and hood contacts. No liquid, aerosol or humidity physics.",
    fine_turning=True,
)
