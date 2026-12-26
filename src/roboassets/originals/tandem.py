from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    """A tournament chess clock with independent wide plunger pads."""
    d = Drawing()
    b = d.block
    case = Finish((33, 48, 69), 0.29, 0.44, "brushed")
    walnut = Finish((118, 70, 43), 0.42, 0, "oak")
    cream = Finish((239, 229, 201), 0.28)
    slate = Finish((67, 83, 96), 0.22, 0.1)
    amber = Finish((229, 119, 39), 0.3)
    glass = Finish((11, 30, 31), 0.11, 0.16)
    b("shell", case, (0, 0, 39), (172, 55, 70), 4, solid=True)
    b("gasket", BLACK, (0, -28.5, 39), (159, 3, 52), 1.45)
    b("bezel", NICKEL, (0, -30.6, 39), (156, 1.2, 49), 0.55)
    b("surround", BLACK, (0, -31.7, 39), (154, 1, 47), 0.45)
    b("display", glass, (0, -33.2, 39), (146, 2, 37), 0.9)
    marks = [Marking("readout", "display", "05:00   05:00", "front", (0.97, 0.92), style="display")]
    joints = []
    sites = []
    for side, key, cap in ((-1, "left", cream), (1, "right", slate)):
        x = side * 48
        b(key + "_cheek", walnut, (side * 91, 0, 38), (10, 58, 72), 4, solid=True)
        b(key + "_tread", RUBBER, (side * 72, 0, 2), (26, 48, 4), 1.8, solid=True)
        b(key + "_seat", BLACK, (x, 0, 75), (64, 37, 2), 0.85)
        b(key + "_neck", NICKEL, (x, 0, 80.5), (16, 16, 9), 1, axis="z", link=key)
        b(key + "_pad", cap, (x, 0, 88.5), (60, 35, 9), 4, link=key, grams=23)
        for i in (-1, 0, 1):
            b(f"{key}_flute_{i + 1}", case, (x + 6 * i, 0, 93.04), (1, 19, 0.1), link=key)
        for j, z in enumerate((14, 64)):
            b(f"{key}_boss_{j}", NICKEL, (side * 96.5, 0, z), (1, 6, 6), 0.4, axis="x")
            b(f"{key}_bolt_{j}", BLACK, (side * 97.05, 0, z), (0.12, 2.5, 2.5), axis="x")
        for i in range(6):
            b(f"{key}_vent_{i}", BLACK, (side * (47 + 4 * i), 27.6, 34), (2, 0.3, 21), 0.14)
        b(key + "_index", cap, (x, -27.9, 69), (24, 0.9, 2), 0.4)
        joints.append(
            Joint(
                key,
                (0, 0, -1),
                0.007,
                metres((x, 0, 93)),
                damping=1.4,
                resistance=0.06,
                spring=Spring(230, rest=-0.0015),
            )
        )
        sites.append(Site(key, key + "_pad", ("press", "release"), (0, 0, 1)))
    b("center_seat", BLACK, (0, 0, 75), (27, 17, 2), 0.9)
    b("pause", amber, (0, 0, 79), (22, 12, 6), 2, link="pause", grams=4)
    for side in ("left", "right"):
        b(
            side + "_stroke",
            cream,
            (-2 if side == "left" else 2, 0, 82.06),
            (1.7, 7, 0.16),
            link="pause",
        )
    joints.append(
        Joint(
            "pause",
            (0, 0, -1),
            0.002,
            (0, 0, 0.082),
            damping=0.5,
            resistance=0.02,
            spring=Spring(260, rest=-0.0003),
        )
    )
    sites.append(Site("pause", "pause", ("press",), (0, 0, 1)))
    b("plate", NICKEL, (0, -28.1, 9), (46, 1.2, 7), 0.52)
    marks.append(Marking("maker", "plate", "TANDEM", "front", (0.86, 0.76), style="badge"))
    return Asset("tandem_chess_clock", d.parts, joints, markings=marks, sites=sites)


design = Original(
    "tandem_chess_clock",
    build,
    family="clocks_and_audio",
    environment="home",
    interactions=("press", "release", "time"),
    materials=("steel", "polymer", "glass", "wood"),
    mechanisms=("slide",),
    notes=(
        "Tandem chess clock. Each player button starts the other clock. Pause and resume at"
        " center. Reset for five minutes per side. Local timing only. Rear slots and trim "
        "are fixed."
    ),
)
