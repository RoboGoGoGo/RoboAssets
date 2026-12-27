from .bench import Bench, DrawingReview, brass, ink, oak, rubber, walnut

review = DrawingReview(
    "Scripta cookbook stand",
    "Slide the two weighted page fingers inward on separate tracks. Spread them to release the book. The upright slats and book ledge are fixed. Pages are omitted.",
    "book_press",
    "Two lateral page retainers ride in a brass channel on an open slat backrest. The book press uses a top platen.",
    ("wood", "brass", "rubber"),
)


def build():
    d = Bench()
    b = d.part
    d.feet(131, 56)
    b("base", walnut, (0, 0, 15), (314, 144, 21), 7, solid=True)
    b("ledge", oak, (0, -22, 32), (337, 54, 16), 4, solid=True)
    for i in range(7):
        h = 187 + 12 * (3 - abs(i - 3))
        b(f"rest_{i}", oak, (42 * i - 126, 11, 25 + h / 2), (36, 18, h), 6, solid=True)
        b(f"peg_{i}", brass, (42 * i - 126, 1, 170), (7, 4, 7), 1, "y")
    b("brace", walnut, (0, 27, 170), (303, 15, 25), 5, solid=True)
    b("rail", brass, (0, -54, 36), (312, 11, 9), 3, solid=True)
    for i, (s, name) in enumerate(((-1, "left"), (1, "right"))):
        x = s * 140
        b(f"stop_{i}", ink, (s * 156, -54, 37), (8, 18, 17), 2, solid=True)
        b(f"shoe_{i}", walnut, (x, -63, 36), (22, 6, 19), 2, link=name, mass=17)
        b(f"lip_{i}", brass, (x, -54, 44), (22, 18, 5), 1.9, link=name, mass=12)
        b(f"finger_{i}", brass, (x, -50, 95), (9, 9, 104), 2, "z", name, 67)
        b(f"tip_{i}", walnut, (x, -50, 147), (22, 22, 30), 8, "z", name, 14)
        b(f"cushion_{i}", rubber, (x, -36, 147), (19, 12, 19), 4, "y", name, 7)
        d.motion(name, f"tip_{i}", (-s, 0, 0), 114, ("retain", "release"))
    return d.model("scripta_cookbook_stand")
