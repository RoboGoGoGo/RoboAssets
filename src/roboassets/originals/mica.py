"""Mica. Small ultrasonic cleaning bath with a captive lift-out wire basket."""

from math import radians

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from ..refrigerators import GLASS
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    violet = Finish((76, 62, 92), 0.31, 0.3)
    chalk = Finish((238, 229, 224), 0.26)
    jade = Finish((46, 149, 129), 0.21)
    satin = Finish((142, 152, 155), 0.29, 0.75, "brushed")
    for i, x in enumerate((-89, 89)):
        b(f"skid_{i}", RUBBER, (x, 0, 4), (20, 115, 8), 3.9, solid=True)
    b("plinth", violet, (0, 0, 22), (229, 148, 32), 12, solid=True)
    b("bottom", NICKEL, (0, 0, 39), (213, 130, 6), 2.8, solid=True)
    for i, s in enumerate((-1, 1)):
        b(f"shell_{i}", chalk, (109 * s, 0, 67), (18, 149, 74), 8, solid=True)
        b(f"rim_{i}", violet, (109 * s, 0, 104), (18, 149, 5), 2)
        b(f"wall_{i}", NICKEL, (100 * s, 0, 71), (3, 111, 67), 1.4, solid=True)
        b(f"end_{i}", chalk, (0, 65 * s, 67), (204, 19, 74), 6, solid=True)
        b(f"ledge_{i}", violet, (0, 65 * s, 104), (204, 19, 5), 2)
        b(f"liner_{i}", NICKEL, (0, 55 * s, 71), (199, 3, 67), 1.4, solid=True)
        b(f"hinge_{i}", satin, (s * 80, 74, 111), (37, 15, 15), 2, axis="x", solid=True)
    # Capped lift arms ride between the steel liners.
    for i, s in enumerate((-1, 1)):
        b(f"end_rail_{i}", satin, (s * 90, 0, 64), (6, 93, 38), 2, link="basket", grams=24)
        b(f"cross_{i}", satin, (0, s * 45, 64), (177, 4, 38), 1.95, link="basket", grams=28)
        b(f"ear_{i}", violet, (s * 91, 0, 87), (9, 44, 25), 4, link="basket", grams=13)
        b(f"grip_{i}", jade, (s * 87, 0, 99), (15, 53, 9), 4, link="basket", grams=11)
    for i in range(25):
        b(f"wire_{i}", NICKEL, (-84 + i * 7, 0, 48), (3, 90, 3), axis="y", link="basket", grams=2.6)
    for i in range(5):
        b(
            f"stay_{i}",
            NICKEL,
            (0, -32 + 16 * i, 45.5),
            (180, 3, 3),
            axis="x",
            link="basket",
            grams=4,
        )
    b("window", GLASS, (0, 0, 115), (203, 109, 6), 2.9, link="lid", grams=160)
    for i, s in enumerate((-1, 1)):
        b(f"side_{i}", violet, (107 * s, 0, 115), (18, 138, 14), 5, link="lid", grams=34)
        b(f"frame_{i}", violet, (0, 61 * s, 115), (201, 18, 14), 5, link="lid", grams=41)
    b("pull", satin, (0, -76, 117), (86, 22, 10), 4.9, link="lid", grams=54)
    b("panel", violet, (0, -75, 66), (172, 10, 54), 4.9, solid=True)
    b("display", BLACK, (0, -81, 69), (77, 3, 28), 1.46)
    b("pulse", jade, (0, -81, 48), (54, 3, 5), 1.42)
    b("label", violet, (0, -74, 23), (81, 3, 15), 1.48)
    marks = [
        Marking("seconds", "display", "90 SEC", style="display"),
        Marking("brand", "label", "MICA", style="badge"),
    ]
    joints = [
        Joint(
            "lid",
            (-1, 0, 0),
            radians(104),
            (0, -0.076, 0.122),
            (0, 0.074, 0.111),
            damping=0.08,
            resistance=0.34,
        ),
        Joint("basket", (0, 0, 1), 0.051, (0.087, 0, 0.1035), damping=2, resistance=3.3),
    ]
    sites = [
        Site("open", "pull", ("open", "close"), (0, -1, 0)),
        Site("lift", "grip_1", ("raise", "lower"), (0, 0, 1)),
    ]
    for key, x, shade, label in (("time", -61, chalk, "TIME"), ("start", 61, jade, "RUN")):
        b(key + "_bezel", NICKEL, (x, -80, 66), (35, 6, 35), 2.8, axis="y")
        b(key + "_cap", shade, (x, -85, 66), (29, 10, 29), 4, axis="y", link=key, grams=10)
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.004,
                metres((x, -90, 66)),
                damping=0.7,
                resistance=0.09,
                spring=Spring(530, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
        marks.append(
            Marking(key + "_legend", key + "_cap", label, "front", (0.78, 0.44), style="key")
        )
    return Asset("mica_jewelry_cleaner", d.parts, joints, markings=marks, sites=sites)


design = Original(
    "mica_jewelry_cleaner",
    build,
    family="electronics",
    environment="home",
    interactions=("open", "close", "raise", "lower", "press", "stop"),
    materials=("steel", "glass", "polymer"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    coated_parts=("plinth", "panel", "shell_0", "shell_1", "end_0", "end_1"),
    notes="Mica jewelry cleaner. Open the lid fully to raise the captive basket, lower it and close the lid to run a timed cycle. Opening cancels the cycle in Studio. Native joints are independent. No ultrasonic field or liquid simulation.",
)
