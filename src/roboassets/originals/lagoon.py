"""Lagoon. Vertical groove cleaning trainer with a sliding brush."""

from math import cos, pi, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from ..surfaces import revolved
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original


def shells(asset):
    p = next(v for v in asset.parts if v.name == "record")
    scale = p.size[0] / 300
    path = [(0, -1), (54, -1)]
    # Relief bands group grooves for legibility at the working distance.
    for r in range(56, 146, 3):
        path.extend([(r, -1), (r + 0.35, -0.92), (r + 0.7, -1)])
    path.extend(
        [
            (148, -1),
            (149, -1.13),
            (149.7, -1.13),
            (150, -0.65),
            (150, 0.66),
            (149.6, 1.13),
            (148, 1.13),
            (147, 1),
            (0, 1),
        ]
    )
    v, f, n = revolved(tuple((r * scale, z * scale) for r, z in path), 160)
    rot = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])
    meshes = {p.name: (v @ rot, f, n @ rot, p.finish)}
    for band in asset.parts:
        if not band.name.startswith("land_"):
            continue
        r = band.size[0] / (2 * scale)
        path = [(r, -0.1), (r, 0.1), (r - 1.5, 0.1), (r - 1.5, -0.1), (r, -0.1)]
        v, f, n = revolved(tuple((a * scale, b * scale) for a, b in path), 128)
        meshes[band.name] = (v @ rot, f, n @ rot, band.finish)
    return meshes


def build():
    d = Drawing()
    b = d.block
    aqua = Finish((41, 129, 155), 0.25, 0.32)
    navy = Finish((30, 49, 65), 0.31)
    vinyl = Finish((39, 41, 47), 0.27, 0.19)
    tissue = Finish((224, 149, 68), 0.53)
    felt = Finish((113, 54, 62), 0.91)
    pale = Finish((228, 224, 207), 0.36)
    for j, x in enumerate((-135, 135)):
        b(f"runner_{j}", RUBBER, (x, 11, 4), (35, 117, 8), 3.85, solid=True)
        b(f"wall_{j}", aqua, (x * 162 / 135, 0, 64), (14, 122, 84), 6.9, solid=True)
    b("base", navy, (0, 7, 17), (343, 146, 19), 9, solid=True)
    b("liner", navy, (0, 0, 27), (323, 108, 8), 3.9, solid=True)
    for j, y in enumerate((-53, 53)):
        b(f"side_{j}", aqua, (0, y, 65), (337, 21, 86), 9.6, solid=True)
        b(f"rim_{j}", navy, (0, y, 107), (336, 22, 6), 2.94, solid=True)
    b("pedestal", navy, (0, 61, 109), (74, 38, 169), 11, solid=True)
    b("motor", aqua, (0, 58, 186), (79, 62, 79), 9, axis="y", solid=True)
    b("bearing", NICKEL, (0, 20, 186), (34, 17, 34), 2, axis="y", solid=True)
    b("shaft", BLACK, (0, 7, 186), (22, 10, 22), 1, axis="y")
    b("record", vinyl, (0, 0, 186), (300, 2.26, 300), link="disc")
    d.round_contact("disc", vinyl, (0, 0, 186), 150, 2.26, 1, 175)
    for j, r in enumerate((64, 83, 104, 126, 147)):
        b(
            f"land_{j}",
            Finish((48, 50, 56), 0.43, 0.34),
            (0, -1, 186),
            (r * 2, 0.2, r * 2),
            link="disc",
        )
    b("reverse_label", tissue, (0, 1.22, 186), (100, 0.48, 100), 0.21, axis="y", link="disc")
    b("label", tissue, (0, -1.22, 186), (100, 0.48, 100), 0.21, axis="y", link="disc")
    b("stripe", navy, (0, -1.53, 218), (61, 0.3, 17), 0.14, link="disc")
    b("index", pale, (0, -1.6, 147), (9, 0.43, 9), 0.19, axis="y", link="disc")
    b("clamp", navy, (0, -7, 186), (41, 11, 41), 3, axis="y", link="disc", grams=28)
    b("boss", NICKEL, (0, -13, 186), (24, 4, 24), 1.9, axis="y", link="disc")
    for j in range(12):
        a = j * pi / 6
        b(
            f"rib_{j}",
            navy,
            (20 * cos(a), -6.6, 186 + 20 * sin(a)),
            (4, 9, 4),
            1.9,
            axis="y",
            link="disc",
        )
    b("rear", navy, (0, 28, 83), (33, 32, 103), 4, solid=True)
    b("velvet", felt, (0, 6.65, 85), (23, 10.9, 98), 2, solid=True)
    b("track", NICKEL, (0, -22, 35), (41, 39, 8), 3, solid=True)
    b("sled", pale, (0, -32, 88), (33, 15, 98), 4, link="brush", grams=75)
    b("pad", felt, (0, -19.85, 87), (23, 9.7, 90), 2.6, link="brush", grams=11)
    b("thumb", tissue, (0, -32, 140), (56, 19, 19), 7.8, link="brush", grams=33)
    for j in range(5):
        b(f"grip_{j}", navy, (-12 + 6 * j, -32, 149), (2, 10, 2), 0.92, link="brush")
    b("inset", navy, (0, -64, 63), (288, 6, 46), 2.9)
    b("screen", BLACK, (0, -68, 63), (90, 4, 29), 1.86)
    b("lamp", tissue, (0, -66, 94), (72, 6, 6), 2.92)
    marks = [
        Marking("title", "stripe", "LAGOON", style="key"),
        Marking("cycle", "screen", "OPEN", style="display"),
    ]
    joints = [
        Joint(
            "disc",
            (0, -1, 0),
            2 * pi,
            (0.014, -0.01, 0.186),
            (0, 0, 0.186),
            damping=0.016,
            resistance=0.024,
        ),
        Joint("brush", (0, 1, 0), 0.0138, (0, -0.04, 0.14), damping=1.65, resistance=1.22),
    ]
    sites = [Site("rotate", "clamp", ("turn",)), Site("engage", "thumb", ("slide",))]
    for key, label, x, mat in (("cycle", "RUN", -93, tissue), ("halt", "STOP", 93, pale)):
        b(key + "_cap", mat, (x, -75, 63), (63, 15, 30), 6, link=key, grams=22)
        marks.append(
            Marking(key + "_word", key + "_cap", label, "front", (0.81, 0.64), style="key")
        )
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.003,
                (x / 1000, -0.08, 0.063),
                damping=0.8,
                resistance=0.13,
                spring=Spring(610, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
    return Asset("lagoon_record_cleaner", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "lagoon_record_cleaner",
    build,
    family="electronics",
    environment="recording_studio",
    interactions=("slide", "turn", "press", "clean"),
    materials=("steel", "polymer", "felt"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    shells=shells,
    fine_turning=True,
    coated_parts=("side_0", "side_1", "motor"),
    notes="Lagoon record cleaner. Engage the front brush to enable a four-turn pass in Studio. Stop pauses. Retract the brush to cancel. The 300 mm disc is captive. Both pad faces keep a nominal 0.07 mm running gap to the raised edge. Grooves grouped in relief bands. No liquid, cleaning effect or sound.",
)
