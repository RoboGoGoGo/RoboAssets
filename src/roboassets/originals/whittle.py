"""Whittle. Vertical electric sharpener with a captive pencil and chip box."""

from math import cos, pi, sin

from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    lake = Finish((46, 81, 124), 0.29, 0.31)
    paper = Finish((221, 217, 199), 0.34)
    cherry = Finish((207, 93, 94), 0.75)
    yellow = Finish((225, 163, 43), 0.28)
    wood = Finish((206, 169, 128), 0.7, 0, "oak")
    lead = Finish((61, 63, 66), 0.48, 0.41)
    b("tread", RUBBER, (0, 0, 2), (109, 123, 4), 1.86, solid=True)
    b("shoe", lake, (0, 0, 10), (117, 133, 13), 6, solid=True)
    b("back", lake, (0, 52, 60), (115, 29, 104), 13, solid=True)
    for i, x in enumerate((-52, 52)):
        b(f"jamb_{i}", lake, (x, -7, 44), (12, 109, 58), 5.9, solid=True)
        b(f"post_{i}", BLACK, (x, 58, 68), (7, 14, 81), 2)
        for k in range(7):
            b(f"louver_{i}_{k}", BLACK, (x * 1.116, 18, 28 + k * 6), (1, 24, 2), 0.49)
    b("base", lead, (0, -15, 19), (86, 92, 4), 1.92, solid=True)
    b("floor", paper, (0, -14, 24), (86, 94, 6), 2.9, link="bin", grams=48)
    b("rear", paper, (0, 30, 44), (86, 6, 42), 2.87, link="bin", grams=16)
    for i, x in enumerate((-40, 40)):
        b(f"flank_{i}", paper, (x, -14, 44), (6, 90, 42), 2.87, link="bin", grams=19)
    b("front", paper, (0, -60, 44), (89, 10, 48), 4.89, link="bin", grams=58)
    b("well", lake, (0, -65, 42), (61, 4, 18), 1.94, link="bin")
    b("pull", yellow, (0, -71, 47), (65, 13, 10), 4.61, link="bin", grams=14)
    # Twin supports leave a vertical bore and an unobstructed fall into the drawer.
    for i, x in enumerate((-33, 33)):
        b(f"cheek_{i}", lake, (x, -2, 91), (51, 123, 36), 11, solid=True)
    for i, y in enumerate((-43, 26)):
        b(f"bridge_{i}", lake, (0, y, 91), (37, 45, 36), 10, solid=True)
    d.turn(
        "bonnet",
        paper,
        0,
        -9,
        [
            (52, 108),
            (54, 113),
            (51, 119),
            (45, 124),
            (34, 128),
            (29, 128),
            (28, 124),
            (28, 108),
            (52, 108),
        ],
    )
    d.turn(
        "bezel",
        BLACK,
        0,
        -9,
        [(28, 108), (29, 125), (28, 129), (23, 129), (22, 128), (22, 108), (28, 108)],
    )
    # A hollow sleeve turns around the pencil. The yellow tooth indicates rotation.
    race = [
        (19, 109),
        (21, 112),
        (21, 129),
        (20, 132),
        (17, 134),
        (10, 134),
        (5.8, 127),
        (5.8, 109),
        (19, 109),
    ]
    d.parts.append(
        Part.revolved("chuck", [metres(v) for v in race], NICKEL, "cutter", xy=(0, -0.009))
    )
    for j in range(12):
        a = j * pi / 6
        x, y = 14 * cos(a), -9 + 14 * sin(a)
        d.parts.append(
            Part(
                f"jaw_{j}",
                metres((x, y, 121)),
                (0.007, 0.007, 0.022),
                NICKEL,
                "cutter",
                0.003,
                visible=False,
            )
        )
        b(f"dot_{j}", yellow if j == 0 else BLACK, (x, y, 134), (1.7, 1), 0.47, link="cutter")
    b("plate", BLACK, (0, -65, 91), (65, 5, 24), 2.4)
    b("light", yellow, (0, -68, 97), (39, 3, 4), 1.4)
    b("badge", lake, (0, -68, 86), (58, 3, 13), 1.44)
    b("barrel", yellow, (0, -9, 210), (4.48, 149), 1.1, link="pencil", grams=9)
    b("band", NICKEL, (0, -9, 289), (4.7, 11), 0.88, link="pencil", grams=2)
    for i, z in enumerate((285, 287, 292)):
        b(f"bead_{i}", lead, (0, -9, z), (4.78, 0.7), 0.31, link="pencil")
    b("eraser", cherry, (0, -9, 298), (4.36, 9), 1.65, link="pencil", grams=1.6)
    for key, finish, path in (
        ("wood", wood, [(0, 121), (1.2, 121), (4.46, 136), (0, 136)]),
        ("lead", lead, [(0, 117), (0.38, 117), (1.2, 121.5), (0, 121.5)]),
    ):
        d.parts.append(
            Part.revolved(key, [metres(v) for v in path], finish, "pencil", xy=(0, -0.009))
        )
    return Asset(
        "whittle_pencil_sharpener",
        d.parts,
        [
            Joint("pencil", (0, 0, -1), 0.034, (0, -0.009, 0.301), damping=0.74, resistance=0.36),
            Joint("bin", (0, -1, 0), 0.067, (0, -0.077, 0.047), damping=1.64, resistance=1.2),
            Joint(
                "cutter",
                (0, 0, 1),
                2 * pi,
                (0.014, -0.009, 0.131),
                (0, -0.009, 0.121),
                damping=0.002,
                resistance=0.009,
            ),
        ],
        sites=[
            Site("feed", "eraser", ("push", "pull")),
            Site("empty", "pull", ("pull", "push")),
            Site("rotate", "chuck", ("turn",)),
        ],
        markings=[Marking("brand", "badge", "WHITTLE", style="key")],
    )


design = Original(
    "whittle_pencil_sharpener",
    build,
    family="electronics",
    environment="office",
    interactions=("insert", "sharpen", "empty", "pull", "push", "turn"),
    materials=("steel", "wood", "polymer"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    fine_turning=True,
    coated_parts=("shoe", "cheek_0", "cheek_1"),
    notes="Whittle pencil sharpener. Lower the captive pencil fully to start a three-second illustrative cycle. The drawer must be shut. Pull the pencil or drawer to interrupt. Native links move independently. No graphite removal, chips or changing pencil length.",
)
