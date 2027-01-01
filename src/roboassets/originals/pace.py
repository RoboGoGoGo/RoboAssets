"""Pace. Rechargeable cycle inflator with a cam-lock chuck."""

from math import pi

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    petrol = Finish((20, 84, 94), 0.29, 0.18)
    pewter = Finish((101, 114, 116), 0.45, 0.7, "brushed")
    cloud = Finish((193, 213, 207), 0.27)
    amber = Finish((226, 139, 42), 0.33)
    b("sole", RUBBER, (0, 0, 6), (81, 51, 12), 5.9, solid=True)
    b("body", petrol, (0, 0, 71), (86, 55, 128), 16, solid=True)
    b("boot", BLACK, (0, 0, 21), (88, 56, 28), 12)
    b("stripe", pewter, (0, 0, 32), (87, 56, 7), 3)
    b("socket", RUBBER, (0, -28, 20), (32, 5, 13), 2.4)
    b("usb", pewter, (0, -30, 20), (19, 4, 8), 1.9)
    b("plug", BLACK, (0, -32, 20), (15, 2, 5), 0.94)
    b("cowl", pewter, (0, 0, 126), (82, 52, 26), 11)
    b("end", BLACK, (0, 0, 136), (79, 50, 11), 5)
    b("port", BRASS, (24, 0, 147), (23, 23, 17), 4, axis="z", solid=True)
    b("boot_ring", RUBBER, (24, 0, 145), (30, 30, 7), 2, axis="z")
    b("chuck", BLACK, (33, 0, 166), (34, 33, 33), 7, axis="x", solid=True)
    b("sleeve", BRASS, (49, 0, 166), (17, 28, 28), 4, axis="x", solid=True)
    for i in range(4):
        b(f"thread_{i}", BRASS, (45 + i * 3, 0, 166), (1.5, 30, 30), 0.7, axis="x")
    b("seal", RUBBER, (58, 0, 166), (4, 21, 21), 1.9, axis="x")
    b("inlet", BLACK, (60, 0, 166), (2, 13, 13), 0.94, axis="x")
    for i, s in enumerate((-1, 1)):
        b(f"ear_{i}", BLACK, (9, s * 11, 166), (24, 7, 21), 3)
        b(f"pin_{i}", NICKEL, (5, s * 15, 166), (9, 3, 9), 1.4, axis="y")
        b(f"vent_{i}", BLACK, (s * 42, 0, 71), (5, 31, 62), 2.4)
        for j in range(9):
            b(f"fin_{i}_{j}", petrol, (s * 43, 0, 44 + 6.7 * j), (5, 35, 3.5), 1.7)
    b("cam", amber, (5, 0, 166), (20, 13, 20), 5, axis="y", link="lock", grams=9)
    b("lever", amber, (-17, 0, 166), (42, 11, 10), 4.8, link="lock", grams=12)
    b("thumb", amber, (-34, 0, 166), (20, 20, 12), 5.8, link="lock", grams=7)
    for j in range(4):
        b(f"grip_{j}", amber, (-40 + j * 4, 0, 172), (1.8, 14, 2), 0.87, link="lock")
    b("dash", BLACK, (0, -27, 94), (67, 11, 48), 5)
    b("screen", BLACK, (0, -32, 101), (57, 4, 19), 1.9)
    b("badge", petrol, (0, -33, 82), (41, 4, 13), 1.9)
    b("led", amber, (26, -33, 82), (5, 4, 11), 1.9)
    b("intake", BLACK, (0, 27, 82), (54, 6, 78), 2.9)
    for j in range(11):
        b(f"slot_{j}", pewter, (0, 30, 48 + j * 6.7), (44, 3, 3), 1.4)
    marks = [
        Marking("label", "badge", "PACE", style="key"),
        Marking("pressure", "screen", "0/40", style="display"),
    ]
    joints = [
        Joint(
            "lock",
            (0, 1, 0),
            pi / 2,
            (-0.036, 0, 0.171),
            (0.005, 0, 0.166),
            damping=0.009,
            resistance=0.07,
        )
    ]
    sites = [Site("seat", "thumb", ("turn",))]
    for k, x, tone, title in [
        ("target", -23, cloud, "SET"),
        ("pump", 0, amber, "GO"),
        ("bleed", 23, cloud, "AIR"),
    ]:
        b(k + "_seat", BLACK, (x, -27, 53), (22, 7, 22), 3, axis="y")
        b(k + "_key", tone, (x, -33, 53), (19, 9, 19), 4, axis="y", link=k, grams=8)
        marks.append(Marking(k + "_legend", k + "_key", title, size=(0.8, 0.37), style="badge"))
        joints.append(
            Joint(
                k,
                (0, 1, 0),
                0.003,
                metres((x, -37, 53)),
                spring=Spring(480, rest=-0.0009),
                damping=0.72,
                resistance=0.2,
            )
        )
        sites.append(Site(k, k + "_key", ("press",), (0, -1, 0)))
    return Asset("pace_cycle_inflator", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "pace_cycle_inflator",
    build,
    "electronics",
    "workshop",
    ("lock", "inflate", "stop", "vent", "press", "turn"),
    ("steel", "rubber", "polymer", "brass"),
    ("hinge", "slide"),
    "Pace cycle inflator. Lock the chuck, select a target and run or stop the pump. Bleed vents the attached virtual tyre. Opening the lever interrupts inflation. Fixed outlet and charging socket. No tyre, compressed gas, electrical or thermal physics.",
    mapped=True,
    coated_parts=("body", "boot", "dash"),
)
