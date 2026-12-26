"""Pinion. Instrumented tilt fixture for measuring and setting inclines."""

from math import cos, pi, sin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    cobalt = Finish((27, 58, 82), 0.31, 0.27)
    lime = Finish((211, 202, 55), 0.3)
    steel = Finish((144, 155, 164), 0.26, 0.75, "brushed")
    shell = Finish((55, 60, 67), 0.31, 0.3)
    for i, x in enumerate((-114, 109)):
        b(f"mat_{i}", RUBBER, (x, 0, 4), (52, 134, 8), 3, solid=True)
    b("bed", cobalt, (0, 0, 19), (300, 157, 23), 6, solid=True)
    b("recess", BLACK, (24, 0, 30.7), (206, 102, 2), 0.98)
    b("insert", steel, (24, 0, 31.8), (197, 94, 1.2), 0.52)
    for i, y in enumerate((-48, 48)):
        b(f"seat_{i}", RUBBER, (112, y, 36.7), (15, 12), 1, solid=True)
    for i, y in enumerate((-71, 71)):
        b(f"cheek_{i}", cobalt, (-111, y, 44), (69, 16, 46), 6, solid=True)
        b(f"flange_{i}", cobalt, (-111, y, 54), (70, 16, 70), 4, axis="y")
    b("encoder", NICKEL, (-111, -80, 54), (63, 5, 63), 1.9, axis="y")
    b("dial", BLACK, (-111, -83, 54), (59, 2, 59), 0.8, axis="y")
    for i in range(19):
        a = i * pi / 36
        r = 1.85 if i % 3 == 0 else 0.86
        b(
            f"grad_{i}",
            lime if i % 3 == 0 else NICKEL,
            (-111 + 25 * cos(a), -84.15, 54 + 25 * sin(a)),
            (2 * r, 0.7, 2 * r),
            0.25,
            axis="y",
        )
    b("axle", steel, (-111, 0, 54), (28, 171, 28), 2, axis="y")
    b("wheel", shell, (-111, 80, 54), (47, 8, 47), 2, axis="y")
    b("rotor", shell, (-111, 0, 54), (39, 122, 39), 3, axis="y", link="tilt")
    d.round_contact("tilt", shell, (-111, 0, 54), 19.5, 122, 1, 256)
    b("pointer", lime, (-101, -86.5, 54), (24, 2, 3), 0.9, link="tilt", grams=1)
    b("bolt", NICKEL, (-111, -88, 54), (12, 4, 12), 1.8, axis="y", link="tilt", grams=4)
    b("table", steel, (22, 0, 54), (242, 122, 22), 3, link="tilt", grams=1073)
    b("stop", shell, (-89, 0, 73), (11, 121, 20), 2.7, link="tilt", grams=78)
    for i, x in enumerate((-49, 23, 95)):
        for j, y in enumerate((-38, 38)):
            b(f"boss_{i}_{j}", NICKEL, (x, y, 65.15), (7, 0.64), 0.31, link="tilt")
            b(f"socket_{i}_{j}", BLACK, (x, y, 65.45), (4, 0.26), 0.12, link="tilt")
    for i, y in enumerate((-20, 20)):
        b(f"strip_{i}", RUBBER, (24, y, 65.8), (206, 11, 1.9), 0.93, link="tilt", grams=6)
    b("tab", shell, (148, 0, 54), (16, 50, 16), 4, link="tilt", grams=28)
    b("handle", lime, (164, 0, 54), (24, 94, 24), 5, axis="y", link="tilt", grams=71)
    b("console", shell, (22, -81, 38), (188, 32, 56), 6, solid=True)
    b("face", BLACK, (22, -97, 38), (178, 2, 45), 0.95)
    b("display", Finish((18, 30, 30), 0.12), (12, -98.5, 38), (83, 2, 33), 0.94)
    b("badge", cobalt, (14, -79.5, 66.3), (70, 20, 1.3), 0.64)
    marks = [
        Marking("label", "badge", "PINION", face="top", style="badge"),
        Marking("angle", "display", "OFF", style="display"),
    ]
    joints = [
        Joint(
            "tilt",
            (0, -1, 0),
            pi / 2,
            (0.164, 0, 0.066),
            (-0.111, 0, 0.054),
            damping=0.35,
            resistance=2.55,
        )
    ]
    sites = [Site("angle_set", "handle", ("raise", "lower"), (0, 0, 1))]
    for key, label, x, shade in (
        ("power", "ON", -48, lime),
        ("zero", "REL", 70, steel),
        ("hold", "H", 95, steel),
    ):
        b(key + "_rim", NICKEL, (x, -99, 38), (23, 5, 23), 2, axis="y")
        b(key + "_cap", shade, (x, -103, 38), (20, 8, 20), 3, axis="y", link=key, grams=9)
        marks.append(Marking(key + "_text", key + "_cap", label, "front", (0.68, 0.5), style="key"))
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.004,
                metres((x, -107, 38)),
                damping=0.61,
                resistance=0.07,
                spring=Spring(440, rest=-0.0007),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
    return Asset("pinion_angle_plate", d.parts, joints, markings=marks, sites=sites)


design = Original(
    "pinion_angle_plate",
    build,
    family="electronics",
    environment="workplace",
    interactions=("raise", "lower", "measure", "press"),
    materials=("steel", "rubber", "polymer"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    coated_parts=("bed", "console", "flange_0", "flange_1"),
    notes="Pinion angle plate. Set the incline from 0 to 90 degrees. Power the digital readout. Relative toggles a local zero and Hold freezes the reading. Fixed bed. Simulated angle, decorative mounting sockets and estimated hinge friction.",
)
