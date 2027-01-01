"""Barlow. Cast throat with a dial indicator and thumb lift."""

from math import cos, pi, sin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original


def build():
    d = Drawing()
    b = d.block
    fir = Finish((39, 89, 81), 0.35, 0.42)
    ink = Finish((46, 52, 57), 0.38)
    red = Finish((180, 49, 36), 0.28)
    face = Finish((231, 227, 207), 0.49)
    b("tread", RUBBER, (0, 0, 3), (162, 85, 6), 2.86, solid=True)
    b("foot", fir, (0, 0, 14), (171, 94, 17), 8.42, solid=True)
    b("buttress", fir, (-57, 0, 34), (52, 60, 48), 19, solid=True)
    b("column", fir, (-57, 0, 88), (41, 44, 134), 19, solid=True)
    b("rib", fir, (-56, -20, 92), (17, 11, 106), 5.46)
    b("arm", fir, (-30, 0, 137), (88, 44, 42), 20, solid=True)
    b("collar", BLACK, (37, 0, 24), (25, 6), 2.94, solid=True)
    b("anvil", NICKEL, (37, 0, 33), (17, 12), 2.55, solid=True)
    b("seat", NICKEL, (37, 0, 41), (12, 4), 0.76, solid=True)
    for j, s in enumerate((-1, 1)):
        b(f"jaw_{j}", fir, (37 + 18 * s, 0, 130), (24, 41, 57), 10, solid=True)
        b(f"brace_{j}", fir, (37, s * 14, 130), (28, 13, 57), 6, solid=True)
    d.turn(
        "boss",
        BRASS,
        37,
        0,
        [(14, 94), (15, 95), (15, 101), (18, 102), (18, 105), (6, 105), (6, 94), (14, 94)],
    )
    d.turn(
        "guide",
        NICKEL,
        37,
        0,
        [(15, 157), (15, 163), (12, 165), (12, 174), (11, 175), (6, 175), (6, 157), (15, 157)],
    )
    b("stem", NICKEL, (37, 0, 123), (5, 147), 1, link="probe", grams=89)
    b("tip", NICKEL, (37, 0, 47), (10, 8), 1.25, link="probe", grams=17)
    b("cap", BRASS, (37, 0, 192), (10, 14), 1.91, link="probe", grams=13)
    b("handle", ink, (37, 0, 201), (21, 10), 4.87, link="probe", grams=36)
    b("crown", red, (37, 0, 205), (13, 3), 1.42, link="probe")
    b("drum", ink, (37, -32, 130), (91, 25, 91), 7, axis="y", solid=True)
    b("rim", NICKEL, (37, -44, 130), (88, 8, 88), 3.76, axis="y")
    b("dial", face, (37, -48, 130), (81, 3, 81), 1.4, axis="y")
    marks = []
    for j in range(81):
        a = j * pi / 48
        x = 37 + 37.5 * sin(a)
        z = 130 + 37.5 * cos(a)
        r = 1.16 if j % 4 == 0 else 0.47
        b(f"dot_{j}", ink, (x, -49.64, z), (r * 2, 0.55, r * 2), 0.26, axis="y")
        if j % 16 == 0:
            b(f"sign_{j}", face, (37 + 29 * sin(a), -49.54, 130 + 29 * cos(a)), (11, 0.62, 7), 0.29)
            marks.append(
                Marking(f"text_{j}", f"sign_{j}", str(j // 4), "front", (0.95, 0.94), style="key")
            )
    b("label", face, (37, -49.55, 116), (24, 0.66, 7), 0.31)
    marks.append(Marking("brand", "label", "BARLOW", style="key"))
    b("pointer", red, (37, -51.6, 143), (2.2, 1.4, 45), 0.67, link="needle", grams=2)
    b("tail", red, (37, -51.6, 122), (5, 1.5, 6), 0.67, link="needle", grams=0.85)
    b("button", BRASS, (37, -52, 130), (8, 6, 8), 2.9, axis="y")
    b("badge", ink, (-27, -46.6, 14), (63, 3, 12), 1.42)
    marks.append(Marking("range", "badge", "0 - 20 mm", style="key"))
    return Asset(
        "barlow_thickness_gauge",
        d.parts,
        [
            Joint(
                "probe",
                (0, 0, 1),
                0.020,
                (0.037, 0, 0.201),
                spring=Spring(145),
                damping=1.8,
                resistance=0.03,
            ),
            Joint(
                "needle",
                (0, 1, 0),
                5 * pi / 3,
                (0.037, -0.0516, 0.163),
                (0.037, -0.0516, 0.13),
                damping=0.001,
                resistance=0.002,
            ),
        ],
        sites=[
            Site("lift", "handle", ("lift", "release")),
            Site("measure", "tip", ("contact",)),
            Site("show", "pointer", ("turn",)),
        ],
        markings=marks,
    )


design = Original(
    "barlow_thickness_gauge",
    build,
    family="layout_tools",
    environment="workshop",
    interactions=("lift", "release", "measure", "contact", "turn"),
    materials=("steel", "brass", "rubber"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    fine_turning=True,
    coated_parts=("foot", "arm", "column"),
    notes="Barlow thickness gauge. Lift the contact up to 20 mm off the polished anvil. Studio synchronizes the pointer and gap and lets the spring return the probe. Native probe and pointer move independently. No automatic recognition of a workpiece or calibration.",
)
