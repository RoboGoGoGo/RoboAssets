from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    """Two folded steel leaves open outwards around a central carry bridge."""
    d = Drawing()
    b = d.block
    scarlet = Finish((161, 46, 30), 0.345, 0.27)
    clinker = Finish((86, 31, 28), 0.28, 0.38)
    felt = Finish((59, 62, 56), 0.96)
    iron = Finish((54, 51, 46), 0.34, 0.52, "brushed")
    b("pan", clinker, (0, 0, 9), (398, 204, 8), 3.9, solid=True)
    b("lining", felt, (0, 0, 14.5), (388, 194, 3), 1.3, solid=True)
    b("divider", iron, (0, 0, 66), (388, 4, 101), 1.6, solid=True)
    b("spine", iron, (0, 0, 121), (390, 12, 10), 3.6, solid=True)
    b("bridge", iron, (0, 0, 218), (406, 14, 15), 5, solid=True)
    b("grip", RUBBER, (0, 0, 218), (162, 27, 27), 3, axis="x", solid=True)
    for i, x in enumerate(range(-70, 71, 10)):
        b("ring_" + str(i), BLACK, (x, 0, 218), (2, 28, 28), 0.95, axis="x")
    markings = []
    sites = [Site("carry", "grip", ("hold",), (0, 0, 1))]
    joints = []
    for side, end in ((-1, "left"), (1, "right")):
        x = side * 197
        b(end + "_runner", RUBBER, (side * 158, 0, 2.5), (32, 189, 5), 2, solid=True)
        b(end + "_wall", scarlet, (x, 0, 69), (6, 206, 114), 2.4, solid=True)
        b(end + "_stanchion", iron, (side * 203, 0, 143), (7, 18, 152), 2.7, solid=True)
        for i, z in enumerate((79, 112, 218)):
            b(f"{end}_stud_{i}", NICKEL, (side * 207, 0, z), (2, 9, 9), 0.8, axis="x")
        b(end + "_collar", NICKEL, (side * 83, 0, 218), (4, 27, 27), 1.4, axis="x")
    for sign, key in ((-1, "front"), (1, "rear")):
        b(key + "_wall", scarlet, (0, sign * 101, 69), (388, 6, 114), 2.8, solid=True)
        b(key + "_rail", clinker, (0, sign * 104, 19), (388, 3, 7), 1.25)
        for i, z in enumerate((36, 106)):
            b(f"{key}_rib_{i}", scarlet, (0, sign * 104, z), (320, 5, 7), 2.4)
        for i, x in enumerate((-175, 175)):
            b(f"{key}_brace_{i}", iron, (x, sign * 105.5, 69), (18, 3, 114), 1)
            for j, z in enumerate((32, 102)):
                b(f"{key}_rivet_{i}_{j}", NICKEL, (x, sign * 108, z), (7, 2, 7), 0.8, axis="y")
        b(key + "_lid", scarlet, (0, sign * 55, 131), (398, 94, 8), 3.9, link=key, grams=478)
        b(key + "_hem", clinker, (0, sign * 10, 136), (392, 4, 3), 1, link=key)
        # The hinge pin runs along X. Knuckles alternate between fixed and moving leaves.
        for i, x in enumerate((-138, 138)):
            for j, offset in enumerate((-25, 0, 25)):
                moving = j == 1
                b(
                    f"{key}_knuckle_{i}_{j}",
                    NICKEL if moving else iron,
                    (x + offset, sign * 106, 130),
                    (24, 12, 12),
                    0.8,
                    axis="x",
                    link=key if moving else "fixed",
                )
                if not moving:
                    b(f"{key}_ear_{i}_{j}", iron, (x + offset, sign * 105, 120), (24, 3, 15), 0.9)
        for i, x in enumerate((-52, 52)):
            b(f"{key}_foot_{i}", NICKEL, (x, sign * 54, 149), (11, 16, 28), 3.4, link=key, grams=21)
        b(key + "_pull", NICKEL, (0, sign * 54, 162), (115, 12, 12), 1.4, axis="x", link=key)
        b(
            key + "_sleeve",
            BLACK,
            (0, sign * 54, 162),
            (85, 16, 16),
            1.7,
            axis="x",
            link=key,
            grams=71,
        )
        joints.append(
            Joint(
                key,
                (-sign, 0, 0),
                1.78,
                metres((0, sign * 54, 170)),
                metres((0, sign * 106, 130)),
                damping=0.08,
                resistance=0.43,
            )
        )
        sites.append(Site(key, key + "_sleeve", ("pull", "open", "close"), (0, 0, 1)))
    for i, x in enumerate((-100, 68)):
        b(f"partition_{i}", iron, (x, -50, 46), (3, 96, 60), 1, solid=True)
    b("badge", NICKEL, (0, -105, 71), (111, 2, 29), 0.9)
    markings.append(Marking("maker", "badge", "C A I R N", "front", (0.92, 0.8), style="badge"))
    return Asset("cairn_split_lid_tool_chest", d.parts, joints, sites=sites, markings=markings)


design = Original(
    "cairn_split_lid_tool_chest",
    build,
    family="toolboxes",
    environment="workplace",
    interactions=("open", "close", "pull", "place", "hold"),
    materials=("steel", "rubber"),
    mechanisms=("hinge",),
    notes=(
        "Cairn split-lid tool chest. Open either lid independently for three front bins and"
        " a long rear bay. Fixed bridge, case and dividers."
    ),
)
