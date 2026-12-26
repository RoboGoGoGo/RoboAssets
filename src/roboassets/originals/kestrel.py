from math import asin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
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


design = Original(
    "kestrel_twin_paddle_key",
    build,
    family="electronics",
    environment="workplace",
    interactions=("press", "release", "signal"),
    materials=("brass", "steel", "polymer"),
    mechanisms=("hinge",),
    notes=(
        "Kestrel twin-paddle key. Press either spring-loaded paddle inward for a short or "
        "long signal. Studio shows a local pulse and history. Adjusters are fixed. No radio"
        " or audio transmission."
    ),
)
