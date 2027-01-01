"""Basil. Lift-off receiver over a twelve-sector pulse dial."""

from math import cos, pi, sin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, BRASS, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    cream = Finish((230, 218, 184), 0.34)
    red = Finish((142, 37, 32), 0.24, 0.09)
    shade = Finish((63, 21, 18), 0.36)
    b("shoe", RUBBER, (0, 0, 4), (174, 209, 8), 3.9, solid=True)
    b("lower", shade, (0, 0, 17), (191, 221, 20), 9.9, solid=True)
    b("body", red, (0, 0, 33), (190, 220, 38), 18.9, solid=True)
    b("cradle", red, (0, 71, 56), (178, 76, 46), 22, solid=True)
    b("valley", shade, (0, 71, 76), (143, 64, 12), 5.92)
    for j, s in enumerate((-1, 1)):
        x = s * 84
        b(f"saddle_{j}", red, (s * 69, 71, 68), (48, 69, 33), 13, solid=True)
        for k, y in enumerate((36, 106)):
            b(f"horn_{j}_{k}", red, (s * 69, y, 87), (34, 10, 39), 4.87, solid=True)
        path = [
            (0, 86),
            (24, 86),
            (27, 87),
            (28, 90),
            (28, 99),
            (26, 103),
            (25, 113),
            (23, 120),
            (20, 125),
            (16, 127),
            (0, 128),
        ]
        d.parts.append(
            Part.revolved(
                f"bell_{j}", [metres(v) for v in path], red, "receiver", xy=metres((x, 71))
            )
        )
        b(f"ring_{j}", shade, (x, 71, 96), (28.5, 4), 1.92, link="receiver")
        b(f"seam_{j}", BRASS, (x, 71, 99), (28.3, 1.32), 0.62, link="receiver")
        d.parts.append(
            Part(
                f"cup_{j}",
                metres((x, 71, 106)),
                (0.049, 0.049, 0.039),
                red,
                "receiver",
                0.103,
                visible=False,
            )
        )
        b(f"mouth_{j}", shade, (x, 71, 86.3), (22, 1.36), 0.6, link="receiver")
        for k in range(12):
            a = k * pi / 6
            b(
                f"hole_{j}_{k}",
                BLACK,
                (x + 16 * cos(a), 71 + 16 * sin(a), 85.7),
                (1.72, 0.6),
                0.29,
                link="receiver",
            )
        b(f"insert_{j}", BLACK, (x, 71, 85.7), (9, 0.73), 0.31, link="receiver")
    b("grip", red, (0, 71, 125), (169, 35, 24), 11.95, link="receiver", grams=156)
    b("moulding", shade, (0, 71, 136), (118, 17, 2.9), 1.41, link="receiver")
    b("stripe", BRASS, (0, 71, 137), (99, 3, 1.5), 0.72, link="receiver")
    d.turn("dish", shade, 0, -33, [(0, 51), (63, 51), (66, 53), (66, 56), (64, 58), (0, 58)])
    b("face", cream, (0, -33, 58), (61, 2), 0.9, solid=True)
    marks = []

    def ring(name, x, y, r, inner):
        profile = [
            (r - 1, 60),
            (r, 61),
            (r, 65),
            (r - 1, 66),
            (inner + 1, 66),
            (inner, 65),
            (inner, 61),
            (inner + 1, 60),
            (r - 1, 60),
        ]
        d.parts.append(
            Part.revolved(name, [metres(v) for v in profile], BRASS, "dial", xy=metres((x, y)))
        )

    ring("rim", 0, -33, 63, 57.5)
    ring("hub", 0, -33, 35.5, 27)
    b("boss", red, (0, -33, 64), (26.6, 12), 3, solid=True)
    b("coin", cream, (0, -33, 70), (22, 2), 0.9)
    b("plate", BLACK, (0, -33, 71), (37, 14, 1.4), 0.67)
    marks.append(Marking("maker", "plate", "BASIL", "top", style="key"))
    for i in range(12):
        a = pi * (i - 0.5) / 6
        x, y = 46.5 * cos(a), -33 + 46.5 * sin(a)
        if i < 10:
            ring(f"eye_{i}", x, y, 12.2, 9)
            b(f"digit_{i}", cream, (x, y, 59), (12, 14, 0.55), 0.25)
            marks.append(
                Marking(
                    f"number_{i}", f"digit_{i}", str((i + 1) % 10), "top", (0.97, 0.98), style="key"
                )
            )
        else:
            b(f"blank_{i}", BRASS, (x, y, 63), (12.2, 6), 1.4, link="dial", grams=7)
        # Discrete contacts along the ring edges leave each finger aperture clear.
        for j, r in enumerate((31, 60)):
            d.parts.append(
                Part(
                    f"band_{i}_{j}",
                    metres((r * cos(a), -33 + r * sin(a), 63)),
                    (0.004, 0.004, 0.006),
                    BRASS,
                    "dial",
                    0.002,
                    visible=False,
                )
            )
        a += pi / 12
        d.parts.append(
            Part(
                f"web_{i}",
                metres((45 * cos(a), -33 + 45 * sin(a), 63)),
                (0.003, 0.003, 0.006),
                BRASS,
                "dial",
                0.0015,
                visible=False,
            )
        )
    b("post", shade, (54, -87, 57), (13, 15, 30), 5, solid=True)
    b("stop", BRASS, (46, -79, 72), (26, 17, 6), 2.93, solid=True)
    b("flag", BRASS, (39, -78, 76), (10, 17, 7), 3.43, solid=True)
    return Asset(
        "basil_rotary_phone",
        d.parts,
        [
            Joint("receiver", (0, 0, 1), 0.119, (0, 0.071, 0.133), damping=1.6, resistance=4),
            Joint(
                "dial",
                (0, 0, -1),
                5 * pi / 3,
                (0.058, -0.0485, 0.064),
                (0, -0.033, 0.063),
                spring=Spring(0.034),
                damping=0.005,
                resistance=0.0006,
            ),
        ],
        sites=[Site("answer", "grip", ("lift", "lower")), Site("wind", "rim", ("turn", "release"))],
        markings=marks,
    )


design = Original(
    "basil_rotary_phone",
    build,
    family="electronics",
    environment="office",
    interactions=("lift", "turn", "release", "dial", "lower"),
    materials=("brass", "polymer", "rubber"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    fine_turning=True,
    coated_parts=("body", "grip", "lower"),
    notes="Basil rotary phone. Lift the receiver and wind a numbered hole to the stop. Studio records the digit after the return stroke. Replace the handset to clear the local sequence. The native receiver travels vertically and the wheel has discrete contacts and a return spring. No cord, network or audio.",
)
