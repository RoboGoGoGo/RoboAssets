"""Dapple. A four-cell soil blocker with a lift-off die."""

from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original


def build():
    d = Drawing()
    b = d.block
    moss = Finish((45, 90, 64), 0.31, 0.57)
    paint = Finish((202, 117, 50), 0.28, 0.29)
    steel = Finish((128, 137, 140), 0.34, 0.81, "brushed")
    beech = Finish((207, 159, 98), 0.43, 0, "oak_cross")
    for i, x in enumerate((-127, 127)):
        b(f"tread_{i}", RUBBER, (x, 0, 4), (34, 130, 8), 3.9, solid=True)
    b("table", moss, (0, 0, 15), (331, 151, 16), 7.9, solid=True)
    b("bed", steel, (0, -9, 24), (235, 113, 4), 1.9, solid=True)
    for i, s in enumerate((-1, 1)):
        x = 141 * s
        b(f"socket_{i}", moss, (x, 0, 33), (30, 43, 22), 5, solid=True)
        b(f"post_{i}", NICKEL, (x, 0, 91), (7, 113), 2, solid=True)
        b(f"cap_{i}", BLACK, (x, 0, 145), (11, 8), 2)
        # Four bearing faces around the fixed post keep the die captive.
        for j, t in enumerate((-1, 1)):
            b(f"ear_{i}_{j}", steel, (x + 11 * t, 0, 56), (6, 26, 20), 1.8, link="mold", grams=21)
            b(f"guide_{i}_{j}", steel, (x, 11 * t, 56), (17, 6, 20), 1.8, link="mold", grams=14)
        b(f"tie_{i}", moss, (122 * s, 0, 56), (22, 21, 18), 3, link="mold", grams=32)
        b(f"branch_{i}", paint, (91 * s, -42, 58), (14, 36, 13), 3, link="mold", grams=19)
        b(f"column_{i}", moss, (s * 82, 67, 148), (24, 26, 252), 5, solid=True)
        b(f"rail_{i}", NICKEL, (s * 82, 51, 185), (17, 8, 174), 3, solid=True)
        b(f"shoe_{i}", BLACK, (s * 82, 39, 224), (28, 15, 63), 4, link="press", grams=58)
        b(f"bridge_{i}", moss, (s * 82, 16, 237), (28, 43, 21), 4, link="press", grams=42)
        b(f"stud_{i}", NICKEL, (s * 83, 0, 249), (6, 24), 1.92, link="press")
    b("stop", moss, (0, 66, 273), (189, 28, 11), 4.9, solid=True)
    for i, y in enumerate((-27, 27)):
        b(f"face_{i}", moss, (0, y, 55), (223, 4, 56), 1.65, link="mold", grams=98)
    for j in range(5):
        b(f"web_{j}", steel, (-109 + 54.5 * j, 0, 55), (4, 51, 56), 1.45, link="mold", grams=41)
    b("bail", paint, (0, -60, 58), (194, 13, 13), 3, axis="x", link="mold", grams=74)
    b("grip", RUBBER, (0, -60, 58), (117, 20, 20), 4, axis="x", link="mold", grams=48)
    b("badge", BLACK, (0, -29, 73), (93, 3, 15), 1.3, link="mold")
    # Separate punches can travel between the partitions at any die height.
    for i, x in enumerate((-81.75, -27.25, 27.25, 81.75)):
        b(f"foot_{i}", steel, (x, 0, 154), (48, 48, 8), 2.4, link="press", grams=90)
        b(f"dimple_{i}", BLACK, (x, 0, 146), (6, 11), 2.8, link="press", grams=5)
        b(f"bolt_{i}", BLACK, (x, 0, 160), (11, 7), 1.4, link="press")
        b(f"ram_{i}", NICKEL, (x, 0, 193), (7, 74), 2, link="press", grams=45)
    b("carrier", moss, (0, 0, 237), (199, 30, 21), 4, link="press", grams=151)
    b("palm", beech, (0, 0, 261), (200, 28, 28), 12, axis="x", link="press", grams=118)
    return Asset(
        "dapple_soil_blocker",
        d.parts,
        [
            Joint("press", (0, 0, -1), 0.086, (0, 0, 0.27), damping=11, resistance=12),
            Joint("mold", (0, 0, 1), 0.055, (0, -0.067, 0.058), damping=7, resistance=9),
        ],
        sites=[Site("pack", "palm", ("push", "pull")), Site("strip", "grip", ("lift", "lower"))],
        markings=[Marking("brand", "badge", "DAPPLE   /   4", style="key")],
    )


design = Original(
    "dapple_soil_blocker",
    build,
    family="plant_propagation",
    environment="greenhouse",
    interactions=("press", "lift", "lower", "pull", "push"),
    materials=("steel", "wood", "rubber"),
    mechanisms=("slide",),
    mapped=True,
    fine_turning=True,
    coated_parts=("carrier", "face_0", "face_1"),
    notes="Dapple soil blocker. Push the wooden bar to lower four dimpled punches together. Raise the mold by the front grip to strip the blocks, then raise the punches. Independent captive slides. The bed stays fixed. Soil, deformation, release adhesion and seed placement are omitted.",
)
