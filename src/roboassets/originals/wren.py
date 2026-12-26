"""Wren, a manual rail cutter with a separate registration fence and pressing bar."""

from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    powder = Finish((42, 69, 82), 0.33, 0.23)
    mint = Finish((114, 157, 151), 0.7)
    ink = Finish((210, 232, 208), 0.56)
    yellow = Finish((226, 150, 30), 0.34)
    silver = Finish((192, 202, 205), 0.3, 0.72, "brushed")
    for i, x in enumerate((-138, 110)):
        b(f"skid_{i}", RUBBER, (x, 0, 2), (31, 364, 4), 1.9, solid=True)
    b("frame", powder, (-15, 0, 10), (310, 394, 12), 5.8, solid=True)
    b("core", mint, (-36, 0, 19), (257, 375, 6), 2.95, solid=True)
    b("strip", mint, (115, 0, 19), (39, 375, 6), 2.9, solid=True)
    b("channel", BLACK, (94, 0, 16.2), (3, 369, 0.4), 0.19, solid=True)
    # Each grid interval is 20 mm. The ruler counts away from the cutting plane.
    marks = []
    for i in range(1, 13):
        x = 94 - 20 * i
        b(f"column_{i}", ink, (x, 0, 22.03), (0.42, 321, 0.065))
        for k in range(4):
            h = (6, 2, 4, 2)[k]
            b(f"tick_{i}_{k}", ink, (x + 5 * k, -178 + h / 2, 22.04), (0.5, h, 0.1))
        if not i % 2:
            b(f"scale_{i}", ink, (x, -167, 22.05), (14, 7, 0.12))
            marks.append(Marking(f"value_{i}", f"scale_{i}", str(20 * i), "top", (0.95, 0.9)))
    for i in range(17):
        b(f"row_{i}", ink, (-33.5, -160 + i * 20, 22.025), (251, 0.4, 0.058))
    b("fence", silver, (-142, 0, 27), (10, 320, 9), 2, link="fence", grams=63)
    b("finger", powder, (-142, -99, 36), (17, 49, 13), 5.8, link="fence", grams=15)
    for i in range(5):
        b(f"tread_{i}", BLACK, (-142, -111 + 6 * i, 42.5), (10, 2, 1), 0.4, link="fence")
    for i, sign in enumerate((-1, 1)):
        y = sign * 184
        b(f"arch_{i}", powder, (94, y, 34), (54, 16, 36), 5, solid=True)
        for j, x in enumerate((84, 104)):
            b(f"cap_{i}_{j}", NICKEL, (x, sign * 192.5, 44), (11, 2, 11), 0.9, axis="y")
        b(f"cheek_{i}", powder, (50 + sign * 13, 169, 29), (6, 18, 14), 2.8, solid=True)
    for j, x in enumerate((84, 104)):
        b(f"rod_{j}", NICKEL, (x, 0, 44), (9, 364, 9), 0.8, axis="y", solid=True)
    b("pivot", NICKEL, (50, 169, 28), (34, 7, 7), 1.2, axis="x")
    b("press", silver, (50, 2, 28), (19, 334, 9), 3.2, link="clamp", grams=75)
    b("cushion", RUBBER, (50, 0, 23), (15, 320, 1.5), 0.6, link="clamp", grams=4)
    b("tab", powder, (50, -154, 38), (24, 30, 13), 4.8, link="clamp", grams=14)
    # The carriage straddles two guide rods, with the blade between them.
    b("blade", NICKEL, (94, -155, 25), (0.87, 17, 12), 0.3, link="carriage", grams=1)
    b("chuck", BLACK, (94, -155, 40), (9, 29, 21), 2.8, link="carriage", grams=12)
    for i, x in enumerate((75, 113)):
        b(f"guard_{i}", yellow, (x, -155, 44), (7, 39, 25), 3.3, link="carriage", grams=9)
    b("bridge", yellow, (94, -155, 55), (44, 39, 12), 5, link="carriage", grams=25)
    b("rest", RUBBER, (94, -155, 63), (35, 28, 6), 2.9, link="carriage", grams=5)
    for i in range(4):
        b(f"grip_{i}", BLACK, (94, -164 + i * 6, 66), (26, 2, 1.4), 0.6, link="carriage")
    b("badge", silver, (-78, -197, 10), (55, 1, 10), 0.4)
    marks.append(Marking("name", "badge", "WREN", "front", (0.96, 0.85), style="badge"))
    return Asset(
        "wren_rail_paper_trimmer",
        d.parts,
        (
            Joint(
                "fence", (1, 0, 0), 0.145, metres((-142, -99, 42.5)), damping=2.8, resistance=2.1
            ),
            Joint(
                "clamp",
                (-1, 0, 0),
                1.2,
                metres((50, -154, 44.5)),
                metres((50, 169, 28)),
                damping=0.04,
                resistance=0.23,
            ),
            Joint("carriage", (0, 1, 0), 0.31, metres((94, -155, 66)), damping=3, resistance=1.7),
        ),
        markings=marks,
        sites=(
            Site("width", "finger", ("slide",), (0, 0, 1)),
            Site("hold", "tab", ("lift", "press"), (0, 0, 1)),
            Site("cut", "rest", ("slide", "trim"), (0, 0, 1)),
        ),
    )


design = Original(
    "wren_rail_paper_trimmer",
    build,
    family="paper_trimmers",
    environment="workplace",
    interactions=("slide", "lift", "press", "trim"),
    materials=("steel", "polymer", "rubber"),
    mechanisms=("slide", "hinge"),
    notes="Wren rail paper trimmer. Set the width fence, lower the pressing bar and slide the carriage. Fixed blade cartridge and rods. No paper deformation or cutting.",
    mapped=True,
)
