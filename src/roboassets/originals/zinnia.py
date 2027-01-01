"""Zinnia. Ceramic reflow table on four spacers, with adjustable edge fences."""

from math import cos, pi, sin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    brick = Finish((162, 61, 39), 0.37, 0.31)
    grey = Finish((69, 74, 85), 0.34, 0.55, "brushed")
    offwhite = Finish((235, 226, 199), 0.48)
    yellow = Finish((249, 164, 34), 0.28)
    graphite = Finish((42, 44, 49), 0.45, 0.24)
    for j, x in enumerate((-53, 53)):
        b(f"runner_{j}", RUBBER, (x, 0, 6), (24, 119, 12), 5.9, solid=True)
    b("base", graphite, (0, 0, 13), (147, 143, 12), 5, solid=True)
    b("body", brick, (0, 0, 35), (163, 153, 41), 10, solid=True)
    b("deck", grey, (0, 0, 53), (165, 154, 8), 3.8, solid=True)
    for j, x in enumerate((-81, 81)):
        b(f"panel_{j}", BLACK, (x, 0, 34), (3, 115, 23), 1.45)
        for k in range(11):
            b(f"grate_{j}_{k}", brick, (x, -52 + 10.4 * k, 34), (6, 6, 27), 2.85)
    b("port", BLACK, (0, 76, 33), (39, 7, 21), 3, solid=True)
    b("connector", NICKEL, (0, 80, 33), (20, 5, 8), 2.4)
    b("slot", BLACK, (0, 82, 33), (17, 3, 5), 1.4)
    b("front", graphite, (0, -77, 34), (149, 11, 36), 5)
    b("screen", BLACK, (0, -83, 33), (59, 5, 21), 2.4)
    b("status", yellow, (0, -83, 47), (35, 4, 3), 1.42)
    b("legend", graphite, (0, 65, 57), (46, 15, 2), 0.96)
    # Narrow fingers ride on both rails without touching the ceramic.
    for j, y in enumerate((-63, 63)):
        b(f"track_{j}", NICKEL, (0, y, 85), (144, 6, 6), 1, axis="x", solid=True)
        for i, x in enumerate((-72, 72)):
            b(f"tower_{j}_{i}", grey, (x, y, 73), (11, 16, 37), 5, solid=True)
            b(f"cap_{j}_{i}", NICKEL, (x, y, 92), (8, 8, 3), 1, axis="z")
            b(
                f"peg_{j}_{i}",
                BRASS,
                (x * 0.54, y * 0.63, 64),
                (12, 12, 17),
                3,
                axis="z",
                solid=True,
            )
    b("core", graphite, (0, 0, 78), (95, 94, 14), 4, solid=True)
    for j in range(4):
        b(f"fin_{j}", grey, (0, 0, 72 + 4 * j), (112, 108, 2.3), 1.1, solid=True)
    b("copper", BRASS, (0, 0, 86), (110, 107, 3), 1.4, solid=True)
    b("tile", offwhite, (0, 0, 90), (105, 102, 6), 2.8, solid=True)
    for j in range(9):
        for i, s in enumerate((-1, 1)):
            b(
                f"tick_{i}_{j}",
                grey,
                (-40 + j * 10, s * 46, 93.04),
                (0.5, 6 if j % 2 == 0 else 3, 0.09),
            )
    b("warning", offwhite, (0, 0, 93.04), (26, 12, 0.09))
    joints = []
    sites = []
    for k, s in (("left", -1), ("right", 1)):
        x = 59 * s
        for i, y in enumerate((-63, 63)):
            b(f"{k}_bearing_{i}", graphite, (x, y, 86), (13, 13, 13), 3, link=k)
            b(f"{k}_spacer_{i}", brick, (x, y, 94), (11, 11, 10), 3, link=k, grams=7)
        b(k + "_fence", grey, (x, 0, 99), (7, 135, 10), 3, link=k, grams=34)
        b(k + "_handle", brick, (x, 0, 105), (14, 49, 10), 4, link=k, grams=8)
        for i in range(6):
            b(f"{k}_rib_{i}", brick, (x, -15 + i * 6, 110), (12, 2, 2.5), 0.96, link=k)
        joints.append(
            Joint(k, (-s, 0, 0), 0.047, metres((x, 0, 109)), resistance=0.91, damping=0.6)
        )
        sites.append(Site(k, k + "_handle", ("slide",)))
    b("bezel", NICKEL, (-51, -83, 34), (31, 5, 31), 2, axis="y")
    b("axle", NICKEL, (-51, -86, 34), (7, 7, 7), 2, axis="y")
    b("knob", BLACK, (-51, -94, 34), (26, 14, 26), 4, axis="y", link="dial", grams=19)
    b("index", yellow, (-51, -100, 42), (3, 4, 8), 1.42, link="dial", grams=1)
    for i in range(3):
        a = i * pi / 3
        b(
            f"dot_{i}",
            offwhite,
            (-51 + 14.4 * sin(a), -85.4, 34 + 14.4 * cos(a)),
            (2, 2, 2),
            0.9,
            axis="y",
        )
    b("key", yellow, (52, -85, 34), (29, 14, 23), 6, link="start", grams=14)
    joints.extend(
        [
            Joint(
                "dial",
                (0, 1, 0),
                2 * pi / 3,
                (-0.051, -0.101, 0.042),
                (-0.051, -0.09, 0.034),
                resistance=0.019,
                damping=0.001,
            ),
            Joint(
                "start",
                (0, 1, 0),
                0.003,
                (0.052, -0.092, 0.034),
                spring=Spring(495, rest=-0.001),
                damping=0.73,
                resistance=0.3,
            ),
        ]
    )
    sites.extend([Site("set", "knob", ("turn",)), Site("run", "key", ("press",))])
    return Asset(
        "zinnia_reflow_plate",
        d.parts,
        joints,
        sites=sites,
        markings=[
            Marking("profile", "screen", "A 22", style="display"),
            Marking("label", "legend", "ZINNIA", "top", (0.87, 0.63), style="badge"),
            Marking("hazard", "warning", "HOT", "top", (0.76, 0.72), style="warning"),
            Marking("run", "key", "RUN", size=(0.79, 0.45), style="key"),
        ],
    )


design = Original(
    "zinnia_reflow_plate",
    build,
    "electronics",
    "workshop",
    ("align", "set", "heat", "cool", "press", "slide", "turn"),
    ("steel", "ceramic", "rubber", "brass"),
    ("slide", "hinge"),
    "Zinnia reflow plate. Position the two fences, turn the profile dial and run the staged heating and cooling exercise. Fixed tracks, plate, vent slots and connector. Studio temperatures are illustrative. Native sliders are independent. No board, heat transfer or solder model.",
    mapped=True,
    coated_parts=("body", "deck"),
)
