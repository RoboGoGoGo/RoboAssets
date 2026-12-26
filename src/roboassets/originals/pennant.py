"""Pennant. Mechanical gate and boarding indicator with vertical drums."""

from math import cos, pi, sin

from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    oak = Finish((130, 80, 51), 0.41, 0, "oak_cross")
    navy = Finish((34, 57, 79), 0.34, 0.23)
    ink = Finish((41, 44, 48), 0.4)
    ivory = Finish((223, 218, 194), 0.38)
    amber = Finish((223, 153, 47), 0.37)
    mint = Finish((79, 156, 132), 0.39)
    rust = Finish((167, 65, 43), 0.28)
    for j, x in enumerate((-178, 178)):
        b(f"rail_{j}", RUBBER, (x, 0, 5), (44, 248, 10), 4.89, solid=True)
    b("sill", oak, (0, 0, 28), (466, 319, 37), 14, solid=True)
    b("roof", oak, (0, 0, 215), (466, 319, 32), 12, solid=True)
    b("back", navy, (0, 145, 124), (449, 21, 173), 9, solid=True)
    for i, x in enumerate((-217, 217)):
        b(f"cheek_{i}", navy, (x, 0, 123), (21, 297, 176), 9, solid=True)
        b(f"trim_{i}", BRASS, (x, -147, 123), (22, 11, 162), 5)
        for j, z in enumerate((64, 183)):
            b(f"screw_{i}_{j}", NICKEL, (x, -153, z), (13, 5, 13), 2, axis="y")
            b(f"slot_{i}_{j}", BLACK, (x, -155.5, z), (9, 1, 1.86), 0.42)
    b("stile", navy, (-67, -143, 123), (53, 20, 157), 8, solid=True)
    b("board", navy, (0, -143, 186), (420, 20, 35), 8, solid=True)
    b("lip", navy, (0, -143, 61), (420, 20, 35), 8, solid=True)
    for i, (x, w) in enumerate(((-86, 19), (187, 46))):
        b(f"chevron_{i}", navy, (x, -144, 124), (w, 21, 105), 9, solid=True)
    b("edge", navy, (-204, -143, 122), (19, 20, 98), 8, solid=True)
    b("label", BLACK, (-145, -154, 186), (91, 6, 29), 2.96)
    b("status", BLACK, (67, -154, 186), (181, 6, 29), 2.96)
    b("plaque", BRASS, (-68, -154, 119), (43, 6, 35), 2.86)
    marks = [
        Marking("gate_label", "label", "GATE", style="key"),
        Marking("info", "status", "BOARDING", style="key"),
        Marking("logo", "plaque", "P", style="key"),
    ]
    joints = []
    sites = []
    for name, x, y, r, labels in (
        ("gate", -144, -65, 41, ("1", "2", "3", "4")),
        ("phase", 49, 0, 86, ("WAIT", "OPEN", "FINAL", "CLOSED")),
    ):
        b(
            name + "_core",
            ink,
            (x, y, 120),
            (2 * r, 2 * r, 111),
            10,
            link=name,
            grams=196 if name == "gate" else 380,
        )
        b(name + "_shaft", NICKEL, (x, y, 144), (13, 203), 2, link=name)
        for k, (dx, dy, face) in enumerate(
            ((0, -1, "front"), (1, 0, "right"), (0, 1, "back"), (-1, 0, "left"))
        ):
            w = 2 * r - 11
            tint = ivory if name == "gate" else (amber, mint, amber, rust)[k]
            b(
                f"{name}_face_{k}",
                tint,
                (x + (r + 0.4) * dx, y + (r + 0.4) * dy, 120),
                (w, 4, 89) if dy else (4, w, 89),
                1.95,
                link=name,
            )
            marks.append(
                Marking(
                    f"{name}_print_{k}",
                    f"{name}_face_{k}",
                    labels[k],
                    face,
                    (0.79, 0.61),
                    style="key",
                )
            )
        b(name + "_collar", BRASS, (x, y, 231), (45, 11), 3, solid=True)
        b(name + "_wheel", BLACK, (x, y, 258), (41, 35), 8, link=name, grams=126)
        b(name + "_medallion", BRASS, (x, y, 275), (31, 5), 2.43, link=name)
        b(name + "_tick", ink, (x, y - 18, 278), (6, 22, 2), 0.97, link=name)
        for j in range(24):
            a = j * pi / 12
            b(
                f"{name}_knurl_{j}",
                BLACK,
                (x + 41 * cos(a), y + 41 * sin(a), 257),
                (3, 24),
                1.4,
                link=name,
            )
        joints.append(
            Joint(
                name,
                (0, 0, -1),
                2 * pi,
                metres((x + 32, y, 261)),
                metres((x, y, 120)),
                damping=0.018,
                resistance=0.046,
            )
        )
        sites.append(Site("set_" + name, name + "_wheel", ("turn",)))
    return Asset("pennant_gate_sign", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "pennant_gate_sign",
    build,
    family="transit_stops",
    environment="transport",
    interactions=("turn", "index", "read"),
    materials=("wood", "brass", "polymer"),
    mechanisms=("hinge",),
    mapped=True,
    fine_turning=True,
    coated_parts=("roof", "sill"),
    notes="Pennant gate sign. Turn the two top wheels independently to select a gate and boarding state. Studio steps by quarter turns. The native drums turn continuously. Shafts, knurling and print details are visual. No linked terminal service.",
)
