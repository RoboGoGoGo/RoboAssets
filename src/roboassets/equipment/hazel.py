from .bench import Bench, DrawingReview, brass, ink, red, steel, walnut

review = DrawingReview(
    "Hazel lever nutcracker",
    "Lift the handle to open the jaw. Lower it over the serrated anvil. The nut and shell fracture are omitted.",
    "arbor_press",
    "A long offset lever closes a toothed jaw onto a stepped cradle. No sliding arbor or interchangeable dies.",
    ("wood", "steel", "brass"),
)


def build():
    d = Bench()
    b = d.part
    d.feet(82, 30)
    b("board", walnut, (0, 0, 16), (204, 84, 22), 7, solid=True)
    b("plinth", ink, (-55, 0, 30), (83, 60, 9), 3, solid=True)
    for i, s in enumerate((-1, 1)):
        b(f"post_{i}", red, (-81, s * 18, 48), (22, 10, 39), 4, solid=True)
        b(f"washer_{i}", brass, (-81, s * 24, 59), (18, 3, 18), 1, "y")
        b(f"bolt_{i}", ink, (-81, s * 26, 59), (9, 3, 9), 1, "y")
        for j in range(2):
            b(f"screw_{i}_{j}", brass, (-59 + j * 35, s * 23, 35), (7, 7, 2), 0.9, "z")
    b("anvil", steel, (-42, 0, 37), (40, 35, 7), 2, solid=True)
    for i in range(8):
        height = 2 + abs(i - 3.5) * 1.6
        b(
            f"serration_{i}",
            brass,
            (-59.5 + 5 * i, 0, 40 + height / 2),
            (4, 32, height),
            1.2,
            solid=True,
        )
    b("pin", steel, (-81, 0, 59), (9, 53, 9), 1, "y")
    b("beam", red, (-5, 0, 62), (167, 20, 13), 4, link="jaw", mass=160)
    b("head", ink, (-42, 0, 55), (36, 24, 8), 2, link="jaw", mass=62)
    for i in range(6):
        b(f"tooth_{i}", steel, (-57 + 6 * i, 0, 51), (4, 23, 4), 1.6, link="jaw", mass=2)
    b("collar", brass, (53, 0, 62), (12, 26, 26), 2, "x", "jaw", 9)
    b("handle", walnut, (102, 0, 62), (94, 29, 29), 8, "x", "jaw", 46)
    for i in range(4):
        b(f"band_{i}", ink, (118 + 5 * i, 0, 62), (2, 30, 30), 0.9, "x", "jaw")
    d.motion("jaw", "handle", (0, -1, 0), 58, ("lift", "crack"), pivot=(-81, 0, 59), friction=0.29)
    return d.model("hazel_lever_nutcracker")
