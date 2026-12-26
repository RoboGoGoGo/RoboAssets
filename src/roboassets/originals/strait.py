"""Strait. Separate throttle quadrants for a twin-engine helm."""

from math import cos, radians, sin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    mist = Finish((221, 225, 214), 0.31, 0.2)
    port = Finish((179, 41, 28), 0.25)
    starboard = Finish((22, 117, 88), 0.27)
    navy = Finish((24, 45, 64), 0.36, 0.35)
    b("gasket", RUBBER, (0, 0, 2), (176, 160, 4), 1.95, solid=True)
    b("shoe", NICKEL, (0, 0, 7), (184, 168, 7), 3.4, solid=True)
    b("plinth", navy, (0, 1, 21), (166, 154, 23), 7, solid=True)
    b("face", BLACK, (0, -76, 21), (140, 2, 18), 0.98)
    b("display", Finish((12, 25, 32), 0.17), (0, -77.2, 21), (103, 1.6, 15), 0.78)
    marks = [Marking("orders", "display", "0 | 0", "front", (0.88, 0.96), style="display")]
    for i, x in enumerate((-86, 86)):
        for j, y in enumerate((-76, 76)):
            b(f"bolt_{i}_{j}", BLACK, (x, y, 10.6), (3.2, 1.5))
            b(f"drive_{i}_{j}", NICKEL, (x, y, 11.34), (4, 0.9, 0.2))
    b("spine", navy, (0, 8, 55), (36, 97, 54), 7, solid=True)
    b("bridge", NICKEL, (0, 8, 82), (37, 100, 100), 3, axis="x")
    b("crown", navy, (0, 8, 82), (32, 102, 102), 3, axis="x")
    b("badge", navy, (0, -44, 61), (31, 8, 13), 0.9)
    marks.append(Marking("name", "badge", "STRAIT", "front", (0.95, 0.93), style="badge"))
    joints = []
    sites = []
    for side, sign, color, label in (("port", -1, port, "P"), ("starboard", 1, starboard, "S")):
        x = sign * 40
        b(side + "_lamp", color, (sign * 61, -77.5, 21), (9, 2, 9), 0.8, axis="y")
        b(side + "_base", mist, (sign * 70, 8, 55), (20, 101, 51), 6, solid=True)
        b(side + "_arc", mist, (sign * 70, 8, 80), (20, 104, 104), 4, axis="x")
        b(side + "_graduations", navy, (sign * 80, 8, 80), (2, 92, 92), 0.95, axis="x")
        for i in range(11):
            a = radians(i * 6)
            r = 2.5 if i % 5 == 0 else 1.2
            b(
                f"{side}_tick_{i}",
                color if i == 10 else mist,
                (sign * 81, 8 + 39 * sin(a), 80 + 39 * cos(a)),
                (1.4, 2 * r, 2 * r),
                0.6,
                axis="x",
            )
        b(side + "_pivot", NICKEL, (sign * 82, 8, 80), (6, 35, 35), 2, axis="x")
        b(side + "_seal", BLACK, (sign * 85, 8, 80), (3, 24, 24), 1, axis="x")
        b(side + "_axle", color, (sign * 87, 8, 80), (3, 15, 15), 1, axis="x")
        # A radial slot around the moving blade runs between the spine and the outer cheek.
        b(side + "_roller", RUBBER, (x, 8, 80), (39, 94, 94), 3, axis="x", link=side)
        d.round_contact(side, RUBBER, (x, 8, 80), 47, 39, 0, 95)
        b(side + "_socket", BLACK, (x, 8, 129), (29, 30, 13), 4, link=side, grams=16)
        b(side + "_blade", NICKEL, (x, 8, 163), (17, 13, 63), 4, link=side, grams=67)
        b(side + "_inlay", color, (x, 1.5, 163), (6, 1, 45), 0.45, link=side)
        b(side + "_grip", BLACK, (x, 8, 208), (70, 37, 37), 7, axis="x", link=side, grams=95)
        b(side + "_collar", NICKEL, (sign * 67, 8, 208), (5, 37.6, 37.6), 1.5, axis="x", link=side)
        b(side + "_plug", color, (sign * 75, 8, 208), (8, 30, 30), 3.9, axis="x", link=side)
        b(side + "_legend", color, (x, -10.2, 208), (26, 1.6, 12), 0.75, link=side)
        marks.append(
            Marking(side + "_id", side + "_legend", label, "front", (0.74, 0.86), style="key")
        )
        joints.append(
            Joint(
                side,
                (-1, 0, 0),
                radians(60),
                metres((x, 8, 208)),
                metres((x, 8, 80)),
                damping=0.037,
                resistance=0.27,
            )
        )
        sites.append(Site(side + "_order", side + "_grip", ("push", "pull"), (0, -1, 0)))
    for key, x, text, shade in (("match", -34, "SYNC", mist), ("idle", 34, "IDLE", port)):
        b(key + "_rim", NICKEL, (x, -58, 33), (40, 23, 4), 1.95)
        b(key + "_well", BLACK, (x, -58, 35), (36, 19, 2), 0.98)
        b(key + "_cap", shade, (x, -58, 38), (33, 16, 6), 2.6, link=key, grams=7)
        marks.append(Marking(key + "_word", key + "_cap", text, "top", (0.88, 0.8), style="key"))
        joints.append(
            Joint(
                key,
                (0, 0, -1),
                0.003,
                metres((x, -58, 41)),
                spring=Spring(360, rest=-0.0005),
                damping=0.55,
                resistance=0.04,
            )
        )
        sites.append(Site(key + "_command", key + "_cap", ("press",), (0, 0, 1)))
    return Asset("strait_twin_throttle", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "strait_twin_throttle",
    build,
    family="electronics",
    environment="workplace",
    interactions=("push", "pull", "press", "release"),
    materials=("steel", "polymer", "rubber"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    coated_parts=("plinth", "spine", "port_base", "starboard_base"),
    notes="Strait twin throttle. Set two forward power requests independently. Sync copies port to starboard. Idle zeros both orders. Studio displays percentages. No steering, reverse gear or engine dynamics. The mounting flange is fixed.",
)
