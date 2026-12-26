from ..model import Asset, Finish, Joint, Site
from .drawing import NICKEL, RUBBER, Drawing, Original


def build():
    """A nine-wire egg slicer with a slotted, dished nest."""
    d = Drawing()
    b = d.block
    bone = Finish((226, 219, 194), 0.34)
    apricot = Finish((189, 62, 25), 0.28)
    wire = Finish((124, 129, 131), 0.24, 0.91)
    for sign in (-1, 1):
        end = "left" if sign < 0 else "right"
        b(end + "_skid", RUBBER, (sign * 31, 0, 1.5), (13, 75, 3), 1.4, solid=True)
        b(end + "_ear", bone, (sign * 48, 43, 10), (7, 15, 15), 3.3, solid=True)
        b(end + "_cap", NICKEL, (sign * 52, 43, 12), (2, 9, 9), 0.85, axis="x")
        b(end + "_rail", apricot, (sign * 40, -3, 12), (8, 92, 7.8), 3, link="bow", grams=5)
        b(end + "_rib", NICKEL, (sign * 40, -1, 15.95), (1.8, 75, 0.5), 0.22, link="bow")
    b("base", bone, (0, 0, 5.5), (101, 100, 5), 2.35, solid=True)
    b("axle", NICKEL, (0, 43, 12), (106, 5, 5), axis="x")
    b("hinge", apricot, (0, 43, 12), (88, 7.6, 7.6), 0.8, axis="x", link="bow")
    d.round_contact("bow", apricot, (0, 43, 12), 3.8, 88, 0, 5)
    b("crossbar", apricot, (0, -45, 12), (79, 8, 8), 2.5, link="bow", grams=5)
    b("paddle", apricot, (0, -55, 12), (44, 18, 8), 3.5, link="bow", grams=5)
    for k in range(3):
        b("grip_" + str(k), RUBBER, (0, -51 - 4 * k, 16), (31, 1.9, 1.1), 0.5, link="bow")
    for i in range(9):
        x = (i - 4) * 7
        b(f"wire_{i}", wire, (x, -1, 12), (0.56, 84, 0.56), axis="y", link="bow", grams=0.16)
        b(f"anchor_{i}", NICKEL, (x, -45, 16), (2.4, 2.4, 0.7), 0.25, axis="z", link="bow")
    # Ten transverse ribs flank the wires. Taller steps at the ends cup the egg.
    for i, rise in enumerate((12, 7, 3.5, 1, 0, 0, 1, 3.5, 7, 12)):
        x = (i - 4.5) * 7
        for k, y in enumerate((-18, -11, 0, 11, 18)):
            h = min(21, 6 + rise + (10, 3, 0, 3, 10)[k])
            b(
                f"nest_{i}_{k}",
                bone,
                (x, y, 8 + h / 2),
                (5.15, 15 if not y else 7, h),
                1.5,
                solid=True,
            )
    return Asset(
        "finch_wire_egg_slicer",
        d.parts,
        (
            Joint(
                "bow",
                (-1, 0, 0),
                1.78,
                (0, -0.063, 0.012),
                (0, 0.043, 0.012),
                damping=0.002,
                resistance=0.021,
            ),
        ),
        sites=(Site("lift", "paddle", ("lift", "press"), (0, 0, 1)),),
    )


design = Original(
    "finch_wire_egg_slicer",
    build,
    family="food_prep",
    environment="kitchen",
    interactions=("lift", "press", "slice"),
    materials=("steel", "polymer", "rubber"),
    mechanisms=("hinge",),
    notes=(
        "Finch wire egg slicer. Lift the bow to load the slotted nest, then press it to "
        "lower nine wires. Fixed nest and axle. No food fracture or wire flex."
    ),
)
