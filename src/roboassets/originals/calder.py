"""Calder. Front loader with a side hinge, ribbed basket and twin detergent wells."""

from math import cos, pi, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..surfaces import revolved
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    parts = {p.name: p for p in asset.parts}
    result = {}

    def spin(name, path):
        p = parts[name]
        s = p.size[0] / (2 * max(r for r, z in path))
        v, f, n = revolved(tuple((r * s, z * s) for r, z in path), 112)
        m = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
        result[name] = (v @ m, f, n @ m, p.finish)

    spin(
        "gasket",
        [
            (201, -19),
            (222, -17),
            (227, -10),
            (226, -4),
            (217, 0),
            (204, 2),
            (202, 12),
            (199, 16),
            (188, 17),
            (183, 12),
            (182, 6),
            (186, -2),
            (186, -11),
            (190, -18),
            (201, -19),
        ],
    )
    spin(
        "surround",
        [
            (211, -25),
            (225, -23),
            (228, -13),
            (228, 5),
            (223, 16),
            (212, 24),
            (186, 25),
            (175, 21),
            (154, 19),
            (150, 10),
            (151, -9),
            (162, -20),
            (211, -25),
        ],
    )
    spin(
        "trim",
        [
            (194, -4),
            (198, -2),
            (197, 2),
            (192, 4),
            (167, 5),
            (163, 2),
            (162, -1),
            (169, -4),
            (194, -4),
        ],
    )
    spin(
        "glass",
        [(0, -19), (146, -19), (160, -13), (165, -6), (160, 1), (135, 9), (89, 16), (0, 19)],
    )
    # Low raised circumferential ribs in the basket wall.
    path = [
        (0, -228),
        (227, -228),
        (234, -222),
        (234, 217),
        (231, 226),
        (216, 228),
        (199, 224),
        (193, 216),
        (196, 205),
        (225, 192),
    ]
    for i in range(14):
        z = 176 - 27 * i
        path.extend(((225, z + 6), (222, z + 2), (222, z - 2), (225, z - 6)))
    path.extend(((225, -207), (216, -217), (110, -217), (102, -211), (0, -211)))
    spin("basket", path)
    # Match a rectangular fascia to the circular boot without filling the opening.
    p = parts["apron"]
    s = p.size[0] / 574
    t = np.arange(128) * pi / 64
    ray = np.column_stack((np.cos(t), np.sin(t)))
    boundary = ray / np.max(np.abs(ray) / [287, 315], axis=1, keepdims=True)
    hole = ray * 199

    def points(xz, y):
        return np.column_stack((xz[:, 0], np.full(128, y), xz[:, 1]))

    vertices, faces, normals = [], [], []

    def strip(a, b, n):
        off = len(vertices)
        vertices.extend(a)
        vertices.extend(b)
        normals.extend(n)
        normals.extend(n)
        for k in range(128):
            j = (k + 1) % 128
            for tri in ((k, j, k + 128), (j, j + 128, k + 128)):
                u, v, w = (vertices[off + i] for i in tri)
                if np.cross(v - u, w - u) @ n[k] < 0:
                    tri = tri[::-1]
                faces.append([off + i for i in tri])

    for i in (-1, 1):
        strip(points(boundary, i * 10), points(hole, i * 10), np.tile([0, i, 0], (128, 1)))
    strip(points(hole, -10), points(hole, 10), points(-ray, 0))
    strip(points(boundary, -10), points(boundary, 10), points(ray, 0))
    result[p.name] = (s * np.array(vertices), np.array(faces), np.array(normals), p.finish)
    return result


