"""Spica. Three-point spoke deflection gauge with a direct lever scale."""

from math import cos, sin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original


def build():
    d = Drawing()
    b = d.block
    red = Finish((187, 55, 37), 0.29, 0.36)
    ink = Finish((29, 42, 57), 0.39, 0.33)
    white = Finish((226, 215, 187), 0.34)
    silver = Finish((148, 153, 159), 0.33, 0.73, "brushed")
    b("anvil", red, (0, -19, 4), (128, 37, 8), 3.9, solid=True)
    b("neck", red, (-42, 30, 4), (37, 91, 8), 3.9, solid=True)
    b("spine", red, (12, 69, 5), (117, 15, 10), 4.9, solid=True)
    b("fixed_grip", ink, (75, 69, 8.5), (76, 16, 16), 7, solid=True)
    for i in range(6):
        b(f"groove_{i}", RUBBER, (50 + 10 * i, 69, 8.5), (5, 16.8, 16.8), 2.4)
    b("label", red, (-2, -37, 4), (37, 3, 8), 1.4)
    for j, x in enumerate((-51, 51)):
        b(f"collar_{j}", ink, (x, -24, 9), (18, 18, 5), 2.4, axis="z")
        b(f"anchor_{j}", silver, (x, -24, 20), (10, 10, 25), 2.4, axis="z", solid=True)
        for i, z in enumerate([19, 31]):
            b(f"rim_{j}_{i}", NICKEL, (x, -24, z), (14, 14, 3), 1.45, axis="z")
        b(f"rivet_{j}", ink, (x, -24, 33), (6, 6, 3), 1.45, axis="z")
    # The pointer is the continuation of the moving handle on the other side of the pin.
    b("rack", ink, (-78, 13, 4), (88, 33, 8), 3.9, solid=True)
    b("scale", white, (-102, 13, 8), (37, 32, 2), 0.9)
    for j in range(6):
        a = j * 0.042
        b(
            f"tick_{j}",
            ink,
            (-40 - 75 * cos(a), 20 - 75 * sin(a), 9.35),
            (9 if j % 5 == 0 else 6, 0.9, 0.85),
            0.29,
        )
    b("beam", silver, (7, 20, 14), (111, 12, 7), 3.4, link="squeeze", grams=43)
    b("finger", red, (73, 20, 15), (70, 15, 10), 4.9, link="squeeze", grams=45)
    b("handle", ink, (76, 20, 16), (72, 16, 12), 5.9, link="squeeze", grams=27)
    for i in range(6):
        b(f"rib_{i}", RUBBER, (51 + 10 * i, 20, 16), (4, 17, 13), 1.9, link="squeeze")
    b("pointer", red, (-74, 20, 13), (78, 4, 3), 1.4, link="squeeze", grams=5)
    b("tip", ink, (-112, 20, 14), (5, 1.3, 2.5), 0.6, link="squeeze")
    b("link", silver, (0, 1, 14), (20, 53, 7), 3.4, link="squeeze", grams=30)
    b("roller", BRASS, (0, -17, 24), (12, 12, 15), 2, axis="z", link="squeeze", grams=12)
    b("plug", ink, (0, -17, 31), (7, 7, 3), 1.45, axis="z", link="squeeze")
    b("hub", red, (-40, 20, 16), (27, 27, 13), 4, axis="z", link="squeeze", grams=37)
    b("pin", NICKEL, (-40, 20, 15), (11, 11, 21), 3, axis="z")
    b("washer", BLACK, (-40, 20, 24), (19, 19, 2), 0.94, axis="z")
    b("bolt", BRASS, (-40, 20, 26), (13, 13, 5), 2.4, axis="z")
    b("slot", ink, (-40, 20, 28.5), (7, 1.2, 0.75), 0.36)
    return Asset(
        "spica_spoke_gauge",
        d.parts,
        [
            Joint(
                "squeeze",
                (0, 0, 1),
                0.21,
                (0.09, 0.014, 0.016),
                (-0.04, 0.02, 0.014),
                damping=0.022,
                resistance=0.001,
                spring=Spring(1.8),
            )
        ],
        sites=[Site("compress", "handle", ("squeeze", "release"), (0, -1, 0))],
        markings=[Marking("brand", "label", "SPICA", style="key")],
    )


design = Original(
    "spica_spoke_gauge",
    build,
    "workshop_tools",
    "workshop",
    ("squeeze", "release", "measure"),
    ("steel", "brass", "rubber"),
    ("hinge",),
    "Spica spoke gauge. Squeeze to clear the fixed supports and release to return the center probe. The long pointer and roller move on one spring-loaded arm. Studio shows the signed offset from the support line and can hold the reading. No spoke, bending or tension calibration.",
    mapped=True,
    coated_parts=("anvil", "rack", "handle"),
)
