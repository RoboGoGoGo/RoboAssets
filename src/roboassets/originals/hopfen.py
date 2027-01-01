"""Hopfen. Bench crown capper with a captive practice bottle on a draw sled."""

from math import cos, pi, sin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    green = Finish((31, 88, 67), 0.31, 0.24)
    iron = Finish((60, 70, 69), 0.35, 0.7, "brushed")
    red = Finish((183, 54, 33), 0.25)
    ivory = Finish((242, 226, 174), 0.39)
    amber = Finish((94, 46, 19), 0.17, 0.1)
    b("mat", RUBBER, (0, -23, 4), (138, 256, 8), 3.8, solid=True)
    b("bed", green, (0, -23, 16), (148, 264, 23), 11, solid=True)
    b("way", iron, (0, -47, 28), (92, 193, 4), 1.9, solid=True)
    for i, x in enumerate((-53, 53)):
        b(f"rail_{i}", NICKEL, (x, -47, 35), (13, 189, 16), 5, solid=True)
        for j, y in enumerate((-126, 32)):
            b(f"bolt_{i}_{j}", BLACK, (x, y, 43), (9, 9, 3), 1, axis="z")
    b("sled", iron, (0, 0, 37), (90, 92, 12), 5, link="carriage", grams=187)
    b("socket", RUBBER, (0, 0, 44), (84, 84, 9), 3, axis="z", link="carriage", grams=62)
    b("nose", green, (0, -44, 44), (66, 14, 19), 6, link="carriage", grams=41)
    b("tab", BRASS, (0, -51, 48), (53, 17, 12), 5, link="carriage", grams=43)

    def spin(name, finish, path):
        d.parts.append(Part.revolved(name, [metres(pair) for pair in path], finish, "carriage"))

    spin(
        "bottle",
        amber,
        [
            (0, 48),
            (29, 48),
            (32, 49),
            (34, 52),
            (34, 58),
            (33, 60),
            (33, 155),
            (32, 161),
            (27, 171),
            (21, 180),
            (18, 188),
            (14, 212),
            (13, 228),
            (15, 230),
            (15, 234),
            (13, 235),
            (13, 245),
            (0, 245),
        ],
    )
    spin("band", ivory, [(32, 75), (33.4, 75), (33.4, 134), (32, 134), (32, 75)])
    for j, z in enumerate((79, 129)):
        spin(f"rule_{j}", red, [(33, z), (33.6, z), (33.6, z + 2), (33, z + 2), (33, z)])
    b("roundel", green, (0, -31, 105), (43, 7, 43), 3.4, link="carriage", axis="y")
    b("stamp", green, (0, -34, 105), (34, 3, 13), 1.4, link="carriage")
    b("neck_contact", amber, (0, 0, 211), (25, 25, 67), 3, link="carriage", grams=57, axis="z")
    d.round_contact("carriage", amber, (0, 0, 103), 33, 104, 2, 254)
    b("crown", BRASS, (0, 0, 248), (32, 32, 8), 2.5, axis="z", link="carriage", grams=4)
    for i in range(21):
        t = 2 * pi * i / 21
        b(
            f"flute_{i}",
            BRASS,
            (15.6 * sin(t), 15.6 * cos(t), 246.7),
            (2.9, 2.9, 6),
            1.38,
            link="carriage",
            axis="z",
        )
    b("heel", green, (0, 77, 44), (92, 57, 55), 13, solid=True)
    b("column", iron, (0, 79, 214), (46, 34, 341), 7, solid=True)
    b("inlay", BRASS, (0, 62, 185), (18, 3, 224), 1.4)
    for j in range(23):
        b(f"division_{j}", BLACK, (3, 60, 80 + 9.5 * j), (12 if j % 5 == 0 else 6, 1.2, 1.7), 0.56)
    b("head", green, (0, 60, 353), (87, 90, 76), 15, solid=True)
    for i, x in enumerate((-32, 32)):
        b(f"guide_{i}", green, (x, 1, 353), (30, 54, 78), 12, solid=True)
    b("apron", green, (0, -23, 353), (88, 15, 67), 7, solid=True)
    b("shield", ivory, (0, -31, 353), (69, 6, 25), 2.9)
    b("rack", NICKEL, (0, 0, 368), (25, 25, 146), 4, link="ram", grams=282)
    b("stop", iron, (0, 0, 442), (32, 32, 13), 4, link="ram", grams=27)
    d.parts.append(
        Part.revolved(
            "bell",
            [
                metres(pair)
                for pair in [
                    (0, 282.3),
                    (20, 282.3),
                    (23, 284),
                    (24, 288),
                    (24, 294),
                    (22, 298),
                    (16, 301),
                    (15, 306),
                    (0, 306),
                ]
            ],
            NICKEL,
            "ram",
        )
    )
    b("anvil", iron, (0, 0, 289), (40, 40, 13.4), 6, axis="z", link="ram", grams=110)
    b("banding", BRASS, (0, 0, 292), (49, 49, 4), 1.83, axis="z", link="ram")
    b("bearing", iron, (-44, 32, 354), (16, 42, 42), 6, axis="x")
    b("pinion", NICKEL, (0, 32, 354), (146, 24, 24), 4, axis="x", link="lever")
    b("hub", green, (69, 32, 354), (36, 48, 48), 7, axis="x", link="lever", grams=171)
    b("nut", BRASS, (88, 32, 354), (9, 24, 24), 4, axis="x", link="lever")
    b("rod", NICKEL, (69, 32, 441), (16, 16, 166), 3, axis="z", link="lever", grams=131)
    b("ferrule", iron, (69, 32, 502), (25, 25, 16), 4, axis="z", link="lever", grams=27)
    b("grip", red, (69, 32, 548), (32, 32, 89), 14, axis="z", link="lever", grams=107)
    for j in range(5):
        b(f"rib_{j}", red, (69, 32, 522 + 11 * j), (34, 34, 4), 1.9, axis="z", link="lever")
    return Asset(
        "hopfen_crown_capper",
        d.parts,
        [
            Joint("carriage", (0, -1, 0), 0.09, (0, -0.058, 0.048), damping=2.3, resistance=2),
            Joint(
                "lever",
                (1, 0, 0),
                pi / 2,
                (0.069, 0.032, 0.55),
                (0.069, 0.032, 0.354),
                spring=Spring(0.91, rest=-0.03),
                resistance=0.13,
                damping=0.05,
            ),
            Joint(
                "ram",
                (0, 0, -1),
                0.03,
                (0, 0, 0.291),
                spring=Spring(512, rest=-0.01),
                resistance=2,
                damping=3,
            ),
        ],
        sites=[
            Site("pull", "tab", ("slide",)),
            Site("press", "grip", ("turn",)),
            Site("die", "bell", ("press",)),
        ],
        markings=[
            Marking("title", "shield", "HOPFEN", style="badge"),
            Marking("mark", "stamp", "MALT", style="key"),
        ],
    )


design = Original(
    "hopfen_crown_capper",
    build,
    "presses",
    "kitchen",
    ("locate", "press", "release", "slide", "turn"),
    ("steel", "glass", "rubber", "brass"),
    ("hinge", "slide"),
    "Hopfen crown capper. Slide the sample bottle out for inspection, seat it and draw the red arm down. Studio couples the lever to the bell and requires a full stroke before release. Native slides and handle are independent. Fixed column, captive enamelled bottle and crown. No internal gear teeth, cap deformation or liquid.",
    mapped=True,
    coated_parts=("bed", "head", "grip"),
)
