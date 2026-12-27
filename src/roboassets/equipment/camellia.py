from .bench import Bench, DrawingReview, brass, ivory, steel, teal, walnut

review = DrawingReview(
    "Camellia tea sachet wringer",
    "Slide the right jaw toward the slotted back to squeeze a sachet. Slide the captive cup forward to the brass stops. No tea, bag deformation or fluid simulation.",
    "tea_strainer",
    "A horizontal wringing jaw travels over a slatted drain with a captive collection cup below.",
    ("ceramic", "steel", "wood", "brass"),
)


def build():
    d = Bench()
    b = d.part
    d.feet(71, 46)
    b("base", teal, (0, 0, 12), (166, 107, 15), 4, solid=True)
    for i, s in enumerate((-1, 1)):
        b(f"post_{i}", teal, (s * 65, 0, 63), (18, 61, 96), 5, solid=True)
        b(f"arm_{i}", brass, (0, s * 32, 108), (153, 9, 11), 3, solid=True)
    for i in range(9):
        b(f"drip_{i}", steel, (-55 + 7 * i, 0, 109), (4, 64, 6), 1, solid=True)
    for i in range(7):
        b(f"screen_{i}", steel, (-46, -24 + 8 * i, 145), (7, 5, 74), 1.8, solid=True)
    b("crown", teal, (-46, 0, 181), (10, 64, 11), 3, solid=True)
    b("pad", ivory, (3, 0, 148), (12, 52, 68), 4, link="squeeze", mass=78)
    b("ram", steel, (43, 0, 148), (77, 12, 12), 2, "x", "squeeze", mass=62)
    b("grip", walnut, (91, 0, 148), (34, 52, 52), 13, "x", "squeeze", 34)
    for i, y in enumerate((-24, 24)):
        b(f"support_{i}", brass, (28, y, 138), (11, 10, 54), 2, solid=True)
    for i, s in enumerate((-1, 1)):
        b(f"cheek_{i}", teal, (28, 10 * s, 148), (17, 6, 25), 2, solid=True)
        b(f"guide_{i}", teal, (28, 0, 148 + 10 * s), (17, 16, 6), 2, solid=True)
    b("top", teal, (28, 0, 164), (16, 55, 12), 3, solid=True)
    b("rest", teal, (-20, -73, 12), (88, 72, 15), 4, solid=True)
    for i, x in enumerate((-51, 11)):
        b(f"slide_{i}", brass, (x, -35, 20), (6, 125, 1), 0.4, solid=True)
        b(f"support_pad_{i}", teal, (x, -92, 4), (19, 19, 8), 2, "z", solid=True)
    # Capture the flared base below narrow lips with 0.5 mm vertical play.
    for i, s in enumerate((-1, 1)):
        b(f"rail_{i}", brass, (-20 + s * 35.25, -31, 24.5), (1.5, 134, 11), 0.5, solid=True)
        b(f"keeper_{i}", brass, (-20 + s * 34.25, -31, 29.5), (3.5, 134, 3), 0.7, solid=True)
    for i, y in enumerate((-99, 36)):
        b(f"stop_{i}", brass, (-20, y, 22.5), (70, 4, 7), 1, solid=True)
    b("cup", ivory, (-20, 0, 24), (68, 68, 7), 3, None, "cup_slide", 41)
    for i, k in enumerate((-1, 1)):
        b(f"side_{i}", ivory, (-20 + k * 29, 0, 46), (6, 59, 43), 2, link="cup_slide", mass=27)
        b(f"wall_{i}", ivory, (-20, k * 29, 46), (61, 6, 43), 2, link="cup_slide", mass=27)
    b("pull", walnut, (-20, -45, 50), (40, 32, 14), 5, link="cup_slide", mass=14)
    d.motion("squeeze", "grip", (-1, 0, 0), 37, ("press", "release"))
    d.motion("cup_slide", "pull", (0, -1, 0), 63, ("pull", "return"))
    return d.model("camellia_tea_sachet_wringer")
