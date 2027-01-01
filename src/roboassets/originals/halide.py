"""Halide. Hand-agitated film tank with a paired spiral reel and base drive."""

from math import pi

import numpy as np

from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original


def shells(asset):
    # A 4.2 mm pitch leaves a winding channel between consecutive turns.
    t = np.linspace(0, 18 * pi, 577)
    r = 14.2 + 4.2 * t / (2 * pi)
    section = [
        (0.55, -2.5),
        (0.85, -2.2),
        (0.85, 2.2),
        (0.55, 2.5),
        (-0.55, 2.5),
        (-0.85, 2.2),
        (-0.85, -2.2),
        (-0.55, -2.5),
    ]
    v = np.array(
        [
            [(radius + w) * np.cos(q), (radius + w) * np.sin(q), z]
            for radius, q in zip(r, t, strict=True)
            for w, z in section
        ]
    )
    f = []
    end = len(v) - 8
    for a in range(0, end, 8):
        for i in range(8):
            lo = a + i
            hi = a + (i + 1) % 8
            f.extend(((lo, lo + 8, hi), (hi, lo + 8, hi + 8)))
    for i in range(1, 7):
        f.extend(((0, i, i + 1), (end, end + i + 1, end + i)))
    f = np.array(f)
    a, b, c = v[f].transpose(1, 0, 2)
    faces = np.cross(b - a, c - a)
    n = np.zeros_like(v)
    for col in f.T:
        np.add.at(n, col, faces / np.linalg.norm(faces, axis=1)[:, None])
    n /= np.linalg.norm(n, axis=1)[:, None]
    return {
        p.name: (v * p.size[0] / 105.7, f, n, p.finish)
        for p in asset.parts
        if p.name.startswith("spiral_")
    }


def build():
    d = Drawing()
    b = d.block
    bakelite = Finish((38, 36, 43), 0.23, 0.15)
    enamel = Finish((158, 46, 39), 0.25, 0.19)
    sand = Finish((216, 202, 166), 0.31)
    gray = Finish((73, 82, 87), 0.4, 0.64, "brushed")
    b("foot", RUBBER, (0, 0, 4), (129, 129, 8), 3.5, axis="z")
    b("lower", gray, (0, 0, 9), (133, 133, 5), 2.3, axis="z")
    b("core", gray, (0, 0, 5), (78, 78, 10), 4, solid=True)
    b("ring", enamel, (0, 0, 24), (143, 143, 23), 5, axis="z", link="reel")
    d.round_contact("reel", enamel, (0, 0, 24), 71, 22, 2, 135)
    for i in range(36):
        u = i * pi / 18
        b(
            f"flute_{i}",
            sand if i == 0 else enamel,
            (70 * np.sin(u), -70 * np.cos(u), 24),
            (5, 5, 17),
            2.4,
            axis="z",
            link="reel",
        )
    b("floor", bakelite, (0, 0, 41), (136, 136, 9), 4, axis="z")
    b("base", bakelite, (0, 0, 41), (88, 88, 8), 3, solid=True)
    d.turn(
        "tank",
        bakelite,
        0,
        0,
        [
            (57, 40),
            (66, 40),
            (68, 46),
            (67, 57),
            (67, 108),
            (69, 111),
            (69, 117),
            (67, 120),
            (60, 120),
            (58, 118),
            (58, 46),
            (57, 40),
        ],
    )
    for j, s in enumerate((-1, 1)):
        b(f"side_{j}", bakelite, (62 * s, 0, 81), (7, 23, 63), 3, solid=True)
        b(f"panel_{j}", bakelite, (0, 62 * s, 81), (23, 7, 63), 3, solid=True)
    for j in [0, 1]:
        d.turn(
            f"bead_{j}",
            gray,
            0,
            0,
            [
                (65, 49 + 56 * j),
                (69, 49 + 56 * j),
                (69, 52 + 56 * j),
                (65, 52 + 56 * j),
                (65, 49 + 56 * j),
            ],
        )
    b("badge", enamel, (0, -65, 85), (66, 8, 23), 3.7)
    b("triangle", sand, (0, -68, 63), (4, 3, 13), 1)
    # The two spirals share a hub, with a clear gap between the winding guides.
    b("hub", sand, (0, 0, 80), (28, 28, 66), 5, axis="z", link="reel", grams=50)
    b("spindle", gray, (0, 0, 111), (18, 18, 9), 3, axis="z", link="reel")
    b("screw", BLACK, (0, 0, 116), (9, 9, 2), 0.9, axis="z", link="reel")
    for j, s in enumerate((-1, 1)):
        z = 80 + s * 20
        b(f"spiral_{j}", sand, (0, 0, z), (105.7, 105.7, 5), 1, link="reel")
        b(f"arm_{j}", sand, (0, 0, z + s * 4), (107, 6, 4), 1.9, link="reel", grams=26)
        b(f"rib_{j}", sand, (0, 0, z + s * 4), (6, 103, 4), 1.9, link="reel", grams=26)
        b(f"entry_{j}", enamel, (51, 0, z + s * 4), (10, 12, 6), 2.9, link="reel", grams=2)
    b("spine", gray, (0, 69, 100), (38, 16, 37), 7, solid=True)
    b("boss", gray, (0, 77, 119), (37, 10, 18), 4, solid=True)
    b("bush", gray, (0, 0, 46), (19, 19, 5), 2, axis="z")
    b("hinge", NICKEL, (0, 77, 128), (64, 10, 10), 3, axis="x")
    b("cap", enamel, (0, 0, 128), (139, 139, 14), 6, axis="z", link="lid")
    d.round_contact("lid", enamel, (0, 0, 128), 69, 13, 2, 108)
    b("seal", bakelite, (0, 0, 135), (121, 121, 5), 2, axis="z", link="lid")
    b("crown", enamel, (0, 0, 139), (98, 98, 9), 4, axis="z", link="lid")
    b("bar", bakelite, (0, 0, 146), (17, 91, 15), 7, link="lid", grams=19)
    b("grip", enamel, (0, -69, 129), (46, 27, 13), 6, link="lid", grams=13)
    for i, s in enumerate((-1, 1)):
        b(f"ear_{i}", enamel, (26 * s, 67, 128), (12, 33, 13), 5.9, link="lid", grams=11)
        b(f"stud_{i}", gray, (32 * s, 77, 128), (4, 8, 8), 1.9, axis="x", link="lid")
    return Asset(
        "halide_spiral_tank",
        d.parts,
        [
            Joint(
                "lid",
                (-1, 0, 0),
                pi * 0.58,
                (0, -0.079, 0.129),
                (0, 0.077, 0.128),
                damping=0.02,
                resistance=0.19,
            ),
            Joint(
                "reel",
                (0, 0, 1),
                2 * pi,
                (0, -0.069, 0.024),
                (0, 0, 0.024),
                damping=0.008,
                resistance=0.09,
            ),
        ],
        sites=[Site("open", "grip", ("pull",)), Site("agitate", "ring", ("turn",))],
        markings=[Marking("model", "badge", "HALIDE", style="key")],
    )


design = Original(
    "halide_spiral_tank",
    build,
    "artists_tools",
    "art_studio",
    ("open", "inspect", "turn", "agitate", "pull"),
    ("steel", "polymer", "rubber"),
    ("hinge",),
    "Halide spiral tank. Raise the light cover to inspect the winding channel. Turn the lower ring to rotate the paired reel. Studio counts alternating half turns with the lid shut. Rigid coupling. Partial wall and reel contacts. No film, liquid or light simulation.",
    mapped=True,
    fine_turning=True,
    shells=shells,
)
