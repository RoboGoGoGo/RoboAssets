from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, RUBBER, Drawing, Original


def build():
    """Semicircular test dial. The pointer travels clockwise across the ivory scale."""
    from math import cos, pi, sin

    d = Drawing()
    b = d.block
    charcoal = Finish((48, 43, 36), 0.31, 0.2)
    ivory = Finish((242, 229, 190), 0.48)
    red = Finish((174, 39, 30), 0.26)
    jade = Finish((44, 111, 91), 0.27)
    wood = Finish((125, 65, 31), 0.39, 0, "oak")
    b("skid", RUBBER, (0, 0, 3), (169, 86, 6), 2.95, solid=True)
    b("base", wood, (0, 0, 17), (184, 98, 22), 6, solid=True)
    b("reveal", BRASS, (0, 0, 27), (180, 94, 2), 0.9)
    b("body", charcoal, (0, 16, 91), (149, 56, 129), 11, solid=True)
    b("rear_cover", BLACK, (0, 44, 92), (123, 3, 98), 1.4)
    for i in range(12):
        b(f"vent_{i}", charcoal, (-44 + 8 * i, 45.4, 115), (4, 1.2, 31), 0.55)
    b("recess", BLACK, (0, -12, 90), (142, 8, 142), 3, axis="y")
    b("rim", BRASS, (0, -16, 90), (137, 7, 137), 3, axis="y")
    b("gasket", BLACK, (0, -19.5, 90), (131, 2, 131), 0.9, axis="y")
    b("scale", ivory, (0, -21, 90), (126, 2, 126), 0.9, axis="y")
    marks = []
    # Graduations from 0 to 1.5 V with five minor intervals per division.
    for i in range(31):
        a = pi * i / 30
        ink = red if i < 20 else jade
        major = i % 5 == 0
        r = 1.7 if major else 0.7
        b(
            f"tick_{i}",
            ink,
            (-51 * cos(a), -22.1, 90 + 51 * sin(a)),
            (2 * r, 0.35, 2 * r),
            0.14,
            axis="y",
        )
        if major:
            x, z = -40 * cos(a), 90 + 40 * sin(a)
            plate = f"number_{i}"
            b(plate, ivory, (x, -22.05, z), (12, 0.16, 6))
            marks.append(
                Marking(f"label_{i}", plate, f"{i / 20:g}", "front", (0.96, 0.96), style="paper")
            )
    b("nameplate", ivory, (0, -22.04, 63), (64, 0.16, 14))
    marks.append(Marking("brand", "nameplate", "MERIDIAN", "front", (0.97, 0.86), style="badge"))
    b("units", ivory, (0, -22.04, 78), (21, 0.16, 8))
    marks.append(Marking("symbol", "units", "DC V", "front", (0.96, 0.96)))
    b("spindle", BRASS, (0, -24, 90), (10, 5, 10), 1, axis="y")
    b("needle", BLACK, (-22, -26, 90), (58, 1.7, 1.8), 0.8, link="needle", grams=1)
    b("tip", red, (-47, -26, 90), (12, 1.85, 2.4), 0.85, link="needle", grams=0.36)
    b("hub", charcoal, (0, -27.5, 90), (14, 3, 14), 1.4, axis="y", link="needle", grams=2)
    b("cap", BRASS, (0, -29.1, 90), (8, 1.5, 8), 0.6, axis="y", link="needle")
    b("deck", charcoal, (0, -34, 28), (164, 27, 3), 1.4)
    b("track", BLACK, (-29, -37, 30), (94, 10, 2), 0.8)
    for i, x in enumerate((-65, -29, 7)):
        b(f"notch_{i}", BRASS, (x, -44, 29.7), (1, 4, 0.6), 0.28)
    b("slider", jade, (-65, -37, 35), (19, 14, 9), 3, link="sample", grams=9)
    for i in range(3):
        b(f"knurl_{i}", charcoal, (-69 + 4 * i, -37, 39.65), (1.3, 9, 0.6), 0.29, link="sample")
    d.turn(
        "socket",
        BRASS,
        55,
        -36,
        [(9.5, 29.5), (11, 29.5), (11.5, 30), (11.5, 32.5), (11, 33), (9.5, 33), (9.5, 29.5)],
    )
    b("switch", red, (55, -36, 38.5), (18, 18, 9), 3, axis="z", link="test", grams=6)
    b("stem", BLACK, (55, -36, 32.25), (10, 10, 4), axis="z", link="test")
    for i, (x, text) in enumerate(((-65, "LOW"), (-29, "NiMH"), (7, "AA"), (55, "TEST"))):
        label = f"plate_{i}"
        b(label, BLACK, (x, -49.15, 17), (30, 0.5, 11), 0.21)
        marks.append(Marking(f"cell_{i}", label, text, "front", (0.95, 0.94), style="badge"))
    marks.append(Marking("test_top", "switch", "V", "top", (0.45, 0.45), style="key"))
    return Asset(
        "meridian_cell_tester",
        d.parts,
        (
            Joint(
                "sample", (1, 0, 0), 0.072, (-0.065, -0.037, 0.0395), damping=0.54, resistance=0.45
            ),
            Joint(
                "test",
                (0, 0, -1),
                0.004,
                (0.055, -0.036, 0.043),
                damping=0.6,
                resistance=0.08,
                spring=Spring(380, rest=-0.0006),
            ),
            Joint(
                "needle",
                (0, 1, 0),
                pi,
                (-0.047, -0.026, 0.09),
                (0, -0.026, 0.09),
                damping=0.00003,
                resistance=0.0005,
            ),
        ),
        markings=marks,
        sites=(
            Site("select", "slider", ("slide",), (0, 0, 1)),
            Site("measure", "switch", ("press", "release"), (0, 0, 1)),
        ),
    )


design = Original(
    "meridian_cell_tester",
    build,
    family="electronics",
    environment="workplace",
    interactions=("slide", "press", "test", "release"),
    materials=("brass", "wood", "polymer"),
    mechanisms=("slide", "hinge"),
    notes=(
        "Meridian cell tester. Choose a simulated cell with the slider and press Test to "
        "swing the needle for two seconds. Stop to release. Fixed housing and scale. No "
        "actual battery measurement."
    ),
    mapped=True,
    fine_turning=True,
)
