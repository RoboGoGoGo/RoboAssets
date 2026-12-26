"""Dulce syrup station. A captive graduate selects one of two measured strokes."""

from math import pi

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..refrigerators import GLASS
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    latte = Finish((225, 197, 148), 0.32)
    cacao = Finish((87, 46, 32), 0.27)
    navy = Finish((29, 48, 59), 0.26, 0.26)
    walnut = Finish((130, 73, 38), 0.35, 0, "oak_cross")
    b("feet", RUBBER, (0, -30, 4), (298, 279, 8), 3.9, solid=True)
    b("base", walnut, (0, -30, 21), (313, 296, 28), 12, solid=True)
    b("deck", navy, (0, -30, 36), (304, 287, 8), 3.8, solid=True)
    b("escutcheon", BRASS, (0, -178, 23), (211, 5, 24), 2.2)
    b("display", BLACK, (0, -182, 23), (159, 5, 19), 2.43)
    marks = [Marking("amount", "display", "---", "front", (0.93, 0.84), style="display")]
    joints = []
    sites = []
    for name, x, r, mat, label in (
        ("cocoa", -74, 61, cacao, "COCOA"),
        ("vanilla", 74, 52, latte, "VANILLA"),
    ):
        b(name + "_socket", BRASS, (x, 39, 47), (r + 6, 18), 6, solid=True)
        d.turn(
            name + "_jar",
            mat,
            x,
            39,
            [
                (0, 54),
                (r - 4, 54),
                (r, 61),
                (r, 201),
                (r - 2, 207),
                (r - 7, 213),
                (41, 221),
                (34, 232),
                (33, 248),
                (0, 248),
            ],
        )
        d.parts.append(
            Part(name + "_body", metres((x, 39, 139)), metres((r - 0.5, 166)), mat, visible=False)
        )
        for j, z in enumerate((68, 194)):
            b(f"{name}_band_{j}", BRASS, (x, 39, z), (r + 0.65, 4), 1.75)
        b(name + "_label", navy, (x, 39 - r, 143), (83, 7, 45), 3.38)
        marks.append(
            Marking(name + "_text", name + "_label", label, "front", (0.94, 0.63), style="badge")
        )
        b(name + "_neck", mat, (x, 39, 231), (32, 33), 4, solid=True)
        b(name + "_cap", navy, (x, 39, 249), (39, 25), 6, solid=True)
        b(name + "_trim", BRASS, (x, 39, 258), (39.4, 4), 1.65)
        d.turn(
            name + "_spring",
            NICKEL,
            x,
            39,
            [(19, 261), (19, 276), (12, 279), (10, 279), (10, 261), (19, 261)],
        )
        stroke = 24 if x < 0 else 16
        b(name + "_rod", NICKEL, (x, 39, 294), (9, 52), 2, link=name)
        b(name + "_head", BRASS, (x, 39, 323), (23, 24), 5, link=name, grams=62)
        b(name + "_tube", NICKEL, (x, -27, 320), (16, 137, 16), 3, axis="y", link=name, grams=41)
        b(name + "_elbow", BRASS, (x, -99, 318), (12, 18), 4, link=name, grams=21)
        b(name + "_nozzle", NICKEL, (x, -99, 303), (8, 25), 2, link=name, grams=12)
        b(name + "_port", BLACK, (x, -99, 290.5), (5, 1.5), 0.7, link=name)
        b(name + "_pad", mat, (x, 39, 342), (41, 18), 7.8, link=name, grams=59)
        marks.append(
            Marking(
                name + "_dose",
                name + "_pad",
                "15 ML" if x < 0 else "10 ML",
                "top",
                (0.79, 0.4),
                style="key",
            )
        )
        joints.append(
            Joint(
                name,
                (0, 0, -1),
                stroke / 1000,
                metres((x, 39, 351)),
                damping=3,
                resistance=0.32,
                spring=Spring(580, rest=-0.004),
            )
        )
        sites.append(Site(name + "_press", name + "_pad", ("press", "dose")))
    for i, y in enumerate((-138, -61)):
        b(f"track_{i}", NICKEL, (0, y, 43), (281, 11, 8), 3.88, solid=True)
    b("sled", navy, (-74, -99, 55), (113, 121, 15), 7, link="cup", grams=206)
    b("handle", BRASS, (-74, -162, 60), (73, 19, 23), 8.4, link="cup", grams=83)
    b("rest", RUBBER, (-74, -99, 64), (47, 5), 2.39, link="cup", grams=25)
    path = [(0, 66), (19, 66), (21, 70), (25, 158), (23, 160), (22, 158), (18, 73), (0, 73)]
    d.parts.append(
        Part.revolved("graduate", [metres(q) for q in path], GLASS, "cup", xy=(-0.074, -0.099))
    )
    for i, sign in enumerate((-1, 1)):
        for j in range(2):
            v = sign * 21
            d.parts.append(
                Part(
                    f"cup_wall_{i}_{j}",
                    metres((-74 + v * j, -99 + v * (1 - j), 114)),
                    metres((6, 28, 86) if j else (28, 6, 86)),
                    GLASS,
                    "cup",
                    0.014,
                    visible=False,
                )
            )
    b("bottom", GLASS, (-74, -99, 69), (19, 6), 2.5, link="cup", grams=28)
    for j in range(10):
        # Solve for the fill height in the tapered bore at each 10 ml mark.
        slope = 4 / 85
        r = (18**3 + 3 * slope * (j + 1) * 10000 / pi) ** (1 / 3)
        z = 73 + (r - 18) / slope
        b(
            f"level_{j}",
            navy,
            (-74, -120 - (z - 70) / 22, z),
            (15 if j % 2 else 9, 2, 1.6),
            0.6,
            link="cup",
        )
    joints.append(
        Joint("cup", (1, 0, 0), 0.148, (-0.074, -0.170, 0.060), damping=2.8, resistance=1.5)
    )
    sites.append(Site("align", "handle", ("slide",), (0, -1, 0)))
    return Asset("dulce_syrup_station", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "dulce_syrup_station",
    build,
    family="countertop_machines",
    environment="cafe",
    interactions=("press", "slide", "dose"),
    materials=("steel", "brass", "wood", "glass"),
    mechanisms=("slide",),
    mapped=True,
    fine_turning=True,
    coated_parts=("base", "deck", "sled"),
    notes="Dulce twin syrup station. Slide the captive graduate between the two stops. A full stroke adds 15 ml cocoa or 10 ml vanilla to a 100 ml counter in Studio. Reset device clears the tally. Fixed jars, no liquid or mixing simulation. Native pump springs return independently.",
)
