"""Plover. Four-leaf admission turnstile with an interleaved return comb."""

from math import pi

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    petrol = Finish((29, 71, 87), 0.27, 0.42)
    chrome = Finish((211, 216, 218), 0.19, 0.91, "brushed")
    gold = Finish((236, 166, 41), 0.26)
    green = Finish((40, 167, 117), 0.22)
    rust = Finish((173, 57, 46), 0.25)
    b("foot", petrol, (0, 0, 20), (157, 40), 9, solid=True)
    b("socket", NICKEL, (0, 0, 63), (110, 52), 6, solid=True)
    b("gasket", RUBBER, (0, 0, 92), (96, 8), 2, solid=True)
    for i, (x, y) in enumerate([(129, 0), (0, -129), (-129, 0), (0, 129)]):
        b(f"bolt_{i}", NICKEL, (x, y, 43), (12, 8), 2)
        b(f"socket_{i}", BLACK, (x, y, 47), (6, 1))
    b("drum", petrol, (0, 0, 563), (83, 932), 10, link="rotor", grams=5700)
    b("crown", chrome, (0, 0, 1031), (85, 27), 11, link="rotor", grams=420)
    b("medallion", BLACK, (0, 0, 1044), (61, 7), 3, link="rotor")
    for j, z in enumerate((269, 592, 915)):
        b(f"flange_{j}", chrome, (0, 0, z), (90, 113), 9, link="rotor", grams=630)
        for k, s in enumerate((-1, 1)):
            b(f"trim_{j}_{k}", BLACK, (0, 0, z + s * 42), (90.6, 5), 2, link="rotor")
        for i, (dx, dy) in enumerate([(1, 0), (0, 1), (-1, 0), (0, -1)]):
            for name, lo, hi, r, mat, mass in (
                ("bush", 79, 137, 36, petrol, 108),
                ("rail", 126, 691, 25, chrome, 452),
                ("sleeve", 491, 654, 28, gold if j == 2 else petrol, 51),
                ("end", 681, 718, 30, RUBBER, 39),
            ):
                center = (dx * (lo + hi) / 2, dy * (lo + hi) / 2, z)
                size = (hi - lo, r * 2, r * 2) if dx else (r * 2, hi - lo, r * 2)
                b(
                    f"{name}_{j}_{i}",
                    mat,
                    center,
                    size,
                    min(r * 0.31, (hi - lo) * 0.35),
                    axis="x" if dx else "y",
                    link="rotor",
                    grams=mass,
                )

    # Stationary forks pass midway between rotating rails on the return side.
    for i, x in enumerate((-863, 863)):
        b(f"plate_{i}", NICKEL, (x, 0, 13), (241, 349, 26), 10, solid=True)
        for k, y in enumerate((-145, 145)):
            b(f"fixing_{i}_{k}", BLACK, (x, y, 29), (12, 9), 2)
        b(f"boot_{i}", BLACK, (x, 0, 63), (216, 247, 77), 18, solid=True)
    b("post", petrol, (863, 0, 578), (144, 180, 1001), 26, solid=True)
    b("cap", NICKEL, (863, 0, 1074), (151, 187, 35), 17)
    b("stripe", gold, (863, 0, 934), (146, 182, 64), 24)
    for k, z in enumerate((430, 753)):
        b(f"comb_{k}", chrome, (-485, 0, z), (632, 51, 51), 6, axis="x", solid=True)
        b(f"tip_{k}", RUBBER, (-176, 0, z), (38, 60, 60), 9, axis="x", solid=True)
        b(f"seat_{k}", petrol, (-742, 0, z), (100, 82, 82), 10, axis="x", solid=True)
    b("console", petrol, (-863, 0, 617), (210, 240, 1081), 26, solid=True)
    b("hatch", NICKEL, (-863, -121, 494), (159, 8, 685), 3.8)
    b("lock", BLACK, (-863, -128, 739), (31, 10, 31), 4, axis="y")
    b("visor", BLACK, (-863, -122, 1003), (189, 21, 262), 10)
    b("display", Finish((21, 39, 38), 0.15), (-863, -134, 1075), (172, 6, 68), 2)
    b("collar", BLACK, (-863, 0, 1157), (85, 26), 6)
    b("pass_lamp", green, (-863, 0, 1197), (79, 63), 13)
    b("lid", NICKEL, (-863, 0, 1229), (84, 14), 6)
    marks = [
        Marking("status", "display", "000", style="display"),
        Marking("brand", "hatch", "PLOVER", style="badge", size=(0.81, 0.076)),
    ]
    joints = [
        Joint(
            "rotor",
            (0, 0, 1),
            pi * 2,
            (0.57, 0, 0.915),
            (0, 0, 0.563),
            damping=1.2,
            resistance=0.62,
        )
    ]
    sites = [Site("passage", "sleeve_2_0", ("push", "turn"), (0, -1, 0))]
    for key, x, color, label in (("admit", -907, green, "IN"), ("cancel", -819, rust, "X")):
        b(key + "_rim", NICKEL, (x, -134, 947), (74, 16, 74), 7, axis="y")
        b(key + "_cap", color, (x, -147, 947), (58, 22, 58), 7, axis="y", link=key, grams=35)
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.008,
                metres((x, -158, 947)),
                damping=0.93,
                resistance=0.13,
                spring=Spring(470, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
        marks.append(
            Marking(key + "_label", key + "_cap", label, "front", (0.72, 0.57), style="key")
        )
    return Asset("plover_turnstile", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "plover_turnstile",
    build,
    family="electronics",
    environment="workplace",
    interactions=("press", "push", "turn", "stop"),
    materials=("steel", "rubber", "polymer"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    coated_parts=("drum", "post", "console", "foot"),
    notes="Plover entry turnstile. Admit releases a quarter turn in Studio. Push the yellow sleeve or drag Rotor to pass. Completion counts one entry and locks the gate. Cancel holds travel. Native rotation is unlatched. Both posts are fixed. No credential reader or person sensor.",
)
