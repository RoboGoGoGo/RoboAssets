"""Marlin. Short-post parking clock with a token plunger and wind-up handle."""

from math import cos, pi, sin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, Drawing, Original


def build():
    d = Drawing()
    b = d.block
    shell = Finish((57, 79, 81), 0.42, 0.49, "brushed")
    enamel = Finish((41, 101, 110), 0.27, 0.27)
    iron = Finish((93, 97, 96), 0.49, 0.72, "brushed")
    ivory = Finish((229, 224, 201), 0.47)
    red = Finish((186, 55, 35), 0.32)
    b("flange", iron, (0, 0, 9), (118, 18), 5, solid=True)
    for j in range(6):
        a = j * pi / 3
        x, y = 95 * cos(a), 95 * sin(a)
        b(f"washer_{j}", BLACK, (x, y, 19), (12, 3), 1.37)
        b(f"nut_{j}", NICKEL, (x, y, 24), (9, 9), 2.1)
    d.turn(
        "plinth",
        shell,
        0,
        0,
        [(0, 17), (77, 17), (77, 27), (72, 32), (53, 38), (44, 56), (42, 92), (39, 97), (0, 97)],
    )
    b("steel", iron, (0, 0, 350), (36, 658), 5, solid=True)
    for j, z in enumerate((77, 615, 637)):
        b(f"band_{j}", shell, (0, 0, z), (44, 12), 4)
    b("neck", shell, (0, 0, 678), (61, 59), 9, solid=True)
    b("vault", enamel, (0, 0, 824), (238, 191, 275), 42, solid=True)
    b("barrel", shell, (0, 0, 1004), (348, 201, 348), 34, axis="y", solid=True)
    b("ring", iron, (0, -93, 1004), (321, 32, 321), 14, axis="y")
    b("liner", BLACK, (0, -111, 1004), (291, 16, 291), 7, axis="y")
    b("face", ivory, (0, -119, 1004), (277, 7, 277), 3, axis="y")
    marks = []
    for j in range(31):
        a = j * pi / 30
        r = 4.7 if j % 5 == 0 else 2.1
        b(
            f"dot_{j}",
            red if j < 4 else BLACK,
            (-123 * cos(a), -123, 1004 + 123 * sin(a)),
            (2 * r, 2, 2 * r),
            0.95,
            axis="y",
        )
        if j % 5 == 0:
            b(f"block_{j}", ivory, (-94 * cos(a), -123, 1004 + 94 * sin(a)), (34, 1.9, 23), 0.87)
            marks.append(
                Marking(f"mark_{j}", f"block_{j}", str(j * 2), "front", (0.91, 0.92), style="key")
            )
    b("name", shell, (0, -123, 965), (168, 5, 30), 2.34)
    b("screen", BLACK, (0, -123, 922), (147, 6, 40), 2.95)
    marks.extend(
        (
            Marking("brand", "name", "M A R L I N", style="key"),
            Marking("credit", "screen", "EXPIRED", style="display"),
        )
    )
    b("hand", red, (-47, -130, 1004), (136, 7, 9), 3.2, link="pointer", grams=24)
    b("button", BRASS, (0, -132, 1004), (30, 19, 30), 6.1, axis="y")
    b("rim", iron, (49, -94, 772), (113, 25, 113), 8, axis="y", solid=True)
    b("drum", BLACK, (49, -110, 772), (98, 15, 98), 5, axis="y")
    b("grip", NICKEL, (49, -138, 772), (21, 41, 107), 9, link="wind", grams=236)
    b("line", enamel, (49, -158, 799), (7, 4, 34), 1.93, link="wind")
    b("cap", BRASS, (49, -159, 772), (15, 6, 15), 2.7, axis="y", link="wind")
    for j, s in enumerate((-1, 1)):
        b(f"guide_{j}", iron, (-58 + 19 * s, -117, 772), (28, 62, 93), 10, solid=True)
        b(f"liner_{j}", BLACK, (-58 + 6 * s, -130, 772), (3, 40, 64), 1.32)
    b("token", BRASS, (-58, -164, 772), (7, 52, 52), 2, axis="x", link="coin", grams=65)
    b("top", iron, (-58, -115, 813), (55, 61, 17), 7, solid=True)
    b("bottom", iron, (-58, -115, 731), (55, 61, 17), 7, solid=True)
    b("label", shell, (0, -111, 852), (132, 20, 24), 7)
    marks.append(Marking("rate", "label", "15 MIN", style="key"))
    return Asset(
        "marlin_parking_meter",
        d.parts,
        [
            Joint("coin", (0, 1, 0), 0.039, (-0.058, -0.187, 0.772), damping=0.88, resistance=0.61),
            Joint(
                "wind",
                (0, 1, 0),
                pi / 2,
                (0.049, -0.15, 0.813),
                (0.049, -0.138, 0.772),
                spring=Spring(0.36, rest=-0.01),
                damping=0.032,
                resistance=0.003,
            ),
            Joint(
                "pointer",
                (0, 1, 0),
                pi,
                (-0.099, -0.130, 1.004),
                (0, -0.130, 1.004),
                damping=0.002,
                resistance=0.012,
            ),
        ],
        sites=[
            Site("insert", "token", ("push", "pull"), (0, -1, 0)),
            Site("wind", "grip", ("turn", "release")),
            Site("indicate", "hand", ("turn",)),
        ],
        markings=marks,
    )


design = Original(
    "marlin_parking_meter",
    build,
    family="electronics",
    environment="street",
    interactions=("insert", "turn", "time", "pull", "push", "release"),
    materials=("steel", "brass", "polymer"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    fine_turning=True,
    coated_parts=("vault", "barrel", "flange"),
    notes="Marlin parking meter. Push in a captive token and wind the silver handle for fifteen minutes of practice credit, up to one hour. Studio runs at one minute per second and resets the token for reuse. The native joints are independent. No money, payment or network services.",
)
