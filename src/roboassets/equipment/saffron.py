from .bench import Bench, DrawingReview, brass, copper, ink, steel, walnut

review = DrawingReview(
    "Saffron counter rotisserie",
    "Use the crank to rotate the forked spit over the drip pan. Pull the pan forward to empty it. The stand and fork spacing are fixed. Heating and food are omitted.",
    "rotisserie_picnic_grill",
    "A hand crank drives a horizontal twin-fork spit in an open steel cradle. An independent rolled pan slides between the feet.",
    ("steel", "wood", "brass", "rubber"),
)


def build():
    d = Bench()
    b = d.part
    d.feet(156, 70, 6, 25)
    for i, s in enumerate((-1, 1)):
        b(f"runner_{i}", ink, (0, s * 70, 12), (343, 25, 13), 4, solid=True)
        b(f"upright_{i}", ink, (s * 156, 0, 93), (22, 29, 151), 4, solid=True)
        b(f"footbar_{i}", ink, (s * 156, 0, 24), (23, 159, 16), 4, solid=True)
        b(f"bearing_{i}", brass, (s * 156, 0, 180), (25, 28, 28), 3, "x")
        for j in range(2):
            b(f"rivet_{i}_{j}", steel, (s * 156, (-1) ** j * 59, 32), (9, 9, 3), 1, "z")
        b(f"fork_{i}", steel, (s * 97, 0, 180), (14, 15, 82), 4, link="roast", mass=62)
        for j, h in enumerate((145, 215)):
            b(f"prong_{i}_{j}", steel, (s * 67, 0, h), (64, 6, 6), 2, "x", "roast", 11)
        b(f"boss_{i}", brass, (s * 107, 0, 180), (14, 25, 25), 2, "x", "roast", 30)
        b(f"lip_{i}", copper, (s * 130, 0, 38), (6, 166, 32), 2, link="pan", mass=38)
        b(f"wall_{i}", copper, (0, s * 80, 38), (257, 6, 32), 2, link="pan", mass=50)
        b(f"slide_{i}", steel, (s * 126, 0, 19), (11, 175, 1.5), 0.6, solid=True)
        b(f"guide_{i}", ink, (s * 138, 0, 37), (8, 169, 38), 2, solid=True)
        b(f"catch_{i}", ink, (s * 133, 0, 56), (14, 165, 3), 1, solid=True)
    b("shaft", steel, (0, 0, 180), (386, 11, 11), 3, "x", "roast", 191)
    b("crank", ink, (192, 0, 151), (14, 15, 74), 4, link="roast", mass=54)
    b("knob", walnut, (225, 0, 121), (58, 23, 23), 6, "x", "roast", 25)
    b("basin", copper, (0, 0, 23), (265, 165, 6), 2, link="pan", mass=281)
    b("pull", ink, (0, -91, 46), (81, 22, 12), 4, link="pan", mass=25)
    d.motion("roast", "knob", (1, 0, 0), 360, ("turn", "reverse"), pivot=(0, 0, 180))
    d.motion("pan", "pull", (0, -1, 0), 95, ("pull", "return"))
    return d.model("saffron_counter_rotisserie")
