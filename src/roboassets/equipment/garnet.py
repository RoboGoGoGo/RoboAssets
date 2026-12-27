from .bench import Bench, DrawingReview, brass, ink, ivory, red, steel, walnut

review = DrawingReview(
    "Garnet honey gate",
    "Swing the red gate to uncover the outlet above the jar shelf. Reverse to close. The pail and shelf are fixed. No viscosity or liquid simulation.",
    "dulce_syrup_station",
    "A face-sealing circular gate swings in front of an elevated spout. Dulce uses a vertically stroked pump.",
    ("steel", "brass", "wood", "rubber"),
)


def build():
    d = Bench()
    b = d.part
    d.feet(103, 110, 6, 25)
    b("plinth", walnut, (0, -16, 14), (235, 283, 18), 6, solid=True)
    for i, s in enumerate((-1, 1)):
        b(f"leg_{i}", ink, (90 * s, 25, 100), (25, 107, 170), 5, solid=True)
        b(f"bolt_{i}", brass, (90 * s, -29, 163), (13, 4, 13), 1.8, "y")
    b("shelf", steel, (0, -104, 26), (92, 92, 7), 2, "z", solid=True)
    b("floor", ink, (0, 25, 183), (222, 205, 16), 5, solid=True)
    d.turn(
        "pail",
        steel,
        0,
        25,
        [
            (0, 191),
            (93, 191),
            (98, 198),
            (104, 346),
            (108, 348),
            (108, 355),
            (101, 355),
            (96, 208),
            (0, 205),
        ],
    )
    b("tank_base", steel, (0, 25, 198), (184, 184, 13), 2, "z", solid=True)
    for i, z in enumerate((205, 332)):
        d.turn(f"strap_{i}", brass, 0, 25, [(97, z), (105, z), (105, z + 7), (97, z + 7), (97, z)])
    b("plate", brass, (0, -88, 229), (89, 33, 54), 8, solid=True)
    b("opening", ink, (0, -105, 229), (38, 2, 38), 0.8, "y")
    b("axle", steel, (-32, -111, 229), (8, 18, 8), 2, "y")
    b("cover", red, (0, -111, 229), (48, 8, 48), 3, "y", "gate", 63)
    b("lever", red, (11, -111, 229), (104, 8, 15), 3, link="gate", mass=40)
    b("cap", brass, (-32, -116, 229), (15, 7, 15), 2, "y", "gate")
    b("grip", walnut, (61, -115, 229), (41, 18, 20), 6, link="gate", mass=22)
    b("dot", ivory, (46, -125, 229), (6, 3, 6), 1, "y", "gate")
    d.motion(
        "gate", "grip", (0, -1, 0), 110, ("open", "seal"), pivot=(-32, -111, 229), friction=0.12
    )
    return d.model("garnet_honey_gate")
