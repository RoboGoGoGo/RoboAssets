"""Puff. Tabletop piston and receiver with a digital differential gauge."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    cream = Finish((233, 222, 183), 0.29)
    blue = Finish((43, 99, 133), 0.26, 0.38)
    copper = Finish((189, 100, 57), 0.23, 0.84, "brushed")
    brick = Finish((179, 60, 39), 0.31)
    for i, x in enumerate((-108, 108)):
        for k, y in enumerate((-54, 54)):
            b(f"rubber_{i}_{k}", RUBBER, (x, y, 6), (17, 12), 4, solid=True)
    b("base", blue, (0, 0, 27), (269, 162, 31), 11, solid=True)
    b("bead", NICKEL, (0, 0, 43), (258, 155, 6), 2.8)
    b("deck", cream, (0, 0, 48), (255, 152, 9), 4, solid=True)
    # The nominal 750 mL receiver is fixed to a cast saddle.
    b("saddle", blue, (52, 15, 71), (57, 42), 9, solid=True)
    d.turn(
        "receiver",
        blue,
        52,
        15,
        [
            (0, 72),
            (29, 72),
            (40, 75),
            (48, 80),
            (54, 89),
            (57, 101),
            (57, 161),
            (56, 171),
            (52, 181),
            (45, 189),
            (35, 195),
            (19, 199),
            (12, 199),
            (12, 210),
            (0, 210),
        ],
    )
    d.parts.append(
        Part("receiver_contact", (0.052, 0.015, 0.137), (0.1, 0.1, 0.103), blue, visible=False)
    )
    b("seam", blue, (52, 15, 136), (58.3, 6), 2.8)
    b("neck", BRASS, (52, 15, 207), (16, 14), 3, solid=True)
    b("tee", BRASS, (52, 15, 220), (12, 22), 2.5, solid=True)
    b("vent", NICKEL, (52, 15, 232), (10, 11), 2)
    for i in range(3):
        b(f"groove_{i}", BLACK, (52, 15, 229 + i * 3), (10.1, 1), 0.48)
    b("line", copper, (15, 15, 220), (74, 12, 12), 2, axis="x", solid=True)
    for i, x in enumerate((-5, 27)):
        b(f"coupling_{i}", BRASS, (x, 15, 220), (22, 20, 20), 3, axis="x", solid=True)
        b(f"gland_{i}", NICKEL, (x, 15, 220), (8, 23, 23), 1.9, axis="x")
    # A hollow sleeve keeps both the guide and the bore open.
    b("foot", BLACK, (-73, 15, 69), (39, 36), 5, solid=True)
    d.turn(
        "cylinder", copper, -73, 15, [(28, 81), (28, 220), (26, 233), (16, 233), (16, 81), (28, 81)]
    )
    b("outlet", BRASS, (-38, 15, 96), (32, 18, 18), 3, axis="x", solid=True)
    b("riser", copper, (-22, 15, 158), (6, 124), 2, solid=True)
    for i, z in enumerate((96, 220)):
        b(f"elbow_{i}", BRASS, (-22, 15, z), (11, 22), 4, solid=True)
    for i, z in enumerate((84, 217)):
        d.turn(
            f"band_{i}",
            BRASS,
            -73,
            15,
            [
                (31, z - 8),
                (32, z - 6),
                (32, z + 6),
                (31, z + 8),
                (26, z + 8),
                (26, z - 8),
                (31, z - 8),
            ],
        )
    for i, (x, y) in enumerate(((1, 0), (-1, 0), (0, -1), (0, 1))):
        d.parts.append(
            Part(
                f"guide_{i}",
                metres((-73 + x * 22, 15 + y * 22, 156)),
                metres((11, 32, 140) if x else (32, 11, 140)),
                copper,
                visible=False,
            )
        )
    d.turn(
        "gland", BLACK, -73, 15, [(25, 230), (25, 236), (22, 239), (10, 239), (10, 230), (25, 230)]
    )
    b("rod", NICKEL, (-73, 15, 291), (8, 137), 2, link="stroke", grams=71)
    b("plunger", RUBBER, (-73, 15, 219), (15.8, 12), 2, link="stroke", grams=14)
    b("boss", BLACK, (-73, 15, 363), (22, 22), 6, link="stroke", grams=31)
    b("palm", brick, (-73, 15, 383), (52, 29), 14, link="stroke", grams=92)
    b("cap", RUBBER, (-73, 15, 397), (38, 8), 3.9, link="stroke", grams=15)
    for i in range(4):
        b(f"grip_{i}", BLACK, (-73, 15, 400 + i * 0.12), (31 - 6 * i, 2), 0.94, link="stroke")
    b("panel", cream, (32, -62, 85), (180, 32, 71), 11, solid=True)
    b("frame", BLACK, (32, -78, 85), (166, 6, 55), 2.9)
    b("display", Finish((17, 42, 42), 0.17), (6, -81, 85), (96, 3, 38), 1.48)
    marks = [Marking("reading", "display", "0.0 kPa", style="display")]
    joints = [Joint("stroke", (0, 0, -1), 0.107, (-0.073, 0.015, 0.4), damping=3.7, resistance=2.6)]
    sites = [Site("pump", "palm", ("push", "pull"), (0, 0, 1))]
    for key, x, mat, label in (("units", 70, cream, "U"), ("bleed", 99, brick, "V")):
        b(key + "_cap", mat, (x, -85, 85), (25, 13, 25), 3.6, axis="y", link=key, grams=8)
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.004,
                metres((x, -91, 85)),
                damping=0.55,
                resistance=0.06,
                spring=Spring(400, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
        marks.append(
            Marking(key + "_print", key + "_cap", label, "front", (0.63, 0.63), style="key")
        )
    return Asset("puff_pressure_trainer", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "puff_pressure_trainer",
    build,
    family="electronics",
    environment="workplace",
    interactions=("press", "push", "pull", "measure"),
    materials=("steel", "brass", "rubber"),
    mechanisms=("slide",),
    mapped=True,
    fine_turning=True,
    coated_parts=("base", "receiver", "palm", "panel"),
    notes="Puff pressure trainer. Depress the plunger to raise simulated gauge pressure. Draw it back to refill. U switches units and V vents the receiver. Studio assumes ideal one-way valves and a capped reading. Native piston resistance is constant. No pneumatic coupling or gas transfer in physics.",
)
