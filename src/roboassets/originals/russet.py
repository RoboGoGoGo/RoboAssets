"""Russet. A through-feed roll toaster with an open-sided heating tunnel."""

from math import pi

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    plum = Finish((122, 42, 41), 0.26, 0.44)
    cream = Finish((237, 214, 168), 0.31)
    toast = Finish((211, 76, 18), 0.18, 0.21)
    alloy = Finish((99, 109, 112), 0.36, 0.8, "brushed")
    b("chassis", plum, (0, 0, 37), (527, 310, 42), 13, solid=True)
    for i, x in enumerate((-212, 212)):
        for k, y in enumerate((-114, 114)):
            b(f"foot_{i}_{k}", RUBBER, (x, y, 9), (24, 18), 6, solid=True)
        b(f"runner_{i}", alloy, (x, 0, 60), (22, 268, 6), 2.96, solid=True)
    for j, y in enumerate((-130, 130)):
        b(f"bed_{j}", alloy, (0, y, 120), (539, 40, 58), 12, solid=True)
        b(f"lip_{j}", NICKEL, (0, y, 152), (532, 35, 10), 4.96, solid=True)
        b(f"wall_{j}", plum, (0, y, 204), (239, 54, 112), 14, solid=True)
        for k, x in enumerate((-103, 103)):
            b(f"edging_{j}_{k}", NICKEL, (x, y, 205), (9, 57, 110), 4)
    b("backstop", BLACK, (0, 136, 74), (468, 31, 39), 8, solid=True)
    for i, x in enumerate((-253, 253)):
        b(f"support_{i}", alloy, (x, -124, 75), (21, 41, 48), 5, solid=True)
    b("canopy", plum, (0, 0, 277), (247, 316, 68), 24, solid=True)
    b("trim", NICKEL, (0, 0, 288), (250, 317, 6), 2.96)
    b("roof", alloy, (0, 0, 307), (209, 263, 13), 6)
    for i in range(9):
        b(f"slot_{i}", BLACK, (0, 23 * (i - 4), 313), (151, 10, 3), 1.43)
    b("reflector", NICKEL, (0, 0, 245), (231, 214, 14), 6, solid=True)
    b("element", toast, (0, 0, 237), (192, 184, 7), 3.4, solid=True)
    for i in range(11):
        b(f"guard_{i}", alloy, (18 * (i - 5), 0, 229), (5, 212, 5), 1, axis="y", solid=True)
    joints = []
    sites = []
    for i in range(11):
        key = f"feed_{i}"
        x = (i - 5) * 47
        b(key + "_roll", NICKEL, (x, 0, 125), (44, 215, 44), 2.6, axis="y", link=key)
        d.round_contact(key, NICKEL, (x, 0, 125), 22, 215, 1, 293)
        for j, s in enumerate((-1, 1)):
            b(f"{key}_bearing_{j}", BLACK, (x, s * 109, 125), (24, 8, 24), 2, axis="y")
            b(f"{key}_band_{j}", plum, (x, s * 88, 125), (44.4, 5, 44.4), 1.1, axis="y", link=key)
        b(key + "_stripe", alloy, (x, 0, 147), (5, 161, 0.55), 0.26, link=key)
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                2 * pi,
                metres((x, 0, 146.8)),
                metres((x, 0, 125)),
                damping=0.01,
                resistance=0.017,
            )
        )
        if i in (0, 10):
            sites.append(Site(key + "_contact", key + "_roll", ("turn", "feed")))
    b("pan", alloy, (0, -16, 68), (478, 259, 9), 4, link="crumbs", grams=403)
    for i, s in enumerate((-1, 1)):
        b(f"side_{i}", alloy, (s * 236, -16, 77), (6, 252, 15), 2.8, link="crumbs", grams=65)
    b("end", alloy, (0, 110, 77), (473, 7, 15), 3, link="crumbs", grams=67)
    b("front", NICKEL, (0, -149, 75), (481, 13, 28), 6, link="crumbs", grams=225)
    b("pull", BLACK, (0, -163, 75), (124, 22, 24), 10.7, link="crumbs", grams=75)
    joints.append(
        Joint("crumbs", (0, -1, 0), 0.101, (0, -0.174, 0.075), damping=6, resistance=1.95)
    )
    sites.append(Site("empty", "pull", ("pull", "push"), (0, -1, 0)))
    b("console", BLACK, (0, -160, 212), (188, 17, 133), 8)
    b("display", alloy, (0, -169, 244), (146, 6, 42), 2.96)
    marks = [Marking("reading", "display", "---", "front", (0.94, 0.8), style="display")]
    for key, x, label, mat in (
        ("run", -55, "RUN", cream),
        ("heat", 0, "HOT", toast),
        ("rate", 55, "SPD", cream),
    ):
        b(key + "_cap", mat, (x, -177, 185), (46, 22, 41), 8, link=key, grams=24)
        marks.append(
            Marking(key + "_text", key + "_cap", label, "front", (0.82, 0.57), style="key")
        )
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.005,
                metres((x, -188, 185)),
                spring=Spring(490, rest=-0.001),
                damping=0.7,
                resistance=0.17,
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
    return Asset("russet_roller_toaster", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "russet_roller_toaster",
    build,
    family="countertop_machines",
    environment="kitchen",
    interactions=("turn", "feed", "press", "pull", "toast", "push"),
    materials=("steel", "rubber", "polymer"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    coated_parts=("canopy", "wall_0", "wall_1", "chassis"),
    notes="Russet through-feed toaster. Start or stop all eleven rollers, toggle the heating strip and choose feed speed. Sliding the crumb pan interrupts operation. Native rollers turn independently, with no thermal or food model. Studio drives the empty mechanism and simulates heater glow.",
)
