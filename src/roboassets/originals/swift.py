"""Swift overhead camera arm for repeatable horizontal arc moves."""

from math import radians

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    metal = Finish((92, 101, 106), 0.3, 0.83, "brushed")
    teal = Finish((18, 93, 100), 0.29, 0.46)
    lime = Finish((218, 188, 66), 0.3)
    glass = Finish((28, 58, 84), 0.09, 0.51)
    b("foot", RUBBER, (0, 0, 6), (132, 12), 5, solid=True)
    b("disk", metal, (0, 0, 22), (142, 22), 9, solid=True)
    b("boss", teal, (0, 0, 40), (118, 22), 8, solid=True)
    b("collar", BLACK, (0, 0, 71), (63, 53), 9, solid=True)
    b("post", metal, (0, 0, 241), (36, 342), 7, solid=True)
    for i, z in enumerate((105, 361, 369)):
        b(f"band_{i}", BLACK, (0, 0, z), (38, 5), 2.4)
    b("drive", teal, (0, 0, 409), (61, 58), 11, solid=True)
    b("index", NICKEL, (0, 0, 443), (56, 12), 5, solid=True)
    b("rotor", BLACK, (0, 0, 494), (52, 88), 6, link="sweep", grams=719)
    b("wheel", teal, (0, 0, 542), (59, 22), 7, link="sweep", grams=92)
    b("bolt", NICKEL, (0, 0, 553), (24, 6), 2.9, link="sweep")
    b("arrow", lime, (34, 0, 553), (34, 8, 2), 0.9, link="sweep")
    for i, y in enumerate((-25, 25)):
        b(f"tube_{i}", metal, (122, y, 492), (687, 22, 22), 4, axis="x", link="sweep", grams=164)
        for j, x in enumerate((-133, 63, 400)):
            b(
                f"coupler_{i}_{j}",
                BLACK,
                (x, y, 492),
                (28, 29, 29),
                5,
                axis="x",
                link="sweep",
                grams=41,
            )
    b("brace", teal, (244, 0, 492), (38, 75, 31), 6, link="sweep", grams=106)
    b("weight", BLACK, (-184, 0, 492), (80, 103, 99), 15, link="sweep", grams=1480)
    for i, x in enumerate((-205, -186, -167)):
        b(f"ridge_{i}", metal, (x, 0, 492), (8, 105, 101), 3.8, link="sweep")
    b("end", teal, (447, 0, 491), (71, 87, 47), 8, link="sweep", grams=186)
    b("clamp", NICKEL, (447, 0, 463), (32, 15), 3, link="sweep", grams=41)
    b("camera", BLACK, (447, 0, 418), (110, 94, 83), 13, link="sweep", grams=317)
    b("sensor", teal, (447, 0, 379), (43, 17), 6, link="sweep", grams=49)
    b("barrel", metal, (447, 0, 347), (35, 52), 4, link="sweep", grams=99)
    b("lens", glass, (447, 0, 319), (31, 9), 3.8, link="sweep")
    for i in range(5):
        b(f"ring_{i}", BLACK, (447, 0, 330 + 6 * i), (38, 5), 1.9, link="sweep")
    for i in range(6):
        b(f"vent_{i}", metal, (502, 0, 397 + i * 8), (2, 55, 3), 0.94, link="sweep")
    b("tally", lime, (447, -47, 434), (29, 4, 9), 1.8, link="sweep")
    b("plate", metal, (447, -47, 410), (71, 3, 18), 1.45, link="sweep")
    b("controller", teal, (0, -96, 89), (192, 77, 89), 16, solid=True)
    b("control_face", BLACK, (0, -134, 89), (167, 6, 71), 2.9)
    b("display", Finish((14, 33, 39), 0.15), (0, -138, 104), (133, 4, 28), 1.9)
    marks = [
        Marking("name", "plate", "SWIFT", style="badge"),
        Marking("status", "display", "0 DEG", style="display"),
    ]
    joints = [
        Joint(
            "sweep",
            (0, 0, -1),
            radians(126),
            (0.447, 0, 0.49),
            (0, 0, 0.494),
            damping=0.26,
            resistance=0.14,
        )
    ]
    sites = [Site("aim", "end", ("turn",))]
    for key, x, mat, label in (
        ("mark_a", -60, NICKEL, "A"),
        ("mark_b", -20, NICKEL, "B"),
        ("go", 20, lime, "GO"),
        ("stop", 60, teal, "X"),
    ):
        b(key + "_cap", mat, (x, -141, 72), (32, 14, 23), 5, link=key, grams=14)
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.005,
                metres((x, -148, 72)),
                damping=0.65,
                resistance=0.075,
                spring=Spring(475, rest=-0.001),
            )
        )
        marks.append(Marking(key + "_icon", key + "_cap", label, "front", (0.7, 0.6), style="key"))
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
    return Asset("swift_arc_camera", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "swift_arc_camera",
    build,
    family="electronics",
    environment="workplace",
    interactions=("turn", "press", "stop"),
    materials=("steel", "glass", "rubber"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    coated_parts=("drive", "controller", "camera", "brace", "end"),
    notes="Swift arc camera. Aim with Sweep, store A and B, and alternate between them with Go. Stop holds position. Manual aim interrupts powered movement. The lens points down. Studio simulates motion and position only. No recording or image generation.",
)
