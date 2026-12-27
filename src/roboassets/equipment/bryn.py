from .bench import Bench, DrawingReview, brass, ink, oak, steel, walnut

review = DrawingReview(
    "Bryn bagel guillotine",
    "Draw the bridge down to carry the blade through the upright cradle. Lift to clear the opening. Fixed shields and simulated blade travel only. Bread is omitted.",
    "bread_board",
    "A twin-channel vertical blade travels between cheeks above an open slot in the bagel cradle.",
    ("wood", "steel", "brass"),
)


def build():
    d = Bench()
    b = d.part
    d.feet(79, 43)
    b("footboard", walnut, (0, 0, 14), (199, 114, 18), 6, solid=True)
    for i, s in enumerate((-1, 1)):
        b(f"rail_{i}", oak, (0, s * 19, 29), (177, 30, 12), 2, solid=True)
        for k, x in enumerate((-47, -31, 31, 47)):
            b(
                f"cradle_{i}_{k}",
                oak,
                (x, s * 17, 36),
                (15, 26, 8 if abs(x) == 31 else 21),
                2,
                solid=True,
            )
        for j, x in enumerate((-79, 79)):
            b(f"tower_{i}_{j}", oak, (x, s * 17, 127), (21, 22, 214), 5, solid=True)
            b(f"guide_{i}_{j}", steel, (x, s * 6, 136), (14, 3, 185), 1, solid=True)
            for k in range(2):
                b(f"bolt_{i}_{j}_{k}", brass, (x, s * 28, 51 + 158 * k), (10, 3, 10), 1.3, "y")
        for j in range(4):
            b(f"guard_{i}_{j}", steel, (0, s * 29, 52 + 23 * j), (151, 5, 5), 1.5, "x", solid=True)
        b(f"rim_{i}", walnut, (0, s * 29, 140), (163, 10, 13), 3, solid=True)
    b("blade", steel, (0, 0, 186), (165, 3, 50), 1, link="cut", mass=157)
    b("edge", ink, (0, 0, 161), (162, 2, 3), 0.8, link="cut", mass=5)
    for i, s in enumerate((-1, 1)):
        b(f"slide_{i}", ink, (78 * s, 0, 223), (17, 7, 123), 2, link="cut", mass=45)
    b("back", walnut, (0, 0, 211), (165, 7, 11), 2, link="cut", mass=20)
    b("carrier", ink, (0, 0, 280), (166, 7, 13), 2, link="cut", mass=32)
    b("handle", walnut, (0, 0, 288), (128, 26, 25), 9, link="cut", mass=78)
    b("palm", ink, (0, 0, 300), (117, 20, 5), 2, link="cut")
    d.motion("cut", "handle", (0, 0, -1), 135, ("slice", "raise"), friction=6)
    return d.model("bryn_bagel_guillotine")
