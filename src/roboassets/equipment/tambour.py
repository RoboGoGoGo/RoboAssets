from math import sqrt

from .bench import Bench, DrawingReview, brass, ink, steel, teal, walnut

review = DrawingReview(
    "Tambour rotary flour sifter",
    "Turn the side crank to sweep a pair of agitators over a fixed wire screen. The wall and all 54 wires have contact surfaces. Flour flow is omitted.",
    "kitchen_sieve",
    "An open cylindrical flour drum has a central spindle, radial wipers and a crank above the rim. The catalog sieve has a fixed handle.",
    ("steel", "wood", "brass"),
)


def build():
    d = Bench()
    b = d.part
    d.turn(
        "drum",
        teal,
        0,
        0,
        [
            (84, 0),
            (86, 0),
            (86, 5),
            (86, 9),
            (86, 97),
            (90, 99),
            (90, 104),
            (82, 104),
            (82, 12),
            (84, 0),
        ],
    )
    d.sleeve("shell", teal, 82, 86, 12, 104)
    for i, z in enumerate((4, 97)):
        d.turn(f"trim_{i}", steel, 0, 0, [(85, z), (88, z), (88, z + 4), (85, z + 4), (85, z)])
    for i in range(-13, 14):
        length = 2 * sqrt(84**2 - (i * 6) ** 2)
        b(f"warp_{i + 13}", steel, (i * 6, 0, 12), (1.5, length, 1.5), 0.55, solid=True)
        b(f"weft_{i + 13}", steel, (0, i * 6, 13.5), (length, 1.5, 1.5), 0.55, solid=True)
    for i, x in enumerate((-80, 80)):
        b(f"edge_{i}", steel, (x, 0, 7), (8, 21, 14), 2, solid=True)
    for i, s in enumerate((-1, 1)):
        b(f"arm_{i}", steel, (0, 50 * s, 102), (18, 75, 5), 2, solid=True)
        b(f"ear_{i}", teal, (0, s * 82, 92), (21, 7, 23), 2, solid=True)
        b(f"mount_{i}", brass, (102, 0, 52 + s * 32), (40, 14, 8), 3, solid=True)
    b("handle", walnut, (122, 0, 52), (18, 23, 79), 7, solid=True)
    d.turn("bearing", brass, 0, 0, [(7.5, 92), (16, 92), (16, 107), (7.5, 107), (7.5, 92)])
    d.sleeve("liner", brass, 7.5, 16, 92, 107)
    b("rotor", steel, (0, 0, 69), (10, 10, 100), 1, "z", "sift")
    d.round_contact("sift", steel, (0, 0, 69), 5, 100, 2, 38)
    b("sweep", steel, (0, 0, 21), (149, 8, 11), 2, link="sift", mass=37)
    for i, x in enumerate((-50, 50)):
        b(f"wiper_{i}", ink, (x, 0, 17), (44, 6, 3), 1, link="sift", mass=4)
    b("lever", teal, (-33, 0, 120), (84, 17, 8), 3, link="sift", mass=28)
    b("stud", brass, (-67, 0, 131), (9, 9, 20), 2, "z", "sift", 5)
    b("knob", walnut, (-67, 0, 149), (22, 22, 31), 6, "z", "sift", 12)
    d.motion("sift", "knob", (0, 0, 1), 360, ("sift", "reverse"), pivot=(0, 0, 21))
    return d.model("tambour_rotary_flour_sifter")
