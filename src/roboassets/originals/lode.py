"""Lode. Spring desoldering pump on a low service cradle."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..surfaces import revolved
from .drawing import BLACK, NICKEL, Drawing, Original, metres


# Axial stations measured from the nozzle mouth.
def contours():
    return {
        "tip": [
            (1.1, 0),
            (2.1, 0),
            (2.6, 0.8),
            (3.2, 12),
            (5.4, 14),
            (5.4, 22),
            (1.1, 22),
            (1.1, 0),
        ],
        "collet": [(0, 16), (6, 16), (7, 17), (7, 22), (12, 27), (12, 30), (10, 33), (0, 33)],
        "barrel": [
            (0, 29),
            (10, 29),
            (12, 31),
            (13, 34),
            (13, 110),
            (12, 112),
            (12, 121),
            (5, 121),
            (5, 45),
            (0, 45),
        ],
        "collar": [
            (5, 106),
            (13, 106),
            (14, 108),
            (14, 129),
            (13, 131),
            (9, 131),
            (8, 135),
            (5, 135),
            (5, 106),
        ],
        "button": [
            (0, 183),
            (8, 183),
            (10.5, 185),
            (11, 187),
            (11, 194),
            (10.6, 195),
            (10, 196),
            (8, 196.5),
            (0, 195),
        ],
    }


def shells(asset):
    meshes = {}
    forms = contours()
    for p in asset.parts:
        if p.name not in forms:
            continue
        path = forms[p.name]
        lo, hi = min(x for r, x in path), max(x for r, x in path)
        s = p.size[0] / (hi - lo)
        v, f, n = revolved(tuple((r * s, (x - (hi + lo) / 2) * s) for r, x in path), 96)
        meshes[p.name] = (v[:, [2, 0, 1]], f, n[:, [2, 0, 1]], p.finish)
    return meshes


def build():
    d = Drawing()
    b = d.block
    ivory = Finish((234, 227, 203), 0.48)
    silver = Finish((198, 203, 208), 0.3, 0.73, "brushed")
    navy = Finish((39, 78, 110), 0.26, 0.3)
    fire = Finish((241, 110, 48), 0.28)
    rubber = Finish((41, 48, 54), 0.73)
    # The pump centreline sits 23 mm over the service mat.
    for (name, path), finish in zip(
        contours().items(), (ivory, silver, navy, BLACK, fire), strict=True
    ):
        lo, hi = min(x for r, x in path), max(x for r, x in path)
        r = max(v for v, x in path)
        b(
            name,
            finish,
            ((lo + hi) / 2 - 95, 0, 23),
            (hi - lo, 2 * r, 2 * r),
            0.4,
            axis="x",
            link="plunger" if name == "button" else "fixed",
            grams=9 if name == "button" else 0,
        )
    b("shoe", rubber, (-13, 0, 3), (109, 43, 6), 2.9, solid=True)
    for j, x in enumerate((-49, 4)):
        b(f"seat_{j}", rubber, (x, 0, 7), (16, 36, 6), 2.8, solid=True)
        for i, s in enumerate((-1, 1)):
            b(f"ear_{j}_{i}", rubber, (x, s * 15, 12), (16, 7, 21), 3.4, solid=True)
    for i, x in enumerate((-59, -56, -31, -28, -25, -22, -19, -16, -13, -10)):
        b(f"ring_{i}", silver if i < 2 else navy, (x, 0, 23), (1.7, 27.5, 27.5), 0.8, axis="x")
    for j, s in enumerate((-1, 1)):
        d.parts.append(
            Part(f"shell_{j}", metres((-12, s * 9, 23)), metres((106, 7, 15)), navy, visible=False)
        )
    d.parts.append(Part("nose", metres((-81, 0, 23)), metres((27, 5, 5)), ivory, visible=False))
    b("badge", navy, (-43, -12.55, 24), (19, 1.8, 6), 0.81)
    b("pin", NICKEL, (25, -14, 23), (4.8, 2.6, 4.8), 1.1, axis="y")
    b("guide", BLACK, (23, 0, 36), (17, 15, 5), 2.4)
    b("release", fire, (23, 0, 40), (14, 12, 6), 2.92, link="trigger", grams=3)
    for i in range(4):
        b(f"tread_{i}", fire, (19.1 + i * 2.6, 0, 43), (1.3, 8, 1.2), 0.59, link="trigger")
    b("shaft", silver, (57, 0, 23), (73, 8, 8), 2, axis="x", link="plunger", grams=16)
    b("gland", silver, (40, 0, 23), (2, 14, 14), 0.9, axis="x")
    b("stop", BLACK, (87, 0, 23), (5, 15, 15), 2.4, axis="x", link="plunger", grams=5)
    for i in range(3):
        b(f"band_{i}", BLACK, (49 + i * 10, 0, 23), (1, 8.25, 8.25), 0.42, axis="x", link="plunger")
    return Asset(
        "lode_desoldering_pump",
        d.parts,
        [
            Joint(
                "plunger",
                (-1, 0, 0),
                0.042,
                (0.100, 0, 0.023),
                spring=Spring(162, rest=-0.003),
                damping=0.6,
                resistance=0.24,
            ),
            Joint(
                "trigger",
                (0, 0, -1),
                0.003,
                (0.023, 0, 0.043),
                spring=Spring(522, rest=-0.001),
                damping=0.36,
                resistance=0.12,
            ),
        ],
        sites=[Site("cock", "button", ("push",)), Site("fire", "release", ("press",))],
        markings=[Marking("name", "badge", "LODE", style="key")],
    )


design = Original(
    "lode_desoldering_pump",
    build,
    "repair_tools",
    "workshop",
    ("cock", "trigger", "reset", "press", "push"),
    ("steel", "polymer", "rubber"),
    ("slide",),
    "Lode desoldering pump. Seat the rear plunger until the catch engages. Trip the thumb release to drive a single suction stroke. Studio models the latch. Both native springs return independently. Pump and cradle are fixed together. No solder or air simulation.",
    mapped=True,
    shells=shells,
)
