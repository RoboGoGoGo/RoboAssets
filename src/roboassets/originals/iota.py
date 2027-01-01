"""Iota. Optical component counter with a short captive carrier tape."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    aqua = Finish((47, 122, 122), 0.33, 0.16)
    white = Finish((225, 226, 208), 0.32)
    dark = Finish((36, 48, 58), 0.34, 0.13)
    green = Finish((150, 189, 93), 0.31)
    silver = Finish((175, 180, 191), 0.25, 0.73, "brushed")
    for i, x in enumerate((-91, 91)):
        b(f"foot_{i}", RUBBER, (x, 0, 5), (31, 96, 10), 4, solid=True)
    b("case", dark, (0, 0, 22), (240, 118, 30), 10, solid=True)
    b("platen", silver, (0, -13, 37), (238, 55, 7), 3, solid=True)
    for i, s in enumerate((-1, 1)):
        b(f"fence_{i}", aqua, (0, -13 + 20 * s, 42), (239, 8, 10), 3, solid=True)
        for j, x in enumerate((-107, -62, 63, 107)):
            b(f"bolt_{i}_{j}", NICKEL, (x, -13 + 20 * s, 47), (5, 5, 2), 0.9, axis="z")
    b("housing", aqua, (0, 37, 44), (101, 43, 45), 11, solid=True)
    b("post", aqua, (0, 34, 77), (39, 39, 59), 10, solid=True)
    b("eye", white, (0, 7, 97), (49, 89, 28), 12, solid=True)
    b("strip", aqua, (0, -34, 97), (35, 11, 15), 5)
    b("pilot", green, (0, -40, 97), (24, 3, 6), 1.4)
    b("label", white, (0, -9, 111), (35, 17, 2), 0.95)
    d.turn(
        "lens", BLACK, 0, -13, [(0, 57), (11, 57), (13, 60), (13, 68), (18, 74), (18, 86), (0, 86)]
    )
    for j, z in enumerate((62, 66, 78)):
        b(
            f"rim_{j}",
            silver,
            (0, -13, z),
            (28 if j < 2 else 38, 28 if j < 2 else 38, 2.7),
            1.27,
            axis="z",
            solid=True,
        )
    b("reader", BLACK, (0, -13, 60), (22, 22, 6), 1, axis="z", solid=True)
    b("front", aqua, (0, -57, 24), (186, 18, 31), 8)
    b("screen", BLACK, (-24, -66, 24), (65, 6, 19), 2.8)
    b("tape", white, (-60, -13, 42.5), (143, 29, 3), 1.4, link="feed", grams=26)
    b("tail", aqua, (-127, -13, 46), (9, 30, 9), 4, link="feed", grams=7)
    b("handle", green, (7, -13, 46), (8, 30, 9), 3.9, link="feed", grams=6)
    for i in range(12):
        x = -5 - i * 10
        b(f"nest_{i}", dark, (x, -11, 44), (7.4, 16, 1.4), 0.66, link="feed")
        b(f"index_{i}", BLACK, (x, -24, 44), (3.6, 3.6, 0.7), 0.3, axis="z", link="feed")
        if i in (2, 6, 9):
            b(f"vacant_{i}", silver, (x, -11, 44.66), (5.4, 12.5, 0.15), 0.06, link="feed")
            continue
        b(f"package_{i}", BLACK, (x, -11, 45), (5.4, 12, 2.1), 0.7, link="feed")
        for j, y in enumerate((-16, -6)):
            b(f"end_{i}_{j}", NICKEL, (x, y, 45.2), (5.5, 2.3, 2.2), 0.4, link="feed")
    marks = [
        Marking("brand", "label", "IOTA", "top", (0.86, 0.6), style="badge"),
        Marking("count", "screen", "0 / 0", style="display"),
    ]
    sites = [Site("pull", "handle", ("slide",))]
    joints = [Joint("feed", (1, 0, 0), 0.12, (0.009, -0.013, 0.048), resistance=0.58, damping=0.42)]
    for key, x, title, tint in (
        ("home", -74, "HOME", white),
        ("step", 29, "STEP", white),
        ("scan", 69, "RUN", green),
    ):
        b(key + "_key", tint, (x, -67, 24), (29, 12, 18), 5, link=key, grams=11)
        marks.append(Marking(key + "_text", key + "_key", title, size=(0.8, 0.54), style="key"))
        sites.append(Site(key, key + "_key", ("press",), (0, -1, 0)))
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.0035,
                metres((x, -73, 24)),
                spring=Spring(425, rest=-0.001),
                damping=0.65,
                resistance=0.25,
            )
        )
    return Asset("iota_component_counter", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "iota_component_counter",
    build,
    "electronics",
    "workshop",
    ("scan", "advance", "stop", "home", "press", "slide"),
    ("steel", "rubber", "polymer"),
    ("slide",),
    "Iota component counter. Step or run the strip past the optical head. Home rewinds the twelve-pocket strip. Studio counts the occupied and total positions. Fixed optics. Tape contacts approximate a continuous strip. No detachable parts or optical sensing.",
    mapped=True,
    coated_parts=("case", "post", "eye"),
)
