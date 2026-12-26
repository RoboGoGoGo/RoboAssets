"""Mako. Paired aquarium cleaning blocks and a clear test pane."""

from ..model import Asset, Finish, Joint, Marking, Site
from ..refrigerators import GLASS
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original


def build():
    d = Drawing()
    b = d.block
    carbon = Finish((48, 59, 64), 0.41)
    surf = Finish((107, 177, 183), 0.23, 0.22)
    orange = Finish((221, 97, 48), 0.31)
    pale = Finish((229, 219, 202), 0.38)
    felt = Finish((111, 114, 110), 0.91)
    b("pane", GLASS, (0, 0, 99), (336, 8, 181), 3.95, solid=True)
    b("rim", surf, (0, 0, 188), (334, 8.4, 3), 1.45)
    b("sole", carbon, (0, 0, 20), (347, 26, 23), 11, solid=True)
    b("scale", pale, (0, -13, 20), (259, 3, 14), 1.45)
    for j in range(21):
        h = 10 if j % 5 == 0 else 5
        b(f"mark_{j}", carbon, (-100 + j * 10, -14.65, 26 - h / 2), (1, 0.4, h), 0.18)
    for i, x in enumerate((-164, 164)):
        b(f"leg_{i}", RUBBER, (x, 0, 5), (49, 121, 10), 4.9, solid=True)
        b(f"brace_{i}", carbon, (x, 0, 17), (44, 113, 19), 9, solid=True)
        b(f"pillar_{i}", carbon, (x, 0, 43), (27, 42, 56), 13, solid=True)
        b(f"edge_{i}", surf, (x * 1.021, 0, 121), (4, 8.5, 135), 1.94, solid=True)
        b(f"knob_{i}", NICKEL, (x, -21, 46), (17, 10, 17), 4, axis="y")
        b(f"keyway_{i}", BLACK, (x, -26, 46), (8, 1, 1.7), 0.45)
    # Outer handle and inner scraper each start at the left alignment mark.
    b("glide", felt, (-100, -6.2, 105), (80, 4, 102), 1.93, link="outer", grams=23)
    b("shell", orange, (-100, -17, 105), (83, 22, 106), 10, link="outer", grams=197)
    for i, z in enumerate((75, 135)):
        b(f"lug_{i}", carbon, (-100, -33, z), (35, 29, 28), 13, link="outer", grams=21)
    b("grip", carbon, (-100, -47, 105), (38, 23, 85), 11, link="outer", grams=72)
    b("face", orange, (-100, -58, 105), (29, 4, 17), 1.95, link="outer")
    for i in range(3):
        for j, s in enumerate((-1, 1)):
            b(
                f"rib_{i}_{j}",
                RUBBER,
                (-100, -58, 105 + s * (17 + 7 * i)),
                (24, 3, 3),
                1.4,
                link="outer",
            )
    b("cursor", orange, (-100, -17, 46), (9, 8, 27), 3.8, link="outer", grams=5)
    b("pad", felt, (-100, 6.2, 105), (69, 4, 96), 1.97, link="inner", grams=27)
    b("keeper", surf, (-100, 18, 105), (82, 23, 109), 11, link="inner", grams=197)
    b("back", carbon, (-100, 29, 105), (59, 9, 95), 4.4, link="inner")
    for i in range(6):
        b(f"channel_{i}", surf, (-100, 34, 75 + 12 * i), (41, 5, 6), 2.4, link="inner")
    for i, x in enumerate((-140, -60)):
        b(f"shoe_{i}", carbon, (x, 11, 105), (7, 11, 94), 3.4, link="inner", grams=19)
        b(f"blade_{i}", NICKEL, (x, 6, 105), (3, 3.6, 91), 1.45, link="inner", grams=9)
    return Asset(
        "mako_magnetic_scraper",
        d.parts,
        [
            Joint("outer", (1, 0, 0), 0.2, (-0.100, -0.058, 0.106), damping=2.5, resistance=2.2),
            Joint("inner", (1, 0, 0), 0.2, (-0.1, 0.026, 0.109), damping=2.1, resistance=2.9),
        ],
        markings=[Marking("brand", "face", "MAKO", style="key")],
        sites=[Site("hold", "grip", ("slide",)), Site("wipe", "keeper", ("slide",))],
    )


design = Original(
    "mako_magnetic_scraper",
    build,
    "cleaning",
    "home",
    ("align", "couple", "slide", "separate"),
    ("glass", "polymer", "steel", "rubber"),
    ("slide",),
    "Mako magnetic aquarium scraper. Couple and sweep the two pads along a clear test pane. Uncouple to reposition one side. Studio simulates magnetic tracking only when aligned. Independent native slides. Fixed pane and scale. No magnetic field, water, surface wear or algae.",
    mapped=True,
    coated_parts=("grip", "shell", "keeper", "sole"),
)