def build():
    d = Drawing()
    b = d.block
    white = Finish((216, 219, 215), 0.29, 0.17)
    pearl = Finish((184, 189, 189), 0.24, 0.26)
    slate = Finish((49, 65, 73), 0.31, 0.32)
    ink = Finish((23, 39, 53), 0.15, 0.29)
    sea = Finish((49, 131, 154), 0.29)
    glow = Finish((162, 210, 225), 0.28)
    for j, x in enumerate((-243, 243)):
        for k, y in enumerate((-222, 222)):
            b(f"foot_{j}_{k}", RUBBER, (x, y, 17), (36, 34), 6, solid=True)
        b(
            f"panel_{j}",
            white,
            (286 * (-1 if j == 0 else 1), 0, 436),
            (27, 570, 807),
            10,
            solid=True,
        )
        for k in range(3):
            x1 = -299 if j == 0 else 299
            b(f"rib_{j}_{k}", pearl, (x1, -148 + 148 * k, 401), (5, 47, 534), 2.46)
            b(f"crease_{j}_{k}", white, (x1 * 1.005, -148 + 148 * k, 401), (3, 34, 509), 1.43)
    b("plinth", slate, (0, 0, 50), (572, 552, 44), 10, solid=True)
    b("lid", white, (0, 0, 836), (606, 586, 28), 12, solid=True)
    b("spine", pearl, (0, 269, 441), (566, 27, 787), 9, solid=True)
    b("rear", slate, (0, 237, 385), (492, 26, 510), 10, solid=True)
    b("hatch", white, (0, 284, 402), (486, 12, 565), 5.97)
    b("boss", pearl, (0, 290, 385), (402, 12, 402), 5.95, axis="y")
    for j, x in enumerate((-216, 216)):
        for k, z in enumerate((145, 405, 661)):
            b(f"bolt_{j}_{k}", slate, (x, 291, z), (13, 6, 13), 2.94, axis="y")
            b(f"slot_{j}_{k}", NICKEL, (x, 294, z), (8, 1, 1.9), 0.45)
    for k in range(5):
        b(f"vent_{k}", slate, (0, 291, 597 + 16 * k), (221, 6, 8), 2.95)
    for k, (x, z, r) in enumerate(((-168, 757, 17), (-105, 757, 17), (168, 750, 26))):
        b(f"port_{k}", slate, (x, 287, z), (2 * r + 13, 16, 2 * r + 13), 5, axis="y")
        b(f"fitting_{k}", NICKEL, (x, 306, z), (2 * r, 29, 2 * r), 4, axis="y", solid=True)
        b(f"bore_{k}", BLACK, (x, 320, z), (2 * r - 6, 3, 2 * r - 6), 1.45, axis="y")
        for i in range(3):
            b(
                f"thread_{k}_{i}",
                pearl,
                (x, 303 + i * 5, z),
                (2 * r + 3, 2.5, 2 * r + 3),
                1.21,
                axis="y",
            )
    b("apron", white, (0, -270, 385), (574, 20, 630))
    b("gasket", RUBBER, (0, -278, 385), (454, 36, 454))
    for j, s in enumerate((-1, 1)):
        d.parts.append(
            Part(
                f"post_{j}",
                metres((243 * s, -270, 385)),
                (0.081, 0.018, 0.614),
                white,
                visible=False,
            )
        )
        d.parts.append(
            Part(
                f"beam_{j}",
                metres((0, -270, 385 + 255 * s)),
                (0.423, 0.018, 0.102),
                white,
                visible=False,
            )
        )
    for j in range(28):
        a = j * pi / 14
        d.parts.append(
            Part(
                f"bead_{j}",
                metres((206 * cos(a), -276, 385 + 206 * sin(a))),
                (0.029, 0.032, 0.029),
                RUBBER,
                visible=False,
            )
        )
    b("basket", NICKEL, (0, -20, 385), (468, 456, 468), link="drum")
    b("plate", slate, (0, 193, 385), (176, 22, 176), 10, axis="y", link="drum", grams=2350)
    b("fastener", NICKEL, (0, 181, 385), (53, 14, 53), 4, axis="y", link="drum")
    d.parts.append(
        Part(
            "backplate",
            (0, 0.201, 0.385),
            (0.344, 0.012, 0.344),
            NICKEL,
            "drum",
            1.86,
            visible=False,
        )
    )
    for j in range(40):
        a = j * pi / 20
        x, z = 228 * cos(a), 385 + 228 * sin(a)
        d.parts.append(
            Part(
                f"wall_{j}",
                metres((x, -20, z)),
                (0.021, 0.431, 0.021),
                NICKEL,
                "drum",
                0.127,
                visible=False,
            )
        )
    for j, (x, z) in enumerate(((0, 178), (0, 592), (-207, 385), (207, 385))):
        b(f"lift_{j}", pearl, (x, -22, z), (47, 338, 47), 21, link="drum", grams=169)
        for k in range(6):
            b(
                f"hole_{j}_{k}",
                slate,
                (x * 0.89, -141 + 48 * k, 385 + (z - 385) * 0.89),
                (5,),
                link="drum",
            )
    b("mount", slate, (-247, -295, 385), (54, 36, 156), 14)
    b("joint", NICKEL, (-246, -319, 385), (15, 130), 4)
    b("hinge", slate, (-224, -320, 385), (68, 33, 96), 12, link="door", grams=242)
    b("surround", ink, (0, -325, 385), (456, 50, 456), link="door")
    b("trim", NICKEL, (0, -347, 385), (396, 9, 396), link="door")
    b("glass", Finish((47, 71, 83), 0.12, 0.53), (0, -330, 385), (330, 38, 330), link="door")
    d.round_contact("door", ink, (0, -324, 385), 226, 46, 1, 3880)
    b("grip", slate, (207, -353, 385), (41, 32, 153), 15, link="door", grams=194)
    b("pull", NICKEL, (211, -368, 385), (22, 14, 114), 6.7, link="door", grams=121)
    b("trim_plate", pearl, (0, -282, 98), (568, 14, 62), 6)
    b("panel_gap", slate, (0, -281, 706), (568, 16, 10), 4.83)
    b("deck", slate, (0, -121, 709), (562, 325, 9), 4, solid=True)
    b("controls", white, (108, -250, 769), (358, 78, 114), 10, solid=True)
    b("bin", pearl, (-175, -174, 722), (190, 212, 10), 4.94, link="drawer", grams=162)
    for j, x in enumerate((-266, -170, -84)):
        b(
            f"divider_{j}",
            sea if j == 1 else pearl,
            (x, -174, 748),
            (8, 209, 61),
            3.93,
            link="drawer",
            grams=56,
        )
    b("rear_wall", pearl, (-175, -72, 746), (186, 8, 57), 3.9, link="drawer", grams=47)
    b("front", white, (-174, -282, 768), (194, 22, 106), 8, link="drawer", grams=211)
    b("recess", slate, (-175, -293, 741), (151, 6, 30), 2.95, link="drawer")
    b("lip", white, (-175, -302, 758), (167, 22, 14), 6.94, link="drawer", grams=48)
    b("brand", slate, (-175, -293, 790), (124, 6, 32), 2.93, link="drawer")
    b("dial", NICKEL, (-9, -308, 768), (81, 34, 81), 9, axis="y", link="mode", grams=142)
    b("face", slate, (-9, -325, 768), (64, 6, 64), 2.9, axis="y", link="mode")
    b("index", glow, (-9, -329, 789), (6, 4, 21), 1.93, link="mode")
    b("screen", BLACK, (117, -291, 769), (131, 7, 72), 3)
    b("bezel", slate, (229, -291, 769), (73, 8, 79), 3.94)
    b("start_key", sea, (229, -300, 769), (58, 13, 56), 6.35, link="start", grams=42)
    marks = [
        Marking("name", "brand", "CALDER", style="key"),
        Marking("status", "screen", "WASH", style="display"),
        Marking("start_tag", "start_key", "RUN", style="key"),
    ]
    for j in range(4):
        a = pi * j / 2
        b(f"detent_{j}", slate, (-9 + 49 * sin(a), -291, 768 + 49 * cos(a)), (8, 5, 8), 2, axis="y")
    joints = [
        Joint(
            "door",
            (0, 0, -1),
            1.96,
            (0.211, -0.368, 0.385),
            (-0.246, -0.319, 0.385),
            damping=0.48,
            resistance=0.93,
        ),
        Joint(
            "drum",
            (0, 1, 0),
            2 * pi,
            (0, -0.13, 0.178),
            (0, -0.020, 0.385),
            damping=0.12,
            resistance=0.74,
        ),
        Joint("drawer", (0, -1, 0), 0.164, (-0.175, -0.311, 0.758), damping=2.3, resistance=2.8),
        Joint(
            "mode",
            (0, 1, 0),
            1.5 * pi,
            (-0.009, -0.322, 0.795),
            (-0.009, -0.308, 0.768),
            damping=0.021,
            resistance=0.028,
        ),
        Joint(
            "start",
            (0, 1, 0),
            0.003,
            (0.229, -0.306, 0.769),
            spring=Spring(620, rest=-0.001),
            damping=1.2,
            resistance=0.26,
        ),
    ]
    return Asset(
        "calder_front_loader",
        d.parts,
        joints,
        sites=[
            Site("open", "pull", ("pull", "push")),
            Site("tumble", "lift_0", ("turn",)),
            Site("soap", "lip", ("slide",)),
            Site("program", "dial", ("turn",)),
            Site("press", "start_key", ("press",), (0, -1, 0)),
        ],
        markings=marks,
    )


design = Original(
    "calder_front_loader",
    build,
    family="electronics",
    environment="laundry",
    interactions=("open", "load", "turn", "wash", "pause", "press", "pull", "push", "slide"),
    materials=("steel", "rubber", "polymer"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    fine_turning=True,
    shells=shells,
    coated_parts=("lid", "panel_0", "panel_1"),
    notes="Calder front loader. Open the side door and divided soap drawer. Choose Wash, Rinse, Spin or a combined program and press Run to start or pause. Studio interlocks the drum and access panels. Independent native joints and segmented basket contacts. The tinted door is opaque. Fixed rear fittings. No laundry deformation, water or actual cleaning.",
)
