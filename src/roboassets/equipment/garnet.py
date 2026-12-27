from .bench import Bench, DrawingReview, brass, ink, ivory, red, steel, walnut

review = DrawingReview(
    "Garnet honey gate",
    "Swing the red gate to uncover the outlet above the jar shelf. Reverse to close. The rectangular settling tank, 28 mm square outlet and jar shelf are fixed. No viscosity or liquid simulation.",
    "dulce_syrup_station",
    "A pivoting round shutter covers a square through-port in the front wall of a settling tank. Dulce uses a vertically stroked pump.",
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
    b("tank_base", steel, (0, 25, 197), (208, 196, 12), 4, solid=True)
    b("back", steel, (0, 119, 274), (208, 8, 161), 3, solid=True)
    for i, s in enumerate((-1, 1)):
        b(f"flank_{i}", steel, (100 * s, 25, 274), (8, 185, 161), 3, solid=True)
        b(f"front_{i}", steel, (59 * s, -69, 274), (90, 8, 161), 2, solid=True)
        b(f"rim_{i}", brass, (100 * s, 25, 353), (15, 197, 9), 3, solid=True)
        b(f"lip_{i}", brass, (0, 25 + s * 94, 353), (204, 15, 9), 3, solid=True)
        b(f"band_{i}", brass, (0, 25 + s * 98, 333), (211, 4, 9), 1.7)
        b(f"rail_{i}", brass, (104 * s, 25, 333), (4, 198, 9), 1.7)
        for j in range(4):
            b(f"stud_{i}_{j}", brass, (94 * s, -73, 220 + j * 31), (7, 4, 7), 1, "y")
        # Leave the port open through the steel wall and brass throat.
        b(f"jamb_{i}", brass, (29 * s, -89, 229), (30, 36, 54), 1.4, solid=True)
        b(f"sill_{i}", brass, (0, -89, 229 + 20.5 * s), (28.4, 36, 13), 1.4, solid=True)
    b("upper", steel, (0, -69, 298.75), (29, 7.6, 111.5), 1, solid=True)
    b("lower", steel, (0, -69, 207.5), (29, 7.6, 15), 1, solid=True)
    b("axle", steel, (-32, -111, 229), (8, 18, 8), 2, "y")
    b("cover", red, (0, -111, 229), (48, 8, 48), 3, "y", "gate", 63)
    b("lever", red, (11, -115, 229), (104, 6, 15), 2, link="gate", mass=40)
    b("cap", brass, (-32, -119, 229), (15, 7, 15), 2, "y", "gate")
    b("grip", walnut, (61, -120, 229), (41, 18, 20), 6, link="gate", mass=22)
    b("dot", ivory, (46, -129, 229), (6, 3, 6), 1, "y", "gate")
    d.motion(
        "gate", "grip", (0, -1, 0), 122, ("open", "seal"), pivot=(-32, -111, 229), friction=0.12
    )
    return d.model("garnet_honey_gate")
