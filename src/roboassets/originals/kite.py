"""Kite. Three first-response switches and a central mechanical annunciator."""

from math import pi

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    ink = Finish((31, 34, 56), 0.29, 0.3)
    porcelain = Finish((245, 234, 203), 0.24)
    red = Finish((188, 39, 48), 0.22)
    gold = Finish((242, 160, 24), 0.23)
    blue = Finish((27, 107, 166), 0.23)
    b("spar", ink, (0, 0, 13), (285, 55, 15), 7, solid=True)
    b("keel", ink, (0, -63, 13), (55, 135, 15), 7, solid=True)
    b("crossbar", NICKEL, (0, 0, 20), (240, 17, 2), 0.96)
    b("spine", NICKEL, (0, -52, 20), (17, 107, 2), 0.96)
    b("console", ink, (0, 9, 27), (81, 133, 46), 11, solid=True)
    b("foot", RUBBER, (0, 56, 2), (67, 33, 4), 1.9, solid=True)
    b("dial", ink, (0, 0, 29), (67, 44), 6, solid=True)
    b("ring", NICKEL, (0, 0, 50), (64, 4), 1.9)
    b("face", porcelain, (0, 0, 52), (60, 2), 0.9)
    b("hub", NICKEL, (0, 0, 57), (9, 9), 1)
    b("arrow", ink, (0, 15, 56), (7, 38, 3), 1.45, link="needle", grams=6)
    b("point", BLACK, (0, 35, 56), (6, 3.3), 1.57, link="needle", grams=2)
    b("hub_cap", RUBBER, (0, 0, 62), (7, 3), 1.4)
    b("maker", ink, (0, -74, 21.4), (48, 12, 1.1))
    marks = [Marking("brand", "maker", "KITE", "top", style="badge")]
    joints = [
        Joint(
            "needle",
            (0, 0, 1),
            1.5 * pi,
            (0, 0.035, 0.056),
            (0, 0, 0.056),
            damping=0.00005,
            resistance=0.0003,
        )
    ]
    sites = []
    for key, x, y, color, index in (
        ("red", -130, 0, red, "1"),
        ("amber", 0, -130, gold, "2"),
        ("blue", 130, 0, blue, "3"),
    ):
        b(key + "_sole", RUBBER, (x, y, 3), (43, 6), 2, solid=True)
        b(key + "_base", ink, (x, y, 19), (50, 26), 6, solid=True)
        b(key + "_welt", color, (x, y, 23), (50.3, 3), 1.35)
        b(key + "_rim", NICKEL, (x, y, 32), (46, 5), 2)
        b(key + "_well", BLACK, (x, y, 34), (43, 3), 1.3)
        b(key + "_piston", BLACK, (x, y, 40), (26, 10), 1.8, link=key)
        # Low spherical palm cap, with a stepped cylindrical contact underneath.
        d.parts.append(
            Part.revolved(
                key + "_cap",
                [
                    metres(pair)
                    for pair in (
                        (0, 44),
                        (36, 44),
                        (38, 45),
                        (39, 48),
                        (38.6, 51),
                        (37, 55),
                        (34, 59),
                        (30, 62),
                        (25, 64),
                        (19, 65.5),
                        (12, 66.6),
                        (6, 67),
                        (0, 67),
                    )
                ],
                color,
                key,
                xy=metres((x, y)),
            )
        )
        for i, (z, r, h, m) in enumerate(
            ((51, 37, 14, 36), (60, 29, 4, 12), (63.5, 21, 3, 6), (66, 10, 2, 3))
        ):
            d.parts.append(
                Part(
                    key + "_surface_" + str(i),
                    metres((x, y, z)),
                    metres((r, h)),
                    color,
                    key,
                    m / 1000,
                    visible=False,
                )
            )
        b(key + "_number", color, (x, y, 67), (18, 14, 0.6), 0.29, link=key)
        b(key + "_target", color, (x * 0.38, y * 0.38, 53.3), (7, 0.8), 0.35)
        marks.append(Marking(key + "_player", key + "_number", index, "top", style="key"))
        joints.append(
            Joint(
                key,
                (0, 0, -1),
                0.008,
                metres((x, y, 67)),
                damping=1.7,
                resistance=0.15,
                spring=Spring(530, rest=-0.002),
            )
        )
        sites.append(Site(key + "_answer", key + "_cap", ("press", "release"), (0, 0, 1)))
    b("reset_well", BLACK, (0, 52, 54), (46, 19, 2), 0.94)
    b("clear_cap", ink, (0, 52, 60), (42, 16, 10), 3, link="clear", grams=13)
    marks.append(Marking("reset", "clear_cap", "CLEAR", "top", style="key"))
    b("lens", Finish((96, 176, 141), 0.15), (28, 31, 53.6), (6, 1.1), 0.51)
    joints.append(
        Joint(
            "clear",
            (0, 0, -1),
            0.005,
            (0, 0.052, 0.065),
            damping=0.57,
            resistance=0.08,
            spring=Spring(360, rest=-0.001),
        )
    )
    sites.append(Site("reset", "clear_cap", ("press",), (0, 0, 1)))
    return Asset("kite_response_console", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "kite_response_console",
    build,
    family="electronics",
    environment="workplace",
    interactions=("press", "release", "reset", "signal"),
    materials=("steel", "polymer", "rubber"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    fine_turning=True,
    coated_parts=("dial", "spar", "keel", "red_base", "amber_base", "blue_base"),
    notes="Kite response console. First press selects one of three pads and lights the indicator. Clear releases the lock and parks the pointer facing Clear with the light off. Studio uses input order. L0 exposes separate switches and pointer. No timing measurement or audio.",
)
