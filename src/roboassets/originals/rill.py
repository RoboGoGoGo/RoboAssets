from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, RUBBER, Drawing, Original, metres


def build():
    """A reversible tabletop photography stage with 24 index stations."""
    from math import cos, pi, sin

    d = Drawing()
    b = d.block
    shell = Finish((46, 52, 62), 0.36, 0.32)
    alloy = Finish((160, 173, 182), 0.33, 0.74, "brushed")
    mat = Finish((212, 216, 218), 0.78)
    blue = Finish((29, 103, 135), 0.24, 0.13)
    orange = Finish((214, 76, 24), 0.3)
    green = Finish((55, 188, 112), 0.18)
    d.turn(
        "pedestal",
        shell,
        0,
        17,
        [
            (0, 4),
            (94, 4),
            (98, 5),
            (100, 9),
            (100, 28),
            (99, 31),
            (96, 33),
            (80, 33),
            (80, 35),
            (0, 35),
        ],
    )
    d.turn("waist", alloy, 0, 17, [(99.9, 12), (100.25, 12), (100.25, 15), (99.9, 15), (99.9, 12)])
    # A stepped footprint under the spindle, with a projecting switch deck.
    for i, (x, w, h) in enumerate(
        ((0, 74, 184), (-51, 28, 143), (51, 28, 143), (-79, 28, 70), (79, 28, 70))
    ):
        d.parts.append(
            Part(
                f"base_contact_{i}", metres((x, 17, 19.5)), metres((w, h, 31)), shell, visible=False
            )
        )
    for i, (x, y) in enumerate(((-54, 70), (54, 70), (-52, -98), (52, -98))):
        b(f"pad_{i}", RUBBER, (x, y, 2), (10, 4), solid=True)
    b("console", shell, (0, -92, 18), (146, 58, 28), 7, solid=True)
    b("trim", alloy, (0, -102, 32), (136, 34, 2), 0.9)
    b("insert", BLACK, (0, -102, 33), (132, 31, 1), 0.4)
    b("face", BLACK, (0, -121, 18), (114, 1, 19), 0.49)
    b("display", Finish((17, 27, 33), 0.16), (0, -122, 18), (90, 1.4, 15), 0.65)
    b("status", green, (-51, -122, 18), (5, 2, 5), 0.8, axis="y")
    b("spindle", BLACK, (0, 17, 36), (110, 110, 2), axis="z")
    for name, finish, profile in (
        (
            "rim",
            alloy,
            [
                (0, 37),
                (101, 37),
                (103, 37.5),
                (104, 38.5),
                (104, 41),
                (103.45, 41.5),
                (103.45, 42.5),
                (104, 43),
                (104, 45),
                (103.5, 46.3),
                (102, 47),
                (0, 47),
            ],
        ),
        ("pad", mat, [(0, 47), (98, 47), (98.5, 47.5), (98.5, 48.4), (97.9, 49), (0, 49)]),
    ):
        d.parts.append(
            Part.revolved(name, [metres(v) for v in profile], finish, "platter", xy=(0, 0.017))
        )
    d.round_contact("platter", mat, (0, 17, 43), 98.5, 12, 2, 490)
    for i in range(24):
        a = i * pi / 12
        x, y = 92 * sin(a), 17 - 92 * cos(a)
        r = 3 if i == 0 else 1.7 if i % 6 == 0 else 0.85
        b(f"dot_{i}", orange if i == 0 else shell, (x, y, 49.025), (r, 0.07), link="platter")
    for i, r in enumerate((29, 55, 81)):
        d.parts.append(
            Part.revolved(
                f"guide_{i}",
                [
                    metres(v)
                    for v in [
                        (r, 48.96),
                        (r + 0.45, 48.96),
                        (r + 0.45, 49.05),
                        (r, 49.05),
                        (r, 48.96),
                    ]
                ],
                alloy,
                "platter",
                xy=(0, 0.017),
            )
        )
    b("center", shell, (0, 17, 49.025), (1.3, 0.06), link="platter")
    joints = [
        Joint(
            "platter",
            (0, 0, 1),
            2 * pi,
            (0, -0.074, 0.049),
            (0, 0.017, 0.043),
            damping=0.045,
            resistance=0.12,
        )
    ]
    marks = [Marking("angle", "display", "000   3 RPM", "front", (0.95, 0.9), style="display")]
    sites = [Site("spin", "pad", ("turn",), (0, -0.8, 1))]
    for i, (key, text, color) in enumerate(
        (
            ("start", "RUN", blue),
            ("stop", "STOP", orange),
            ("reverse", "REV", shell),
            ("rate", "RPM", shell),
            ("index", "15", shell),
        )
    ):
        x = 25 * (i - 2)
        b(key + "_key", color, (x, -103, 38.5), (22, 18, 5), 2.4, link=key, grams=4)
        b(key + "_stem", BLACK, (x, -103, 34), (8, 8, 5), 1, axis="z", link=key)
        marks.append(Marking(key + "_legend", key + "_key", text, "top", (0.78, 0.49), style="key"))
        sites.append(Site(key, key + "_key", ("press", "release"), (0, 0, 1)))
        joints.append(
            Joint(
                key,
                (0, 0, -1),
                0.002,
                metres((x, -103, 41)),
                damping=0.45,
                resistance=0.02,
                spring=Spring(365, rest=-0.0003),
            )
        )
    return Asset("rill_photo_turntable", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "rill_photo_turntable",
    build,
    family="electronics",
    environment="workplace",
    interactions=("press", "turn", "reverse", "stop", "release"),
    materials=("steel", "rubber", "polymer"),
    mechanisms=("hinge", "slide"),
    notes=(
        "Rill photo turntable. Run, stop, reverse, cycle speed and step 15 degrees with "
        "five spring keys. Studio simulates the motor. L0 exposes one revolution and the "
        "keys. Fixed base. Scene payloads do not follow the platter automatically."
    ),
    mapped=True,
    fine_turning=True,
)
