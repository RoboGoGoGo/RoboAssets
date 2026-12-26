"""Cinder bell kiln with a lifting insulated hood and twin-column gantry."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    clay = Finish((184, 63, 33), 0.38, 0.27)
    graphite = Finish((52, 55, 59), 0.41, 0.39)
    firebrick = Finish((210, 190, 147), 0.81)
    stainless = Finish((156, 158, 162), 0.31, 0.8, "brushed")
    amber = Finish((229, 124, 34), 0.26)
    for i, x in enumerate((-169, 169)):
        for j, y in enumerate((-153, 156)):
            b(f"foot_{i}_{j}", RUBBER, (x, y, 14), (27, 28), 4, solid=True)
    b("base", graphite, (0, 0, 67), (431, 387, 85), 19, solid=True)
    b("lip", stainless, (0, 0, 109), (428, 383, 10), 4)
    b("table", graphite, (0, 0, 119), (421, 378, 14), 5, solid=True)
    b("bed", stainless, (0, -19, 132), (166, 16), 4, solid=True)
    b("hearth", firebrick, (0, -19, 147), (151, 17), 4, solid=True)
    b("shelf", Finish((230, 213, 185), 0.87), (0, -19, 160), (103, 10), 3)
    for i, x in enumerate((-147, 147)):
        b(f"mount_{i}", clay, (x, 143, 148), (34, 45), 7, solid=True)
        b(f"guide_{i}", NICKEL, (x, 143, 437), (16, 557), 3, solid=True)
        b(f"boot_{i}", BLACK, (x, 143, 172), (27, 17), 4)
        b(f"bushing_{i}", graphite, (x, 143, 362), (29, 99), 6, link="hood")
        for j, z in enumerate((319, 405)):
            b(f"seal_{i}_{j}", RUBBER, (x, 143, z), (30, 7), 2, link="hood")
    b("head", graphite, (0, 143, 730), (365, 76, 59), 16, solid=True)
    b("inset", stainless, (0, 105, 732), (247, 5, 29), 2)
    b("drive", clay, (0, 143, 754), (131, 84, 42), 12, solid=True)
    b("spine", graphite, (0, 184, 420), (66, 26, 573), 8, solid=True)
    b("track", NICKEL, (0, 168, 420), (36, 8, 566), 2, solid=True)
    b("beam", clay, (0, 143, 361), (290, 40, 54), 7, link="hood")
    b("arm", graphite, (0, 90, 398), (101, 96, 36), 9, link="hood", grams=563)
    b("saddle", clay, (0, 26, 412), (110, 132, 31), 8, link="hood", grams=434)
    d.parts.append(
        Part("platform_contact", (0, -0.019, 0.160), (0.144, 0.144, 0.01), firebrick, visible=False)
    )

    # Lined bell is open beneath. Split the walls into collision strips to retain a cavity.
    def turn(name, mat, profile):
        d.parts.append(
            Part.revolved(name, [metres(pair) for pair in profile], mat, "hood", xy=(0, -0.019))
        )

    turn(
        "insulation",
        firebrick,
        [(142, 156), (142, 365), (113, 365), (113, 164), (116, 156), (142, 156)],
    )
    turn("jacket", clay, [(148, 165), (148, 366), (145, 372), (141, 372), (141, 165), (148, 165)])
    for i, z in enumerate((169, 351)):
        turn(
            f"strap_{i}",
            stainless,
            [
                (150, z - 7),
                (151, z - 6),
                (151, z + 6),
                (150, z + 7),
                (146, z + 7),
                (146, z - 7),
                (150, z - 7),
            ],
        )
    for i in range(6):
        z = 181 + 30 * i
        turn(
            f"coil_{i}",
            graphite,
            [
                (114, z - 4),
                (114, z + 4),
                (110, z + 4),
                (108, z + 2),
                (108, z - 2),
                (110, z - 4),
                (114, z - 4),
            ],
        )
    for i, (x, y) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
        d.parts.append(
            Part(
                f"brick_{i}",
                metres((x * 126, -19 + y * 126, 260)),
                metres((28, 132, 205) if x else (132, 28, 205)),
                clay,
                "hood",
                0.68,
                visible=False,
            )
        )
    b("ceiling", firebrick, (0, -19, 371), (138, 21), 6, link="hood", grams=730)
    b("dome", graphite, (0, -19, 382), (149, 29), 13, link="hood")
    d.round_contact("hood", graphite, (0, -19, 382), 149, 29, 2, 939)
    for i, x in enumerate((-1, 1)):
        b(f"stud_{i}", NICKEL, (x * 37, -17, 429), (8, 7), 2, link="hood")
        b(f"anchor_{i}", NICKEL, (x * 147, 105, 728), (17, 6, 17), 2, axis="y")
        for k, z in enumerate((169, 351)):
            b(f"clip_{i}_{k}", stainless, (x * 149, -19, z), (10, 28, 24), 4, link="hood")
            b(f"pin_{i}_{k}", BLACK, (x * 154, -19, z), (4, 10, 10), 1.9, axis="x", link="hood")
    for i in range(7):
        b(f"slot_{i}", BLACK, (-45 + i * 15, 141, 775), (7, 49, 1), 0.48)
    for i, x in enumerate((-56, 56)):
        b(f"lug_{i}", graphite, (x, -167, 288), (19, 58, 22), 6, link="hood", grams=54)
    b("handle", RUBBER, (0, -193, 288), (148, 25, 25), 6, axis="x", link="hood", grams=148)
    b("plate", graphite, (0, -166, 224), (98, 8, 38), 3.8, link="hood")
    b("panel", stainless, (0, -195, 69), (346, 10, 65), 4.8)
    b("display", BLACK, (-64, -201, 69), (171, 5, 46), 2.3)
    b("signal", amber, (153, -202, 70), (12, 8, 33), 3.8)
    marks = [
        Marking("status", "display", "IDLE", style="display"),
        Marking("brand", "plate", "CINDER", style="badge"),
    ]
    joints = [Joint("hood", (0, 0, 1), 0.25, (0, -0.193, 0.288), damping=54, resistance=66)]
    sites = [Site("lift", "handle", ("raise", "lower"), (0, -1, 0))]
    for key, x, mat, label in (("program", 59, graphite, "SET"), ("cycle", 110, clay, "RUN")):
        b(key + "_cap", mat, (x, -206, 69), (42, 18, 42), 6, axis="y", link=key, grams=32)
        marks.append(
            Marking(key + "_label", key + "_cap", label, "front", (0.74, 0.55), style="key")
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.006,
                metres((x, -215, 69)),
                damping=0.74,
                resistance=0.065,
                spring=Spring(480, rest=-0.001),
            )
        )
    return Asset("cinder_bell_kiln", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "cinder_bell_kiln",
    build,
    family="electronics",
    environment="workplace",
    interactions=("press", "raise", "lower", "stop"),
    materials=("steel", "ceramic", "rubber"),
    mechanisms=("slide",),
    mapped=True,
    fine_turning=True,
    coated_parts=("base", "dome", "jacket", "beam"),
    notes="Cinder bell kiln. Lift the hood to reach the shelf. Lower it, select a program and run an accelerated warm, hold and cool sequence. Stop cancels a run. Native motion is independent of Studio. No heat transfer, clay changes or working safety controls. Wall contacts are approximate.",
)
