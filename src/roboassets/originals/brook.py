"""Brook. Ground-level water station with a broad sprung paw pad."""

from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    sea = Finish((49, 124, 132), 0.25, 0.32)
    ash = Finish((70, 81, 80), 0.36, 0.2)
    tan = Finish((208, 128, 65), 0.53)
    b("skid", RUBBER, (0, 33, 4), (126, 8), 3, solid=True)
    b("plinth", sea, (0, 33, 22), (140, 32), 8, solid=True)
    b("band", NICKEL, (0, 33, 27), (140.4, 4), 1.9)
    b("toe", ash, (0, -117, 18), (160, 145, 32), 14, solid=True)
    b("tread", RUBBER, (0, -132, 3), (129, 78, 6), 2.9, solid=True)
    b("valve_seat", BLACK, (0, -140, 36), (134, 81, 7), 3)
    b("pedal", sea, (0, -140, 59), (128, 75, 17), 8, link="valve", grams=212)
    b("gaiter", RUBBER, (0, -140, 45), (113, 62, 13), 4, link="valve")
    b("pad", tan, (0, -140, 68), (116, 64, 6), 2.9, link="valve", grams=52)
    for i, x in enumerate((-42, -28, 28, 42)):
        b(f"groove_{i}", RUBBER, (x, -140, 71), (5, 42, 1), 0.48, link="valve")
    b("print", ash, (0, -146, 71.1), (11, 0.8), 0.37, link="valve")
    for i, (x, y) in enumerate(((-14, -124), (-6, -114), (6, -114), (14, -124))):
        b(f"toe_{i}", ash, (x, y - 14, 71.1), (4, 0.8), 0.37, link="valve")
    # Spun basin with a broad rolled lip and a shallow annular drain.
    d.turn(
        "basin",
        NICKEL,
        0,
        14,
        [
            (0, 37),
            (78, 37),
            (95, 41),
            (103, 48),
            (109, 62),
            (112, 78),
            (114, 80),
            (114, 85),
            (112, 87),
            (108, 87),
            (105, 84),
            (103, 72),
            (98, 58),
            (87, 50),
            (66, 46),
            (31, 44),
            (0, 44),
        ],
    )
    b("floor", NICKEL, (0, 14, 40), (77, 8), 1, solid=True)
    b("drain", ash, (0, 14, 44.4), (27, 2), 0.8)
    b("plug", NICKEL, (0, 14, 46), (15, 3), 1.4)
    for i in range(-3, 4):
        b(
            f"slot_{i + 3}",
            BLACK,
            (6 * i, 14, 45.5),
            (2, 1.87 * (25**2 - (6 * i) ** 2) ** 0.5, 0.35),
            0.15,
        )
    # Contact around the perimeter. The exposed bowl floor stays accessible.
    for side, sign in enumerate((-1, 1)):
        for j, (axis, rad, w) in enumerate(
            ((0, 108, 39), (34, 101, 26), (59, 89, 22), (76, 76, 14))
        ):
            for k, o in enumerate((-axis, axis) if axis else (0,)):
                for u in range(2):
                    x, y = (o, sign * rad) if u else (sign * rad, o)
                    size = (w, 8, 39) if u else (8, w, 39)
                    d.parts.append(
                        Part(
                            f"edge_{side}_{j}_{k}_{u}",
                            metres((x, 14 + y, 65)),
                            metres(size),
                            NICKEL,
                            visible=False,
                        )
                    )
    b("neck", ash, (0, 149, 100), (66, 38, 145), 14, solid=True)
    b("cap", sea, (0, 149, 172), (66, 39, 18), 8, solid=True)
    b("tap", NICKEL, (0, 109, 154), (38, 91, 23), 8, solid=True)
    b("outlet", ash, (0, 77, 139), (14, 16), 2.5, solid=True)
    b("screen", BLACK, (0, 77, 131), (10, 2), 0.85)
    b("crest", sea, (0, 129.7, 99), (50, 3, 16), 1.4)
    b("feed", NICKEL, (0, 173, 52), (26, 23, 26), 2.5, axis="y", solid=True)
    for i in range(3):
        b(f"thread_{i}", ash, (0, 174 + 4 * i, 52), (28, 2, 28), 0.94, axis="y")
    return Asset(
        "brook_paw_fountain",
        d.parts,
        (Joint("valve", (0, 0, -1), 0.01, (0, -0.14, 0.071), damping=3.7, resistance=0.2),),
        markings=(Marking("name", "crest", "BROOK", style="badge"),),
        sites=(Site("fill", "pad", ("press", "release"), (0, 0, 1)),),
    )


design = Original(
    "brook_paw_fountain",
    build,
    family="flow_controls",
    environment="home",
    interactions=("press", "release", "fill"),
    materials=("steel", "rubber", "polymer"),
    mechanisms=("slide",),
    mapped=True,
    fine_turning=True,
    coated_parts=("plinth", "neck", "toe", "pedal"),
    behavior="spring_water",
    notes="Brook paw fountain. Depress the pad to open the valve. Python L2 simulates spring return and water transfer between tanks. Studio estimates delivery from pedal travel and time. Bowl contact is approximate. No fluid surface, hose or drainage simulation.",
)
