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


def tandem():
    """A tournament chess clock with independent wide plunger pads."""
    d = Drawing()
    b = d.block
    case = Finish((33, 48, 69), 0.29, 0.44, "brushed")
    walnut = Finish((118, 70, 43), 0.42, 0, "oak")
    cream = Finish((239, 229, 201), 0.28)
    slate = Finish((67, 83, 96), 0.22, 0.1)
    amber = Finish((229, 119, 39), 0.3)
    glass = Finish((11, 30, 31), 0.11, 0.16)
    b("shell", case, (0, 0, 39), (172, 55, 70), 4, solid=True)
    b("gasket", BLACK, (0, -28.5, 39), (159, 3, 52), 1.45)
    b("bezel", NICKEL, (0, -30.6, 39), (156, 1.2, 49), 0.55)
    b("surround", BLACK, (0, -31.7, 39), (154, 1, 47), 0.45)
    b("display", glass, (0, -33.2, 39), (146, 2, 37), 0.9)
    marks = [Marking("readout", "display", "05:00   05:00", "front", (0.97, 0.92), style="display")]
    joints = []
    sites = []
    for side, key, cap in ((-1, "left", cream), (1, "right", slate)):
        x = side * 48
        b(key + "_cheek", walnut, (side * 91, 0, 38), (10, 58, 72), 4, solid=True)
        b(key + "_tread", RUBBER, (side * 72, 0, 2), (26, 48, 4), 1.8, solid=True)
        b(key + "_seat", BLACK, (x, 0, 75), (64, 37, 2), 0.85)
        b(key + "_neck", NICKEL, (x, 0, 80.5), (16, 16, 9), 1, axis="z", link=key)
        b(key + "_pad", cap, (x, 0, 88.5), (60, 35, 9), 4, link=key, grams=23)
        for i in (-1, 0, 1):
            b(f"{key}_flute_{i + 1}", case, (x + 6 * i, 0, 93.04), (1, 19, 0.1), link=key)
        for j, z in enumerate((14, 64)):
            b(f"{key}_boss_{j}", NICKEL, (side * 96.5, 0, z), (1, 6, 6), 0.4, axis="x")
            b(f"{key}_bolt_{j}", BLACK, (side * 97.05, 0, z), (0.12, 2.5, 2.5), axis="x")
        for i in range(6):
            b(f"{key}_vent_{i}", BLACK, (side * (47 + 4 * i), 27.6, 34), (2, 0.3, 21), 0.14)
        b(key + "_index", cap, (x, -27.9, 69), (24, 0.9, 2), 0.4)
        joints.append(
            Joint(
                key,
                (0, 0, -1),
                0.007,
                metres((x, 0, 93)),
                damping=1.4,
                resistance=0.06,
                spring=Spring(230, rest=-0.0015),
            )
        )
        sites.append(Site(key, key + "_pad", ("press", "release"), (0, 0, 1)))
    b("center_seat", BLACK, (0, 0, 75), (27, 17, 2), 0.9)
    b("pause", amber, (0, 0, 79), (22, 12, 6), 2, link="pause", grams=4)
    for side in ("left", "right"):
        b(
            side + "_stroke",
            cream,
            (-2 if side == "left" else 2, 0, 82.06),
            (1.7, 7, 0.16),
            link="pause",
        )
    joints.append(
        Joint(
            "pause",
            (0, 0, -1),
            0.002,
            (0, 0, 0.082),
            damping=0.5,
            resistance=0.02,
            spring=Spring(260, rest=-0.0003),
        )
    )
    sites.append(Site("pause", "pause", ("press",), (0, 0, 1)))
    b("plate", NICKEL, (0, -28.1, 9), (46, 1.2, 7), 0.52)
    marks.append(Marking("maker", "plate", "TANDEM", "front", (0.86, 0.76), style="badge"))
    return Asset("tandem_chess_clock", d.parts, joints, markings=marks, sites=sites)


def cairn():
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


def ferry():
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


DESIGNS = {
    "ferry_queue_dispenser": ferry,
    "cairn_split_lid_tool_chest": cairn,
    "tandem_chess_clock": tandem,
    "kestrel_twin_paddle_key": kestrel,
    "oriole_darkroom_safelight": oriole,
}
