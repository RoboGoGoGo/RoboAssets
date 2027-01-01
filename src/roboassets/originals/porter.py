"""Porter wall key cabinet, with a mechanical catch beside the code panel."""

from math import radians

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    enamel = Finish((22, 72, 86), 0.26, 0.33)
    white = Finish((219, 214, 191), 0.3, 0.18)
    steel = Finish((103, 120, 124), 0.36, 0.69, "brushed")
    red = Finish((161, 54, 33), 0.28)
    key = Finish((61, 76, 84), 0.42)
    b("back", white, (0, 40, 150), (320, 8, 300), 3.8, solid=True)
    b("bottom", enamel, (0, 0, 6), (320, 85, 12), 4, solid=True)
    b("top", enamel, (0, 0, 294), (320, 85, 12), 4, solid=True)
    b("jamb", enamel, (-154, 0, 150), (12, 82, 279), 4, solid=True)
    b("box", enamel, (114, 0, 150), (92, 86, 279), 5, solid=True)
    b("liner", BLACK, (-40, -2, 13), (213, 70, 2), 0.9, solid=True)
    for i, x in enumerate((-121, 41)):
        for k, z in enumerate((42, 265)):
            b(f"mount_{i}_{k}", NICKEL, (x, 35, z), (12, 3, 12), 1.3, axis="y")
            b(f"slot_{i}_{k}", BLACK, (x, 33.47, z), (6, 0.18, 1.35))
    marks = []
    # Two ranks of three numbered hooks. The folded tips leave the mouths open above.
    for i, z in enumerate((224, 104)):
        b(f"rail_{i}", steel, (-40, 30, z), (201, 11, 48), 5.4, solid=True)
        for j, x in enumerate((-107, -40, 27)):
            n = 3 * i + j + 1
            tag = f"tag_{n}"
            b(tag, white, (x, 24, z + 11), (36, 2, 16), 0.9)
            marks.append(Marking(f"number_{n}", tag, f"{n:02d}", "front", (0.8, 0.87)))
            b(f"peg_{n}", BRASS, (x, 7, z - 12), (6, 36, 6), 1.9, axis="y", solid=True)
            b(f"hook_{n}", BRASS, (x, -10, z - 6), (6, 6, 17), 2.3, axis="z", solid=True)
    # A solid lower door, open viewing slots across the top, and an offset pull.
    b("front", enamel, (-38, -51, 114), (205, 11, 212), 5, link="door", grams=562)
    b("crown", enamel, (-38, -51, 269), (205, 11, 46), 5, link="door", grams=122)
    for i, x in enumerate((-131, -76, -9, 55)):
        b(f"stile_{i}", enamel, (x, -51, 233), (19, 11, 36), 4, link="door", grams=20)
    for i, z in enumerate((45, 255)):
        b(f"barrel_{i}", steel, (-150, -54, z), (16, 16, 45), 2.5, axis="z", link="door")
        b(f"strap_{i}", steel, (-130, -53, z), (39, 8, 24), 3.3, link="door", grams=28)
        b(f"lug_{i}", BLACK, (-150, -54, z - 27), (16, 16, 9), 1.9, axis="z")
        b(f"heel_{i}", enamel, (-151, -45, z - 27), (15, 20, 9), 3)
        for k, x in enumerate((-135, -118)):
            b(f"stud_{i}_{k}", NICKEL, (x, -57.5, z), (7, 2, 7), 0.85, axis="y", link="door")
        b(f"pin_{i}", BRASS, (-150, -54, z + 22), (10, 10, 4), 1.4, axis="z")
    for i, x in enumerate((-87, 5)):
        b(f"boss_{i}", steel, (x, -68, 133), (16, 30, 16), 3, axis="y", link="door", grams=23)
    b("pull", white, (-41, -84, 133), (113, 16, 16), 6.7, axis="x", link="door", grams=72)
    for i, z in enumerate((73, 82, 91)):
        b(f"rib_{i}", enamel, (-42, -56, z), (124, 5, 5), 2.45, link="door")
    for i, x in enumerate((82, 148)):
        for k, z in enumerate((28, 273)):
            b(f"fastener_{i}_{k}", NICKEL, (x, -54, z), (6, 2, 6), 0.85, axis="y")
    b("badge", BRASS, (-42, -57, 43), (96, 2, 23), 0.95, link="door")
    marks.append(Marking("maker", "badge", "PORTER", "front", (0.9, 0.73), style="badge"))
    # The catch slides clear of the free edge before the door can rotate.
    b("catch", NICKEL, (78, -63, 148), (43, 9, 24), 3.8, link="release", grams=44)
    b("lug", BLACK, (94, -55, 148), (10, 15, 14), 2.5, link="release", grams=9)
    b("console", steel, (115, -48, 150), (84, 12, 269), 5)
    b("screen_border", BLACK, (115, -55, 249), (76, 5, 37), 2.4)
    b("display", Finish((21, 32, 31), 0.14), (115, -58, 249), (70, 2, 31), 0.95)
    b("receiver", BLACK, (115, -55, 148), (69, 5, 11), 2)
    b("light", Finish((63, 170, 101), 0.21), (116, -56, 34), (8, 4, 8), 1.1, axis="y")
    marks.append(Marking("legend", "display", "KEYS", "front", (0.93, 0.88), style="display"))
    joints = [
        Joint(
            "door",
            (0, 0, -1),
            radians(110),
            (-0.041, -0.092, 0.133),
            (-0.150, -0.054, 0.15),
            damping=0.18,
            resistance=0.32,
        ),
        Joint("release", (1, 0, 0), 0.018, (0.078, -0.0675, 0.148), damping=1.7, resistance=0.21),
    ]
    sites = [Site("handle", "pull", ("open", "close"), (0, -1, 0))]
    for i, (name, text, x, z, color) in enumerate(
        (
            ("one", "1", 96, 203, key),
            ("two", "2", 134, 203, key),
            ("three", "3", 96, 97, key),
            ("four", "4", 134, 97, key),
            ("clear", "CLR", 96, 62, red),
            ("lock", "LOCK", 134, 62, key),
        )
    ):
        cap = name + "_key"
        b(name + "_socket", BLACK, (x, -55, z), (33, 5, 29), 2.3)
        b(cap, color, (x, -62, z), (29, 8, 25), 3.4, link=name, grams=8)
        marks.append(Marking(f"legend_{i}", cap, text, "front", (0.85, 0.62), style="key"))
        sites.append(Site(name, cap, ("press", "release"), (0, -1, 0)))
        joints.append(
            Joint(
                name,
                (0, 1, 0),
                0.003,
                metres((x, -66, z)),
                damping=0.65,
                resistance=0.035,
                spring=Spring(420, rest=-0.0004),
            )
        )
    return Asset("porter_key_cabinet", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "porter_key_cabinet",
    build,
    family="electronics",
    environment="workplace",
    interactions=("press", "unlock", "open", "close", "lock", "release"),
    materials=("steel", "brass", "polymer"),
    mechanisms=("hinge", "slide"),
    behavior="latched",
    mapped=True,
    coated_parts=(
        "front",
        "crown",
        "back",
        "top",
        "bottom",
        "jamb",
        "box",
        "stile_0",
        "stile_1",
        "stile_2",
        "stile_3",
    ),
    notes="Porter wall key cabinet. Enter 314 on the Studio keypad. Swing the door by its pull, close and lock it. The six hooks are fixed. Python L2 couples the release and latch. Native L0 has independent joints. The training code has no security function.",
)
