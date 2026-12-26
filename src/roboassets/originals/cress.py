"""Cress. Hose-mounted irrigation timer with quarter-turn bypass."""

from math import cos, pi, sin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, BRASS, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    spruce = Finish((32, 80, 58), 0.33)
    sand = Finish((209, 205, 176), 0.31)
    lime = Finish((170, 199, 61), 0.28)
    grey = Finish((65, 75, 80), 0.43)
    # Hose tail with an open throat, four barbs and a captive top union.
    tail = [(9, 0)]
    for z in (0, 6, 12, 18):
        tail.extend([(10.7, z + 4.8), (10.7, z + 5.4), (9, z + 6)])
    tail.extend(
        [(9, 27), (15, 27), (15, 31), (13, 31), (13, 42), (6.5, 42), (6.5, 0.6), (7, 0), (9, 0)]
    )
    d.turn("tail", BRASS, 0, 0, tail)
    for j in range(16):
        a = j * pi / 8
        d.parts.append(
            Part(
                f"barb_{j}",
                metres((8 * cos(a), 8 * sin(a), 14)),
                metres((2, 2, 28)),
                BRASS,
                visible=False,
            )
        )
    b("tail_core", BLACK, (0, 0, 35), (7, 7), 1, solid=True)
    b("head", spruce, (0, 0, 92), (115, 56, 112), 19, solid=True)
    b("lip", BLACK, (0, -21, 92), (113, 28, 112), 12)
    b("fascia", sand, (0, -31, 92), (109, 23, 108), 11, solid=True)
    b("seal", RUBBER, (0, 0, 150), (17, 9), 2, solid=True)
    b("boss", BRASS, (0, 0, 158), (16, 12), 3, solid=True)
    d.turn(
        "socket",
        grey,
        0,
        0,
        [(20, 159), (23, 162), (23, 178), (21, 181), (15, 181), (14, 179), (14, 159), (20, 159)],
    )
    for j in range(20):
        a = j * pi / 10
        b(f"grip_{j}", grey, (22 * cos(a), 22 * sin(a), 170), (2.35, 15), 1, solid=True)
    for i, z in enumerate((166, 169, 172, 175, 178)):
        d.turn(f"ridge_{i}", BRASS, 0, 0, [(14.5, z), (14.5, z + 2), (12.9, z + 1), (14.5, z)])
    b("panel", spruce, (0, -43, 119), (87, 7, 30), 3.3)
    b("screen", BLACK, (-5, -47, 119), (62, 2, 22), 0.94)
    b("lamp", lime, (34, -47, 119), (6, 4, 13), 1.93)
    b("dial", BLACK, (-19, -43, 74), (53, 9, 53), 4, axis="y", solid=True)
    for i in range(7):
        a = i * pi / 12
        b(
            f"pip_{i}",
            lime if i == 6 else sand,
            (-19 + 22 * sin(a), -48, 74 + 22 * cos(a)),
            (3, 1.6, 3),
            0.7,
            axis="y",
        )
    b("hub", spruce, (-19, -54, 74), (37, 12, 37), 4.5, axis="y", link="valve", grams=39)
    b("wing", lime, (-19, -64, 74), (12, 17, 38), 4, link="valve", grams=31)
    b("line", BLACK, (-19, -72, 86), (4, 2, 9), 0.9, link="valve")
    marks = [Marking("status", "screen", "10 SEC", style="display")]
    joints = [
        Joint(
            "valve",
            (0, 1, 0),
            pi / 2,
            (-0.019, -0.07, 0.088),
            (-0.019, -0.05, 0.074),
            damping=0.028,
            resistance=0.095,
        )
    ]
    sites = [Site("regulate", "wing", ("turn",), (0, -1, 0))]
    for key, title, mat, z in (("time", "SEC", grey, 89), ("run", "RUN", spruce, 61)):
        b(key + "_rim", BLACK, (26, -44, z), (37, 7, 25), 3.3)
        b(key + "_cap", mat, (26, -52, z), (33, 12, 21), 5.7, link=key, grams=14)
        marks.append(Marking(key + "_tag", key + "_cap", title, "front", (0.82, 0.56), style="key"))
        sites.append(Site(key + "_push", key + "_cap", ("press",), (0, -1, 0)))
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.003,
                (0.026, -0.058, z / 1000),
                damping=0.78,
                resistance=0.12,
                spring=Spring(560, rest=-0.001),
            )
        )
    return Asset("cress_irrigation_timer", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "cress_irrigation_timer",
    build,
    family="electronics",
    environment="horticulture",
    interactions=("turn", "press", "time", "water"),
    materials=("brass", "polymer", "rubber"),
    mechanisms=("hinge", "slide"),
    behavior="water",
    mapped=True,
    fine_turning=True,
    coated_parts=("head", "fascia"),
    notes="Cress irrigation timer. Select 10, 20 or 30 seconds. Run opens or closes the quarter-turn valve. Turning the wing manually sets a partial opening until the timer expires. Python L2 transfers water between tanks from the valve position. Timing is local to Studio. The fittings and union stay fixed. No hoses, visible flow or helical threads.",
)
