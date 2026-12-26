"""Individual, original mechanisms. Dimensions in the workshop drawings are mm."""

from math import asin

from .dynamics import Spring
from .model import Asset, Finish, Joint, Marking, Part, Site

BRASS = Finish((218, 164, 83), 0.245, 0.88, "brushed")
NICKEL = Finish((190, 199, 206), 0.21, 0.9, "brushed")
BLACK = Finish((22, 25, 29), 0.37, 0.23)
RUBBER = Finish((31, 30, 28), 0.78)


def metres(values):
    return tuple(v / 1000 for v in values)


class Drawing:
    def __init__(self):
        self.parts = []

    def block(
        self, name, finish, center, size, edge=0, *, axis=None, link="fixed", grams=0, solid=False
    ):
        self.parts.append(
            Part(
                name,
                metres(center),
                metres(size),
                finish,
                link,
                grams / 1000,
                bevel=edge / 1000,
                round_axis=axis,
                collision=solid or grams > 0,
            )
        )

    def turn(self, name, finish, x, y, profile):
        self.parts.append(
            Part.revolved(name, [metres(pair) for pair in profile], finish, xy=metres((x, y)))
        )


def kestrel():
    """Two independent inward strokes close the outer contacts behind the pivots."""
    d = Drawing()
    b = d.block
    enamel = Finish((22, 61, 65), 0.24, 0.24)
    paddle = Finish((158, 38, 24), 0.18, 0.05)
    honey = Finish((223, 103, 17), 0.14)
    b("sole", BLACK, (0, 0, 4), (99, 101, 4), 1.8, solid=True)
    b("pinstripe", BRASS, (0, 0, 6.45), (99, 101, 0.9), 0.35)
    b("plinth", enamel, (0, 0, 13.45), (100, 102, 13.1), 4, solid=True)
    b("inset", BLACK, (0, 4, 20.35), (85, 82, 0.7), 0.3)
    b("nameplate", BRASS, (29, -31, 21.1), (24, 8, 0.8), 0.35)
    markings = [Marking("signature", "nameplate", "KESTREL", "top", (0.86, 0.64), style="badge")]
    joints = []
    sites = []
    # The ends of the rear contact buttons have 0.75 mm of clearance at rest.
    stroke = asin(0.75 / 26)
    for key, side in (("dot", -1), ("dash", 1)):
        x = side * 8
        for i, y in enumerate((-40, 40)):
            b(f"{key}_foot_{i}", RUBBER, (side * 39, y, 1), (7, 2), solid=True)
        d.turn(
            key + "_bearing",
            BRASS,
            x,
            4,
            [
                (0, 20.7),
                (6.8, 20.7),
                (6.8, 22),
                (6, 22.6),
                (5, 22.6),
                (5, 28.5),
                (4.6, 29),
                (0, 29),
            ],
        )
        b(key + "_post", NICKEL, (x, 4, 25.1), (8, 8, 8.8), axis="z", solid=True)
        b(key + "_arm", BRASS, (x, -7, 33.5), (5, 82, 8), 0.8, link=key, grams=25)
        b(key + "_hub", BRASS, (x, 4, 33.5), (11, 11, 8), 0.75, axis="z", link=key)
        d.turn(
            key + "_nut",
            NICKEL,
            x,
            4,
            [
                (0, 37.8),
                (5.2, 37.8),
                (5.2, 39),
                (3.8, 39.3),
                (3.8, 40.5),
                (5, 41),
                (5, 43.5),
                (4.4, 44),
                (0, 44),
            ],
        )
        b(key + "_axle", NICKEL, (x, 4, 37.65), (4, 4, 0.3), axis="z")
        b(key + "_slot", BLACK, (x, 4, 44.03), (6, 0.7, 0.06))
        b(key + "_pad", paddle, (x, -60, 33.5), (6, 24, 24), 2.85, link=key, grams=4)
        b(key + "_tang", BRASS, (x, -49, 33.5), (3, 6, 7), 0.6, link=key)
        for i, y in enumerate((-53, -65)):
            b(
                f"{key}_rivet_{i}",
                NICKEL,
                (x + side * 3.1, y, 33.5),
                (0.6, 4, 4),
                0.2,
                axis="x",
                link=key,
            )
            b(
                f"{key}_recess_{i}",
                BLACK,
                (x + side * 3.42, y, 33.5),
                (0.08, 1.8, 1.8),
                axis="x",
                link=key,
            )
        b(key + "_tip", NICKEL, (x + side * 3.5, 30, 33.5), (2, 4, 4), axis="x", link=key)
        b(key + "_insulator", RUBBER, (side * 26, 30, 21.4), (13, 13, 1.4), 0.5)
        b(key + "_terminal", BRASS, (side * 26, 30, 30.5), (10, 10, 17), 1, solid=True)
        b(key + "_contact", NICKEL, (side * 17.125, 30, 33.5), (7.75, 3, 3), axis="x")
        b(key + "_stem", NICKEL, (side * 34, 30, 33.5), (6, 4, 4), axis="x")
        b(key + "_cap", BRASS, (side * 38.5, 30, 33.5), (5, 10, 10), 0.65, axis="x")
        b(key + "_groove", BLACK, (side * 41.04, 30, 33.5), (0.08, 1, 7))
        d.turn(
            key + "_binding",
            BLACK,
            side * 26,
            30,
            [(0, 39), (4, 39), (4, 40), (5, 40.3), (5, 43), (4.5, 43.5), (0, 43.5)],
        )
        b(key + "_bolt", NICKEL, (side * 26, 30, 43.7), (2.5, 0.5))
        # The two enamel inlays show which paddle sends the longer pulse.
        b(key + "_index", BRASS, (side * 27, -16, 21), (17, 13, 0.6), 0.25)
        b(
            key + "_symbol",
            BLACK,
            (side * 27, -16, 21.45),
            (4 if side < 0 else 11, 4, 0.3),
            axis="z" if side < 0 else None,
        )
        joints.append(
            Joint(
                key,
                (0, 0, -side),
                stroke,
                metres((side * 11, -60, 33.5)),
                metres((x, 4, 33.5)),
                damping=0.002,
                resistance=0.0001,
                spring=Spring(0.55),
            )
        )
        sites.append(Site(key, key + "_pad", ("press", "release"), (side, 0, 0)))
    d.turn("bezel", BRASS, 32, 2, [(0, 20.7), (5, 20.7), (5, 22.5), (4.6, 23), (0, 23)])
    d.turn(
        "signal",
        honey,
        32,
        2,
        [(0, 23), (3.8, 23), (3.8, 24), (3.5, 25), (2.8, 26), (1.7, 26.6), (0, 26.9)],
    )
    return Asset("kestrel_twin_paddle_key", d.parts, joints, sites=sites, markings=markings)


def oriole():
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


DESIGNS = {"kestrel_twin_paddle_key": kestrel, "oriole_darkroom_safelight": oriole}
