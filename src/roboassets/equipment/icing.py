from math import cos, pi, sin

from ..model import Part
from ..originals.drawing import metres
from .bench import Bench, DrawingReview, brass, ivory, red, rubber, steel, teal

review = DrawingReview(
    "Icing cake turntable",
    "Rotate the platter against the fixed index to position a cake for decorating. Align the red zero with the fixed pointer. The four rings mark 80, 130, 180 and 230 mm diameters. No icing or cake is included.",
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
    b("bearing", brass, (0, 0, 97), (104, 104, 14), 2, "z", solid=True)
    b("datum", brass, (0, -107, 89), (14, 118, 5), 2, solid=True)
    b("tip", red, (0, -163, 102), (14, 12, 31), 2, solid=True)
    b("disc", steel, (0, 0, 110), (298, 298, 12), 4, "z", "decorate")
    d.round_contact("decorate", steel, (0, 0, 111.5), 149, 15, 2, 948)
    b("surface", ivory, (0, 0, 117), (292, 292, 4), 1.7, "z", "decorate")
    for i in range(36):
        angle = i * pi / 18
        x, y = 140 * sin(angle), -140 * cos(angle)
        dia = 10 if i == 0 else 7 if i % 3 == 0 else 4
        b(f"mark_{i}", teal if i else red, (x, y, 118.9), (dia, dia, 0.5), 0.2, "z", "decorate")
    for j, r in enumerate((40, 65, 90, 115)):
        ring = [
            (r - 1.25, 118.9),
            (r + 1.25, 118.9),
            (r + 1.25, 119.18),
            (r - 1.25, 119.18),
            (r - 1.25, 118.9),
        ]
        d.parts.append(Part.revolved(f"guide_{j}", [metres(p) for p in ring], teal, "decorate"))
    d.motion("decorate", "mark_0", (0, 0, 1), 360, ("turn", "reverse"), pivot=(0, 0, 110))
    return d.model("icing_cake_turntable")
