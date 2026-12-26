from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original


def build():
    """Queue dispenser with a horizontal roll and a straight paper feed."""
    d = Drawing()
    b = d.block
    vermilion = Finish((205, 53, 29), 0.23, 0.12)
    cream = Finish((236, 222, 181), 0.41)
    graphite = Finish((44, 49, 56), 0.32, 0.48)
    paper = Finish((249, 236, 206), 0.74)
    b("foot", RUBBER, (0, 0, 2), (73, 4), solid=True)
    d.turn(
        "stand",
        graphite,
        0,
        0,
        [
            (0, 4),
            (78, 4),
            (78, 9),
            (77.5, 10),
            (75, 12),
            (54, 14),
            (35, 16),
            (29, 19),
            (23, 26),
            (20, 35),
            (20, 46),
            (0, 46),
        ],
    )
    b("ballast", graphite, (0, 0, 8), (136, 136, 8), axis="z", solid=True)
    b("post", NICKEL, (0, 0, 66), (39, 39, 40), 1.6, axis="z", solid=True)
    b("saddle", BLACK, (0, 0, 85), (83, 54, 18), 6, solid=True)
    b("drum", vermilion, (0, 0, 167), (88, 154, 154), 7, axis="x", solid=True)
    for sign, side in ((1, "right"), (-1, "left")):

        def axle(name, x, r, t, material, side=side, sign=sign):
            b(
                side + "_" + name,
                material,
                (sign * x, 0, 167),
                (t, 2 * r, 2 * r),
                min(1.8, t * 0.44),
                axis="x",
            )

        axle("seal", 44.6, 66, 1.2, graphite)
        axle("cheek", 47.2, 64, 4, vermilion)
        axle("lip", 49.75, 45, 1.1, NICKEL)
        axle("badge", 50.8, 42, 1, cream)
        axle("boss", 52.5, 18, 2.6, graphite)
        axle("button", 55, 14, 3, NICKEL)
        axle("plug", 56.8, 9, 0.8, BLACK)
        b(side + "_slot", graphite, (sign * 57.5, 0, 167), (0.7, 13, 2))
    b("reader", graphite, (0, -74, 170), (78, 22, 47), 7, solid=True)
    b("bezel", BLACK, (0, -85.5, 170), (69, 3, 35), 1.35)
    b("display", Finish((23, 34, 32), 0.14), (0, -87.5, 171), (62, 2, 27), 0.96)
    b("feed_top", vermilion, (0, -65, 130.75), (89, 57, 17.5), 4, solid=True)
    b("feed_bottom", vermilion, (0, -65, 112.25), (89, 57, 11.5), 3.8, solid=True)
    for sign, side in ((-1, "left"), (1, "right")):
        b(side + "_guide", vermilion, (sign * 38, -65, 120), (13, 57, 6), 1.8, solid=True)
        b(side + "_stop", BLACK, (sign * 34, -94, 120), (7, 6, 6), 1)
    b("exit_top", BLACK, (0, -94.5, 124.5), (76, 5, 5), 1.4)
    b("exit_bottom", BLACK, (0, -94.5, 116.5), (76, 5, 3), 1.2)
    b("blade", NICKEL, (0, -97.5, 125), (72, 3, 3), 0.66)
    for i in range(16):
        b("tooth_" + str(i), NICKEL, (-30 + 4 * i, -98.5, 123), (2, 1, 1.8), 0.38)
    b("paper", paper, (0, -81, 120), (56, 58, 1), 0.44, link="ticket")
    b("stub", paper, (0, -112.5, 120), (56, 13, 2), 0.9, link="ticket", grams=3)
    for i in range(8):
        b(
            "perforation_" + str(i),
            graphite,
            (-24.5 + 7 * i, -107, 121.05),
            (3, 0.65, 0.13),
            link="ticket",
        )
    b("stripe", vermilion, (0, -115, 121.05), (49, 2, 0.14), link="ticket")
    return Asset(
        "ferry_queue_dispenser",
        d.parts,
        (Joint("ticket", (0, -1, 0), 0.043, (0, -0.117, 0.121), damping=1.2, resistance=0.38),),
        sites=(Site("ticket", "stub", ("pull", "take"), (0, -1, 0)),),
        markings=(Marking("queue", "display", "A 001", "front", (0.91, 0.8), style="display"),),
    )


design = Original(
    "ferry_queue_dispenser",
    build,
    family="office_devices",
    environment="workplace",
    interactions=("pull", "take", "dispense"),
    materials=("steel", "polymer", "paper"),
    mechanisms=("slide",),
    notes=(
        "Ferry queue dispenser. Pull out a ticket, take it and advance the counter. The "
        "feed strip resets for the next visitor. Fixed internal roll and cutter. No paper "
        "tearing simulation."
    ),
)
