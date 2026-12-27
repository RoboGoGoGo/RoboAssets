from .bench import Bench, DrawingReview, ink, ivory, steel, walnut, yellow

review = DrawingReview(
    "Ribbon kitchen foil dispenser",
    "Turn the exposed roll to feed or rewind, then draw the yellow blade guard across the slotted rail. The fixed axle and captive roll are illustrative. Sheet deformation and severing are omitted.",
    "stretch_wrap_roll",
    "A horizontal foil reel rotates between raised end plates. A second carriage slides across a separate front guide.",
    ("wood", "steel", "polymer", "rubber"),
)


def build():
    d = Bench()
    b = d.part
    d.feet(163, 51)
    b("deck", walnut, (0, 0, 13), (365, 132, 17), 5, solid=True)
    for i, s in enumerate((-1, 1)):
        b(f"cheek_{i}", ivory, (s * 171, 17, 57), (18, 90, 78), 7, solid=True)
        b(f"cap_{i}", ink, (s * 181, 19, 75), (8, 36, 36), 3, "x")
        b(f"plug_{i}", yellow, (s * 186, 19, 75), (6, 19, 19), 2, "x")
        b(f"core_{i}", walnut, (s * 154, 19, 75), (13, 36, 36), 3, "x", "feed", 17)
        b(f"ring_{i}", ink, (s * 144, 19, 75), (6, 68, 68), 2, "x", "feed", 9)
        b(f"stop_{i}", ivory, (s * 171, -47, 31), (17, 34, 26), 4, solid=True)
    b("axle", steel, (0, 19, 75), (375, 12, 12), 2, "x")
    b("roll", steel, (0, 19, 75), (296, 66, 66), 2, "x", "feed", 269)
    b("seam", ivory, (0, 19, 108), (279, 1.5, 1), 0.4, link="feed")
    for i, y in enumerate((-57, -37)):
        b(f"guide_{i}", steel, (0, y, 29), (333, 13, 15), 3, solid=True)
    b("knife", ink, (-141, -47, 33), (14, 3, 16), 1, link="cut", mass=6)
    b("guard", yellow, (-141, -47, 44), (34, 32, 13), 4, link="cut", mass=25)
    for i in range(4):
        b(f"ridge_{i}", ink, (-150 + 6 * i, -47, 51), (2, 21, 2), 0.9, link="cut")
    d.motion("feed", "roll", (1, 0, 0), 360, ("feed", "rewind"), pivot=(0, 19, 75))
    d.motion("cut", "guard", (1, 0, 0), 282, ("cut", "return"))
    return d.model("ribbon_kitchen_foil_dispenser")
