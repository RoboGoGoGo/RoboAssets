"""Sirocco wall register with four horizontal motorized vanes."""

from math import radians

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    porcelain = Finish((224, 219, 199), 0.26, 0.18)
    graphite = Finish((46, 55, 55), 0.39, 0.38)
    copper = Finish((191, 111, 59), 0.27, 0.78, "brushed")
    celadon = Finish((103, 145, 133), 0.32, 0.43)
    b("sill", graphite, (0, 0, 32), (728, 92, 64), 9, solid=True)
    b("crown", graphite, (0, 0, 478), (728, 92, 28), 7, solid=True)
    for i, x in enumerate((-342, 342)):
        b(f"frame_{i}", graphite, (x, 0, 264), (44, 90, 402), 6.5, solid=True)
        b(f"stile_{i}", porcelain, (x, -46, 264), (39, 13, 409), 5)
        b(f"seal_{i}", RUBBER, (x, 45, 246), (39, 9, 482), 3.85)
        for j, z in enumerate((89, 439)):
            b(f"screw_{i}_{j}", NICKEL, (x, -54, z), (12, 5, 12), 2.3, axis="y")
            b(f"slot_{i}_{j}", BLACK, (x, -56.5, z), (7, 1, 1.6))
        for j in range(7):
            b(f"vent_{i}_{j}", BLACK, (x, 3, 233 + j * 10), (46, 47, 4), 1.9)
    b("lintel", porcelain, (0, -45, 478), (718, 14, 29), 5)
    b("chin", porcelain, (0, -43, 32), (717, 20, 58), 8)
    b("face", graphite, (75, -54, 32), (408, 7, 51), 3.35)
    b("display", BLACK, (-44, -58, 32), (145, 4, 40), 1.9)
    b("runner", copper, (-227, -53, 32), (138, 5, 28), 2)
    marks = [
        Marking("logo", "runner", "SIROCCO", "front", (0.93, 0.81), style="badge"),
        Marking("read", "display", "---", "front", (0.9, 0.74), style="display"),
    ]
    joints = []
    sites = []
    for i, z in enumerate((414, 314, 214, 114)):
        name = f"vane_{i + 1}"
        for j, sign in enumerate((-1, 1)):
            b(f"{name}_bearing_{j}", NICKEL, (319 * sign, 0, z), (9, 31, 31), 2, axis="x")
            b(f"{name}_pin_{j}", BLACK, (312 * sign, 0, z), (13, 12, 12), 1.8, axis="x")
            b(f"{name}_end_{j}", copper, (306 * sign, 0, z), (12, 20, 94), 5, link=name, grams=39)
        b(name + "_airfoil", celadon, (0, 0, z), (606, 16, 92), 7.8, link=name, grams=576)
        b(name + "_lip", porcelain, (0, -3, z - 41), (606, 15, 10), 4.9, link=name, grams=62)
        b(name + "_band", graphite, (0, -8, z + 32), (598, 3, 7), 1.43, link=name)
        b(name + "_tab", copper, (-248, -10, z - 29), (69, 12, 18), 5, link=name, grams=38)
        joints.append(
            Joint(
                name,
                (1, 0, 0),
                radians(86),
                metres((-248, -16, z - 29)),
                metres((0, 0, z)),
                damping=0.15,
                resistance=0.18,
            )
        )
        sites.append(Site(name + "_tilt", name + "_tab", ("tilt",), (0, -1, 0)))
    for key, x, label, finish in (
        ("open", 73, "OPEN", porcelain),
        ("stop", 151, "STOP", copper),
        ("close", 229, "SHUT", porcelain),
    ):
        b(key + "_key", finish, (x, -65, 32), (66, 23, 35), 8.5, link=key, grams=38)
        marks.append(
            Marking(key + "_title", key + "_key", label, "front", (0.89, 0.71), style="key")
        )
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.006,
                metres((x, -76.5, 32)),
                spring=Spring(430, rest=-0.001),
                damping=0.91,
                resistance=0.16,
            )
        )
        sites.append(Site(key + "_touch", key + "_key", ("press",), (0, -1, 0)))
    return Asset("sirocco_wall_register", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "sirocco_wall_register",
    build,
    family="electronics",
    environment="home",
    interactions=("tilt", "press", "open", "close"),
    materials=("steel", "polymer", "rubber"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    coated_parts=("stile_0", "stile_1", "chin", "lintel"),
    notes="Sirocco wall register. Open and Close drive four independent vanes in Studio. Stop holds the current angles. Set a vane manually to interrupt. The display shows average angle. The native pivots are independent. No airflow, sealing, temperature or duct simulation.",
)
