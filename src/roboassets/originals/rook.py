"""Badge laminator with a reversible sleeve moving through a roller nip."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    frost = Finish((213, 213, 203), 0.35)
    graphite = Finish((41, 47, 56), 0.28, 0.16)
    red = Finish((172, 48, 33), 0.3)
    amber = Finish((239, 146, 36), 0.18)
    aqua = Finish((31, 123, 139), 0.29)
    film = Finish((172, 202, 211), 0.11, 0.21)
    white = Finish((248, 246, 232), 0.53)
    for sign, end in ((-1, "left"), (1, "right")):
        b(end + "_skid", RUBBER, (sign * 77, 0, 1.5), (21, 91, 3), 1.4, solid=True)
        b(end + "_post", graphite, (sign * 76, 0, 25), (38, 98, 44), 10, solid=True)
        b(end + "_cheek", frost, (sign * 80, 0, 39), (32, 97, 51), 10)
        b(end + "_reveal", BLACK, (sign * 95, 0, 40), (2.6, 67, 25), 1.2)
        for i in range(6):
            b(f"{end}_slit_{i}", graphite, (sign * 96.4, -24 + 9.6 * i, 40), (1, 3, 15), 0.4)
        b(end + "_fence", graphite, (sign * 47, -65, 19.7), (4, 68, 5), 1.9, solid=True)
    b("sole", BLACK, (0, 0, 3.8), (162, 92, 1.6), 0.76, solid=True)
    # The upper and lower shells end before the drums. Leave the center open.
    for sign, end in ((-1, "input"), (1, "output")):
        b(end + "_tray", graphite, (0, sign * 54, 14), (116, 90, 10), 4.6, solid=True)
        b(end + "_lip", NICKEL, (0, sign * 45, 19), (109, 6, 0.4), 0.18)
        b(end + "_guide", graphite, (0, sign * 26, 28), (116, 34, 13), 4.8, solid=True)
        for i in range(3):
            b(f"{end}_rib_{i}", BLACK, (0, sign * (59 + 12 * i), 19), (92, 1, 0.5), 0.23)
    b("hood", frost, (0, 0, 49), (174, 87, 27), 11, solid=True)
    b("brow", graphite, (0, -43, 47), (133, 5, 21), 2.45)
    b("display", Finish((9, 25, 32), 0.14), (0, -45.5, 47), (93, 2, 16), 0.97)
    b("lamp", amber, (-55, -46, 47), (6, 2, 6), 0.75, axis="y")
    for i in range(14):
        b(f"vent_{i}", graphite, (-66 + 4 * i, 0, 62.5), (1.85, 28, 0.5), 0.22)
    b("controls", graphite, (34, 0, 63), (86, 45, 3), 1.4)
    marks = [Marking("status", "display", "ROOK", "front", (0.88, 0.84), style="display")]
    # The badge is a single rigid moving link. Keep all print below the upper drum.
    b("sleeve", film, (0, -45, 20), (66, 90, 0.6), 0.29, link="feed", grams=4)
    b("card", white, (0, -45, 20.33), (59, 83, 0.12), 0.055, link="feed")
    b("band", aqua, (0, -70, 20.42), (59, 15, 0.08), link="feed")
    b("portrait", graphite, (0, -29, 20.42), (12, 0.08), link="feed")
    b("emblem", amber, (0, -29, 20.47), (7, 0.055), link="feed")
    for i, w in enumerate((40, 28, 35)):
        b(f"copy_{i}", graphite, (0, -46 - i * 4, 20.42), (w, 1.5, 0.08), link="feed")
    marks.append(Marking("visitor", "band", "VISITOR", "top", (0.92, 0.8), style="badge"))
    joints = [Joint("feed", (0, 1, 0), 0.09, (0, -0.087, 0.0203), damping=1.6, resistance=0.32)]
    sites = [Site("insert", "sleeve", ("feed", "reverse"), (0, -1, 0))]
    for key, sign in (("lower", -1), ("upper", 1)):
        z = 20.1 + sign * 7.95
        b(key + "_roller", RUBBER, (0, 0, z), (114, 14.6, 14.6), 0.6, axis="x", link=key)
        b(key + "_axle", NICKEL, (0, 0, z), (125, 5, 5), 0.7, axis="x", link=key)
        b(key + "_seam", graphite, (0, -7.25, z), (104, 0.2, 0.65), link=key)
        d.round_contact(key, RUBBER, (0, 0, z), 7.3, 114, 0, 35)
        joints.append(
            Joint(
                key,
                (sign, 0, 0),
                90 / 7.3,
                metres((0, -7.2, z)),
                metres((0, 0, z)),
                damping=0.00025,
                resistance=0.002,
            )
        )
    for i, (key, text, color) in enumerate(
        (("run", "FEED", aqua), ("reverse", "REV", frost), ("stop", "STOP", red))
    ):
        x = 8 + i * 26
        b(key + "_cap", color, (x, 0, 69), (22, 26, 5), 2.3, link=key, grams=6)
        b(key + "_stem", BLACK, (x, 0, 65), (10, 9, 5), 2, link=key)
        marks.append(Marking(key + "_label", key + "_cap", text, "top", (0.86, 0.45), style="key"))
        sites.append(Site(key, key + "_cap", ("press", "release"), (0, 0, 1)))
        joints.append(
            Joint(
                key,
                (0, 0, -1),
                0.002,
                metres((x, 0, 71.5)),
                damping=0.5,
                resistance=0.03,
                spring=Spring(410, rest=-0.0004),
            )
        )
    return Asset("rook_badge_laminator", d.parts, joints, markings=marks, sites=sites)


design = Original(
    "rook_badge_laminator",
    build,
    family="office_devices",
    environment="workplace",
    interactions=("feed", "press", "reverse", "stop", "release"),
    materials=("steel", "polymer", "rubber"),
    mechanisms=("slide", "hinge"),
    notes="Rook badge laminator. Feed warms the unit and advances a badge. Reverse backs it out. Stop holds its position. Studio links the two rollers and sleeve. Native joints are independent. Fixed guides, no thermal bonding, detachable film or heat transfer.",
    mapped=True,
)
