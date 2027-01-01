"""Kelp. Serviceable aquarium filter with shutoffs, primer and pleated cassette."""

from math import pi

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    shale = Finish((56, 66, 78), 0.35)
    moss = Finish((103, 127, 87), 0.31)
    flax = Finish((219, 206, 164), 0.74)
    ivory = Finish((224, 224, 212), 0.42)
    red = Finish((192, 84, 61), 0.27)
    sky = Finish((75, 157, 178), 0.31)
    for i, s in enumerate((-1, 1)):
        b(f"foot_{i}", RUBBER, (95 * s, 0, 9), (43, 173, 18), 8, solid=True)
        b(f"pillar_{i}", shale, (111 * s, 0, 155), (49, 191, 274), 23, solid=True)
        for j in range(3):
            b(f"rib_{i}_{j}", moss, (135 * s, 55 * (j - 1), 160), (5, 17, 242), 2.4)
        b(f"runner_{i}", BLACK, (85 * s, -9, 53), (11, 156, 12), 3.9, solid=True)
    b("footing", shale, (0, 0, 30), (267, 194, 39), 18, solid=True)
    b("back", moss, (0, 59, 167), (228, 65, 240), 22, solid=True)
    b("gasket", BLACK, (0, 0, 281), (238, 172, 20), 9, solid=True)
    b("head", moss, (0, 0, 323), (277, 204, 84), 34, solid=True)
    b("control", shale, (0, -99, 320), (183, 24, 61), 11)
    b("screen", BLACK, (-14, -111, 320), (72, 7, 33), 3)
    b("lamp", sky, (-67, -110, 320), (13, 6, 33), 2.89)
    b("key", ivory, (53, -116, 320), (58, 20, 35), 9, link="pump", grams=43)
    marks = [
        Marking("title", "screen", "0 L", style="display"),
        Marking("start", "key", "RUN", size=(0.76, 0.61), style="key"),
    ]
    # Cartridge rides on a retained bottom tongue.
    b("shoe", shale, (0, -30, 56.7), (158, 108, 14), 6, link="media", grams=175)
    b("cassette", moss, (0, -91, 161), (157, 26, 212), 12, link="media", grams=306)
    b("grip", shale, (0, -116, 221), (124, 36, 24), 11, link="media", grams=87)
    b("plate", moss, (0, -104, 145), (84, 4, 26), 1.91, link="media")
    marks.append(Marking("name", "plate", "KELP", style="key"))
    b("gauze", flax, (0, -30, 155), (127, 83, 177), 8, link="media", grams=169)
    for i in range(10):
        b(f"pleat_{i}", flax, (0, -68 + 8.6 * i, 156), (143, 6.4, 174), 3.1, link="media")
    b("lid", shale, (0, -32, 247), (150, 92, 13), 6, link="media", grams=71)
    b("foam", BLACK, (0, -32, 254), (133, 78, 9), 4, link="media", grams=21)
    for j in range(7):
        b(f"perforation_{j}", shale, (-54 + 18 * j, -32, 259), (8, 76, 4), 1.94, link="media")
    b("retainer", BLACK, (0, -20, 365), (80, 80, 12), 5, axis="z")
    b("plunger", NICKEL, (0, -20, 382), (48, 48, 37), 9, axis="z", link="prime", grams=72)
    b("push", ivory, (0, -20, 404), (78, 78, 22), 10, axis="z", link="prime", grams=92)
    marks.append(Marking("prime_text", "push", "PRIME", "top", (0.73, 0.36), style="badge"))
    joints = [
        Joint("media", (0, -1, 0), 0.073, (0, -0.133, 0.221), resistance=4, damping=3),
        Joint(
            "prime",
            (0, 0, -1),
            0.020,
            (0, -0.02, 0.414),
            spring=Spring(661, rest=-0.005),
            resistance=1.5,
            damping=3.7,
        ),
        Joint(
            "pump",
            (0, 1, 0),
            0.008,
            (0.053, -0.125, 0.32),
            spring=Spring(420, rest=-0.003),
            damping=0.9,
            resistance=0.46,
        ),
    ]
    sites = [
        Site("service", "grip", ("slide",)),
        Site("prime", "push", ("press",)),
        Site("run", "key", ("press",)),
    ]
    for key, s, tint, label in (("inlet", -1, sky, "IN"), ("outlet", 1, red, "OUT")):
        x = s * 87
        d.turn(
            key + "_hose",
            shale,
            x,
            30,
            [
                (0, 352),
                (34, 352),
                (34, 369),
                (29, 374),
                (25, 376),
                (25, 416),
                (17, 420),
                (15, 467),
                (11, 467),
                (11, 414),
                (0, 414),
            ],
        )
        for i in range(3):
            z = 424 + 14 * i
            d.turn(
                f"{key}_barb_{i}",
                tint,
                x,
                30,
                [(14, z), (21, z), (21, z + 3), (15, z + 12), (14, z + 12), (14, z)],
            )
        b(key + "_stem", NICKEL, (x, 0, 395), (17, 47, 17), 4, axis="y")
        b(key + "_valve", tint, (x, -22, 395), (33, 22, 33), 8, axis="y", link=key, grams=46)
        b(key + "_handle", tint, (x, -31, 412), (22, 17, 66), 8, link=key, grams=38)
        b(key + "_screw", NICKEL, (x, -41, 395), (12, 6, 12), 2, axis="y", link=key)
        b(key + "_tag", moss, (x, -60, 364), (44, 22, 4), 1.92)
        marks.append(Marking(key + "_code", key + "_tag", label, "top", (0.85, 0.7), style="badge"))
        joints.append(
            Joint(
                key,
                (0, s, 0),
                pi / 2,
                metres((x, -36, 434)),
                metres((x, -22, 395)),
                resistance=0.125,
                damping=0.008,
            )
        )
        sites.append(Site(key, key + "_handle", ("turn",)))
    return Asset("kelp_canister_filter", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "kelp_canister_filter",
    build,
    "electronics",
    "home",
    ("prime", "pump", "close", "service", "open", "press", "slide", "turn"),
    ("polymer", "steel", "rubber", "foam"),
    ("slide", "hinge"),
    "Kelp aquarium filter. Open both valves, prime twice and run. Close both to service the pleated cassette. Studio counts simulated litres and filter use. Fixed hose tails, grille and column ribs. Native links are independent. No water, hoses or filtration physics.",
    mapped=True,
    coated_parts=("head", "cassette", "pillar_0", "pillar_1"),
)
