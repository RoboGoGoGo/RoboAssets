from .bench import Bench, DrawingReview, brass, oak, red, rubber, steel, teal, walnut

review = DrawingReview(
    "Fettuccia pasta drying fan",
    "Fan out four staggered dowels for hanging fresh pasta. Each pivots separately on the mast. The feet and spacers are fixed. No hanging load is modeled.",
    "arden_countertop_pasta_roller",
    "Independent folding drying rods stack on a central upright above a weighted foot. No rollers or extrusion dies.",
    ("wood", "steel", "brass"),
)


def build():
    d = Bench()
    b = d.part
    b("sole", rubber, (0, 0, 3), (201, 201, 6), 2, "z", solid=True)
    b("base", walnut, (0, 0, 17), (209, 209, 25), 9, "z", solid=True)
    b("shoe", brass, (0, 0, 35), (69, 69, 16), 3, "z", solid=True)
    b("mast", oak, (0, 0, 176), (36, 36, 275), 3, "z", solid=True)
    b("pin", steel, (0, 0, 364), (10, 10, 119), 2, "z")
    for i, (name, sign, travel) in enumerate(
        [("lower", -1, 132), ("second", -1, 43), ("third", 1, 48), ("upper", 1, 139)]
    ):
        z = 330 + i * 25
        b(f"sleeve_{i}", brass, (0, 0, z), (39, 39, 20), 2, "z", name, 43)
        b(f"dowel_{i}", oak, (123, 0, z), (216, 14, 14), 4, "x", name, 22)
        b(f"end_{i}", red if i % 2 else teal, (230, 0, z), (14, 20, 20), 4, "x", name, 6)
        b(f"washer_{i}", steel, (0, 0, z - 12), (35, 35, 4), 1, "z", solid=True)
        d.motion(name, f"end_{i}", (0, 0, sign), travel, ("fan", "fold"), pivot=(0, 0, z))
    b("finial", walnut, (0, 0, 426), (37, 37, 21), 9, "z", solid=True)
    b("lock", brass, (0, 0, 437), (15, 15, 4), 1, "z")
    return d.model("fettuccia_pasta_drying_fan")
