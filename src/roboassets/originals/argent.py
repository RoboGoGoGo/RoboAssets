"""Argent. Fixed-column photographic enlarger with sliding negative stage."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    mist = Finish((199, 202, 189), 0.33, 0.25)
    green = Finish((41, 82, 79), 0.29, 0.15)
    orange = Finish((221, 105, 48), 0.33)
    birch = Finish((193, 152, 109), 0.4, 0, "oak_cross")
    satin = Finish((117, 129, 128), 0.36, 0.71, "brushed")
    cream = Finish((227, 220, 201), 0.59)
    for i, x in enumerate((-168, 168)):
        b(f"foot_{i}", RUBBER, (x, 0, 7), (42, 369, 14), 6, solid=True)
    b("base", birch, (0, 0, 31), (418, 456, 34), 8, solid=True)
    b("platen", green, (0, -24, 51), (307, 252, 6), 2.9, solid=True)
    b("field", cream, (0, -24, 54), (273, 216, 2), 0.9)
    for i, s in enumerate((-1, 1)):
        b(f"edge_{i}", BLACK, (s * 141, -24, 55), (7, 226, 6), 2)
        b(f"strip_{i}", BLACK, (0, -24 + s * 112, 55), (289, 6, 6), 2)
    b("footing", green, (0, 165, 71), (158, 103, 46), 11, solid=True)
    b("standard", satin, (0, 170, 323), (76, 68, 507), 9, solid=True)
    b("cap", BLACK, (0, 170, 578), (80, 72, 17), 7)
    for i, x in enumerate((-28, 28)):
        b(f"ridge_{i}", BLACK, (x, 136, 294), (8, 7, 417), 3)
    b("clamp", green, (0, 151, 513), (112, 121, 91), 11, solid=True)
    b("bridge", green, (0, 89, 521), (102, 123, 65), 15, solid=True)
    b("housing", mist, (0, -24, 530), (185, 169, 135), 31, solid=True)
    b("bezel", green, (0, -101, 538), (128, 21, 55), 10)
    b("brand", green, (0, -113, 539), (112, 7, 38), 3)
    d.turn(
        "dome",
        green,
        0,
        -24,
        [
            (0, 589),
            (78, 589),
            (80, 600),
            (78, 613),
            (70, 631),
            (54, 649),
            (30, 658),
            (21, 660),
            (0, 660),
        ],
    )
    for i in range(4):
        b(f"vent_{i}", BLACK, (0, -24, 663 + i * 7), (78, 78, 5), 2.4, axis="z")
    b("stem", BLACK, (0, -24, 667), (42, 42, 26), 6, axis="z")
    b("lid", green, (0, -24, 689), (81, 81, 11), 5, axis="z")
    # Separate the gate from the objective, leaving the front and left edges open.
    b("gate", BLACK, (0, -24, 458), (191, 163, 18), 6, solid=True)
    b("table", BLACK, (0, -24, 425), (191, 163, 18), 6, solid=True)
    for i, y in enumerate((-90, 42)):
        b(f"guide_{i}", satin, (0, y, 441.5), (188, 21, 15), 4, solid=True)
    b("carrier", satin, (0, -24, 441), (207, 105, 12), 4, link="film", grams=170)
    b("stop", orange, (-109, -24, 441), (15, 116, 19), 6, link="film", grams=20)
    b("handle", BLACK, (-126, -24, 441), (41, 84, 15), 7, link="film", grams=54)
    b("negative", BLACK, (0, -24, 447), (62, 45, 2), 0.9, link="film")
    b("frame", Finish((121, 74, 48), 0.19), (0, -24, 448), (36, 24, 1), 0.48, link="film")
    for i in range(9):
        for j, y in enumerate((-40, -8)):
            b(f"hole_{i}_{j}", mist, (-20 + 5 * i, y, 448), (3, 3, 1), 0.47, link="film")
    d.turn(
        "sleeve",
        green,
        0,
        -24,
        [(49, 368), (55, 368), (55, 396), (69, 407), (70, 417), (48, 417), (48, 371), (49, 368)],
    )
    b("tube", satin, (0, -24, 372), (86, 86, 61), 5, axis="z", link="focus")
    d.round_contact("focus", satin, (0, -24, 372), 43, 61, 2, 210)
    b("knurl", BLACK, (0, -24, 341), (113, 113, 24), 7, axis="z", link="focus", grams=91)
    for i in range(3):
        b(f"band_{i}", green, (0, -24, 336 + i * 5), (116, 116, 2.5), 1.2, axis="z", link="focus")
    b("barrel", satin, (0, -24, 321), (78, 78, 25), 3, axis="z", link="focus")
    b(
        "lens",
        Finish((44, 107, 131), 0.13, 0.51),
        (0, -24, 307),
        (56, 56, 11),
        5,
        axis="z",
        link="focus",
    )
    b("index", orange, (0, -80, 341), (9, 8, 25), 3, link="focus", grams=3)
    b("console", green, (0, -193, 66), (266, 65, 43), 12, solid=True)
    b("screen", BLACK, (-65, -225, 66), (94, 8, 29), 3)
    b("lamp", orange, (0, -227, 66), (13, 9, 22), 4)
    marks = [
        Marking("model", "brand", "ARGENT", style="key"),
        Marking("delay", "screen", "5 SEC", style="display"),
    ]
    joints = [
        Joint("film", (-1, 0, 0), 0.141, (-0.14, -0.024, 0.441), damping=2, resistance=2),
        Joint("focus", (0, 0, -1), 0.024, (0, -0.081, 0.341), damping=3, resistance=5.6),
    ]
    sites = [Site("inspect", "handle", ("pull",)), Site("focus", "knurl", ("slide",))]
    for k, x, title, tone in [("timer", 42, "SEC", mist), ("light", 95, "GO", orange)]:
        b(k + "_key", tone, (x, -230, 66), (42, 16, 24), 7, link=k, grams=22)
        marks.append(Marking(k + "_label", k + "_key", title, size=(0.73, 0.57), style="key"))
        joints.append(
            Joint(
                k,
                (0, 1, 0),
                0.004,
                metres((x, -237, 66)),
                spring=Spring(560, rest=-0.002),
                resistance=0.4,
                damping=1,
            )
        )
        sites.append(Site(k, k + "_key", ("press",), (0, -1, 0)))
    return Asset("argent_photo_enlarger", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "argent_photo_enlarger",
    build,
    "electronics",
    "studio",
    ("focus", "expose", "slide", "stop", "press", "pull"),
    ("steel", "polymer", "wood", "glass"),
    ("slide",),
    "Argent photo enlarger. Pull out the negative carrier, seat it, focus the sliding objective and set a timed exposure. The Studio timer stops when the carrier or lens moves. Fixed column, film sample and paper field. No optical projection or chemical development.",
    mapped=True,
    fine_turning=True,
    coated_parts=("housing", "bridge", "console"),
)
