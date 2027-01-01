"""Tamarack. Cast stove with a right-hand swing catch and retained ash pan."""

from math import pi

from ..model import Asset, Finish, Joint, Marking, Site
from ..refrigerators import GLASS
from .drawing import BLACK, BRASS, Drawing, Original


def build():
    d = Drawing()
    b = d.block
    cast = Finish((53, 55, 57), 0.61, 0.62)
    enamel = Finish((38, 80, 77), 0.27, 0.34)
    ceramic = Finish((182, 129, 81), 0.87)
    iron = Finish((76, 71, 68), 0.52, 0.79, "brushed")
    oak = Finish((154, 83, 42), 0.4, 0, "oak")
    for i, x in enumerate((-187, 187)):
        for j, y in enumerate((-135, 135)):
            d.turn(
                f"leg_{i}_{j}",
                cast,
                x,
                y,
                [
                    (0, 0),
                    (34, 0),
                    (36, 4),
                    (35, 10),
                    (28, 15),
                    (23, 28),
                    (22, 47),
                    (24, 68),
                    (34, 83),
                    (39, 85),
                    (38, 94),
                    (0, 94),
                ],
            )
            b(f"post_{i}_{j}", cast, (x, y, 47), (29, 29, 92), 8, solid=True)
        b(f"jamb_{i}", enamel, (x * 1.07, 0, 361), (70, 339, 506), 16, solid=True)
        b(f"rib_{i}", cast, (x * 1.235, 0, 356), (15, 306, 447), 7)
        for j in range(7):
            b(f"fin_{i}_{j}", cast, (x * 1.277, -123 + 41 * j, 356), (24, 15, 427), 7)
        for j in range(2):
            b(
                f"liner_{i}_{j}",
                ceramic,
                (x * 0.838, 0, 325 + 146 * j),
                (16, 285, 144),
                4,
                solid=True,
            )
    b("plinth", cast, (0, 0, 105), (496, 383, 35), 16, solid=True)
    b("heel", cast, (0, 148, 357), (363, 44, 486), 8, solid=True)
    for j in range(4):
        for i in range(3):
            b(
                f"brick_{i}_{j}",
                ceramic,
                (-98 + i * 98, 112, 291 + 72 * j),
                (96, 33, 70),
                5,
                solid=True,
            )
    b("sill", cast, (0, -150, 231), (348, 54, 31), 9, solid=True)
    b("rest", cast, (0, 104, 231), (348, 59, 31), 9, solid=True)
    for j, x in enumerate((-135, 135)):
        b(f"runner_{j}", iron, (x, -22, 125), (26, 284, 6), 2.9, solid=True)
    # Recessed firebed and two lintels.
    for i in range(13):
        b(f"grate_{i}", iron, (-135 + 22.5 * i, -25, 257), (14, 254, 22), 5, solid=True)
    b("guard", cast, (0, -149, 278), (317, 23, 53), 7, solid=True)
    b("beam", cast, (0, 0, 588), (404, 357, 96), 11, solid=True)
    b("ledge", enamel, (0, 0, 633), (498, 385, 32), 13, solid=True)
    b("crown", cast, (0, 0, 649), (482, 373, 16), 7, solid=True)
    d.turn(
        "flue",
        cast,
        0,
        71,
        [
            (62, 652),
            (95, 652),
            (97, 659),
            (96, 667),
            (85, 673),
            (79, 682),
            (78, 707),
            (80, 710),
            (80, 717),
            (65, 717),
            (63, 713),
            (62, 652),
        ],
    )
    d.turn(
        "pipe",
        iron,
        0,
        71,
        [(62, 700), (72, 700), (72, 822), (74, 826), (74, 834), (72, 836), (62, 836), (62, 700)],
    )
    b("throat", BLACK, (0, 71, 657), (129, 129, 6), 2, axis="z")
    for j, x in enumerate((-66, 66)):
        b(f"collar_{j}", iron, (x, 71, 743), (8, 25, 168), 3, solid=True)
    # Separate controls on the header and the ash tray.
    b("slot", BLACK, (0, -179, 590), (225, 8, 27), 3)
    for j in range(6):
        b(f"draft_{j}", iron, (-93 + j * 16, -183, 590), (7, 2, 24), 0.94)
    b("shutter", enamel, (-54, -191, 590), (106, 13, 35), 6, link="air", grams=219)
    b("thumb", BRASS, (-54, -209, 590), (25, 34, 25), 6, axis="y", link="air", grams=65)
    b("pan", iron, (0, -38, 134), (309, 274, 11), 4, link="ash", grams=620)
    for j, x in enumerate((-151, 151)):
        b(f"wall_{j}", iron, (x, -37, 167), (8, 271, 69), 3, link="ash", grams=211)
    b("rear", iron, (0, 98, 167), (307, 9, 69), 4, link="ash", grams=180)
    b("apron", enamel, (0, -184, 167), (343, 25, 83), 11, link="ash", grams=390)
    for i, x in enumerate((-58, 58)):
        b(f"spacer_{i}", BRASS, (x, -207, 166), (19, 33, 19), 5, axis="y", link="ash", grams=24)
    b("pull", oak, (0, -224, 166), (167, 26, 26), 8, axis="x", link="ash", grams=78)
    # Right-hand keeper swings up clear of the stile before opening.
    b("pintle", iron, (214, -198, 390), (31, 75, 31), 6, axis="y", solid=True)
    b("catch", BRASS, (189, -231, 390), (75, 24, 27), 8, link="lock", grams=147)
    b("button", oak, (160, -251, 390), (29, 32, 29), 7, axis="y", link="lock", grams=29)
    b("nut", cast, (214, -244, 390), (21, 9, 21), 4, axis="y", link="lock")
    for j, z in enumerate((286, 500)):
        b(f"strap_{j}", cast, (-209, -181, z), (51, 55, 31), 6, solid=True)
        b(f"pin_{j}", BRASS, (-193, -210, z), (23, 23, 89), 5, axis="z")
        b(f"eye_{j}", cast, (-177, -205, z + 30), (57, 28, 23), 7, link="door", grams=120)
    for i, x in enumerate((-157, 157)):
        b(f"stile_{i}", cast, (x, -199, 395), (49, 38, 311), 10, link="door", grams=945)
        b(f"bead_{i}", iron, (x * 0.869, -218, 395), (9, 8, 276), 3, link="door")
    for j, z in enumerate((261, 529)):
        b(f"rail_{j}", cast, (0, -199, z), (308, 38, 45), 8, link="door", grams=881)
        b(f"trim_{j}", iron, (0, -218, 268 + j * 254), (278, 8, 9), 3, link="door")
    b("pane", GLASS, (0, -196, 395), (268, 13, 233), 5, link="door", grams=1110)
    b("badge", enamel, (0, -219, 254), (136, 7, 23), 3, link="door")
    b("grip", iron, (163, -229, 310), (25, 29, 69), 9, link="door", grams=111)
    b("knob", oak, (163, -250, 310), (34, 34, 99), 11, axis="z", link="door", grams=93)
    joints = [
        Joint(
            "lock",
            (0, 1, 0),
            pi / 2,
            (0.16, -0.26, 0.39),
            (0.214, -0.231, 0.39),
            damping=0.013,
            resistance=0.12,
        ),
        Joint(
            "door",
            (0, 0, -1),
            pi * 0.55,
            (0.163, -0.262, 0.31),
            (-0.193, -0.21, 0.395),
            damping=0.45,
            resistance=0.72,
        ),
        Joint("air", (1, 0, 0), 0.108, (-0.054, -0.22, 0.59), damping=2.1, resistance=3),
        Joint("ash", (0, -1, 0), 0.219, (0, -0.236, 0.166), damping=5.2, resistance=7),
    ]
    return Asset(
        "tamarack_wood_stove",
        d.parts,
        joints,
        sites=[
            Site("release", "button", ("turn",)),
            Site("open", "knob", ("pull",)),
            Site("regulate", "thumb", ("slide",)),
            Site("empty", "pull", ("pull",)),
        ],
        markings=[Marking("name", "badge", "TAMARACK", style="key")],
    )


design = Original(
    "tamarack_wood_stove",
    build,
    "household",
    "home",
    ("unlock", "open", "regulate", "empty", "pull", "slide", "turn"),
    ("iron", "glass", "wood", "brass"),
    ("hinge", "slide"),
    "Tamarack wood stove. Swing the brass catch clear and open the glazed door. Slide the draft shutter and extend the captive ash pan. Studio interlocks door and keeper. Cold handling only. No fire, fuel, ash, airflow or heat model. Fixed grate, liner and flue with partial contacts.",
    mapped=True,
    coated_parts=("apron", "ledge", "plinth", "beam", "rail_0", "rail_1", "stile_0", "stile_1"),
)
