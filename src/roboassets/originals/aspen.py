"""Aspen. Three individually pivoted heating rails on a wall spine."""

from math import pi

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    china = Finish((232, 224, 203), 0.29)
    enamel = Finish((41, 63, 62), 0.27, 0.38)
    wood = Finish((130, 77, 41), 0.37, 0, "oak")
    amber = Finish((230, 149, 38), 0.22)
    b("wall_strip", wood, (0, 41, 249), (125, 21, 498), 8, solid=True)
    b("spine", enamel, (0, 22, 255), (74, 26, 450), 11, solid=True)
    for i, z in enumerate((20, 478)):
        for j, x in enumerate((-46, 46)):
            b(f"anchor_{i}_{j}", BRASS, (x, 30, z), (12, 4, 12), 1.9, axis="y")
            b(f"slot_{i}_{j}", BLACK, (x, 27.9, z), (7, 1, 2), 0.42)
    joints = []
    sites = []
    for name, z, length in (("lower", 174, 280), ("middle", 301, 360), ("upper", 428, 440)):
        b(name + "_mount", enamel, (0, 0, z - 24), (60, 48, 21), 6, solid=True)
        b(name + "_seat", NICKEL, (0, -25, z - 21), (26, 14), 2, solid=True)
        b(name + "_boss", enamel, (0, -25, z), (22.5, 27), 4, link=name, grams=99)
        b(name + "_pin", BRASS, (0, -25, z + 14), (21, 6), 2)
        b(
            name + "_shaft",
            NICKEL,
            (length / 2, -25, z),
            (length, 28, 28),
            5,
            axis="x",
            link=name,
            grams=length * 0.73,
        )
        b(
            name + "_grip",
            wood,
            (length - 20, -25, z),
            (60, 32, 32),
            6,
            axis="x",
            link=name,
            grams=49,
        )
        b(name + "_end", enamel, (length + 9, -25, z + 8), (18, 34, 48), 8, link=name, grams=23)
        for j, x in enumerate((41, length - 52)):
            b(f"{name}_ring_{j}", BRASS, (x, -25, z), (5, 30, 30), 1.9, axis="x", link=name)
        joints.append(
            Joint(
                name,
                (0, 0, -1),
                pi / 2,
                metres((length - 20, -25, z)),
                metres((0, -25, z)),
                damping=0.15,
                resistance=0.23,
            )
        )
        sites.append(Site(name + "_pull", name + "_grip", ("pull", "push"), (0, -1, 0)))
    b("pod", china, (0, -4, 69), (136, 61, 109), 15, solid=True)
    b("insert", enamel, (0, -34, 69), (117, 5, 89), 2.45)
    b("display", BLACK, (0, -37, 94), (96, 3, 31), 1.45)
    b("warm", amber, (0, -37, 70), (57, 3, 5), 1.3)
    marks = [Marking("time", "display", "OFF", style="display")]
    for key, x, color, label in (
        ("power", -36, amber, "ON"),
        ("heat", 0, china, "HEAT"),
        ("timer", 36, china, "TIME"),
    ):
        b(key + "_seat", NICKEL, (x, -38, 47), (31, 6, 31), 2.8, axis="y")
        b(key + "_cap", color, (x, -43, 47), (26, 10, 26), 3, axis="y", link=key, grams=11)
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.004,
                metres((x, -48, 47)),
                damping=0.6,
                resistance=0.06,
                spring=Spring(510, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
        marks.append(
            Marking(key + "_label", key + "_cap", label, "front", (0.76, 0.48), style="key")
        )
    return Asset("aspen_towel_warmer", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "aspen_towel_warmer",
    build,
    family="electronics",
    environment="home",
    interactions=("press", "pull", "push", "time", "stop"),
    materials=("wood", "steel", "brass"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    coated_parts=("spine", "pod", "insert"),
    notes="Aspen towel warmer. Swing the three arms separately. Power starts a simulated timed cycle. Heat selects low or high. Time sets the duration. The wall strip is fixed. No heat transfer or cloth simulation.",
)
