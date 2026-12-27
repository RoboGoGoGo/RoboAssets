from .bench import Bench, DrawingReview, ivory, oak, steel, teal, walnut

review = DrawingReview(
    "Silken tofu press",
    "Load the slatted mold through the 58 mm opening. Lower the weighted follower along the rear guides. Draw the drip tray forward independently. No curd or water dynamics. The frame stays fixed.",
    "tofu_block",
    "A slatted drain box with a weighted fitted lid and a separate lipped collection drawer.",
    ("wood", "steel", "ceramic"),
)


def build():
    d = Bench()
    b = d.part
    d.feet(97, 65, 5, 20)
    b("bottom", walnut, (0, 0, 10), (222, 157, 10), 3, solid=True)
    for i, s in enumerate((-1, 1)):
        b(f"runner_{i}", oak, (101 * s, 0, 36), (18, 155, 46), 3, solid=True)
        b(f"retainer_{i}", steel, (s * 89, 0, 48), (10, 146, 3), 1, solid=True)
        b(f"end_{i}", oak, (96 * s, 0, 95), (19, 150, 82), 4, solid=True)
        for k in range(6):
            b(f"slat_{i}_{k}", oak, (0, 69 * s, 66 + 12 * k), (182, 12, 10), 2, solid=True)
        for k in range(2):
            b(f"strap_{i}_{k}", teal, (75 * (-1) ** k, 76 * s, 96), (14, 4, 73), 1.7, solid=True)
            for j in range(2):
                b(
                    f"bolt_{i}_{k}_{j}",
                    steel,
                    (75 * (-1) ** k, 78 * s, 70 + j * 52),
                    (7, 3, 7),
                    1,
                    "y",
                )
    for i in range(16):
        b(f"drain_{i}", walnut, (-82.5 + i * 11, 0, 58), (8, 142, 6), 1.4, solid=True)
    b("plate", ivory, (0, 0, 200), (169, 122, 12), 3, link="weight", mass=368)
    b("ballast", teal, (0, 0, 218), (137, 94, 27), 6, link="weight", mass=824)
    for i, x in enumerate((-35, 35)):
        b(f"riser_{i}", steel, (x, 0, 247), (10, 10, 38), 2, "z", "weight", 18)
    b("bridge", oak, (0, 0, 268), (98, 22, 22), 7, "x", "weight", 38)
    # Extend the followers behind the mold, leaving the grip clear at the front.
    for i, s in enumerate((-1, 1)):
        x = 96 * s
        b(f"footing_{i}", walnut, (x, 84, 107), (19, 35, 45), 4, solid=True)
        b(f"rail_{i}", steel, (x, 95, 206), (12, 12, 192), 2, solid=True)
        b(f"stop_{i}", teal, (x, 95, 304), (20, 20, 10), 3, solid=True)
        b(f"stem_{i}", steel, (s * 53, 30, 254), (12, 12, 58), 2, link="weight", mass=30)
        b(f"brace_{i}", teal, (s * 53, 63, 281), (17, 75, 14), 3, link="weight", mass=29)
        b(f"shoe_{i}", teal, (s * 71, 95, 281), (35, 35, 18), 3, link="weight", mass=31)
        for j, y in enumerate((83, 107)):
            b(f"flange_{i}_{j}", teal, (s * 95, y, 281), (25, 9, 18), 2, link="weight", mass=9)
    b("tray", steel, (0, -2, 19), (180, 144, 5), 2, link="drain", mass=138)
    for i, s in enumerate((-1, 1)):
        b(f"lip_{i}", steel, (s * 88, -2, 33), (4, 144, 25), 1.5, link="drain", mass=16)
        b(f"rim_{i}", steel, (0, -2 + s * 70, 33), (175, 4, 25), 1.5, link="drain", mass=18)
    b("pull", teal, (0, -83, 32), (70, 23, 17), 5, link="drain", mass=21)
    b("trim", oak, (0, -95, 32), (50, 3, 9), 1.3, link="drain")
    d.motion("weight", "bridge", (0, 0, -1), 131, ("press", "lift"), friction=16)
    d.motion("drain", "pull", (0, -1, 0), 104, ("pull", "return"))
    return d.model("silken_tofu_press")
