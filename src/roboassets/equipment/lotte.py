from .bench import Bench, DrawingReview, brass, ink, ivory, steel, teal

review = DrawingReview(
    "Lotte fry cutter",
    "Advance the pusher to pass its fingers through the fixed cutting grid. Retract to load the open trough. Food and blade forces are omitted.",
    "pbr_idealisk_potato_press",
    "A horizontal 5 × 5 pusher interleaves with a matching open die. Maris uses a vertical platen over a fine lattice.",
    ("steel", "polymer", "rubber"),
)


def build():
    d = Bench()
    b = d.part
    d.feet(119, 49)
    b("bed", teal, (0, 0, 17), (269, 116, 24), 7, solid=True)
    b("channel", steel, (10, 0, 31), (232, 82, 5), 2, solid=True)
    for i, s in enumerate((-1, 1)):
        b(f"wall_{i}", teal, (16, 43 * s, 59), (228, 7, 64), 3, solid=True)
        b(f"rim_{i}", steel, (10, 44 * s, 91), (217, 9, 6), 2, solid=True)
        b(f"cheek_{i}", teal, (119, 46 * s, 76), (20, 14, 100), 4, solid=True)
        b(f"shoe_{i}", ink, (-102, s * 44, 98), (26, 21, 12), 3, solid=True)
        b(f"front_{i}", ink, (81, s * 48, 98), (15, 15, 12), 3, solid=True)
        b(f"shaft_{i}", steel, (-22, 47 * s, 101), (208, 7, 7), 2, "x", solid=True)
        for j in range(2):
            b(f"pin_{i}_{j}", brass, (119, 54 * s, 54 + 60 * j), (8, 3, 8), 1, "y")
    b("lintel", teal, (119, 0, 119), (20, 89, 14), 4, solid=True)
    for i in range(6):
        b(f"vertical_{i}", steel, (116, -37.5 + 15 * i, 73), (12, 1.4, 79), 0.5, solid=True)
        b(f"horizontal_{i}", steel, (116, 0, 35.5 + 15 * i), (12, 80, 1.4), 0.5, solid=True)
    b("platen", ivory, (-79, 0, 73), (13, 75, 75), 3, link="feed", mass=85)
    for i in range(5):
        for j in range(5):
            b(
                f"peg_{i}_{j}",
                ivory,
                (-63, -30 + 15 * i, 43 + 15 * j),
                (21, 11, 11),
                1.7,
                link="feed",
                mass=2,
            )
    b("guide_bar", ink, (-79, 0, 112), (18, 108, 10), 3, link="feed", mass=21)
    for i, s in enumerate((-1, 1)):
        b(f"slide_{i}", steel, (-79, 55 * s, 109), (16, 6, 8), 2, link="feed", mass=7)
    b("stalk", ink, (-79, 0, 127), (17, 30, 45), 4, link="feed", mass=50)
    b("grip", teal, (-79, 0, 151), (28, 112, 28), 7, "y", "feed", 80)
    for i in range(5):
        b(f"rib_{i}", ink, (-79, 12 * i - 24, 151), (29, 6, 29), 2, "y", "feed")
    d.motion("feed", "grip", (1, 0, 0), 178, ("push", "retract"))
    return d.model("lotte_fry_cutter")
