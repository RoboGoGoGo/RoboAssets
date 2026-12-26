"""Ducat. Counter practice bank with a captive token on each slide."""

from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    oxblood = Finish((114, 43, 43), 0.27, 0.29)
    ivory = Finish((233, 226, 203), 0.26)
    bronze = Finish((162, 90, 56), 0.31, 0.87, "brushed")
    oak = Finish((128, 77, 35), 0.37, 0, "oak_cross")
    for i, x in enumerate((-83, 83)):
        b(f"pad_{i}", RUBBER, (x, 3, 3), (19, 92, 6), 2.9, solid=True)
    b("base", oak, (0, 0, 14), (204, 126, 17), 5, solid=True)
    b("bed", oxblood, (0, 3, 25), (190, 107, 7), 3.4, solid=True)
    b("back", oxblood, (0, 47, 75), (190, 17, 100), 7, solid=True)
    b("deck", oxblood, (0, 0, 53), (190, 94, 16), 6, solid=True)
    b("case", ivory, (0, 0, 82), (185, 90, 47), 10, solid=True)
    b("display", BLACK, (0, -46, 82), (102, 6, 30), 2.9)
    b("top", BRASS, (0, 0, 105), (173, 83, 6), 2.8)
    marks = [Marking("total", "display", "0 CENTS", style="display")]
    for i, x in enumerate((-90, -36, 19, 88)):
        b(f"web_{i}", oxblood, (x, 1, 36), (7, 89, 21), 3, solid=True)
    joints = []
    sites = []
    for key, x, r, h, mat, value in (
        ("five", -62, 17, 66, bronze, "5"),
        ("ten", -9, 14, 105, NICKEL, "10"),
        ("quarter", 52, 22, 87, BRASS, "25"),
    ):
        b(key + "_rail", BLACK, (x, -8, 33), (2 * r + 9, 90, 8), 3, link=key, grams=52)
        b(key + "_rim", mat, (x, -14, 39), (r, 5), 1.6, link=key, grams=18)
        b(key + "_coin", mat, (x, -14, 41), (r - 2, 3), 1.2, link=key)
        b(key + "_pull", oxblood, (x, -55, 34), (2 * r + 11, 13, 19), 5, link=key, grams=21)
        b(key + "_tab", mat, (x, -63, 35), (2 * r + 6, 6, 16), 2.9, link=key, grams=11)
        marks.extend(
            (
                Marking(key + "_number", key + "_tab", value, "front", (0.58, 0.78), style="key"),
                Marking(key + "_face", key + "_coin", value, "top", (0.55, 0.55), style="key"),
            )
        )
        # The blind columns hold fixed reference tokens for size comparison.
        b(key + "_seat", oxblood, (x, 4, 111), (r + 7, 12), 3, solid=True)
        b(key + "_body", mat, (x, 4, 116 + h / 2), (r + 3, h), 3, solid=True)
        for i in range(3):
            b(f"{key}_ring_{i}", oxblood, (x, 4, 122 + 6 * i), (r + 3.5, 2.7), 1.24)
        z = 116 + h
        b(key + "_cap", oxblood, (x, 4, z), (r + 5, 13), 4, solid=True)
        b(key + "_example", mat, (x, 4, z + 7), (r, 5), 1.9)
        marks.append(
            Marking(key + "_stamp", key + "_example", value, "top", (0.54, 0.54), style="key")
        )
        joints.append(
            Joint(key, (0, -1, 0), 0.062, metres((x, -66, 35)), damping=0.9, resistance=0.33)
        )
        sites.append(Site(key + "_slide", key + "_tab", ("pull", "push"), (0, -1, 0)))
    return Asset("ducat_change_trainer", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "ducat_change_trainer",
    build,
    family="electronics",
    environment="workplace",
    interactions=("pull", "push", "count"),
    materials=("brass", "steel", "wood"),
    mechanisms=("slide",),
    mapped=True,
    fine_turning=True,
    coated_parts=("case", "back", "deck"),
    notes="Ducat change trainer. Pull the 5, 10 and 25 cent slides to count different sums. Push them back to subtract. Studio reads the outer stops. The top examples are fixed and the matching tokens stay on their slides. No loose coins or payout.",
)
