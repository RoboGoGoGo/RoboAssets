"""Haze. Condensate drawer and oscillating outlet on a laundry dehumidifier."""

from math import pi

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    ivory = Finish((207, 207, 195), 0.31)
    pebble = Finish((134, 147, 147), 0.4, 0.27)
    green = Finish((68, 102, 98), 0.28)
    amber = Finish((213, 135, 56), 0.29)
    fog = Finish((93, 122, 136), 0.26, 0.11)
    b("plinth", BLACK, (0, 0, 25), (304, 235, 34), 14, solid=True)
    for i, s in enumerate((-1, 1)):
        b(f"foot_{i}", RUBBER, (s * 112, 0, 6), (39, 204, 12), 5.9, solid=True)
        b(f"jamb_{i}", ivory, (s * 153, 0, 136), (38, 252, 209), 18, solid=True)
        b(f"strip_{i}", pebble, (s * 134, -3, 92), (4, 214, 12), 1.93, solid=True)
    b("bulkhead", pebble, (0, 95, 139), (285, 65, 195), 20, solid=True)
    b("well", green, (0, -21, 47), (261, 177, 9), 4.45, solid=True)
    b("bottom", fog, (0, -34, 60), (248, 175, 15), 7, link="tank", grams=431)
    b("back", fog, (0, 47, 133), (246, 12, 143), 5.92, link="tank", grams=155)
    for i, x in enumerate((-119, 119)):
        b(f"side_{i}", fog, (x, -35, 136), (11, 165, 145), 5.42, link="tank", grams=96)
        for j in range(4):
            b(f"bead_{i}_{j}", fog, (x * 1.043, -83 + 31 * j, 133), (4, 9, 125), 1.94, link="tank")
    b("bucket", fog, (0, -119, 137), (256, 27, 169), 12, link="tank", grams=212)
    b("panel", green, (0, -129, 139), (244, 14, 166), 6.9, link="tank")
    b("handle", pebble, (0, -145, 180), (129, 24, 22), 10, link="tank", grams=49)
    b("window", BLACK, (0, -136, 111), (24, 7, 84), 3.43, link="tank")
    b("line", fog, (0, -139, 111), (14, 5, 73), 2.44, link="tank")
    for j in range(5):
        b(f"mark_{j}", ivory, (13, -140, 79 + j * 16), (14, 3, 2), 0.9, link="tank")
    b("shell", ivory, (0, 0, 374), (345, 258, 291), 42, solid=True)
    b("belt", pebble, (0, 1, 233), (312, 229, 11), 5.4, solid=True)
    b("trim", pebble, (0, -124, 391), (166, 19, 166), 8, axis="y")
    b("dial", BLACK, (0, -133, 391), (153, 14, 153), 6, axis="y")
    b("brand", BLACK, (0, -140, 437), (80, 3, 20), 1.45)
    b("screen", BLACK, (0, -140, 394), (122, 4, 47), 1.97)
    b("pilot", amber, (0, -140, 351), (53, 6, 10), 2.91)
    b("vent", BLACK, (0, 126, 366), (274, 13, 221), 6)
    for j in range(19):
        b(f"louver_{j}", pebble, (0, 131, 268 + 11 * j), (273, 11, 6), 2.93)
    for j, x in enumerate((-162, 162)):
        for k in range(8):
            b(f"inlet_{j}_{k}", green, (x * 1.06, 0, 278 + 10 * k), (3, 132, 5), 1.44)
    b("duct", BLACK, (0, 19, 518), (291, 148, 12), 5.95, solid=True)
    for j in range(15):
        b(f"fin_{j}", green, (-126 + 18 * j, 19, 525), (8, 117, 7), 3.45, solid=True)
    b("vane", green, (0, 14, 541), (264, 127, 16), 7.93, link="flap", grams=287)
    b("rim", pebble, (0, -47, 541), (253, 7, 12), 3.46, link="flap")
    b("shaft", NICKEL, (0, 70, 541), (293, 14, 14), 4, axis="x", link="flap")
    for j, x in enumerate((-145, 145)):
        b(f"pillow_{j}", pebble, (x, 70, 526), (23, 53, 61), 11, solid=True)
        b(f"hub_{j}", BLACK, (x, 70, 541), (27, 31, 31), 5, axis="x")
    marks = [
        Marking("name", "brand", "HAZE", style="key"),
        Marking("reading", "screen", "72%", style="display"),
    ]
    joints = [
        Joint("tank", (0, -1, 0), 0.137, (0, -0.154, 0.18), damping=4.2, resistance=5.3),
        Joint(
            "flap",
            (-1, 0, 0),
            pi / 3,
            (0, -0.042, 0.541),
            (0, 0.070, 0.541),
            damping=0.019,
            resistance=0.23,
        ),
    ]
    sites = [Site("pull", "handle", ("slide",)), Site("raise", "vane", ("turn",))]
    for key, x, tint, title in (("power", -53, green, "DRY"), ("setpoint", 53, pebble, "SET")):
        b(key + "_seat", BLACK, (x, -130, 280), (89, 13, 42), 6.37)
        b(key + "_key", tint, (x, -143, 280), (79, 17, 35), 8.2, link=key, grams=35)
        marks.append(
            Marking(key + "_text", key + "_key", title, "front", (0.81, 0.61), style="key")
        )
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.005,
                metres((x, -150, 280)),
                spring=Spring(608, rest=-0.001),
                damping=1.2,
                resistance=0.3,
            )
        )
        sites.append(Site(key, key + "_key", ("press",), (0, -1, 0)))
    return Asset("haze_dehumidifier", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "haze_dehumidifier",
    build,
    family="electronics",
    environment="laundry",
    interactions=("dry", "stop", "slide", "empty", "tilt", "press", "turn"),
    materials=("polymer", "steel", "rubber"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    coated_parts=("shell", "bucket", "vane"),
    notes="Haze dehumidifier. Choose a target, run the oscillating outlet and pull out the drawer to empty a full reservoir. Studio uses an illustrative humidity and tank model. The native links are independent. Static vent fins and sight marks. No fan internals, airflow or liquid rendering.",
)
