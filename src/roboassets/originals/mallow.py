"""Mallow. Three independently identifiable feeding wells indexed under one window."""

from math import cos, pi, sin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..surfaces import revolved
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    # The circular cutout is eccentric. Keep both roundovers and move only
    # the rings inside the flat annulus so the top and bottom remain planar.
    lid = next(p for p in asset.parts if p.name == "cover")
    radius = lid.size[0] / 2
    h = lid.size[2] / 2
    path = (
        (0.98, -1),
        (0.992, -0.9),
        (1, -0.6),
        (1, 0.6),
        (0.992, 0.9),
        (0.98, 1),
        (0.371, 1),
        (0.361, 0.91),
        (0.35, 0.5),
        (0.35, -0.5),
        (0.361, -0.91),
        (0.371, -1),
        (0.98, -1),
    )
    v, f, n = revolved(tuple((r * radius, z * h) for r, z in path), 128)
    v = v.copy()
    v[v[:, 0] ** 2 + v[:, 1] ** 2 < (0.5 * radius) ** 2, 1] -= 0.54 * radius
    return {"cover": (v, f, n, lid.finish)}


def build():
    d = Drawing()
    b = d.block
    mist = Finish((223, 226, 208), 0.32)
    moss = Finish((55, 102, 82), 0.32)
    melon = Finish((222, 104, 64), 0.25)
    navy = Finish((43, 67, 90), 0.29)
    honey = Finish((229, 172, 73), 0.21)
    b("foot", RUBBER, (0, 0, 4), (134, 8), 3, solid=True)
    b("base", moss, (0, 0, 18), (151, 23), 8, solid=True)
    b("inset", BLACK, (0, 0, 30), (145, 2), 0.9)
    d.turn(
        "fence",
        mist,
        0,
        0,
        [
            (144, 22),
            (150, 22),
            (151, 26),
            (151, 65),
            (150, 69),
            (148, 70),
            (144, 70),
            (143, 69),
            (143, 25),
            (144, 22),
        ],
    )
    b("tray", moss, (0, 0, 34), (141, 6), 2, link="tray", grams=361)
    b("hub", NICKEL, (0, 0, 40), (18, 10), 3, link="tray", grams=28)
    b("brand", mist, (0, 21, 79), (91, 26, 2), 0.96, link="lid")
    marks = [Marking("label", "brand", "MALLOW", face="top", style="badge")]
    # The next bowl passes clockwise under the window in 120 degree steps.
    for i, color in enumerate((melon, navy, honey)):
        a = i * 2 * pi / 3
        x, y = 81 * sin(a), -81 * cos(a)
        name = f"bowl_{i}"
        d.parts.append(
            Part.revolved(
                name,
                [
                    metres(p)
                    for p in (
                        (0, 37),
                        (42, 37),
                        (46, 38),
                        (49, 42),
                        (55, 63),
                        (55, 66),
                        (54, 68),
                        (51, 68),
                        (49, 66),
                        (44, 46),
                        (40, 43),
                        (0, 43),
                    )
                ],
                color,
                "tray",
                xy=metres((x, y)),
            )
        )
        b(f"bottom_{i}", color, (x, y, 40), (42, 6), 1, link="tray", grams=121)
        for j in range(i + 1):
            b(f"dot_{i}_{j}", mist, (x + (j - i / 2) * 12, y, 43.3), (3.9, 0.8), 0.36, link="tray")
        for s in (-1, 1):
            for axis in (0, 1):
                center = (x + s * 49, y, 55) if axis else (x, y + s * 49, 55)
                size = (6, 27, 22) if axis else (27, 6, 22)
                d.parts.append(
                    Part(
                        f"rim_{i}_{s + 1}_{axis}",
                        metres(center),
                        metres(size),
                        color,
                        "tray",
                        0.009,
                        visible=False,
                    )
                )
    b("cover", mist, (0, 0, 75), (300, 300, 8), link="lid")
    # Thin chords on either side of the access window keep its interior clear.
    slices = []
    for i in range(25):
        y = (i - 12) * 12
        half = (150**2 - (abs(y) + 5.8) ** 2) ** 0.5
        z = max(0, abs(y + 81) - 6)
        hole = max(0, 53**2 - z * z) ** 0.5
        if hole == 0:
            slices.append((0, y, half * 2))
        elif half > hole:
            for s in (-1, 1):
                slices.append((s * (half + hole) / 2, y, half - hole))
    total = sum(a[2] for a in slices)
    for i, (x, y, w) in enumerate(slices):
        d.parts.append(
            Part(
                f"lid_strip_{i}",
                metres((x, y, 75)),
                metres((w, 12, 8)),
                mist,
                "lid",
                0.398 * w / total,
                visible=False,
            )
        )
    b("strap", moss, (0, 140, 75), (68, 33, 9), 4, link="lid", grams=24)
    b("tab", melon, (0, -148, 77), (55, 24, 10), 4, link="lid", grams=14)
    b("hinge", NICKEL, (0, 155, 75), (104, 12, 12), 2, axis="x")
    for i, x in enumerate((-44, 44)):
        b(f"mount_{i}", moss, (x, 155, 48), (18, 12, 63), 5, solid=True)
    b("tongue", moss, (0, -139, 17), (124, 55, 18), 6, solid=True)
    b("rear", moss, (0, 142, 17), (109, 32, 18), 6, solid=True)
    b("console", moss, (0, -174, 32), (146, 48, 49), 12, solid=True)
    b("panel", BLACK, (0, -198, 33), (121, 3, 28), 1.45)
    b("display", BLACK, (0, -200, 33), (70, 2, 22), 0.96)
    marks.append(Marking("position", "display", "BOWL 1", style="display"))
    joints = [
        Joint(
            "tray",
            (0, 0, -1),
            2 * pi,
            (0, -0.081, 0.043),
            (0, 0, 0.034),
            damping=0.04,
            resistance=0.08,
        ),
        Joint(
            "lid",
            (-1, 0, 0),
            1.86,
            (0, -0.148, 0.082),
            (0, 0.155, 0.075),
            damping=0.09,
            resistance=0.79,
        ),
    ]
    sites = [Site("open", "tab", ("open", "close"), (0, 0, 1))]
    for key, x, label, finish in (("index", 49, "NEXT", mist), ("stop", -49, "STOP", melon)):
        b(key + "_rim", NICKEL, (x, -178, 57), (34, 24, 3), 1.4)
        b(key + "_cap", finish, (x, -178, 61), (30, 20, 7), 3, link=key, grams=7)
        marks.append(Marking(key + "_label", key + "_cap", label, "top", (0.88, 0.76), style="key"))
        joints.append(
            Joint(
                key,
                (0, 0, -1),
                0.004,
                metres((x, -178, 64.5)),
                damping=0.52,
                resistance=0.07,
                spring=Spring(360, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, 0, 1)))
    return Asset("mallow_pet_feeder", d.parts, joints, markings=marks, sites=sites)


design = Original(
    "mallow_pet_feeder",
    build,
    family="electronics",
    environment="home",
    interactions=("open", "close", "turn", "press", "stop"),
    materials=("polymer", "steel", "rubber"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    shells=shells,
    coated_parts=("base", "console", "tray"),
    notes="Mallow pet feeder. Lift the lid for loading. Next advances one bowl. Stop pauses and Next resumes to the next full position. The cover interlock operates in Studio. Captive bowls with approximate wall contacts. No food or timed schedule.",
)
