"""Vellum illuminated drawing board with parallel straightedge and two hold-downs."""

from math import radians

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    blue = Finish((22, 56, 82), 0.29, 0.21)
    teal = Finish((33, 134, 151), 0.23, 0.13)
    cream = Finish((222, 223, 209), 0.34)
    glass = Finish((175, 204, 211), 0.17, 0.19)
    orange = Finish((235, 126, 35), 0.32)
    b("plinth", blue, (0, 0, 14), (577, 430, 19), 8, solid=True)
    for i, x in enumerate((-251, 251)):
        b(f"pad_{i}", RUBBER, (x, 0, 3), (42, 383, 6), 2.9, solid=True)
        b(f"runner_{i}", NICKEL, (x, 8, 27), (13, 361, 8), 3.5, solid=True)
        b(f"groove_{i}", BLACK, (x, 8, 31), (5, 359, 1), 0.45)
        for j, y in enumerate((-174, 189)):
            b(f"stop_{i}_{j}", blue, (x, y, 34), (31, 16, 23), 5, solid=True)
            b(f"bolt_{i}_{j}", NICKEL, (x, y, 46), (4, 2.5), 1)
    b("rim", BLACK, (0, 12, 25), (473, 353, 5), 2.3, solid=True)
    b("paper", cream, (0, 12, 27.7), (463, 343, 2.8), 1.35, solid=True)
    b("diffuser", glass, (0, 12, 29.1), (440, 320, 1.4), 0.65, solid=True)
    for i in range(31):
        b(f"index_{i}", blue, (-223, 10 * i - 145, 29.15), (5 if i % 5 else 7, 0.75, 0.29), 0.1)
    # Gauge edge starts at y=-145. The two bearing shoes straddle the guide channels.
    b("blade", teal, (0, -132, 34), (496, 26, 6), 2.7, link="rule", grams=143)
    b("lip", NICKEL, (0, -141, 36.9), (477, 8, 1), 0.46, link="rule")
    for i in range(45):
        b(
            f"division_{i}",
            BLACK,
            (-220 + 10 * i, -142, 37.45),
            (0.66, 6 if i % 5 == 2 else 3, 0.25),
            0.1,
            link="rule",
        )
    for i, x in enumerate((-251, 251)):
        b(f"carriage_{i}", cream, (x, -132, 38.6), (35, 53, 14), 6, link="rule", grams=37)
        b(f"grip_{i}", orange, (x, -132, 48), (14, 41, 9), 4.4, link="rule", grams=14)
        for j in range(5):
            b(f"ridge_{i}_{j}", blue, (x, -144 + j * 6, 52.55), (9, 1.5, 0.75), 0.34, link="rule")
    joints = [Joint("rule", (0, 1, 0), 0.280, (-0.251, -0.132, 0.052), damping=2, resistance=0.65)]
    sites = [Site("guide", "grip_0", ("slide",))]
    # Two independent finger clamps engage the rear margin. Short raised tails provide leverage.
    for name, x in (("left", -127), ("right", 127)):
        for i, sign in enumerate((-1, 1)):
            b(f"{name}_cheek_{i}", teal, (x + sign * 39, 191, 32), (13, 26, 19), 6, solid=True)
        b(name + "_pin", NICKEL, (x, 191, 41), (92, 9, 9), 2, axis="x")
        b(name + "_barrel", blue, (x, 191, 41), (63, 16, 16), 3, link=name, axis="x", grams=23)
        b(name + "_jaw", blue, (x, 181, 39), (62, 32, 6), 2.6, link=name, grams=18)
        b(name + "_pad", RUBBER, (x, 170, 33.5), (59, 9, 7), 3, link=name, grams=8)
        b(name + "_tab", orange, (x, 204, 42), (42, 19, 8), 3.8, link=name, grams=11)
        joints.append(
            Joint(
                name,
                (-1, 0, 0),
                radians(39),
                metres((x, 204, 46)),
                metres((x, 191, 41)),
                damping=0.022,
                resistance=0.044,
            )
        )
        sites.append(Site(name + "_release", name + "_tab", ("press", "release")))
    b("controls", BLACK, (167, -189, 24), (201, 40, 6), 2.9)
    b("display", blue, (116, -189, 27), (78, 29, 2), 0.9)
    b("signature", teal, (-160, -189, 24), (143, 29, 3), 1.45)
    marks = [
        Marking("model", "signature", "VELLUM / A3", "top", (0.9, 0.73), style="badge"),
        Marking("level", "display", "OFF", "top", (0.86, 0.79), style="display"),
    ]
    for key, x, mat, text in (("light", 188, orange, "ON"), ("level", 236, cream, "LV")):
        b(key + "_cap", mat, (x, -189, 37), (37, 31, 16), 7, link=key, grams=22)
        marks.append(Marking(key + "_label", key + "_cap", text, "top", (0.8, 0.65), style="key"))
        joints.append(
            Joint(
                key,
                (0, 0, -1),
                0.005,
                metres((x, -189, 45)),
                spring=Spring(540, rest=-0.001),
                damping=0.6,
                resistance=0.09,
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",)))
    return Asset("vellum_tracing_board", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "vellum_tracing_board",
    build,
    family="electronics",
    environment="office",
    interactions=("slide", "press", "release", "illuminate"),
    materials=("polymer", "steel", "glass"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    coated_parts=("plinth", "blade", "signature"),
    notes="Vellum light table. Lift either rear paper clamp, move the parallel rule, switch the panel on and choose the brightness. Nominal travel in mm. No loose paper, pencil, drawing or optical transmission simulation.",
)
