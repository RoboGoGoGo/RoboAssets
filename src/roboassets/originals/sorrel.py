"""Sorrel. A bench nursery under a telescoping disc light."""

from math import cos, pi, sin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    fern = Finish((74, 93, 57), 0.34, 0.21)
    sage = Finish((162, 172, 130), 0.48)
    cream = Finish((230, 225, 208), 0.32)
    ochre = Finish((179, 92, 59), 0.7)
    gold = Finish((235, 179, 79), 0.23)
    for i, x in enumerate((-86, 86)):
        b(f"foot_{i}", RUBBER, (x, 0, 3), (28, 198, 6), 2.86, solid=True)
    b("base", fern, (0, 0, 17), (230, 242, 23), 11, solid=True)
    b("skid", sage, (0, -16, 31), (204, 194, 7), 3.4, solid=True)
    for i, x in enumerate((-104, 104)):
        b(f"runner_{i}", NICKEL, (x, -18, 38), (8, 193, 14), 3, solid=True)
    b("saddle", cream, (0, -17, 40), (194, 174, 11), 5, link="tray", grams=193)
    b("bar", fern, (0, -110, 49), (171, 16, 29), 7.5, link="tray", grams=58)
    b("pull", gold, (0, -122, 54), (86, 18, 16), 7.9, link="tray", grams=35)
    for i in range(6):
        x, y = -61 + 61 * (i % 3), -57 + 80 * (i // 3)
        path = [
            (0, 45),
            (19, 45),
            (21, 48),
            (24, 84),
            (26, 84),
            (27, 86),
            (27, 93),
            (26, 94),
            (21, 94),
            (20, 92),
            (17, 51),
            (0, 51),
        ]
        d.parts.append(
            Part.revolved(f"cup_{i}", [metres(q) for q in path], ochre, "tray", xy=metres((x, y)))
        )
        b(f"floor_{i}", ochre, (x, y, 48), (17, 5), 1.4, link="tray", grams=21)
        for k in range(12):
            a = k * pi / 6
            d.parts.append(
                Part(
                    f"pot_{i}_{k}",
                    metres((x + 21 * cos(a), y + 21 * sin(a), 71)),
                    metres((6, 6, 42)),
                    ochre,
                    "tray",
                    0.004,
                    visible=False,
                )
            )
    b("block", fern, (0, 98, 39), (73, 41, 32), 12, solid=True)
    for j, x in enumerate((-20, 20)):
        b(f"upright_{j}", NICKEL, (x, 105, 147), (13, 20, 204), 4, solid=True)
    b("column", fern, (0, 105, 202), (26, 18, 151), 5, link="lift", grams=162)
    b("shoe", BLACK, (0, 118, 159), (25, 10, 51), 4, link="lift", grams=20)
    b("elbow", fern, (0, 55, 270), (33, 128, 21), 9, link="lift", grams=146)
    b("joint", NICKEL, (0, -15, 262), (24, 18), 5, link="lift", grams=71)
    shade = [
        (0, 219),
        (99, 219),
        (104, 222),
        (104, 228),
        (99, 233),
        (78, 238),
        (50, 247),
        (30, 254),
        (18, 256),
        (0, 256),
    ]
    d.parts.append(Part.revolved("hood", [metres(q) for q in shade], cream, "lift", xy=(0, -0.015)))
    d.round_contact("lift", cream, (0, -15, 227), 103, 14, 2, 185)
    b("trim", fern, (0, -15, 218), (102, 6), 2.88, link="lift", grams=56)
    b("diffuser", Finish((243, 230, 194), 0.37), (0, -15, 215), (97, 8), 3.8, link="lift", grams=84)
    b("tab", sage, (0, -116, 229), (135, 27, 39), 12, link="lift", grams=79)
    b("display", BLACK, (0, -130, 229), (48, 4, 22), 1.86, link="lift")
    joints = [
        Joint("lift", (0, 0, 1), 0.093, (0, -0.125, 0.242), damping=5.4, resistance=12),
        Joint("tray", (0, -1, 0), 0.094, (0, -0.13, 0.054), damping=2.1, resistance=1.24),
    ]
    sites = [Site("adjust", "tab", ("lift", "lower")), Site("pull_out", "pull", ("pull", "push"))]
    marks = [Marking("readout", "display", "OFF", style="display")]
    b("strip", BLACK, (0, -122, 17), (188, 8, 21), 2.9)
    b("word", fern, (0, -127, 17), (63, 3, 16), 1.4)
    marks.append(Marking("title", "word", "SORREL", style="key"))
    for name, label, x, mat in (("power", "LIGHT", -62, cream), ("time", "TIME", 62, gold)):
        b(name + "_key", mat, (x, -132, 17), (45, 13, 17), 5, link=name, grams=13)
        marks.append(
            Marking(name + "_mark", name + "_key", label, "front", (0.8, 0.69), style="key")
        )
        joints.append(
            Joint(
                name,
                (0, 1, 0),
                0.003,
                (x / 1000, -0.134, 0.017),
                damping=0.7,
                resistance=0.14,
                spring=Spring(480, rest=-0.001),
            )
        )
        sites.append(Site(name + "_push", name + "_key", ("press",), (0, -1, 0)))
    return Asset("sorrel_nursery_light", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "sorrel_nursery_light",
    build,
    family="electronics",
    environment="horticulture",
    interactions=("lift", "slide", "press", "illuminate", "lower", "pull", "push"),
    materials=("ceramic", "steel", "polymer"),
    mechanisms=("slide",),
    mapped=True,
    fine_turning=True,
    coated_parts=("base", "hood", "tab"),
    notes="Sorrel nursery light. Lift the domed lamp and slide out the captive six-cup tray. Select a 10, 30 or 60 second practice cycle. Light switches the diffuser on or off. Sliding out the tray cuts power. The pots are fixed to the carrier with approximate wall contacts. No cast light, growth, soil or water simulation.",
)
