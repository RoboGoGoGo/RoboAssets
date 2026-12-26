"""Vesper. Single-serve press with a sliding filter carrier below a glass cylinder."""

from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..refrigerators import GLASS
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    basalt = Finish((42, 43, 40), 0.36, 0.52)
    wood = Finish((132, 73, 44), 0.32, 0, "oak_cross")
    b("foot", RUBBER, (0, 0, 3), (76, 6), 2, solid=True)
    b("slab", wood, (0, 0, 15), (89, 21), 5, solid=True)
    b("skirt", BRASS, (0, 0, 15), (89.15, 2), 0.91)
    b("mat", basalt, (0, -18, 27), (59, 4), 1.9, solid=True)
    for i, r in enumerate((28, 39, 50)):
        d.turn(
            f"guide_{i}", BRASS, 0, -18, [(r, 28), (r + 1, 28), (r + 1, 29.3), (r, 29.3), (r, 28)]
        )
    b("heel", basalt, (0, 59, 35), (76, 41, 23), 7, solid=True)
    b("standard", basalt, (0, 59, 144), (53, 34, 216), 9)
    b("inlay", wood, (0, 42, 91), (35, 5, 82), 2.4)
    b("tag", BRASS, (0, 39, 90), (34, 2, 13), 0.95)
    b("neck", basalt, (0, 36, 240), (54, 24, 31), 5, solid=True)
    marks = [Marking("name", "tag", "VESPER", style="badge")]

    def fixed_contact(name, xyz, size):
        d.parts.append(Part(name, metres(xyz), metres(size), basalt, visible=False))

    for i, sign in enumerate((-1, 1)):
        fixed_contact(f"post_{i}", (sign * 18, 59, 144), (16, 34, 216))
        fixed_contact(f"liner_{i}", (0, 59 + sign * 13.5, 144), (20, 7, 216))
    # Cylindrical brew chamber, inside radius 33 mm. The top is open.
    d.turn(
        "glass",
        GLASS,
        0,
        -18,
        [
            (37, 166),
            (37, 275),
            (36.7, 277),
            (35, 278),
            (33.5, 277),
            (33, 275),
            (33, 166),
            (37, 166),
        ],
    )
    for z, h, r, finish, name in (
        (166, 14, 46, basalt, "flange"),
        (225, 30, 44, basalt, "yoke"),
        (252, 3, 44.5, BRASS, "fillet"),
        (268, 5, 39, NICKEL, "lip"),
    ):
        d.turn(
            name,
            finish,
            0,
            -18,
            [(37, z), (r - 1, z), (r, z + 1), (r, z + h - 1), (r - 1, z + h), (37, z + h), (37, z)],
        )
    # Leave the whole plunger bore clear, including the tangencies.
    for i, sign in enumerate((-1, 1)):
        for j, (x, y, w, h) in enumerate(
            ((0, 35, 15, 3.5), (15, 33, 13, 3), (26, 26, 8, 3), (-15, 33, 13, 3), (-26, 26, 8, 3))
        ):
            fixed_contact(f"north_{i}_{j}", (x, -18 + sign * y, 221), (w, h, 110))
            fixed_contact(f"east_{i}_{j}", (sign * y, -18 + x, 221), (h, w, 110))
        b(f"cheek_{i}", NICKEL, (sign * 49, -8, 163), (10, 113, 26), 4, solid=True)
        b(f"guideway_{i}", basalt, (sign * 42, -8, 147), (22, 113, 6), 2.5, solid=True)
        for j, y in enumerate((-49, 35)):
            b(f"fastener_{i}_{j}", BRASS, (sign * 54, y, 162), (3, 10, 10), 1.4, axis="x")
    for i in range(8):
        b(f"graduation_{i}", BLACK, (0, -55, 186 + 5 * i), (19 if i % 2 == 0 else 8, 1, 1.4), 0.48)
    # One captive basket slides out between the ledges for access from above.
    b("filter", NICKEL, (0, -18, 152), (40, 3), 1.4, link="basket", grams=59)
    d.parts.append(
        Part.revolved(
            "basket_wall",
            [metres(a) for a in ((38, 152), (41, 152), (41, 164), (40, 165), (38, 165), (38, 152))],
            basalt,
            "basket",
            xy=(0, -0.018),
        )
    )
    for i in range(9):
        b(
            f"screen_{i}",
            BLACK,
            (-24 + 6 * i, -18, 153.55),
            (1.5, 1.8 * (33**2 - (-24 + 6 * i) ** 2) ** 0.5, 0.24),
            link="basket",
        )
    for i, x in enumerate((-39, 39)):
        b(f"tongue_{i}", NICKEL, (x, 14, 154), (8, 82, 7), 1.6, link="basket", grams=27)
    b("ferrule", BRASS, (0, -64, 157), (17, 17, 15), 2, link="basket", grams=14)
    b("pull", wood, (0, -99, 157), (24, 59, 22), 7, link="basket", grams=36)
    b("cap", BRASS, (0, -128, 157), (17, 3, 17), 1.45, axis="y", link="basket")
    # The press face starts above the rim to allow filling from the side.
    b("seal", RUBBER, (0, -18, 303), (32.5, 9), 1.8, link="press", grams=32)
    b("piston", NICKEL, (0, -18, 310), (31, 7), 2, link="press", grams=87)
    b("stem", NICKEL, (0, -18, 370), (9, 119), 1, link="press", grams=121)
    b("boss", BRASS, (0, -18, 421), (16, 16), 3, link="press", grams=32)
    # The piston remains captive when raised above the mouth for filling.
    b("sleeve", NICKEL, (0, 59, 255), (15, 10), 1.8)
    b("guide_seal", RUBBER, (0, 59, 261), (13, 3), 1.3)
    b("guide", NICKEL, (0, 59, 321), (9, 196), 1.4, link="press", grams=102)
    b("bridge", basalt, (0, 21, 418), (22, 103, 15), 5, link="press", grams=66)
    b("button_back", BRASS, (0, 59, 426), (7, 3), 1.4, link="press")
    b("palm", wood, (0, -18, 439), (42, 25), 11, link="press", grams=68)
    b("button", BRASS, (0, -18, 451), (14, 2), 0.97, link="press")
    return Asset(
        "vesper_coffee_press",
        d.parts,
        (
            Joint("press", (0, 0, -1), 0.128, (0, -0.018, 0.4515), damping=6, resistance=6.7),
            Joint("basket", (0, -1, 0), 0.092, (0, -0.105, 0.157), damping=1.5, resistance=1),
        ),
        markings=marks,
        sites=(
            Site("push", "palm", ("push", "pull"), (0, 0, 1)),
            Site("load", "pull", ("slide",), (0, 0, 1)),
        ),
    )


design = Original(
    "vesper_coffee_press",
    build,
    family="coffee_equipment",
    environment="kitchen",
    interactions=("push", "pull", "slide", "press"),
    materials=("glass", "wood", "steel", "rubber"),
    mechanisms=("slide",),
    mapped=True,
    fine_turning=True,
    coated_parts=("standard", "heel", "neck"),
    notes="Vesper single-cup coffee press. Slide out the captive basket to load it, push it in and depress the palm pad 128 mm. The open chamber and stand stay fixed. Mesh strainer details are visual. No extraction, filtration or fluid simulation.",
)
