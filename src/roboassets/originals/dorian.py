"""Dorian. Reflection densitometer with a ten-step neutral reference wheel."""

from math import cos, pi, sin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    butter = Finish((223, 177, 70), 0.33, 0.11)
    cream = Finish((229, 224, 205), 0.29)
    shale = Finish((52, 66, 79), 0.32, 0.25)
    alloy = Finish((146, 153, 153), 0.38, 0.69, "brushed")
    plum = Finish((117, 67, 72), 0.27)
    aqua = Finish((76, 211, 176), 0.21)
    for j, x in enumerate((-98, 78)):
        b(f"pad_{j}", RUBBER, (x, 0, 4), (35, 138, 8), 3.9, solid=True)
    b("base", shale, (-12, 0, 20), (259, 178, 26), 11, solid=True)
    b("shell", butter, (-12, 0, 35), (260, 180, 19), 9, solid=True)
    b("bezel", shale, (-55, 4, 44), (163, 163, 7), 3, axis="z")
    b("axle", NICKEL, (-55, 4, 50), (16, 16, 18), 5, axis="z")
    b("rotor", BLACK, (-55, 4, 55), (155, 155, 13), 4, axis="z", link="index")
    d.round_contact("index", BLACK, (-55, 4, 55), 77, 13, 2, 190)
    b("platter", shale, (-55, 4, 61), (149, 149, 5), 2, axis="z", link="index")
    b("handle", butter, (-55, 4, 70), (55, 55, 21), 6, axis="z", link="index", grams=67)
    b("dial", cream, (-55, 4, 81), (48, 48, 4), 1.9, axis="z", link="index")
    b("pointer", plum, (-38, 4, 83), (13, 5, 2), 0.9, link="index")
    b("cap", shale, (-55, 4, 83), (13, 13, 5), 2, axis="z", link="index")
    for i, gray in enumerate((255, 208, 169, 137, 111, 89, 71, 56, 44, 34)):
        a = -i * pi / 5
        x = -55 + 56 * cos(a)
        y = 4 + 56 * sin(a)
        b(f"mount_{i}", alloy, (x, y, 64), (31, 31, 4), 1.9, axis="z", link="index")
        b(
            f"sample_{i}",
            Finish((gray, gray, gray), 0.63),
            (x, y, 66),
            (27, 27, 3),
            1.4,
            axis="z",
            link="index",
            grams=5,
        )
        b(
            f"notch_{i}",
            cream,
            (-55 + 76 * cos(a), 4 + 76 * sin(a), 55),
            (5, 5, 10),
            2.2,
            axis="z",
            link="index",
        )
    # The sampling carriage runs between the two jaws of the column.
    b("tower", shale, (94, 22, 98), (39, 88, 117), 14, solid=True)
    b("crest", butter, (94, 22, 154), (42, 89, 12), 5)
    b("label", shale, (94, 21, 160), (31, 71, 2), 0.94)
    for j, y in enumerate((-14, 40)):
        b(f"guide_{j}", alloy, (65, y, 102), (34, 18, 109), 5, solid=True)
        b(f"race_{j}", NICKEL, (49, y, 103), (7, 11, 101), 3)
    b("bed", plum, (53, 12, 127), (37, 32, 39), 8, link="head", grams=93)
    b("arm", cream, (25, 10, 131), (73, 29, 26), 9, link="head", grams=134)
    b("optic", cream, (1, 4, 126), (40, 40, 49), 11, axis="z", link="head", grams=105)
    b("grip", plum, (1, 4, 150), (35, 35, 12), 5, axis="z", link="head", grams=19)
    b("barrel", alloy, (1, 4, 102), (27, 27, 16), 4, axis="z", link="head")
    b("seal", RUBBER, (1, 4, 94), (22, 22, 8), 3, axis="z", link="head", grams=6)
    b("glass", BLACK, (1, 4, 89), (14, 14, 3), 1, axis="z", link="head")
    b("panel", shale, (71, -54, 57), (86, 68, 31), 11, solid=True)
    b("screen", BLACK, (71, -41, 73), (65, 24, 4), 1.8)
    b("lamp", aqua, (71, -86, 57), (42, 7, 6), 2.95)
    marks = [
        Marking("name", "label", "D", "top", (0.66, 0.36), style="key"),
        Marking("reading", "screen", "0.00", "top", style="display"),
    ]
    joints = [
        Joint(
            "index",
            (0, 0, 1),
            2 * pi,
            (-0.055, -0.070, 0.055),
            (-0.055, 0.004, 0.055),
            damping=0.013,
            resistance=0.15,
        ),
        Joint("head", (0, 0, -1), 0.0198, (0.001, 0.004, 0.153), damping=5.3, resistance=6),
    ]
    sites = [Site("select", "handle", ("turn",)), Site("lower", "grip", ("press",))]
    for name, title, x, tone in [("zero", "REF", 53, cream), ("read", "D", 89, butter)]:
        b(name + "_key", tone, (x, -69, 75), (31, 19, 12), 5, link=name, grams=9)
        marks.append(
            Marking(name + "_text", name + "_key", title, "top", (0.77, 0.58), style="badge")
        )
        joints.append(
            Joint(
                name,
                (0, 0, -1),
                0.004,
                metres((x, -69, 80)),
                spring=Spring(580, rest=-0.001),
                damping=1,
                resistance=0.2,
            )
        )
        sites.append(Site(name, name + "_key", ("press",), (0, 0, 1)))
    b("tag", shale, (55, -89, 32), (72, 6, 18), 2.9)
    marks.append(Marking("model", "tag", "DORIAN", style="key"))
    return Asset("dorian_densitometer", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "dorian_densitometer",
    build,
    "electronics",
    "studio",
    ("measure", "turn", "compare", "zero", "press"),
    ("steel", "rubber", "polymer"),
    ("hinge", "slide"),
    "Dorian reflection densitometer. Index the neutral step wheel with the head raised. Seat the optic and read the nominal density or set a reference for relative readings. Studio locks the wheel when lowered. Fixed targets at 0.20 density intervals. No optical measurement of the scene.",
    mapped=True,
    coated_parts=("arm", "shell", "panel"),
)
