"""Sorbet. Gelato freezer with a bottom-driven dasher beside the condenser."""

from math import pi

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    mint = Finish((133, 190, 179), 0.28, 0.16)
    cream = Finish((246, 229, 204), 0.29)
    slate = Finish((48, 70, 82), 0.33)
    coral = Finish((228, 106, 80), 0.39)
    alloy = Finish((179, 192, 194), 0.33, 0.76, "brushed")
    for i, x in enumerate((-119, 119)):
        b(f"foot_{i}", RUBBER, (x, 0, 7), (31, 161, 14), 6.8, solid=True)
    b("plinth", slate, (0, 0, 25), (338, 210, 32), 15, solid=True)
    b("drive", mint, (0, 0, 55), (346, 218, 52), 24, solid=True)
    b("tower", mint, (-107, 0, 129), (133, 219, 188), 30, solid=True)
    b("stripe", slate, (-107, 0, 216), (128, 201, 15), 7, solid=True)
    b("crown", cream, (-107, 0, 225), (132, 213, 21), 10, solid=True)
    b("intake", slate, (-170, 0, 140), (12, 166, 117), 5)
    for i in range(16):
        b(f"fin_{i}", mint, (-176, -73 + 9.7 * i, 140), (9, 4, 113), 1.92)
    b("vent", slate, (-107, 106, 142), (92, 14, 112), 6)
    for i in range(9):
        b(f"louver_{i}", mint, (-107, 113, 99 + i * 11), (87, 10, 5), 2.4)
    b("fascia", slate, (-108, -108, 141), (101, 16, 139), 7.9)
    b("brassard", slate, (-108, -116, 193), (77, 4, 15), 1.9)
    b("screen", BLACK, (-108, -116, 162), (79, 7, 33), 3)
    b("indicator", coral, (-108, -117, 136), (61, 5, 5), 2.3)
    # Spun stainless well with an insulating gap behind its rolled lip.
    d.turn(
        "jacket",
        mint,
        67,
        0,
        [
            (0, 68),
            (94, 68),
            (101, 74),
            (103, 96),
            (103, 111),
            *(
                (radius, height + offset)
                for height in (115, 125, 135, 145, 155, 165, 175)
                for radius, offset in ((103, 0), (104, 1), (105, 3), (104, 5), (103, 6))
            ),
            (103, 199),
            (102, 208),
            (99, 213),
            (90, 213),
            (90, 86),
            (0, 86),
        ],
    )
    d.turn(
        "bowl",
        alloy,
        67,
        0,
        [
            (0, 85),
            (93, 85),
            (94, 201),
            (101, 210),
            (102, 216),
            (100, 219),
            (92, 219),
            (88, 215),
            (88, 108),
            (87, 101),
            (81, 95),
            (75, 94),
            (0, 94),
        ],
    )
    d.turn("drive_hub", slate, 67, 0, [(0, 93), (26, 93), (25, 97), (20, 100), (0, 100)])
    d.parts.append(Part("floor", metres((67, 0, 86)), metres((89, 16)), mint, visible=False))
    for i, s in enumerate((-1, 1)):
        for j, (u, v, w) in enumerate(((0, 95, 56), (-44, 89, 30), (44, 89, 30))):
            for a, (x, y, dx, dy) in enumerate(((u, v * s, w, 13), (v * s, u, 13, w))):
                d.parts.append(
                    Part(
                        f"wall_{i}_{j}_{a}",
                        metres((67 + x, y, 152)),
                        metres((dx, dy, 126)),
                        mint,
                        visible=False,
                    )
                )
    b("post", NICKEL, (67, 0, 147), (23, 23, 100), 5, axis="z", link="dasher", grams=81)
    b("cap", coral, (67, 0, 194), (30, 30, 18), 6, axis="z", link="dasher", grams=17)
    # Staggered bars and scraper shoes reaching the sides of the bowl.
    for i, s in enumerate((-1, 1)):
        for j, z in enumerate((111 + i * 29, 153 + i * 32)):
            b(f"rib_{i}_{j}", cream, (67 + 40 * s, 0, z), (80, 19, 12), 5, link="dasher", grams=16)
        b(f"scraper_{i}", coral, (67 + 77 * s, 0, 149), (11, 23, 91), 5, link="dasher", grams=24)
        b(f"edge_{i}", cream, (67 + 82 * s, 5 * s, 148), (5, 13, 92), 2.4, link="dasher", grams=6)
    b("stanchion", mint, (67, 111, 145), (79, 38, 147), 15, solid=True)
    b("hinge", NICKEL, (67, 123, 230), (83, 15, 15), 3, axis="x", solid=True)
    for i, x in enumerate((33, 101)):
        b(f"upright_{i}", slate, (x, 122, 213), (15, 25, 51), 7, solid=True)
    b("knuckle", slate, (67, 123, 230), (49, 23, 23), 5, axis="x", link="lid")
    b("bridge", slate, (67, 105, 231), (41, 42, 15), 7, link="lid", grams=25)
    b("seal", slate, (67, 0, 223), (200, 200, 6), 2.95, axis="z", link="lid")
    b("lid", cream, (67, 0, 233), (207, 207, 19), 9, axis="z", link="lid")
    d.round_contact("lid", cream, (67, 0, 232), 103, 20, 2, 286)
    b("boss", alloy, (67, 0, 244), (71, 71, 8), 3, axis="z", link="lid")
    b("neck", slate, (67, 0, 254), (36, 36, 16), 4, axis="z", link="lid", grams=19)
    b("pull", coral, (67, 0, 264), (56, 56, 18), 8, axis="z", link="lid", grams=47)
    b("inset", alloy, (67, 0, 220), (170, 170, 5), 2.3, axis="z", link="lid")
    b("liner", cream, (67, 0, 217.5), (158, 158, 4), 1.98, axis="z", link="lid")
    b("axle_cover", slate, (67, 0, 215), (39, 39, 7), 3, axis="z", link="lid")
    marks = [
        Marking("name", "brassard", "SORBET", style="key"),
        Marking("time", "screen", "SOFT", style="display"),
    ]
    joints = [
        Joint(
            "lid",
            (-1, 0, 0),
            pi * 0.53,
            (0.067, 0, 0.272),
            (0.067, 0.123, 0.23),
            resistance=0.58,
            damping=0.04,
        ),
        Joint(
            "dasher",
            (0, 0, 1),
            2 * pi,
            (0.144, 0, 0.19),
            (0.067, 0, 0.15),
            resistance=0.03,
            damping=0.002,
        ),
    ]
    sites = [Site("lift", "pull", ("open", "close")), Site("whip", "scraper_1", ("turn",))]
    for key, x, title, tint in (("recipe", -130, "SET", cream), ("motor", -86, "GO", coral)):
        b(key + "_pad", tint, (x, -119, 106), (36, 15, 36), 6, link=key, grams=21, axis="y")
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.004,
                metres((x, -126, 106)),
                spring=Spring(550, rest=-0.001),
                damping=1,
                resistance=0.3,
            )
        )
        sites.append(Site(key, key + "_pad", ("press",)))
        marks.append(Marking(key + "_legend", key + "_pad", title, size=(0.68, 0.51), style="key"))
    return Asset("sorbet_gelato_freezer", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "sorbet_gelato_freezer",
    build,
    "electronics",
    "kitchen",
    ("open", "close", "churn", "pause", "chill", "press", "turn"),
    ("polymer", "steel", "rubber"),
    ("hinge", "slide"),
    "Sorbet gelato freezer. Choose a recipe and run the guarded chill and churn sequence. Lift the lid when stopped and hand turn the staggered scrapers. Native contacts approximate the bowl walls and do not implement the Studio interlock. Fixed cooling vents and condenser housing. Illustrative timing without ice, liquid or refrigeration physics.",
    mapped=True,
    coated_parts=("jacket", "tower", "lid"),
)
