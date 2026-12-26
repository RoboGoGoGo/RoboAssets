"""Turner counter scanner. Swing the test code over a slotted glass window."""

from math import pi

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from ..refrigerators import GLASS
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    graphite = Finish((53, 60, 62), 0.29, 0.33)
    ink = Finish((19, 43, 48), 0.22, 0.5)
    anodized = Finish((180, 182, 173), 0.37, 0.81, "brushed")
    lime = Finish((202, 200, 51), 0.36)
    ivory = Finish((230, 225, 202), 0.47)
    for i, x in enumerate((-93, 93)):
        b(f"pad_{i}", RUBBER, (x, 0, 4), (29, 134, 8), 3.9, solid=True)
    b("case", graphite, (0, 0, 40), (244, 167, 68), 15, solid=True)
    b("throat", BLACK, (0, 0, 73), (233, 155, 8), 3.9)
    b("deck", anodized, (0, 0, 77), (232, 154, 5), 2.4, solid=True)
    b("bezel", ink, (42, 0, 81), (110, 133, 6), 2.9)
    b("mirror", BLACK, (42, 0, 84), (86, 101, 4), 1.96)
    b("glass", GLASS, (42, 0, 87), (91, 105, 3), 1.45, solid=True)
    b("beam", Finish((210, 32, 18), 0.15), (42, 0, 85.9), (4, 84, 1.2), 0.58)
    for i, x in enumerate((-28, 109)):
        for j, y in enumerate((-61, 61)):
            b(f"stud_{i}_{j}", BLACK, (x, y, 80), (4, 2), 0.9)
        for j in range(3):
            b(f"guide_{i}_{j}", NICKEL, (x - 6 + j * 5, 0, 81), (3, 91, 4), 1.47)
    b("pivot", ink, (-68, 0, 87), (29, 17), 5, solid=True)
    b("hub", anodized, (-68, 0, 102), (24, 12), 3, link="card", grams=51)
    b("pin", BLACK, (-68, 0, 108), (15, 6), 2, link="card")
    b("bar", graphite, (-68, -46, 102), (18, 89, 9), 4, link="card", grams=45)
    b("paddle", lime, (-68, -110, 102), (86, 66, 10), 4.9, link="card", grams=52)
    b("target", ivory, (-68, -110, 96), (77, 53, 3), 1.45, link="card", grams=5)
    b("sample", ivory, (-68, -110, 107), (73, 46, 2), 0.95, link="card")
    b("grip", graphite, (-68, -149, 105), (53, 20, 18), 8, link="card", grams=33)
    b("insert", ink, (0, -84, 42), (212, 7, 44), 3)
    b("display", BLACK, (45, -88, 42), (106, 3, 33), 1.45)
    marks = [
        Marking("reading", "display", "0", style="display"),
        Marking("proof", "sample", "CR-08", "top", (0.9, 0.64), (0, -0.1), style="barcode"),
        Marking("code", "target", "CR-08", "bottom", (0.94, 0.73), style="barcode"),
    ]
    joints = [
        Joint(
            "card",
            (0, 0, 1),
            pi / 2,
            (-0.068, -0.149, 0.105),
            (-0.068, 0, 0.102),
            damping=0.024,
            resistance=0.06,
        )
    ]
    sites = [Site("pass_code", "grip", ("turn",), (0, -1, 0))]
    for key, x, mat, label in (("scan", -82, lime, "READ"), ("clear", -37, ivory, "CLR")):
        b(key + "_cap", mat, (x, -91, 42), (37, 15, 27), 6, link=key, grams=13)
        marks.append(
            Marking(key + "_label", key + "_cap", label, "front", (0.83, 0.62), style="key")
        )
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.005,
                metres((x, -98, 42)),
                damping=0.6,
                resistance=0.06,
                spring=Spring(460, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
    return Asset("turner_counter_scanner", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "turner_counter_scanner",
    build,
    family="electronics",
    environment="workplace",
    interactions=("turn", "press", "scan"),
    materials=("glass", "steel", "rubber"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    coated_parts=("case", "insert", "paddle"),
    notes="Turner flatbed counter scanner. Align the captive sample with the window and press Read. Swing clear before counting another pass. Clear resets the tally. Studio infers alignment from card angle. It does not decode images or read external products.",
)
