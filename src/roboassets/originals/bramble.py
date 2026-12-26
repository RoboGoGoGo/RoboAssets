"""Bramble. Countertop volumetric doser with non-overlapping fill and discharge ports."""

from math import radians

from ..model import Asset, Finish, Joint, Marking, Site
from ..refrigerators import GLASS
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original


def build():
    d = Drawing()
    b = d.block
    bean = Finish((71, 44, 33), 0.33, 0.19)
    maple = Finish((182, 113, 66), 0.4, 0, "oak")
    oat = Finish((232, 221, 193), 0.28, 0.12)
    b("sole", RUBBER, (0, -6, 3), (123, 191, 6), 2.95, solid=True)
    b("platter", maple, (0, -6, 15), (136, 204, 18), 6, solid=True)
    b("well", bean, (0, -52, 24.9), (51, 2), 0.91, solid=True)
    b("mat", RUBBER, (0, -52, 26), (47, 1.5), 0.72, solid=True)
    for i in range(-3, 4):
        b(
            f"land_{i + 3}",
            BLACK,
            (11 * i, -52, 26.8),
            (5, 1.91 * (44**2 - (11 * i) ** 2) ** 0.5, 1.2),
            0.59,
        )
    for side, x in (("left", -49), ("right", 49)):
        b(side + "_post", bean, (x, 55, 117), (23, 63, 192), 7, solid=True)
        b(side + "_line", BRASS, (x, 23.4, 97), (6, 1.4, 114), 0.69)
        b(side + "_boot", NICKEL, (x, 55, 30), (26, 67, 13), 4)
        b(side + "_flank", bean, (x, 8, 187), (25, 176, 56), 6, solid=True)
        for i, y in enumerate((-62, 68)):
            b(f"{side}_rivet_{i}", BRASS, (x * 1.25, y, 186), (4, 11, 11), 1.9, axis="x")
    b("brace", maple, (0, 73, 101), (79, 15, 79), 6, solid=True)
    b("plaque", BRASS, (0, 64.5, 100), (68, 2.5, 23), 1.2)
    # y = -52 outlet, +12 inlet. A 36 x 30 x 25 mm measuring
    # pocket cannot overlap both, even partway through the stroke.
    for sign in (-1, 1):
        side = "port" if sign < 0 else "star"
        b(side + "_lower", NICKEL, (sign * 27.5, 8, 166), (19, 176, 10), 0.9, solid=True)
        b(side + "_upper", oat, (sign * 27.5, 8, 205), (19, 176, 16), 0.9, solid=True)
        b(side + "_runner", BRASS, (sign * 33, 8, 184), (7, 176, 26), 0.8, solid=True)
        b(side + "_rail", NICKEL, (sign * 23.5, 12, 184), (11, 30, 25), 0.48, link="dose", grams=27)
        b(side + "_lip", bean, (sign * 21, -52, 154), (6, 39, 14), 1.1, solid=True)
    b("throat", bean, (0, -69.5, 154), (36, 5, 14), 1, solid=True)
    b("rear_lip", bean, (0, -34.5, 154), (36, 5, 14), 1, solid=True)
    b("out_front", NICKEL, (0, -73.5, 166), (36, 13, 10), 0.6, solid=True)
    b("out_back", NICKEL, (0, 29.5, 166), (36, 133, 10), 0.6, solid=True)
    b("in_front", oat, (0, -41.5, 205), (36, 77, 16), 0.6, solid=True)
    b("in_back", oat, (0, 61.5, 205), (36, 69, 16), 0.6, solid=True)
    b("apron", maple, (0, -56, 216), (121, 48, 10), 3, solid=True)
    b("scoop", NICKEL, (0, -44, 184), (58, 82, 25), 0.7, link="dose", grams=136)
    b("shutter", NICKEL, (0, 60.5, 184), (58, 67, 25), 0.7, link="dose", grams=119)
    b("pull_base", bean, (0, -87, 184), (65, 6, 29), 2.8, link="dose", grams=26)
    b("stud", BRASS, (0, -100, 184), (13, 23, 13), 3, axis="y", link="dose", grams=12)
    b("pull", maple, (0, -116, 184), (72, 19, 19), 5, axis="x", link="dose", grams=25)
    for i, x in enumerate((-33, 33)):
        b(f"end_{i}", BRASS, (x, -116, 184), (3, 18, 18), 1.4, axis="x", link="dose")
    # An open clear hopper with a stepped throat and a lift tab at the front.
    for i, x in enumerate((-50, 50)):
        b(f"wall_{i}", GLASS, (x, 12, 269), (5, 88, 112), 1.7, solid=True)
    for i, y in enumerate((-29.5, 53.5)):
        b(f"pane_{i}", GLASS, (0, y, 269), (95, 5, 112), 1.7, solid=True)
    for i, (w, h) in enumerate(((30, 9), (19, 19))):
        for j, sign in enumerate((-1, 1)):
            b(
                f"shoulder_{i}_{j}",
                oat,
                (sign * (48 - w / 2), 12, 213 + (9 * i + h) / 2),
                (w, 78, h - 9 * i),
                2,
                solid=True,
            )
            b(
                f"ramp_{i}_{j}",
                oat,
                (0, 12 + sign * (39 - (w - 6) / 2), 213 + (9 * i + h) / 2),
                (96 - 2 * w, w - 6, h - 9 * i),
                2,
                solid=True,
            )
    for i in range(6):
        b(f"level_{i}", bean, (-33, -32.3, 240 + 14 * i), (22 if i % 2 else 11, 0.9, 2), 0.41)
    b("emblem", bean, (9, -33, 278), (52, 3, 17), 1.4)
    b("hinge", BRASS, (0, 57, 327), (96, 10, 10), 2.2, axis="x")
    b("cover", maple, (0, 10, 333), (114, 94, 14), 4, link="lid", grams=101)
    b("seal", RUBBER, (0, 10, 325.6), (108, 92, 1), 0.45, link="lid")
    b("tab", BRASS, (0, -43, 333), (39, 20, 6), 2.6, link="lid", grams=18)
    return Asset(
        "bramble_coffee_doser",
        d.parts,
        (
            Joint("dose", (0, -1, 0), 0.064, (0, -0.116, 0.184), damping=3, resistance=1.2),
            Joint(
                "lid",
                (-1, 0, 0),
                radians(106),
                (0, -0.05, 0.333),
                (0, 0.057, 0.326),
                damping=0.04,
                resistance=0.11,
            ),
        ),
        markings=(
            Marking("badge", "emblem", "BRAMBLE", style="badge"),
            Marking("volume", "plaque", "32 mL", style="badge"),
        ),
        sites=(
            Site("dispense", "pull", ("pull", "push"), (0, -1, 0)),
            Site("refill", "tab", ("open", "close"), (0, 0, 1)),
        ),
    )


design = Original(
    "bramble_coffee_doser",
    build,
    family="coffee_equipment",
    environment="kitchen",
    interactions=("open", "close", "push", "pull", "dispense"),
    materials=("wood", "steel", "glass", "brass"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    coated_parts=("left_post", "right_post", "left_flank", "right_flank"),
    notes="Bramble coffee doser. Lift the refill lid. Pull the grip 64 mm to move the measuring pocket over the cup rest, then push back to refill. Fixed stand and outlet. Approximate volume from geometry. No granular flow or coffee included.",
)
