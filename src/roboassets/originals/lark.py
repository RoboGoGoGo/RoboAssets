"""Lark. Bar-mounted cycle bell with a rocking thumb hammer."""

from math import asin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original


def build():
    d = Drawing()
    b = d.block
    spruce = Finish((39, 75, 65), 0.35, 0.42)
    copper = Finish((202, 101, 55), 0.23, 0.8, "brushed")
    tan = Finish((178, 106, 47), 0.49, 0.05)
    # A captive lower saddle gives 22 to 32 mm between the pads.
    b("crosshead", spruce, (5, 0, 44), (58, 24, 8), 3.9, solid=True)
    b("liner", RUBBER, (0, 0, 40), (29, 19, 4), 1.9, solid=True)
    b("jaw", spruce, (0, 0, 2), (49, 20, 4), 1.9, link="clamp", grams=24)
    b("pad", RUBBER, (0, 0, 4.5), (29, 17, 3), 1.4, link="clamp", grams=8)
    for i, x in enumerate((-21, 21)):
        b(f"rod_{i}", NICKEL, (x, 0, 22), (5, 5, 43), 2, axis="z")
        b(f"post_{i}", spruce, (x, 0, 34), (8, 12, 18), 3.9, solid=True)
        b(f"slider_{i}", spruce, (x, 0, 6), (8, 13, 11), 3.9, link="clamp", grams=9)
        b(f"pin_{i}", BRASS, (x, 0, 47), (8, 8, 4), 1.9, axis="z")
    b("plate", BLACK, (0, 0, 48), (42, 42, 5), 2.3, axis="z")
    b("pillar", spruce, (0, 0, 65), (11, 11, 35), 3, axis="z", solid=True)
    d.turn(
        "dome",
        BRASS,
        0,
        0,
        [
            (28, 57),
            (29.5, 57),
            (30, 58),
            (30, 67),
            (29.5, 70),
            (28, 73.5),
            (25, 77),
            (20, 80),
            (14, 82),
            (7, 83),
            (4, 83),
            (4, 80),
            (9, 80),
            (16, 78.5),
            (23, 75),
            (26, 71),
            (27, 68),
            (27, 59),
            (28, 57),
        ],
    )
    d.turn("bead", copper, 0, 0, [(29, 59), (30.4, 59), (30.4, 60), (29, 60), (29, 59)])
    b("cap", spruce, (0, 0, 84), (17, 17, 5), 2, axis="z")
    b("screw", NICKEL, (0, 0, 87), (10, 10, 4), 1.9, axis="z")
    b("slot", BLACK, (0, 0, 89), (7, 1.5, 1), 0.4)
    for i, s in enumerate((-1, 1)):
        b(f"cheek_{i}", spruce, (35, s * 10, 46), (23, 6, 14), 2.9, solid=True)
        b(f"stud_{i}", NICKEL, (40, s * 13, 46), (8, 3, 8), 1.4, axis="y")
    b("bearing", BLACK, (40, 0, 46), (12, 13, 12), 3, axis="y", link="hammer", grams=6)
    b("arm", spruce, (40, 0, 56), (4, 6, 21), 1.9, link="hammer", grams=5)
    b("knock", copper, (40, 0, 66), (8, 13, 8), 2, axis="y", link="hammer", grams=12)
    b("bar", spruce, (53, 0, 46), (28, 10, 6), 2.9, link="hammer", grams=6)
    b("paddle", tan, (68, 0, 46), (15, 26, 8), 3.9, link="hammer", grams=12)
    for i in range(4):
        b(f"rib_{i}", tan, (63.5 + 3 * i, 0, 42), (1.6, 21, 2), 0.77, link="hammer")
    b("badge", spruce, (1, -17, 43), (30, 15, 10), 2.5)
    return Asset(
        "lark_cycle_bell",
        d.parts,
        [
            Joint("clamp", (0, 0, 1), 0.01, (0, -0.008, 0.002), resistance=3, damping=1.8),
            Joint(
                "hammer",
                (0, -1, 0),
                asin(0.3),
                (0.068, 0, 0.043),
                (0.04, 0, 0.046),
                spring=Spring(0.25),
                damping=0.002,
                resistance=0.0001,
            ),
        ],
        sites=[
            Site("fit", "jaw", ("slide",)),
            Site("strike", "paddle", ("press", "release"), (0, 0, -1)),
        ],
        markings=[Marking("name", "badge", "LARK", style="key")],
    )


design = Original(
    "lark_cycle_bell",
    build,
    "sports_outdoors",
    "workshop",
    ("adjust", "strike", "release", "press", "slide"),
    ("steel", "brass", "rubber"),
    ("slide", "hinge"),
    "Lark cycle bell. Adjust the sliding saddle to fit a bar. Lift the thumb paddle to tap the spun dome and let the spring bring it back. Studio counts strikes. The native stop sets the impact position. Fixed guide pins. No handlebar, resonance or audio.",
    mapped=True,
    fine_turning=True,
    coated_parts=("paddle", "crosshead"),
)
