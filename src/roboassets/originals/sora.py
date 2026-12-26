from ..model import Asset, Finish, Joint, Part, Site
from .drawing import BLACK, BRASS, Drawing, Original, metres


def build():
    """A glazed salt cellar and an oak lid sweeping horizontally around a brass pivot."""
    d = Drawing()
    b = d.block
    glaze = Finish((49, 88, 88), 0.19)
    clay = Finish((166, 117, 79), 0.8)
    birch = Finish((184, 128, 69), 0.42, 0, "oak_cross")
    ivory = Finish((231, 212, 171), 0.27)
    # Exposed foot ring and a 5 mm floor below the concave salt well.
    d.turn("foot", clay, 0, 0, [(43, 0), (49, 0), (50, 1), (50, 4), (43, 4), (43, 0)])
    d.turn(
        "crock",
        glaze,
        0,
        0,
        [
            (0, 4),
            (49, 4),
            (53, 5),
            (56, 7),
            (58, 10),
            (59, 14),
            (59, 45),
            (58, 48),
            (56, 50),
            (53, 51),
            (50, 51),
            (48, 50),
            (47, 48),
            (47, 17),
            (46, 14),
            (44, 11),
            (40, 9),
            (0, 9),
        ],
    )
    # Thin slip decoration follows the lower shoulder at the circumference.
    for i, z in enumerate((16, 19, 42)):
        d.turn(
            "line_" + str(i),
            ivory,
            0,
            0,
            [
                (58.95, z),
                (59.22, z),
                (59.35, z + 0.2),
                (59.35, z + 0.8),
                (59.22, z + 1),
                (58.95, z + 1),
                (58.95, z),
            ],
        )

    def proxy(name, center, size):
        d.parts.append(Part(name, metres(center), metres(size), glaze, visible=False))

    proxy("floor", (0, 0, 4.5), (50, 9))
    # Stair-stepped inner wall proxies leave the central 94 mm opening clear.
    for sign, side in ((-1, "left"), (1, "right")):
        for j, (offset, across, length, depth) in enumerate(
            ((0, 52, 28, 10), (22, 49, 16, 9), (34, 41, 10, 8))
        ):
            for k, x in enumerate([0] if not offset else [-offset, offset]):
                proxy(f"{side}_wall_{j}_{k}", (x, sign * across, 29), (length, depth, 39))
                proxy(f"{side}_side_{j}_{k}", (sign * across, x, 29), (depth, length, 39))
    d.turn("bushing", BRASS, 0, 54, [(0, 51), (4.5, 51), (4.5, 52), (0, 52)])
    d.turn(
        "pin",
        BRASS,
        0,
        54,
        [(0, 52), (2.5, 52), (2.5, 62.5), (5, 62.5), (5, 63.5), (4.5, 64.5), (3, 65), (0, 65)],
    )
    b("slot", BLACK, (0, 54, 65.04), (5, 0.65, 0.1))
    b("lid", birch, (0, 0, 57), (119, 119, 10), 2.15, axis="z", link="lid")
    d.round_contact("lid", birch, (0, 0, 57), 59.5, 10, 2, 78)
    # A small raised finial gives fingers purchase through the entire arc.
    b("boss", BRASS, (0, -42, 63), (18, 18, 2), 0.75, axis="z", link="lid", grams=4)
    b("stem", BRASS, (0, -42, 68), (9, 9, 8), 0.8, axis="z", link="lid", grams=5)
    b("pull", birch, (0, -42, 76), (24, 24, 9), 3.9, axis="z", link="lid", grams=6)
    return Asset(
        "sora_swivel_salt_cellar",
        d.parts,
        (
            Joint(
                "lid",
                (0, 0, 1),
                3.141592653589793,
                (0, -0.042, 0.0805),
                (0, 0.054, 0.057),
                damping=0.012,
                resistance=0.025,
            ),
        ),
        sites=(Site("grip", "pull", ("open", "close", "turn"), (0, 0, 1)),),
    )


design = Original(
    "sora_swivel_salt_cellar",
    build,
    family="ramekins",
    environment="kitchen",
    interactions=("open", "close", "turn"),
    materials=("ceramic", "brass", "wood"),
    mechanisms=("hinge",),
    notes=(
        "Sora swivel salt cellar. Swing the lid by the front pull to uncover the well. "
        "Fixed ceramic bowl, brass pivot and foot. No salt particles."
    ),
    mapped=True,
)
