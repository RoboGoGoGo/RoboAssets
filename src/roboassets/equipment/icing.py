from math import cos, pi, sin

from .bench import Bench, DrawingReview, brass, ivory, rubber, steel, teal

review = DrawingReview(
    "Icing cake turntable",
    "Rotate the platter against the fixed index to position a cake for decorating. Concentric markings are visual guides. No icing or cake is included.",
    "rill_photo_turntable",
    "An elevated pedestal exposes the edge of a large, marked pastry plate for hand rotation. There is no motor or switch panel.",
    ("steel", "ceramic", "rubber"),
)


def build():
    d = Bench()
    b = d.part
    b("pad", rubber, (0, 0, 3), (176, 176, 6), 2, "z", solid=True)
    d.turn(
        "foot",
        teal,
        0,
        0,
        [
            (0, 5),
            (95, 5),
            (99, 9),
            (97, 16),
            (88, 21),
            (54, 31),
            (43, 42),
            (39, 62),
            (42, 78),
            (53, 85),
            (64, 86),
            (66, 92),
            (0, 92),
        ],
    )
    b("stem", teal, (0, 0, 46), (76, 76, 85), 2, "z", solid=True)
    b("bearing", brass, (0, 0, 96), (104, 104, 11), 2, "z", solid=True)
    b("datum", brass, (0, -97, 89), (12, 98, 5), 2, solid=True)
    b("tip", teal, (0, -145, 95), (11, 9, 17), 2, solid=True)
    b("disc", steel, (0, 0, 110), (298, 298, 12), 4, "z", "decorate", 829)
    b("surface", ivory, (0, 0, 117), (292, 292, 4), 1.7, "z", "decorate", 119)
    for i in range(36):
        angle = i * pi / 18
        x, y = 140 * sin(angle), 140 * cos(angle)
        dia = 6 if i % 3 == 0 else 3
        b(f"mark_{i}", teal if i else brass, (x, y, 119), (dia, dia, 0.5), 0.2, "z", "decorate")
    for j, r in enumerate((40, 65, 90, 115)):
        for i in range(40):
            a = 2 * pi * i / 40
            b(
                f"guide_{j}_{i}",
                steel,
                (r * sin(a), r * cos(a), 119),
                (1.7, 1.7, 0.4),
                0.15,
                "z",
                "decorate",
            )
    d.motion("decorate", "surface", (0, 0, 1), 360, ("turn", "reverse"), pivot=(0, 0, 110))
    return d.model("icing_cake_turntable")
