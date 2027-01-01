"""Lucida. Split-back photographic contact frame, loading side up."""

from math import pi

from ..model import Asset, Finish, Joint, Marking, Site
from ..refrigerators import GLASS
from .drawing import BLACK, BRASS, RUBBER, Drawing, Original


def build():
    d = Drawing()
    b = d.block
    walnut = Finish((120, 67, 38), 0.38, 0, "oak")
    cross = Finish((120, 67, 38), 0.38, 0, "oak_cross")
    pear = Finish((173, 112, 63), 0.36, 0, "oak")
    felt = Finish((51, 70, 63), 0.91)
    lacquer = Finish((82, 36, 29), 0.26)
    b("glass", GLASS, (0, 0, 10), (307, 221, 8), 2, solid=True)
    for i, s in enumerate((-1, 1)):
        b(f"side_{i}", walnut, (s * 165, 0, 16), (41, 282, 32), 5, solid=True)
        b(f"end_{i}", cross, (0, s * 125, 16), (295, 32, 32), 4, solid=True)
        b(f"ledge_{i}", cross, (0, s * 108, 4), (289, 14, 6), 2, solid=True)
        b(f"guide_{i}", BLACK, (s * 144, 0, 16), (5, 209, 10), 2, solid=True)
        for j, y in enumerate((-125, 125)):
            b(f"peg_{i}_{j}", pear, (165 * s, y, 32), (13, 13, 2), 0.9, axis="z")
    b("plate", BRASS, (0, -139, 17), (99, 6, 21), 2.85)
    joints = []
    sites = []
    marks = [Marking("brand", "plate", "LUCIDA", style="badge")]
    for k, s in (("left", -1), ("right", 1)):
        b(k + "_pad", felt, (s * 71, 0, 19), (134, 204, 8), 3.8, link=k, grams=50)
        b(k + "_leaf", pear, (s * 73, 0, 29), (142, 211, 14), 3, link=k, grams=284)
        for j, y in enumerate((-70, 70)):
            b(f"{k}_strap_{j}", BRASS, (s * 123, y, 37), (51, 25, 5), 2, link=k, grams=15)
            b(f"{k}_heel_{j}", BRASS, (s * 166, y, 34), (26, 25, 6), 2)
            b(f"{k}_barrel_{j}", BRASS, (s * 151, y, 40), (12, 39, 12), 3, axis="y")
            for i, x in enumerate((107, 130, 168)):
                link = k if i < 2 else "fixed"
                b(
                    f"{k}_screw_{j}_{i}",
                    lacquer,
                    (x * s, y, 39.5 if i < 2 else 37),
                    (7, 7, 2),
                    0.95,
                    axis="z",
                    link=link,
                )
        b(k + "_stem", BRASS, (s * 27, 0, 45), (14, 14, 19), 3, axis="z", link=k, grams=21)
        b(k + "_pull", lacquer, (s * 27, 0, 56), (33, 33, 14), 6.4, axis="z", link=k, grams=24)
        b(k + "_dot", BRASS, (s * 27, 0, 63), (9, 9, 2), 0.95, axis="z", link=k)
        # The two turn buttons park along the front rail.
        catch = k + "_clip"
        b(k + "_washer", BLACK, (s * 53, -125, 34), (23, 23, 5), 2, axis="z")
        b(k + "_tongue", BRASS, (s * 53, -107, 40), (19, 55, 6), 2.9, link=catch, grams=42)
        b(k + "_heel_pad", RUBBER, (s * 53, -88, 37.1), (16, 14, 1.7), 0.8, link=catch)
        b(k + "_rib", lacquer, (s * 53, -94, 47), (12, 23, 11), 5, link=catch, grams=9)
        b(k + "_stud", BLACK, (s * 53, -125, 44), (13, 13, 5), 2, axis="z")
        joints.extend(
            [
                Joint(
                    catch,
                    (0, 0, -s),
                    pi / 2,
                    (s * 0.053, -0.094, 0.049),
                    (s * 0.053, -0.125, 0.04),
                    damping=0.003,
                    resistance=0.049,
                ),
                Joint(
                    k,
                    (0, s, 0),
                    pi * 0.47,
                    (s * 0.027, 0, 0.06),
                    (s * 0.151, 0, 0.04),
                    damping=0.065,
                    resistance=0.39,
                ),
            ]
        )
        sites.extend(
            [
                Site(k + "_release", k + "_rib", ("turn",)),
                Site(k + "_inspect", k + "_pull", ("pull",)),
            ]
        )
    return Asset("lucida_contact_frame", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "lucida_contact_frame",
    build,
    "artists_tools",
    "art_studio",
    ("open", "inspect", "lock", "pull", "turn"),
    ("wood", "glass", "brass", "felt"),
    ("hinge",),
    "Lucida contact frame. Place loading side up. Turn either brass clip to inspect one half while keeping the other clamped. Close the felt back before returning its clip. Interlocks in Studio only. Fixed glass and frame. No paper, compression or exposure model.",
    mapped=True,
)
