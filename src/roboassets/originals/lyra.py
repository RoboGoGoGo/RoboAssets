"""Lyra optical rail with integral color, resolution and registration targets."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..refrigerators import GLASS
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    ash = Finish((156, 88, 48), 0.39, 0, "oak_cross")
    ink = Finish((36, 42, 56), 0.33, 0.4)
    ivory = Finish((224, 222, 207), 0.47)
    blue = Finish((36, 135, 167), 0.3)
    for i, x in enumerate((-140, 140)):
        b(f"pad_{i}", RUBBER, (x, 1, 3), (22, 112, 6), 2.9, solid=True)
        b(f"cheek_{i}", ash, (x * 1.08, 0, 31), (24, 149, 52), 8, solid=True)
    b("lamp_house", ink, (0, 0, 27), (284, 137, 42), 7, solid=True)
    b("diffuser", Finish((196, 202, 204), 0.23), (0, 0, 49), (273, 86, 6), 2.9, solid=True)
    b("scale", NICKEL, (0, -55, 49), (265, 15, 5), 2)
    centers = (-96, -32, 32, 96)
    for i in range(49):
        b(
            f"division_{i}",
            BLACK,
            (-96 + 4 * i, -55, 51.6),
            (1.2 if i % 16 == 0 else 0.6, 11 if i % 4 == 0 else 6, 0.28),
            0.12,
        )
    labels = []
    for i, x in enumerate(centers):
        for j, sign in enumerate((-1, 1)):
            b(f"mount_{i}_{j}", ivory, (x, sign * 19, 53), (50, 12, 2), 0.7)
            b(f"gate_{i}_{j}", ivory, (x + sign * 22, 0, 53), (6, 27, 2), 0.6)
        b(f"index_{i}", ink, (x, -19, 54.1), (12, 8, 0.4), 0.15)
        marks = Marking(f"number_{i}", f"index_{i}", str(i + 1), "top", (0.69, 0.84), style="key")

        labels.append(marks)
    # Four permanently printed test patterns.
    for i, c in enumerate(
        [(7, 116, 171), (36, 147, 74), (233, 193, 23), (208, 91, 33), (162, 37, 44), (145, 52, 130)]
    ):
        b(f"spectrum_{i}", Finish(c, 0.38), (-111 + i * 6, 0, 52.23), (5.8, 23, 0.44), 0.16)
    for i in range(12):
        b(
            f"pair_{i}",
            BLACK,
            (-48 + 4 * i - 0.1 * i * i, 0, 52.18),
            (1.97 - 0.125 * i, 22, 0.34),
            0.13,
        )
    for i in range(5):
        b(
            f"step_{i}",
            Finish((34 + i * 36,) * 3, 0.42),
            (18 + i * 7, 0, 52.23),
            (6.8, 23, 0.44),
            0.16,
        )
    for i in range(3):
        r = 3 + i * 4
        d.turn(
            f"target_{i}",
            ink,
            96,
            0,
            [(r, 52.03), (r, 52.36), (r - 0.74, 52.36), (r - 0.74, 52.03), (r, 52.03)],
        )
    b("hair", BLACK, (96, 0, 52.49), (34, 0.46, 0.23))
    b("cross", BLACK, (96, 0, 52.5), (0.46, 24, 0.24))
    # Carriage supported on a rear guide. Lens has an open, stepped metal bezel.
    for i, x in enumerate((-132, 132)):
        b(f"seat_{i}", ink, (x, 54, 64), (16, 24, 41), 5, solid=True)
    b("rail", NICKEL, (0, 54, 73), (262, 12, 12), 2, axis="x", solid=True)
    b("truck", ink, (-96, 54, 73), (42, 28, 26), 6, link="carriage")
    b("bridge", ink, (-96, 34, 72), (19, 31, 12), 4, link="carriage", grams=32)
    b("grip", blue, (-96, 54, 88), (35, 22, 11), 5, link="carriage", grams=20)
    for i in range(5):
        b(f"rib_{i}", ink, (-108 + i * 6, 54, 93.4), (2, 15, 1.1), 0.51, link="carriage")
    for key, z, r, h, c in (
        ("bezel", 63, 29, 17, ink),
        ("lip", 79, 30, 4, BRASS),
        ("shade", 82, 28, 6, ink),
    ):
        path = [
            (r - 1, z),
            (r, z + 1),
            (r, z + h - 1),
            (r - 1, z + h),
            (23, z + h),
            (22, z + h - 1),
            (22, z + 1),
            (23, z),
            (r - 1, z),
        ]
        d.parts.append(Part.revolved(key, [metres(v) for v in path], c, "carriage", xy=(-0.096, 0)))
    b("lens", GLASS, (-96, 0, 77), (22.4, 7), 3.4, link="carriage", grams=63)
    b("pointer", BRASS, (-96, -42, 66), (4, 36, 4), 1.8, link="carriage", grams=8)
    b("tip", blue, (-96, -55, 61), (4, 12), 1.8, link="carriage", grams=6)
    joints = [
        Joint("carriage", (1, 0, 0), 0.192, (-0.096, 0.054, 0.093), damping=1.7, resistance=0.37)
    ]
    sites = [Site("align", "grip", ("slide",))]
    b("display", BLACK, (0, -69, 27), (85, 3, 26), 1.45)
    labels.append(Marking("status", "display", "OFF", style="display"))
    for key, x, mat, label in (
        ("power", -106, blue, "ON"),
        ("level", -66, ivory, "LVL"),
        ("back", 66, ivory, "L"),
        ("next", 106, ivory, "R"),
    ):
        b(key + "_rim", NICKEL, (x, -69, 27), (30, 4, 30), 1.9, axis="y")
        b(key + "_cap", mat, (x, -73, 27), (24, 11, 24), 3.5, axis="y", link=key, grams=7)
        labels.append(
            Marking(key + "_legend", key + "_cap", label, "front", (0.73, 0.48), style="key")
        )
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.004,
                metres((x, -78.5, 27)),
                damping=0.51,
                resistance=0.042,
                spring=Spring(500, rest=-0.0008),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
    return Asset("lyra_slide_viewer", d.parts, joints, sites=sites, markings=labels)


design = Original(
    "lyra_slide_viewer",
    build,
    family="electronics",
    environment="workplace",
    interactions=("press", "slide", "inspect"),
    materials=("steel", "wood", "glass"),
    mechanisms=("slide",),
    mapped=True,
    fine_turning=True,
    coated_parts=("lamp_house", "truck"),
    notes="Lyra illuminated target viewer. Switch on the diffuser and set its level. Align the lens manually or use the stepping keys for the four fixed test targets. Studio reports alignment at each index. The glass has no simulated optical magnification. The carriage runs on an ideal guide.",
)
