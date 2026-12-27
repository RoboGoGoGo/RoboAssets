from .bench import Bench, DrawingReview, brass, ink, ivory, red, steel

review = DrawingReview(
    "Maris potato ricer",
    "Push the palm pad to drive the platen through the open basket. Lift it to reload. The die and stabilizing handles are fixed. Food extrusion is omitted.",
    "pbr_idealisk_potato_press",
    "A vertical reloading ram moves through a square lattice die between two raised grips. The IKEA press uses long handles.",
    ("steel", "polymer", "rubber"),
)


def build():
    d = Bench()
    b = d.part
    d.feet(49, 43, 6, 19)
    for i, s in enumerate((-1, 1)):
        for j, k in enumerate((-1, 1)):
            b(f"leg_{i}_{j}", red, (49 * s, 43 * k, 34), (15, 13, 56), 3, solid=True)
        b(f"cheek_{i}", steel, (45 * s, 0, 91), (6, 96, 74), 2, solid=True)
        b(f"wall_{i}", steel, (0, 45 * s, 91), (84, 6, 74), 2, solid=True)
        b(f"rim_{i}", red, (47 * s, 0, 126), (10, 102, 9), 2.8, solid=True)
        b(f"crossrim_{i}", red, (0, 47 * s, 126), (85, 10, 9), 2.8, solid=True)
        for j in range(2):
            b(f"grip_arm_{i}_{j}", red, (s * 65, (-1) ** j * 32, 120), (37, 10, 13), 4, solid=True)
        b(f"grip_{i}", ink, (s * 83, 0, 120), (16, 76, 18), 6, solid=True)
        for j in range(2):
            b(f"stud_{i}_{j}", brass, (s * 83, (-1) ** j * 31, 129), (6, 6, 2), 0.8, "z")
    for i in range(13):
        b(f"die_row_{i}", steel, (7 * i - 42, 0, 57), (3, 90, 3), 0.5, solid=True)
        b(f"die_col_{i}", steel, (0, 7 * i - 42, 55), (90, 3, 2), 0.4, solid=True)
    b("support", red, (0, 50, 161), (24, 9, 98), 3, solid=True)
    b("bridge", red, (0, 32, 206), (24, 38, 12), 3, solid=True)
    d.turn(
        "guide",
        brass,
        0,
        0,
        [(13, 198), (18, 198), (19, 200), (19, 214), (17, 216), (13, 216), (13, 198)],
    )
    d.sleeve("liner", brass, 13, 19, 200, 214)
    b("plate", ivory, (0, 0, 184), (80, 80, 10), 3, link="plunge", mass=84)
    b("boss", red, (0, 0, 191), (46, 46, 9), 3, "z", "plunge", 24)
    b("neck", steel, (0, 0, 272), (24, 24, 158), 1, "z", "plunge")
    d.round_contact("plunge", steel, (0, 0, 272), 12, 158, 2, 90)
    b("pad", red, (0, 0, 355), (78, 78, 19), 8, "z", "plunge", 70)
    b("palm", ink, (0, 0, 365), (61, 61, 4), 1.9, "z", "plunge", 10)
    for i in range(3):
        b(f"stripe_{i}", ivory, (0, 0, 232 + 29 * i), (24.7, 24.7, 2), 0.6, "z", "plunge")
    d.motion("plunge", "palm", (0, 0, -1), 119, ("push", "lift"), friction=5)
    return d.model("maris_potato_ricer")
