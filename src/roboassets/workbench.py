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

    def round_contact(self, link, finish, center, radius, length, axis, grams):
        """Inscribed strips for the box-based native solver, weighted by volume."""
        edges = [
            radius * i
            for i in (
                -0.995,
                -0.96,
                -0.89,
                -0.8,
                -0.69,
                -0.55,
                -0.39,
                -0.22,
                -0.075,
                0.075,
                0.22,
                0.39,
                0.55,
                0.69,
                0.8,
                0.89,
                0.96,
                0.995,
            )
        ]
        strips = []
        for lo, hi in zip(edges, edges[1:], strict=False):
            half = (radius**2 - max(abs(lo), abs(hi)) ** 2) ** 0.5
            strips.append(((lo + hi) / 2, hi - lo, 2 * half))
        area = sum(w * h for _, w, h in strips)
        for i, (offset, w, h) in enumerate(strips):
            point = list(center)
            point[(axis + 1) % 3] += offset
            size = [length, w, h]
            size = size[-axis:] + size[:-axis]
            self.parts.append(
                Part(
                    f"{link}_contact_{i}",
                    metres(point),
                    metres(size),
                    finish,
                    link,
                    grams * w * h / area / 1000,
                    visible=False,
                )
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


def sora():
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


def arden():
    """Counter-rotating kitchen sheeter. Nominal nip is two millimetres."""
    d = Drawing()
    b = d.block
    enamel = Finish((37, 94, 79), 0.235, 0.34)
    steel = Finish((200, 196, 182), 0.28, 0.86, "brushed")
    wood = Finish((161, 84, 42), 0.35, 0, "oak_cross")
    b("sole", RUBBER, (0, 0, 4), (217, 152, 8), 3.8, solid=True)
    b("bed", enamel, (0, 0, 14), (224, 157, 12), 5.5, solid=True)
    b("tray", steel, (0, -4, 21), (151, 140, 2), 0.8, solid=True)
    joints = []
    for i, side in enumerate((-1, 1)):
        end = "left" if i == 0 else "right"
        x = 92 * side
        b(end + "_foot", enamel, (x, 0, 28), (29, 135, 16), 6, solid=True)
        b(end + "_cheek", enamel, (x, 0, 83), (25, 108, 108), 10, solid=True)
        b(end + "_gasket", BLACK, (105 * side, 0, 89), (2, 94, 81), 0.9)
        b(end + "_panel", steel, (107 * side, 0, 89), (2, 91, 78), 0.9)
        b(end + "_heel", enamel, (x, 0, 138), (24, 107, 9), 4)
        for k, y in enumerate((-40, 40)):
            for j, z in enumerate((58, 120)):
                b(f"{end}_stud_{k}_{j}", NICKEL, (side * 108.6, y, z), (1.4, 6, 6), 0.5, axis="x")
        for k, y in enumerate((-21, 21)):
            b(f"{end}_bearing_{k}", BLACK, (side * 77.5, y, 104), (4, 35, 35), 1.2, axis="x")
            b(f"{end}_cover_{k}", enamel, (side * 110, y, 104), (5, 31, 31), 1.6, axis="x")
            b(f"{end}_bush_{k}", NICKEL, (side * 113, y, 104), (2, 21, 21), 0.8, axis="x")
    for key, sign in (("crank", -1), ("idler", 1)):
        y = 21 * sign
        b(key + "_drum", steel, (0, y, 104), (151, 40, 40), 0.8, axis="x", link=key)
        d.round_contact(key, steel, (0, y, 104), 20, 151, 0, 473)
        b(key + "_shaft", NICKEL, (0, y, 104), (234, 10, 10), 1, axis="x", link=key)
        for i, x in enumerate((-65, 65)):
            b(f"{key}_ring_{i}", BLACK, (x, y, 104), (0.85, 40.15, 40.15), 0.2, axis="x", link=key)
        b(key + "_index", BLACK, (-117.1, y, 104), (0.3, 2.1, 7), link=key)
        point = (196, y, 40) if key == "crank" else (0, y, 123.94)
        joints.append(
            Joint(
                key,
                (sign, 0, 0),
                6.283185307179586,
                metres(point),
                metres((0, y, 104)),
                damping=0.014,
                resistance=0.05,
            )
        )
    b("hub", NICKEL, (122, -21, 104), (14, 26, 26), 2.3, axis="x", link="crank", grams=21)
    b("throw", enamel, (130, -21, 72), (8, 18, 80), 3.7, link="crank", grams=40)
    b("stud", NICKEL, (135, -21, 104), (2, 10, 10), 0.7, axis="x", link="crank")
    b("shank", NICKEL, (145, -21, 40), (24, 9, 9), 0.9, axis="x", link="crank", grams=10)
    b("handle", wood, (190, -21, 40), (70, 26, 26), 5, axis="x", link="crank", grams=28)
    for i, x in enumerate((156, 222)):
        b(f"ferrule_{i}", BRASS, (x, -21, 40), (5, 24, 24), 0.7, axis="x", link="crank")
    b("maker", BRASS, (0, -78.7, 14), (70, 1.6, 10), 0.7)
    return Asset(
        "arden_countertop_pasta_roller",
        d.parts,
        joints,
        markings=(Marking("logo", "maker", "ARDEN", "front", (0.83, 0.8), style="badge"),),
        sites=(Site("grip", "handle", ("turn", "roll"), (0, 0, -1)),),
    )


def finch():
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


def pipit():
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
    b("arch", shell, (0, 22.5, 150), (43, 83, 28), 10)
    b("flange", pewter, (0, -19, 150), (45, 45, 34), 4, axis="z")
    b("guide", BLACK, (0, -19, 150), (22, 22, 38), 1.6, axis="z")
    for i, z in enumerate((141, 145, 149)):
        b("trim_" + str(i), BRASS, (0, -19, z), (45.3, 45.3, 1.05), 0.42, axis="z")
    b("pin", NICKEL, (0, -19, 114), (6, 6, 28), 1.2, axis="z", link="punch", grams=6)
    b("ram", pewter, (0, -19, 174), (13, 13, 99), 1.9, axis="z", link="punch", grams=55)
    b("button", shell, (0, -19, 230), (53, 53, 18), 7.5, axis="z", link="punch", grams=32)
    b("thumb", RUBBER, (0, -19, 238), (35, 35, 4), 1.95, axis="z", link="punch", grams=4)
    b("tray_floor", pewter, (0, -2, 13), (67, 104, 3), 1.35, link="tray", grams=28)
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


def rill():
    """A reversible tabletop photography stage with 24 index stations."""
    from math import cos, pi, sin

    d = Drawing()
    b = d.block
    shell = Finish((46, 52, 62), 0.36, 0.32)
    alloy = Finish((160, 173, 182), 0.33, 0.74, "brushed")
    mat = Finish((212, 216, 218), 0.78)
    blue = Finish((29, 103, 135), 0.24, 0.13)
    orange = Finish((214, 76, 24), 0.3)
    green = Finish((55, 188, 112), 0.18)
    d.turn(
        "pedestal",
        shell,
        0,
        17,
        [
            (0, 4),
            (94, 4),
            (98, 5),
            (100, 9),
            (100, 28),
            (99, 31),
            (96, 33),
            (80, 33),
            (80, 35),
            (0, 35),
        ],
    )
    d.turn("waist", alloy, 0, 17, [(99.9, 12), (100.25, 12), (100.25, 15), (99.9, 15), (99.9, 12)])
    # A stepped footprint under the spindle, with a projecting switch deck.
    for i, (x, w, h) in enumerate(
        ((0, 74, 184), (-51, 28, 143), (51, 28, 143), (-79, 28, 70), (79, 28, 70))
    ):
        d.parts.append(
            Part(
                f"base_contact_{i}", metres((x, 17, 19.5)), metres((w, h, 31)), shell, visible=False
            )
        )
    for i, (x, y) in enumerate(((-54, 70), (54, 70), (-52, -98), (52, -98))):
        b(f"pad_{i}", RUBBER, (x, y, 2), (10, 4), solid=True)
    b("console", shell, (0, -92, 18), (146, 58, 28), 7, solid=True)
    b("trim", alloy, (0, -102, 32), (136, 34, 2), 0.9)
    b("insert", BLACK, (0, -102, 33), (132, 31, 1), 0.4)
    b("face", BLACK, (0, -121, 18), (114, 1, 19), 0.49)
    b("display", Finish((17, 27, 33), 0.16), (0, -122, 18), (90, 1.4, 15), 0.65)
    b("status", green, (-51, -122, 18), (5, 2, 5), 0.8, axis="y")
    b("spindle", BLACK, (0, 17, 36), (110, 110, 2), axis="z")
    for name, finish, profile in (
        (
            "rim",
            alloy,
            [
                (0, 37),
                (101, 37),
                (103, 37.5),
                (104, 38.5),
                (104, 41),
                (103.45, 41.5),
                (103.45, 42.5),
                (104, 43),
                (104, 45),
                (103.5, 46.3),
                (102, 47),
                (0, 47),
            ],
        ),
        ("pad", mat, [(0, 47), (98, 47), (98.5, 47.5), (98.5, 48.4), (97.9, 49), (0, 49)]),
    ):
        d.parts.append(
            Part.revolved(name, [metres(v) for v in profile], finish, "platter", xy=(0, 0.017))
        )
    d.round_contact("platter", mat, (0, 17, 43), 98.5, 12, 2, 490)
    for i in range(24):
        a = i * pi / 12
        x, y = 92 * sin(a), 17 - 92 * cos(a)
        r = 3 if i == 0 else 1.7 if i % 6 == 0 else 0.85
        b(f"dot_{i}", orange if i == 0 else shell, (x, y, 49.025), (r, 0.07), link="platter")
    for i, r in enumerate((29, 55, 81)):
        d.parts.append(
            Part.revolved(
                f"guide_{i}",
                [
                    metres(v)
                    for v in [
                        (r, 48.96),
                        (r + 0.45, 48.96),
                        (r + 0.45, 49.05),
                        (r, 49.05),
                        (r, 48.96),
                    ]
                ],
                alloy,
                "platter",
                xy=(0, 0.017),
            )
        )
    b("center", shell, (0, 17, 49.025), (1.3, 0.06), link="platter")
    joints = [
        Joint(
            "platter",
            (0, 0, 1),
            2 * pi,
            (0, -0.074, 0.049),
            (0, 0.017, 0.043),
            damping=0.045,
            resistance=0.12,
        )
    ]
    marks = [Marking("angle", "display", "000   3 RPM", "front", (0.95, 0.9), style="display")]
    sites = [Site("spin", "pad", ("turn",), (0, -0.8, 1))]
    for i, (key, text, color) in enumerate(
        (
            ("start", "RUN", blue),
            ("stop", "STOP", orange),
            ("reverse", "REV", shell),
            ("rate", "RPM", shell),
            ("index", "15", shell),
        )
    ):
        x = 25 * (i - 2)
        b(key + "_key", color, (x, -103, 38.5), (22, 18, 5), 2.4, link=key, grams=4)
        b(key + "_stem", BLACK, (x, -103, 34), (8, 8, 5), 1, axis="z", link=key)
        marks.append(Marking(key + "_legend", key + "_key", text, "top", (0.78, 0.49), style="key"))
        sites.append(Site(key, key + "_key", ("press", "release"), (0, 0, 1)))
        joints.append(
            Joint(
                key,
                (0, 0, -1),
                0.002,
                metres((x, -103, 41)),
                damping=0.45,
                resistance=0.02,
                spring=Spring(365, rest=-0.0003),
            )
        )
    return Asset("rill_photo_turntable", d.parts, joints, sites=sites, markings=marks)


def meridian():
    """Semicircular test dial. The pointer travels clockwise across the ivory scale."""
    from math import cos, pi, sin

    d = Drawing()
    b = d.block
    charcoal = Finish((48, 43, 36), 0.31, 0.2)
    ivory = Finish((242, 229, 190), 0.48)
    red = Finish((174, 39, 30), 0.26)
    jade = Finish((44, 111, 91), 0.27)
    wood = Finish((125, 65, 31), 0.39, 0, "oak")
    b("skid", RUBBER, (0, 0, 3), (169, 86, 6), 2.95, solid=True)
    b("base", wood, (0, 0, 17), (184, 98, 22), 6, solid=True)
    b("reveal", BRASS, (0, 0, 27), (180, 94, 2), 0.9)
    b("body", charcoal, (0, 16, 91), (149, 56, 129), 11, solid=True)
    b("rear_cover", BLACK, (0, 44, 92), (123, 3, 98), 1.4)
    for i in range(12):
        b(f"vent_{i}", charcoal, (-44 + 8 * i, 45.4, 115), (4, 1.2, 31), 0.55)
    b("recess", BLACK, (0, -12, 90), (142, 8, 142), 3, axis="y")
    b("rim", BRASS, (0, -16, 90), (137, 7, 137), 3, axis="y")
    b("gasket", BLACK, (0, -19.5, 90), (131, 2, 131), 0.9, axis="y")
    b("scale", ivory, (0, -21, 90), (126, 2, 126), 0.9, axis="y")
    marks = []
    # Graduations from 0 to 1.5 V with five minor intervals per division.
    for i in range(31):
        a = pi * i / 30
        ink = red if i < 20 else jade
        major = i % 5 == 0
        r = 1.7 if major else 0.7
        b(
            f"tick_{i}",
            ink,
            (-51 * cos(a), -22.1, 90 + 51 * sin(a)),
            (2 * r, 0.35, 2 * r),
            0.14,
            axis="y",
        )
        if major:
            x, z = -40 * cos(a), 90 + 40 * sin(a)
            plate = f"number_{i}"
            b(plate, ivory, (x, -22.05, z), (12, 0.16, 6))
            marks.append(
                Marking(f"label_{i}", plate, f"{i / 20:g}", "front", (0.96, 0.96), style="paper")
            )
    b("nameplate", ivory, (0, -22.04, 63), (64, 0.16, 14))
    marks.append(Marking("brand", "nameplate", "MERIDIAN", "front", (0.97, 0.86), style="badge"))
    b("units", ivory, (0, -22.04, 78), (21, 0.16, 8))
    marks.append(Marking("symbol", "units", "DC V", "front", (0.96, 0.96)))
    b("spindle", BRASS, (0, -24, 90), (10, 5, 10), 1, axis="y")
    b("needle", BLACK, (-22, -26, 90), (58, 1.7, 1.8), 0.8, link="needle", grams=1)
    b("tip", red, (-47, -26, 90), (12, 1.85, 2.4), 0.85, link="needle", grams=0.36)
    b("hub", charcoal, (0, -27.5, 90), (14, 3, 14), 1.4, axis="y", link="needle", grams=2)
    b("cap", BRASS, (0, -29.1, 90), (8, 1.5, 8), 0.6, axis="y", link="needle")
    b("deck", charcoal, (0, -34, 28), (164, 27, 3), 1.4)
    b("track", BLACK, (-29, -37, 30), (94, 10, 2), 0.8)
    for i, x in enumerate((-65, -29, 7)):
        b(f"notch_{i}", BRASS, (x, -44, 29.7), (1, 4, 0.6), 0.28)
    b("slider", jade, (-65, -37, 35), (19, 14, 9), 3, link="sample", grams=9)
    for i in range(3):
        b(f"knurl_{i}", charcoal, (-69 + 4 * i, -37, 39.65), (1.3, 9, 0.6), 0.29, link="sample")
    d.turn(
        "socket",
        BRASS,
        55,
        -36,
        [(9.5, 29.5), (11, 29.5), (11.5, 30), (11.5, 32.5), (11, 33), (9.5, 33), (9.5, 29.5)],
    )
    b("switch", red, (55, -36, 38.5), (18, 18, 9), 3, axis="z", link="test", grams=6)
    b("stem", BLACK, (55, -36, 32.25), (10, 10, 4), axis="z", link="test")
    for i, (x, text) in enumerate(((-65, "LOW"), (-29, "NiMH"), (7, "AA"), (55, "TEST"))):
        label = f"plate_{i}"
        b(label, BLACK, (x, -49.15, 17), (30, 0.5, 11), 0.21)
        marks.append(Marking(f"cell_{i}", label, text, "front", (0.95, 0.94), style="badge"))
    marks.append(Marking("test_top", "switch", "V", "top", (0.45, 0.45), style="key"))
    return Asset(
        "meridian_cell_tester",
        d.parts,
        (
            Joint(
                "sample", (1, 0, 0), 0.072, (-0.065, -0.037, 0.0395), damping=0.54, resistance=0.45
            ),
            Joint(
                "test",
                (0, 0, -1),
                0.004,
                (0.055, -0.036, 0.043),
                damping=0.6,
                resistance=0.08,
                spring=Spring(380, rest=-0.0006),
            ),
            Joint(
                "needle",
                (0, 1, 0),
                pi,
                (-0.047, -0.026, 0.09),
                (0, -0.026, 0.09),
                damping=0.00003,
                resistance=0.0005,
            ),
        ),
        markings=marks,
        sites=(
            Site("select", "slider", ("slide",), (0, 0, 1)),
            Site("measure", "switch", ("press", "release"), (0, 0, 1)),
        ),
    )


# Large circular faces need extra subdivisions in close-up GLBs.
FINE_TURNING = {"rill_photo_turntable", "meridian_cell_tester"}
MAPPED = FINE_TURNING | {"sora_swivel_salt_cellar", "arden_countertop_pasta_roller"}


DESIGNS = {
    "meridian_cell_tester": meridian,
    "rill_photo_turntable": rill,
    "pipit_cherry_pitter": pipit,
    "finch_wire_egg_slicer": finch,
    "arden_countertop_pasta_roller": arden,
    "sora_swivel_salt_cellar": sora,
    "ferry_queue_dispenser": ferry,
    "cairn_split_lid_tool_chest": cairn,
    "tandem_chess_clock": tandem,
    "kestrel_twin_paddle_key": kestrel,
    "oriole_darkroom_safelight": oriole,
}
