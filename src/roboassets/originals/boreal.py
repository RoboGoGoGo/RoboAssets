"""Boreal. Sectional panel radiator with two rocker switches and a return timer."""

from math import cos, pi, sin

from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    ivory = Finish((222, 215, 196), 0.33, 0.19)
    wheat = Finish((177, 157, 124), 0.31, 0.6, "brushed")
    slate = Finish((66, 72, 79), 0.35)
    hot = Finish((201, 77, 40), 0.29)
    for j, x in enumerate((-226, 130)):
        b(f"bracket_{j}", slate, (x, 72, 228), (54, 14, 391), 6, solid=True)
        for k, z in enumerate((52, 402)):
            b(f"catch_{j}_{k}", wheat, (x, 49, z), (41, 51, 33), 7, solid=True)
        for k, z in enumerate((84, 370)):
            b(f"screw_{j}_{k}", NICKEL, (x, 65, z), (19, 7, 19), 3, axis="y")
    for i, z in enumerate((40, 415)):
        b(f"manifold_{i}", ivory, (-25, 0, z), (493, 64, 64), 8, axis="x", solid=True)
        b(f"seal_{i}", wheat, (-273, 0, z), (12, 45, 45), 4, axis="x")
        b(f"plug_{i}", slate, (-279, 0, z), (14, 21, 21), 4, axis="x")
    # A pressed web joins the two vertical waterways on each section.
    for i in range(8):
        x = -238 + 54 * i
        b(f"web_{i}", ivory, (x, 0, 228), (14, 84, 412), 6.95, solid=True)
        for j, s in enumerate((-1, 1)):
            b(f"rail_{i}_{j}", ivory, (x, 43 * s, 228), (32, 32, 408), 15, solid=True)
            b(f"spine_{i}_{j}", ivory, (x, 58 * s, 230), (7, 6, 317), 2.9)
        for j, z in enumerate((34, 422)):
            b(f"end_{i}_{j}", ivory, (x, 0, z), (41, 118, 65), 20, solid=True)
    b("gasket", slate, (189, 0, 226), (39, 94, 413), 18, solid=True)
    b("case", ivory, (232, 0, 227), (101, 136, 454), 39, solid=True)
    b("inset", slate, (232, -67, 300), (92, 25, 244), 12)
    b("trim", wheat, (232, -79, 300), (85, 10, 232), 4.9)
    b("face", slate, (232, -84, 300), (79, 5, 224), 2.4)
    b("brand", slate, (232, -87, 392), (65, 3, 14), 1.4)
    b("screen", BLACK, (232, -87, 273), (64, 6, 28), 2.85)
    b("lamp", hot, (232, -88, 304), (34, 5, 6), 2.47)
    b("vent", BLACK, (232, -66, 99), (67, 12, 112), 5.9)
    for j in range(8):
        b(f"louver_{j}", ivory, (232, -73, 57 + 12 * j), (69, 8, 6), 2.95)
    marks = [
        Marking("name", "brand", "BOREAL", style="key"),
        Marking("heat", "screen", "OFF", style="display"),
    ]
    joints = []
    sites = []
    for i, x in enumerate((212, 252)):
        key = ("low", "boost")[i]
        b(key + "_well", BLACK, (x, -87, 348), (35, 3, 61), 1.4)
        b(key + "_switch", hot, (x, -107, 348), (27, 17, 46), 7, link=key, grams=34)
        b(key + "_light", ivory, (x, -115, 361), (14, 4, 4), 1.94, link=key)
        b(key + "_dot", slate, (x, -115, 335), (7, 3, 7), 1.46, axis="y", link=key)
        for j, s in enumerate((-1, 1)):
            b(key + f"_pivot_{j}", BLACK, (x + s * 16, -98, 348), (4, 26, 48), 1.93)
        b(key + "_axle", NICKEL, (x, -107, 348), (34, 7, 7), 2, axis="x")
        joints.append(
            Joint(
                key,
                (-1, 0, 0),
                pi / 8,
                metres((x, -113, 363)),
                metres((x, -107, 348)),
                resistance=0.041,
                damping=0.002,
            )
        )
        sites.append(Site(key, key + "_switch", ("turn",)))
    b("dial", BLACK, (232, -100, 226), (46, 27, 46), 7, axis="y", link="timer", grams=61)
    b("knurl", wheat, (232, -113, 226), (40, 9, 40), 3.9, axis="y", link="timer", grams=22)
    b("index", BLACK, (232, -118, 238), (4, 3, 14), 1.44, link="timer")
    for i in range(13):
        t = i * pi / 8
        b(
            f"pip_{i}",
            ivory,
            (232 + 29 * sin(t), -87, 226 + 29 * cos(t)),
            (4, 2.5, 4),
            1.15,
            axis="y",
        )
    joints.append(
        Joint(
            "timer",
            (0, 1, 0),
            1.5 * pi,
            (0.232, -0.117, 0.238),
            (0.232, -0.10, 0.226),
            damping=0.006,
            resistance=0.031,
        )
    )
    sites.append(Site("wind", "knurl", ("turn",)))
    return Asset("boreal_sectional_radiator", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "boreal_sectional_radiator",
    build,
    "electronics",
    "home",
    ("heat", "time", "stop", "set", "turn"),
    ("steel", "polymer"),
    ("hinge",),
    "Boreal sectional radiator. Select either bank or both, then wind the timer. Studio counts down and stops heating at zero. Both rocker switches and timer turn independently in the native model. Fixed wall mount, louvers and sealed end plugs. No oil, electrical or thermal transfer simulation.",
    mapped=True,
    coated_parts=("case", "trim", *(f"web_{i}" for i in range(8))),
)
