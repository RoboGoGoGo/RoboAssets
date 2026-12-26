"""Tundra boot dryer, two telescoping tubes with vented toe shelves."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    ice = Finish((174, 192, 199), 0.29, 0.22)
    persimmon = Finish((211, 75, 28), 0.29)
    charcoal = Finish((43, 55, 66), 0.35)
    b("tray", charcoal, (0, 0, 21), (374, 266, 23), 11, solid=True)
    for i, x in enumerate((-145, 145)):
        b(f"skid_{i}", RUBBER, (x, 0, 5), (36, 227, 10), 4.8, solid=True)
    b("bed", ice, (0, 0, 31), (360, 249, 11), 5.2, solid=True)
    b("manifold", charcoal, (0, 25, 54), (309, 133, 39), 17.4, solid=True)
    b("filter", BLACK, (0, 34, 74), (64, 85, 5), 2.48)
    for i in range(8):
        b(f"vane_{i}", NICKEL, (0, 7 + 8 * i, 77), (57, 3.6, 4), 1.75)
    for j, sign in enumerate((-1, 1)):
        for k in range(8):
            b(f"rib_{j}_{k}", ice, (sign * 160, -78 + 22 * k, 39), (24, 9, 7), 3.4)
    joints = []
    sites = []
    marks = [Marking("zones", "display", "---", "top", (0.93, 0.79), style="display")]
    for name, x, key, label in (("left", -91, "west", "L"), ("right", 91, "east", "R")):
        y = 32
        b(name + "_adapter", persimmon, (x, y, 78), (52, 17), 6, solid=True)
        d.turn(
            name + "_sleeve",
            ice,
            x,
            y,
            [
                (46, 84),
                (45, 95),
                (39, 106),
                (37, 112),
                (37, 242),
                (34, 245),
                (28, 245),
                (28, 84),
                (46, 84),
            ],
        )
        for i, (a, c) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
            d.parts.append(
                Part(
                    f"{name}_wall_{i}",
                    metres((x + a * 32, y + c * 32, 166)),
                    metres((9, 38, 155) if a else (38, 9, 155)),
                    ice,
                    visible=False,
                )
            )
        d.turn(
            name + "_band",
            charcoal,
            x,
            y,
            [(37, 221), (41, 224), (41, 245), (38, 251), (27, 251), (27, 221), (37, 221)],
        )
        for k in range(3):
            d.turn(
                f"{name}_bead_{k}",
                persimmon,
                x,
                y,
                [
                    (40, 226 + k * 6),
                    (41.6, 226 + k * 6),
                    (41.6, 229 + k * 6),
                    (40, 229 + k * 6),
                    (40, 226 + k * 6),
                ],
            )
        b(name + "_tube", NICKEL, (x, y, 195), (25, 179), 3, link=name, grams=175)
        b(name + "_collar", persimmon, (x, y, 270), (31, 20), 6, link=name, grams=32)
        b(name + "_base", charcoal, (x, 0, 290), (72, 148, 29), 13.9, link=name, grams=92)
        for i, sign in enumerate((-1, 1)):
            b(
                f"{name}_rail_{i}",
                charcoal,
                (x + sign * 31, 0, 305),
                (9, 136, 24),
                4,
                link=name,
                grams=18,
            )
        b(name + "_well", BLACK, (x, 0, 304), (61, 132, 4), 1.95, link=name)
        for k in range(11):
            b(
                f"{name}_louver_{k}",
                ice,
                (x, 12 * (k - 5), 313),
                (67, 6, 18),
                2.98,
                link=name,
                grams=6,
            )
        b(name + "_toe", persimmon, (x, -73, 304), (72, 23, 39), 10.9, link=name, grams=39)
        b(name + "_heel", charcoal, (x, 67, 306), (68, 24, 29), 10.6, link=name, grams=27)
        marks.append(
            Marking(name + "_end", name + "_toe", label, "front", (0.51, 0.64), style="key")
        )
        joints.append(
            Joint(name, (0, 0, 1), 0.116, metres((x, -80, 314)), damping=4.8, resistance=6.2)
        )
        sites.append(Site(name + "_adjust", name + "_toe", ("raise", "lower"), (0, -1, 0)))
        b(key + "_cap", persimmon, (x * 1.38, -82, 56.5), (51, 39, 27), 11, link=key, grams=37)
        marks.append(Marking(key + "_mark", key + "_cap", label, "top", (0.64, 0.69), style="key"))
        joints.append(
            Joint(
                key,
                (0, 0, -1),
                0.006,
                metres((x * 1.38, -82, 70)),
                damping=1.67,
                resistance=0.15,
                spring=Spring(550, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",)))
    b("fascia", charcoal, (0, -83, 39), (331, 66, 11), 5)
    b("display", BLACK, (0, -83, 45), (144, 46, 7), 3.47)
    return Asset("tundra_boot_dryer", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "tundra_boot_dryer",
    build,
    family="electronics",
    environment="home",
    interactions=("raise", "lower", "press", "dry"),
    materials=("steel", "polymer", "rubber"),
    mechanisms=("slide",),
    mapped=True,
    fine_turning=True,
    coated_parts=("bed", "left_sleeve", "right_sleeve"),
    notes="Tundra twin boot dryer. Set tube heights separately. Tap L or R to run a 30 minute cycle on either side or cancel that side. Moving a raised or lowered tube interrupts its cycle in Studio. No footwear, airflow, moisture or heat simulation. Fixed intake grille.",
)
