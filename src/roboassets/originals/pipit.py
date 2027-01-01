from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Part, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    """Countertop cherry pitter. A narrow punch passes through a flared ceramic seat."""
    d = Drawing()
    b = d.block
    shell = Finish((156, 36, 46), 0.2, 0.17)
    porcelain = Finish((243, 230, 196), 0.21)
    pewter = Finish((108, 118, 117), 0.3, 0.62, "brushed")
    b("pad", RUBBER, (0, 3, 2), (90, 122, 4), 1.8, solid=True)
    b("base", shell, (0, 3, 7), (95, 128, 6), 2.9, solid=True)
    for side, x in (("left", -1), ("right", 1)):
        b(side + "_rail", shell, (x * 41, 3, 30), (11, 125, 40), 5, solid=True)
        b(side + "_lip", pewter, (x * 42, 3, 46), (10, 126, 2), 0.95)
        b(side + "_shoulder", shell, (x * 29.5, 2, 53), (34, 126, 8), 3.8, solid=True)
        b(side + "_rim", pewter, (x * 32, -2, 27), (3, 104, 25), 1.4, link="tray", grams=12)
    b("stop", shell, (0, 60, 30), (74, 12, 40), 4, solid=True)
    b("sill", shell, (0, -46, 53), (27, 30, 8), 3, solid=True)
    b("back", shell, (0, 29, 53), (27, 72, 8), 3, solid=True)
    # Leave a through aperture from the ceramic seat to the open tray.
    d.turn(
        "seat",
        porcelain,
        0,
        -19,
        [
            (7, 57),
            (19, 57),
            (22, 59),
            (23, 62),
            (22.5, 66),
            (21, 68),
            (19, 69),
            (17, 69),
            (14, 68),
            (11, 66),
            (9, 63),
            (7, 62),
            (7, 57),
        ],
    )
    d.turn(
        "glaze_line",
        shell,
        0,
        -19,
        [(22.8, 61.8), (23.25, 61.8), (23.2, 63), (22.8, 63), (22.8, 61.8)],
    )
    for i, sign in enumerate((-1, 1)):
        for k, axis in enumerate(("x", "y")):
            x, y, w, h = (sign * 14, -19, 12, 15) if not k else (0, -19 + sign * 14, 28, 12)
            d.parts.append(
                Part(
                    f"seat_{axis}_{i}",
                    metres((x, y, 61)),
                    metres((w, h, 8)),
                    porcelain,
                    visible=False,
                )
            )
    b("post", shell, (0, 44, 102), (44, 39, 96), 9, solid=True)
    # Stop the arch at the back of the sleeve. The 13 mm ram slides through
    # a continuous bore with 0.35 mm radial clearance, even under the trim.
    b("arch", shell, (0, 28.5, 150), (43, 71, 28), 10)
    d.turn(
        "flange",
        pewter,
        0,
        -19,
        [
            (10.8, 133),
            (18.5, 133),
            (20.5, 133.54),
            (21.96, 135),
            (22.5, 137),
            (22.5, 163),
            (21.96, 165),
            (20.5, 166.46),
            (18.5, 167),
            (10.8, 167),
            (10.8, 133),
        ],
    )
    d.turn(
        "guide",
        BLACK,
        0,
        -19,
        [
            (6.85, 131.6),
            (7.45, 131),
            (9.4, 131),
            (10.53, 131.47),
            (11, 132.6),
            (11, 167.4),
            (10.53, 168.53),
            (9.4, 169),
            (7.45, 169),
            (6.85, 168.4),
            (6.85, 131.6),
        ],
    )
    for i, z in enumerate((141, 145, 149)):
        d.turn(
            f"trim_{i}",
            BRASS,
            0,
            -19,
            [
                (22.2, z - 0.525),
                (22.53, z - 0.42),
                (22.65, z - 0.105),
                (22.65, z + 0.105),
                (22.53, z + 0.42),
                (22.2, z + 0.525),
                (22.2, z - 0.525),
            ],
        )
    b("pin", NICKEL, (0, -19, 114), (6, 6, 28), 1.2, axis="z", link="punch", grams=6)
    b("ram", pewter, (0, -19, 174), (13, 13, 99), 1.9, axis="z", link="punch", grams=55)
    b("button", shell, (0, -19, 230), (53, 53, 18), 7.5, axis="z", link="punch", grams=32)
    b("thumb", RUBBER, (0, -19, 238), (35, 35, 4), 1.95, axis="z", link="punch", grams=4)
    # Seat the leading edge 1 mm into the rounded drawer face. Keep the
    # rear stop at +50 mm so the opening and full pull stay unchanged.
    b("tray_floor", pewter, (0, -2.5, 13), (67, 105, 3), 1.35, link="tray", grams=28)
    b("tray_end", pewter, (0, 48, 27), (62, 4, 25), 1.8, link="tray", grams=9)
    b("face", porcelain, (0, -57, 28), (69, 6, 34), 2.75, link="tray", grams=16)
    b("grip", shell, (0, -65, 28), (45, 12, 14), 4, link="tray", grams=9)
    for i, x in enumerate((-15, 15)):
        b(f"rivet_{i}", BRASS, (x, -71, 28), (4, 1.4, 4), 0.65, axis="y", link="tray")
    return Asset(
        "pipit_cherry_pitter",
        d.parts,
        (
            Joint(
                "punch",
                (0, 0, -1),
                0.047,
                (0, -0.019, 0.240),
                damping=1.9,
                resistance=0.1,
                spring=Spring(190, rest=-0.008),
            ),
            Joint("tray", (0, -1, 0), 0.079, (0, -0.071, 0.028), damping=1, resistance=0.55),
        ),
        sites=(
            Site("press", "thumb", ("press", "release"), (0, 0, 1)),
            Site("pull", "grip", ("open", "close"), (0, -1, 0)),
        ),
    )


design = Original(
    "pipit_cherry_pitter",
    build,
    family="prep_utensils",
    environment="kitchen",
    interactions=("press", "release", "open", "close"),
    materials=("steel", "polymer", "ceramic"),
    mechanisms=("slide",),
    notes=(
        "Pipit cherry pitter. Press the spring-return punch through the ceramic seat and "
        "pull the lower tray to empty it. Fixed guide and column. No fruit or pit "
        "separation."
    ),
)
