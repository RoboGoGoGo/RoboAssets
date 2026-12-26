from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original


def build():
    """A trunnion-mounted safelight with a recessed red filter and cooling fins."""
    d = Drawing()
    b = d.block
    shell = Finish((231, 212, 168), 0.32, 0.17)
    oxblood = Finish((100, 18, 18), 0.31, 0.3)
    filter_red = Finish((174, 12, 9), 0.14, 0.12)
    iron = Finish((56, 53, 48), 0.26, 0.55, "brushed")
    b("foot", RUBBER, (0, 0, 2), (152, 108, 4), 1.8, solid=True)
    b("shoe", iron, (0, 0, 8), (158, 114, 8), 3.8, solid=True)
    b("base", shell, (0, 0, 18), (154, 110, 12), 5.6, solid=True)
    b("badge", oxblood, (-26, -38, 24.6), (68, 15, 1.2), 0.55)
    b("escutcheon", iron, (38, -38, 25), (45, 16, 2), 0.85)
    b("slot", BLACK, (38, -38, 26.3), (36, 9, 0.6), 0.22)
    b("switch", oxblood, (29, -38, 30.6), (16, 13, 8), 2, link="control", grams=6)
    for i in range(4):
        b(f"ridge_{i}", shell, (24.5 + 3 * i, -38, 34.8), (1, 9, 0.5), 0.21, link="control")
    # A through-axis at z=119 leaves room to tilt without sweeping into the switch.
    for sign, side in ((-1, "left"), (1, "right")):
        x = sign * 68
        b(side + "_foot", iron, (x, 6, 27), (15, 56, 6), 2, solid=True)
        b(side + "_fork", oxblood, (x, 6, 74), (7, 26, 90), 2.9, solid=True)
        b(side + "_end", oxblood, (x, 6, 119), (7, 26, 26), 1.4, axis="x")
        b(side + "_boss", iron, (sign * 61, 6, 119), (7, 19, 19), 1, axis="x")
        b(side + "_pin", NICKEL, (sign * 56, 6, 119), (6, 9, 9), axis="x")
        b(side + "_washer", NICKEL, (sign * 72.5, 6, 119), (2, 24, 24), 0.6, axis="x")
        b(side + "_grip", BLACK, (sign * 78, 6, 119), (9, 21, 21), 1.8, axis="x")
        b(side + "_plug", iron, (sign * 83, 6, 119), (1, 13, 13), 0.3, axis="x")
        b(side + "_slot", BLACK, (sign * 83.55, 6, 119), (0.15, 7, 1))
        for y in (-14, 26):
            b(side + ("_front" if y < 0 else "_back"), NICKEL, (x, y, 30.65), (2.6, 1.3))

    def disk(name, finish, y, diameter, thickness, edge, weight=0):
        b(
            name,
            finish,
            (0, y, 119),
            (diameter, thickness, diameter),
            edge,
            axis="y",
            link="tilt",
            grams=weight,
        )

    disk("housing", shell, 5, 108, 51, 6, 364)
    disk("back", iron, 33, 93, 5, 2, 75)
    for i in range(4):
        disk(f"sink_{i}", BLACK, 37.5 + 4 * i, 69 - 5 * i, 4, 1)
        disk(f"fin_{i}", iron, 39 + 4 * i, 85 - 5 * i, 1.5, 0.65)
    disk("cover", oxblood, 53, 51, 4, 1.9)
    disk("gasket", RUBBER, -22, 105, 3, 1.2)
    disk("rim", iron, -27, 114, 7, 2, 68)
    disk("reveal", BLACK, -31, 103, 1, 0.42)
    disk("diffuser", filter_red, -32.5, 96, 2, 0.9, 26)
    for i in range(-4, 5):
        b(
            f"prism_{i + 4}",
            filter_red,
            (i * 10, -33.85, 119),
            (1.3, 1, 2 * (46**2 - (10 * i) ** 2) ** 0.5),
            0.48,
            link="tilt",
        )
    for j, (x, z) in enumerate([(0, 54), (0, -54), (-54, 0), (54, 0)]):
        b(f"screw_{j}", NICKEL, (x, -31, 119 + z), (4, 1, 4), 0.35, axis="y", link="tilt")
    return Asset(
        "oriole_darkroom_safelight",
        d.parts,
        (
            Joint(
                "tilt",
                (-1, 0, 0),
                1.31,
                (0, -0.027, 0.176),
                (0, 0.006, 0.119),
                damping=0.15,
                resistance=0.12,
            ),
            Joint(
                "control", (1, 0, 0), 0.018, (0.029, -0.038, 0.0346), damping=1.8, resistance=0.38
            ),
        ),
        markings=(
            Marking("maker", "badge", "ORIOLE   /   RED", "top", (0.9, 0.72), style="badge"),
        ),
        sites=(
            Site("aim", "rim", ("tilt", "aim"), (0, 0, 1)),
            Site("power", "switch", ("slide", "switch"), (0, 0, 1)),
        ),
    )


design = Original(
    "oriole_darkroom_safelight",
    build,
    family="room_lighting",
    environment="workplace",
    interactions=("slide", "switch", "aim", "tilt"),
    materials=("steel", "polymer", "glass"),
    mechanisms=("hinge", "slide"),
    notes=(
        "Oriole darkroom safelight. Slide the power switch, dim or brighten the filter and "
        "aim the head. Fixed fasteners. Emission is illustrative and does not model "
        "spectral response or scene exposure."
    ),
)
