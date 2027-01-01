"""Vireo counter call station with a rising two-sided semaphore."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    lacquer = Finish((23, 78, 62), 0.24, 0.18)
    pale = Finish((234, 219, 187), 0.32)
    hot = Finish((196, 44, 21), 0.2)
    gold = Finish((204, 159, 98), 0.23, 0.87, "brushed")
    b("sole", RUBBER, (0, 0, 2), (73, 4), 1.55, solid=True)
    d.turn(
        "skirt",
        lacquer,
        0,
        0,
        [
            (0, 4),
            (76, 4),
            (78, 4.5),
            (79, 6),
            (79, 10),
            (78, 11),
            (75, 12),
            (74, 15),
            (74, 19),
            (73.5, 21),
            (72, 23),
            (68, 24),
            (0, 24),
        ],
    )
    b("ballast", BLACK, (0, 0, 13.5), (73, 19), 3, solid=True)
    b("trim", gold, (0, 0, 13), (75, 2), 0.86)
    b("deck", lacquer, (0, 0, 23.5), (68, 2), 0.92, solid=True)
    d.turn(
        "cup",
        gold,
        0,
        -17,
        [
            (29, 24),
            (47, 24),
            (48, 25),
            (48, 27),
            (47, 28),
            (44, 29),
            (43, 32),
            (42, 34),
            (40, 35),
            (37, 35),
            (36, 34),
            (36, 31),
            (29, 30),
            (29, 24),
        ],
    )
    b("socket", BLACK, (0, -17, 27), (35, 5), 1)
    b("shank", BLACK, (0, -17, 32), (26, 11), 1, link="call")
    d.parts.append(
        Part.revolved(
            "plunger",
            [
                metres(t)
                for t in (
                    (0, 37),
                    (30, 37),
                    (32, 38),
                    (33, 40),
                    (33, 44),
                    (32, 47),
                    (30, 49),
                    (26, 51),
                    (23, 51.5),
                    (0, 51.5),
                )
            ],
            hot,
            "call",
            xy=(0, -0.017),
        )
    )
    d.round_contact("call", hot, (0, -17, 44.5), 32, 15, 2, 55)
    b("legend", pale, (0, -17, 51.6), (21, 1), 0.45, link="call")
    # The channel between front and back plates is clear for the whole stroke.
    for i, y in enumerate((39, 56)):
        b(f"panel_{i}", lacquer, (0, y, 61), (94, 7, 75), 3.45, solid=True)
        b(f"band_{i}", gold, (0, y, 92), (94.5, 7.6, 3), 1.42)
        for k, x in enumerate((-40, 40)):
            for j, z in enumerate((34, 81)):
                b(
                    f"rivet_{i}_{k}_{j}",
                    gold,
                    (x, y + 4 * (2 * i - 1), z),
                    (5, 2, 5),
                    0.85,
                    axis="y",
                )
    for i, x in enumerate((-45, 45)):
        b(f"guide_{i}", gold, (x, 47.5, 61), (6, 12, 74), 2, solid=True)
    b("nameplate", BLACK, (0, 35, 69), (65, 3, 23), 1.45)
    b("pilot", hot, (0, 34, 47), (43, 4, 7), 1.93)
    b("flag", hot, (0, 47.5, 73), (81, 7, 53), 3.43, link="flag", grams=48)
    b("rail", gold, (0, 47.5, 102), (96, 20, 5), 2.4, link="flag", grams=31)
    b("return_pad", pale, (0, 47.5, 106), (86, 17, 5), 2.4, link="flag", grams=12)
    for i in range(4):
        b(f"tread_{i}", NICKEL, ((i - 1.5) * 5, 47.5, 108.7), (2, 13, 0.8), 0.36, link="flag")
    return Asset(
        "vireo_service_call",
        d.parts,
        [
            Joint(
                "call",
                (0, 0, -1),
                0.006,
                (0, -0.017, 0.052),
                spring=Spring(830, rest=-0.001),
                damping=2,
                resistance=0.18,
            ),
            Joint("flag", (0, 0, 1), 0.044, (0, 0.0475, 0.1085), damping=1.8, resistance=1.45),
        ],
        sites=[
            Site("request", "plunger", ("press",)),
            Site("ack", "return_pad", ("push", "lower")),
        ],
        markings=[
            Marking("button", "legend", "CALL", "top", (0.79, 0.44), style="key"),
            Marking("badge", "nameplate", "VIREO   05", "front", (0.88, 0.63), style="badge"),
            Marking("front_text", "flag", "HELP", "front", (0.87, 0.54), (0, 0.07), style="badge"),
            Marking("rear_text", "flag", "HELP", "back", (0.87, 0.54), (0, 0.07), style="badge"),
        ],
    )


design = Original(
    "vireo_service_call",
    build,
    family="electronics",
    environment="workplace",
    interactions=("press", "signal", "lower", "push"),
    materials=("steel", "brass", "polymer"),
    mechanisms=("slide",),
    mapped=True,
    fine_turning=True,
    coated_parts=("skirt", "deck", "panel_0", "panel_1"),
    notes="Vireo service call. Tap the round plunger to raise a two-sided HELP flag and illuminate the pilot in Studio. Press the flag rail down to acknowledge. Native plunger and flag are separate slides. Local visual signal only, no sound or network.",
)
