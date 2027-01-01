"""Ginkgo. A wall time recorder with a moving shift card and clock hands."""

from math import cos, pi, sin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    claret = Finish((117, 44, 43), 0.29, 0.46)
    paper = Finish((245, 235, 207), 0.78)
    dark = Finish((47, 53, 55), 0.34)
    blue = Finish((19, 81, 100), 0.24, 0.27)
    red = Finish((185, 61, 40), 0.29)
    marks = []
    # Two halves leave the card throat open from above. Side ears bridge the gap.
    b("back", dark, (0, 25, 131), (196, 27, 262), 11, solid=True)
    for i, x in enumerate((-75, 75)):
        b(f"channel_{i}", claret, (x, 6, 128), (47, 31, 253), 9, solid=True)
        for k, z in enumerate((18, 240)):
            b(f"bolt_{i}_{k}", NICKEL, (x, -59, z), (7, 5, 7), 1.85, axis="y")
    b("face", claret, (0, -29, 130), (194, 58, 260), 17, solid=True)
    b("chin", dark, (0, -31, 12), (185, 57, 22), 9, solid=True)
    b("sill", BRASS, (0, 6, 139), (118, 15, 6), 2.8, solid=True)
    for i, y in enumerate((-1, 13)):
        b(f"lip_{i}", BRASS, (0, y, 260), (128, 8, 8), 3.5, solid=True)
    b("card", paper, (0, 6, 310), (91, 2, 126), 0.83, link="ticket", grams=12)
    b("band", blue, (0, 4.85, 353), (86, 0.55, 25), 0.24, link="ticket")
    marks.append(Marking("id", "band", "STAFF   15", style="key"))
    b("clip", dark, (0, 6, 374), (54, 9, 9), 3.4, link="ticket", grams=14)
    for i in range(6):
        b(f"line_{i}", blue, (0, 4.93, 271 + 12 * i), (80, 0.34, 0.81), 0.14, link="ticket")
    for j in (-1, 1):
        b("rule_" + str(j + 1), blue, (j * 14, 4.93, 301), (0.9, 0.34, 61), 0.14, link="ticket")
    b("case", dark, (0, -62, 167), (161, 15, 161), 5, axis="y", solid=True)
    b("bezel", BRASS, (0, -70, 167), (156, 8, 156), 3.54, axis="y")
    b("dial", paper, (0, -74, 167), (145, 3, 145), 1.43, axis="y")
    for j in range(60):
        a = j * pi / 30
        r = 2.4 if j % 5 == 0 else 0.95
        b(
            f"minute_{j}",
            dark,
            (65 * sin(a), -76, 167 + 65 * cos(a)),
            (r * 2, 0.96, r * 2),
            0.43,
            axis="y",
        )
    for j, title in enumerate(("12", "3", "6", "9")):
        a = j * pi / 2
        b(f"number_{j}", paper, (51 * sin(a), -75.7, 167 + 51 * cos(a)), (19, 1.1, 16), 0.5)
        marks.append(
            Marking(f"letter_{j}", f"number_{j}", title, "front", (0.93, 0.93), style="key")
        )
    b("pin", BRASS, (0, -81, 167), (14, 12, 14), 2, axis="y")
    b("short", dark, (-15, -78.5, 167), (46, 2.6, 8), 1.2, link="hours", grams=9)
    b("long", red, (0, -82.5, 186), (4, 2.5, 70), 1.2, link="minutes", grams=6)
    b("center", BLACK, (0, -88, 167), (9, 5, 9), 2.3, axis="y")
    b("counter", dark, (0, -60, 65), (139, 8, 32), 3.7)
    b("screen", BLACK, (0, -65, 65), (124, 3, 25), 1.49)
    marks.append(Marking("time", "screen", "READY", style="display"))
    joints = [
        Joint("ticket", (0, 0, -1), 0.098, (0, 0.006, 0.378), damping=1.1, resistance=0.51),
        Joint(
            "hours",
            (0, 1, 0),
            2 * pi,
            (-0.034, -0.079, 0.167),
            (0, -0.0785, 0.167),
            damping=0.003,
            resistance=0.005,
        ),
        Joint(
            "minutes",
            (0, 1, 0),
            2 * pi,
            (0, -0.083, 0.219),
            (0, -0.0825, 0.167),
            damping=0.002,
            resistance=0.005,
        ),
    ]
    sites = [
        Site("insert", "clip", ("slide", "lift")),
        Site("hour_hand", "short", ("turn",)),
        Site("minute_hand", "long", ("turn",)),
    ]
    for x, key, label, mat in ((-37, "arrive", "IN", blue), (37, "leave", "OUT", red)):
        b(key + "_rim", dark, (x, -60, 32), (63, 9, 27), 4)
        b(key + "_key", mat, (x, -70, 32), (54, 15, 24), 6, link=key, grams=22)
        marks.append(Marking(key + "_tag", key + "_key", label, "front", (0.78, 0.61), style="key"))
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.0035,
                metres((x, -77, 32)),
                spring=Spring(550, rest=-0.001),
                damping=0.78,
                resistance=0.12,
            )
        )
        sites.append(Site(key + "_push", key + "_key", ("press",), (0, -1, 0)))
    return Asset("ginkgo_time_recorder", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "ginkgo_time_recorder",
    build,
    family="electronics",
    environment="workplace",
    interactions=("slide", "press", "turn", "time", "lift"),
    materials=("brass", "steel", "paper"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    fine_turning=True,
    coated_parts=("face", "channel_0", "channel_1"),
    notes="Ginkgo time recorder. Slide the captive card down to clock in or out. A practice shift begins at nine. Studio advances one minute per second for up to twelve hours and retains the elapsed time. Hands and keys move independently in the native file. No printing or payroll records.",
)
