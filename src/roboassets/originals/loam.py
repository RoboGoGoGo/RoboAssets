"""Loam. Bench riddle on cross rails over a drawer for fines."""

from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original


def build():
    d = Drawing()
    b = d.block
    slate = Finish((52, 68, 77), 0.33, 0.56)
    fir = Finish((167, 110, 63), 0.49, 0, "oak_cross")
    orange = Finish((218, 99, 33), 0.28)
    zinc = Finish((146, 157, 151), 0.41, 0.65, "brushed")
    for j, s in enumerate((-1, 1)):
        x = 203 * s
        b(f"boot_{j}", RUBBER, (x, 0, 5), (34, 294, 10), 4.87, solid=True)
        b(f"beam_{j}", slate, (x, 0, 19), (34, 309, 19), 4, solid=True)
        b(f"ledge_{j}", zinc, (182 * s, 0, 24), (20, 288, 9), 3.6, solid=True)
        for k, y in enumerate((-139, 139)):
            b(f"stile_{j}_{k}", slate, (x, y, 63), (25, 27, 87), 4, solid=True)
            b(f"stop_{j}_{k}", BLACK, (x, y, 115), (21, 30, 33), 6, solid=True)
            b(f"stud_{j}_{k}", NICKEL, (x, y, 132), (5, 3), 1.44)
        b(f"rail_{j}", zinc, (0, s * 139, 94), (408, 21, 15), 3, solid=True)
    b("back", slate, (0, 149, 37), (400, 11, 33), 4, solid=True)
    b("tray", zinc, (0, 0, 31), (374, 264, 5), 2.4, link="pan", grams=462)
    for j, s in enumerate((-1, 1)):
        b(f"end_{j}", zinc, (0, s * 130, 53), (374, 5, 47), 2, link="pan", grams=64)
        b(f"flank_{j}", zinc, (s * 184.5, 0, 53), (5, 257, 47), 2, link="pan", grams=52)
        b(f"knuckle_{j}", slate, (s * 51, -144, 54), (13, 32, 15), 3, link="pan", grams=18)
    b("pull", orange, (0, -160, 54), (124, 15, 15), 4, axis="x", link="pan", grams=46)
    # A 76 mm throw keeps the entire mesh over the seated tray.
    for j, s in enumerate((-1, 1)):
        b(f"skate_{j}", BLACK, (-38, s * 139, 105), (293, 15, 7), 2.9, link="screen", grams=45)
        b(f"rim_{j}", fir, (-38, s * 137, 133), (304, 19, 50), 4.5, link="screen", grams=141)
        b(f"side_{j}", fir, (-38 + s * 142, 0, 133), (19, 257, 50), 4, link="screen", grams=126)
        for k, x in enumerate((-180, 104)):
            b(f"bolt_{j}_{k}", NICKEL, (x, s * 146, 132), (9, 4, 9), 1.8, axis="y", link="screen")
        b(f"stem_{j}", slate, (-38 + s * 42, -162, 134), (12, 38, 14), 3, link="screen", grams=20)
    b("bar", fir, (-38, -182, 134), (110, 23, 23), 7, axis="x", link="screen", grams=58)
    b("grip", RUBBER, (-38, -182, 134), (73, 26, 26), 4, axis="x", link="screen")
    b("label", slate, (44, -147, 136), (83, 2, 20), 0.92, link="screen")
    for i in range(27):
        b(
            f"warp_{i}",
            NICKEL,
            (-168 + 10 * i, 0, 114),
            (1.8, 258, 1.8),
            0.56,
            axis="y",
            link="screen",
            grams=5,
        )
    for i in range(25):
        b(
            f"weft_{i}",
            NICKEL,
            (-38, -120 + 10 * i, 115.8),
            (268, 1.8, 1.8),
            0.56,
            axis="x",
            link="screen",
            grams=5,
        )
    return Asset(
        "loam_soil_sieve",
        d.parts,
        [
            Joint("screen", (1, 0, 0), 0.076, (-0.038, -0.191, 0.134), damping=5, resistance=1.5),
            Joint("pan", (0, -1, 0), 0.184, (0, -0.166, 0.054), damping=4, resistance=1.14),
        ],
        sites=[Site("shake", "grip", ("slide", "sift")), Site("inspect", "pull", ("pull", "push"))],
        markings=[Marking("title", "label", "LOAM / 8", style="key")],
    )


design = Original(
    "loam_soil_sieve",
    build,
    family="plant_propagation",
    environment="greenhouse",
    interactions=("slide", "sift", "pull", "push"),
    materials=("steel", "wood", "rubber"),
    mechanisms=("slide",),
    mapped=True,
    coated_parts=("beam_0", "beam_1"),
    notes="Loam soil sieve. Move the rubber grip back and forth across two rails. Pull the orange handle to inspect the lower pan. Both carriages stay captive. The 52 crossing rods are individually collidable using box envelopes. No particle filtering or soil.",
)
