from .bench import Bench, DrawingReview, blue, brass, ink, ivory, oak, steel

review = DrawingReview(
    "Lento cake leveler",
    "Set the horizontal wire height, then slide the wooden cake carriage through the frame. Retract to unload. No crumb or cutting simulation.",
    "finch_wire_egg_slicer",
    "A horizontal single-wire lift spans a translating circular board. Quince uses a pivoting vertical cut and a thickness fence.",
    ("steel", "wood", "polymer", "brass"),
)


def build():
    d = Bench()
    b = d.part
    d.feet(141, 209, 6, 26)
    b("base", blue, (0, 0, 13), (321, 449, 16), 7, solid=True)
    for i, s in enumerate((-1, 1)):
        b(f"track_{i}", steel, (s * 91, 0, 24), (14, 434, 9), 3, solid=True)
        b(f"column_{i}", steel, (s * 150, 0, 91), (15, 23, 144), 3, solid=True)
        b(f"post_{i}", blue, (s * 151, 0, 165), (16, 30, 12), 4, solid=True)
        b(f"guide_{i}", blue, (s * 136, 0, 66), (12, 30, 31), 3, link="height", mass=42)
        b(f"pin_{i}", brass, (s * 136, -16, 66), (9, 6, 9), 2, "y", "height")
        b(f"arm_{i}", steel, (s * 136, 0, 98), (9, 13, 71), 2, link="height", mass=23)
        for k in range(11):
            b(
                f"mark_{i}_{k}",
                ink,
                (s * 150, -12, 66 + 8 * k),
                (11 if k % 5 == 0 else 6, 1.5, 2),
                0.6,
            )
        b(f"shoe_{i}", ink, (s * 91, -105, 33), (22, 147, 8), 2, link="carriage", mass=48)
    b("wire", steel, (0, 0, 66), (269, 1, 1), 0.35, "x", "height", 2)
    b("yoke", blue, (0, 0, 134), (280, 19, 16), 5, link="height", mass=157)
    b("handle", ivory, (0, 0, 134), (116, 25, 25), 6, "x", "height", 51)
    b("board", oak, (0, -105, 44), (244, 244, 15), 5, "z", "carriage", 405)
    b("pull", blue, (0, -229, 42), (89, 28, 14), 4, link="carriage", mass=49)
    b("accent", brass, (0, -239, 49), (64, 4, 2), 0.8, link="carriage")
    d.motion("height", "handle", (0, 0, 1), 80, ("raise", "lower"), friction=4)
    d.motion("carriage", "pull", (0, 1, 0), 210, ("feed", "retract"))
    return d.model("lento_cake_leveler")
