from .bench import Bench, DrawingReview, brass, ink, oak, rubber, walnut

review = DrawingReview(
    "Cirque expanding trivet",
    "Spread the two halves to support a wider pan. Both combs ride in captive shoes on the center rails. Each has 26 mm of travel. No thermal transfer or pan is modeled.",
    "heat_trivet",
    "A sliding three-piece rack with overlapping fingers and a brass center bridge. The existing trivet has a fixed footprint.",
    ("wood", "brass", "rubber"),
)


def build():
    d = Bench()
    b = d.part
    d.feet(18, 58, 4, 14)
    for i, y in enumerate((-58, 58)):
        b(f"rail_{i}", brass, (0, y, 8), (123, 13, 8), 3, solid=True)
    b("cross", ink, (0, 0, 8), (24, 106, 8), 3, solid=True)
    for i, (name, s) in enumerate([("left", -1), ("right", 1)]):
        b(f"edge_{i}", walnut, (s * 73, 0, 15), (20, 164, 20), 5, link=name, mass=60)
        for j in range(5):
            y = -72 + 32 * j + 16 * i
            b(f"finger_{i}_{j}", oak, (s * 4, y, 21), (128, 12, 9), 3, link=name, mass=11)
        for j, y in enumerate((-58, 58)):
            b(f"strap_{i}_{j}", walnut, (s * 50, y, 14.7), (42, 20, 3.5), 1, link=name, mass=9)
            for k, side in enumerate((-1, 1)):
                b(
                    f"cheek_{i}_{j}_{k}",
                    brass,
                    (s * 34, y + 8.5 * side, 9),
                    (10, 3, 14),
                    1,
                    link=name,
                    mass=2,
                )
            b(f"keeper_{i}_{j}", brass, (s * 34, y, 2.4), (10, 20, 2.2), 0.8, link=name, mass=4)
            b(f"pin_{i}_{j}", brass, (s * 73, y, 25), (8, 8, 2), 0.9, "z", name)
            b(f"sole_{i}_{j}", rubber, (s * 73, y, 2.5), (16, 16, 5), 1, "z", name, 3)
        d.motion(name, f"edge_{i}", (s, 0, 0), 26, ("spread", "collapse"))
    return d.model("cirque_expanding_trivet")
