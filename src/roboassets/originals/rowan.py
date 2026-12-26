"""Rowan. Wall ironing station with a folding tapered board and a separate iron rest."""

from math import pi

from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..surfaces import loft
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres

# Height above hinge and full board width. A broad heel feeds into a rounded nose.
OUTLINE = (
    (19, 304),
    (21, 333),
    (27, 352),
    (41, 367),
    (66, 372),
    (628, 372),
    (720, 365),
    (801, 342),
    (885, 301),
    (948, 240),
    (982, 186),
    (1004, 120),
    (1014, 67),
    (1017, 24),
)


def shells(asset):
    result = {}
    for p in asset.parts:
        if p.name not in ("pan", "cover"):
            continue
        w, d, h = p.size
        sections = tuple(
            ((z - 518) * h / 998, width * w / 372, d, 0.45 * d, 0, 0) for z, width in OUTLINE
        )
        result[p.name] = (*loft(sections, steps=9), p.finish)
    return result


def build():
    d = Drawing()
    b = d.block
    ash = Finish((175, 123, 76), 0.39, 0, "oak_cross")
    teal = Finish((39, 84, 86), 0.34, 0.3)
    flax = Finish((179, 183, 171), 0.81)
    b("mount", ash, (117, 0, 232), (692, 38, 464), 8, solid=True)
    for i, x in enumerate((-203, 431)):
        for j, z in enumerate((39, 424)):
            b(f"anchor_{i}_{j}", NICKEL, (x, -20, z), (21, 5, 21), 2, axis="y")
            b(f"slot_{i}_{j}", BLACK, (x, -22.6, z), (12, 1, 3), 0.42)
    b("rack", teal, (0, -41, 109), (440, 42, 138), 12, solid=True)
    b("spindle", NICKEL, (0, -94, 128), (434, 33, 33), 6, axis="x")
    for i, x in enumerate((-204, 204)):
        b(f"ear_{i}", teal, (x, -80, 120), (38, 87, 94), 8, solid=True)
        b(f"pivot_{i}", NICKEL, (x, -94, 128), (51, 46, 46), 4, axis="x")
        for j, z in enumerate((125, 318)):
            b(
                f"stiffener_{i}_{j}",
                NICKEL,
                (x * 0.58, -117, 128 + z),
                (28, 23, 162),
                6,
                link="board",
                grams=105,
            )
    b("tube", teal, (0, -94, 128), (361, 52, 52), 7, axis="x", link="board", grams=468)
    b("pan", teal, (0, -94, 646), (372, 26, 998), link="board")
    b("cover", flax, (0, -73, 646), (372, 19, 998), link="board")
    for i, ((start, w), (end, next_w)) in enumerate(zip(OUTLINE[:-1], OUTLINE[1:], strict=True)):
        width = min(w, next_w)
        mass = 1.88 * width * (end - start) / 350000
        d.parts.append(
            Part(
                f"board_{i}",
                metres((0, -85.25, 128 + (start + end) / 2)),
                metres((width, 43.5, end - start)),
                flax,
                "board",
                mass,
                visible=False,
            )
        )
    b("spine", ash, (0, -116, 643), (64, 24, 873), 9, link="board", grams=331)
    b("plaque", teal, (0, -129, 673), (53, 4, 28), 1.9, link="board")
    for i, x in enumerate((-53, 53)):
        b(
            f"grip_post_{i}",
            NICKEL,
            (x, -141, 906),
            (15, 72, 15),
            2,
            axis="y",
            link="board",
            grams=29,
        )
    b("pull", ash, (0, -177, 906), (145, 31, 31), 8, axis="x", link="board", grams=59)
    b("arm", teal, (327, -47, 107), (190, 59, 86), 8, solid=True)
    b("axle", NICKEL, (327, -97, 115), (199, 34, 34), 6, axis="x")
    for i, x in enumerate((242, 412)):
        b(f"socket_{i}", teal, (x, -87, 107), (29, 66, 64), 7, solid=True)
    for i, x in enumerate((265, 389)):
        b(f"rail_{i}", teal, (x, -97, 259), (15, 24, 304), 6, link="rest", grams=128)
    for i in range(9):
        b(
            f"slat_{i}",
            NICKEL,
            (327, -91, 159 + 26 * i),
            (122, 13, 13),
            2,
            axis="x",
            link="rest",
            grams=22,
        )
    b("stop", RUBBER, (327, -85, 402), (139, 43, 23), 8, link="rest", grams=83)
    return Asset(
        "rowan_ironing_station",
        d.parts,
        (
            Joint(
                "board",
                (1, 0, 0),
                pi / 2,
                (0, -0.177, 0.906),
                (0, -0.094, 0.128),
                damping=2.3,
                resistance=15,
            ),
            Joint(
                "rest",
                (1, 0, 0),
                pi / 2,
                (0.327, -0.085, 0.402),
                (0.327, -0.097, 0.115),
                damping=0.26,
                resistance=1.1,
            ),
        ),
        sites=(
            Site("deploy", "pull", ("pull", "raise"), (0, -1, 0)),
            Site("shelf", "stop", ("lower", "raise"), (0, -1, 0)),
        ),
        markings=(Marking("name", "plaque", "ROWAN", style="badge"),),
    )


design = Original(
    "rowan_ironing_station",
    build,
    family="workbenches",
    environment="home",
    interactions=("raise", "lower", "pull", "place"),
    materials=("wood", "steel", "fabric"),
    mechanisms=("hinge",),
    mapped=True,
    shells=shells,
    coated_parts=("rack", "pan", "cover"),
    notes="Rowan wall ironing station. Lower the board and iron rest independently through 90 degrees. The wall mounting plate is fixed. Mount above the floor to suit the work height. Contact strips approximate the nose. Rigid padding, no ironing tool or garment.",
)
