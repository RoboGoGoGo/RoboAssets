"""Violet. Fabric shaver resting foil-up for cutter and cup inspection."""

from math import cos, pi, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..surfaces import housing
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    meshes = {}
    for p in asset.parts:
        if p.name.startswith("knife_"):
            a = int(p.name[-1]) * 2 * pi / 3
            mat = np.array([[cos(a), sin(a), 0], [-sin(a), cos(a), 0], [0, 0, 1]])
            m = housing("box", p.size, None, p.bevel)
            meshes[p.name] = (m.vertices @ mat, m.faces, m.vertex_normals @ mat, p.finish)
    foil = next(v for v in asset.parts if v.name == "foil")
    vertices, faces, normals = [], [], []
    # A polar grid of open bores. Each sector has two skins and a bore wall.
    for ring, count in enumerate((8, 14, 20, 26, 32, 38)):
        r = 6.5 + 5 * ring
        for j in range(count):
            a = 2 * pi * j / count
            lo, hi = a - pi / count, a + pi / count
            ts = np.linspace(lo, hi, 9)
            arc = np.column_stack((np.cos(ts), np.sin(ts)))
            outer, inner = arc * (r + 2.5), arc[::-1] * (r - 2.5)
            edge = np.vstack(
                (
                    outer,
                    np.linspace(outer[-1], inner[0], 9)[1:-1],
                    inner,
                    np.linspace(inner[-1], outer[0], 9)[1:-1],
                )
            )
            center = r * np.array([cos(a), sin(a)])
            ray = edge - center
            ray /= np.linalg.norm(ray, axis=1, keepdims=True)
            bore = center + 1.77 * ray

            def xyz(points, z):
                return np.column_stack((points, np.full(len(points), z)))

            for s in (-1, 1):
                first = len(vertices)
                vertices.extend(xyz(edge, 0.48 * s))
                vertices.extend(xyz(bore, 0.48 * s))
                normals.extend([(0, 0, s)] * 64)
                for k in range(32):
                    x, y = first + k, first + (k + 1) % 32
                    for tri in ((x, y, x + 32), (x + 32, y, y + 32)):
                        faces.append(tri if s > 0 else tri[::-1])
            start = len(vertices)
            for z in (-0.48, 0.48):
                vertices.extend(xyz(bore, z))
                normals.extend(xyz(-ray, 0))
            for k in range(32):
                x, y = start + k, start + (k + 1) % 32
                faces.extend(((x, x + 32, y), (y, x + 32, y + 32)))
    meshes["foil"] = (
        np.array(vertices) * foil.size[0] / 34,
        np.array(faces),
        np.array(normals),
        foil.finish,
    )
    return meshes


def build():
    d = Drawing()
    b = d.block
    plum = Finish((83, 58, 102), 0.32, 0.1)
    pale = Finish((222, 214, 219), 0.29)
    coral = Finish((209, 102, 94), 0.31, 0.17)
    violet = Finish((151, 130, 167), 0.29)
    b("heel", RUBBER, (-43, 0, 3), (34, 6), 2.94, solid=True)
    b("body", plum, (-43, 0, 32), (42, 54), 10, solid=True)
    b("bridge", plum, (36, 0, 11), (120, 66, 12), 5.81, solid=True)
    b("base", RUBBER, (73, 0, 3), (23, 6), 2.83, solid=True)
    b("cell", plum, (73, 0, 33), (28, 56), 9, solid=True)
    b("grip", pale, (36, 0, 59), (124, 54, 20), 9.45, solid=True)
    b("end", pale, (76, 0, 59), (27, 20), 9.31, solid=True)
    b("guide", plum, (22, 28, 33), (47, 10, 33), 4, solid=True)
    b("pan", violet, (22, -5, 20), (43, 53, 4), 1.93, link="cup", grams=14)
    b("rear", violet, (22, 19, 33), (43, 5, 28), 2.4, link="cup", grams=6)
    for j, x in enumerate((2.5, 41.5)):
        b(f"side_{j}", violet, (x, -6, 33), (4, 52, 28), 1.94, link="cup", grams=6)
    b("front", violet, (22, -32, 33), (44, 8, 30), 3.92, link="cup", grams=15)
    b("tab", coral, (22, -37, 37), (32, 9, 9), 4.35, link="cup", grams=6)
    b("bezel", plum, (61, 0, 69), (15, 4.8), 1.47)
    b("power_key", coral, (61, 0, 74.3), (12, 6), 2.81, link="power", grams=9)
    b("pilot", coral, (34, 0, 69), (6, 14, 3), 1.45)
    b("badge", plum, (21, -27, 59), (38, 3, 12), 1.48)
    for k in range(5):
        b(f"groove_{k}", violet, (79 + 3 * k, 0, 69), (1.4, 21, 0.88), 0.42)
    d.turn(
        "ring",
        pale,
        -43,
        0,
        [
            (35, 52),
            (42, 54),
            (43, 58),
            (43, 70),
            (42, 74),
            (38, 78),
            (35, 78),
            (34, 75),
            (34, 52),
            (35, 52),
        ],
    )
    d.turn(
        "lip",
        NICKEL,
        -43,
        0,
        [(38, 76), (39, 78), (38, 81), (36, 82), (33.5, 82), (33.5, 76), (38, 76)],
    )
    b("well", BLACK, (-43, 0, 60), (34, 3), 1.41, solid=True)
    b("motor", plum, (-43, 0, 68), (7, 12), 2, link="cutter", grams=11)
    for k in range(3):
        a = k * 2 * pi / 3
        b(
            f"knife_{k}",
            coral if k == 0 else NICKEL,
            (-43 + 17 * cos(a), 17 * sin(a), 74),
            (29, 7, 4),
            1.91,
            link="cutter",
        )
        for j in range(4):
            r = 8 + 6 * j
            d.parts.append(
                Part(
                    f"arm_{k}_{j}",
                    metres((-43 + r * cos(a), r * sin(a), 74)),
                    (0.0055, 0.0055, 0.003),
                    NICKEL,
                    "cutter",
                    0.0018,
                    visible=False,
                )
            )
    b("foil", NICKEL, (-43, 0, 80), (34, 0.96))
    b("dot", NICKEL, (-43, 0, 79.9), (4.2, 1.35), 0.65)
    d.parts.append(
        Part("screen_contact", (-0.043, 0, 0.080), (0.033, 0.001), NICKEL, visible=False)
    )
    return Asset(
        "violet_fabric_shaver",
        d.parts,
        [
            Joint("cup", (0, -1, 0), 0.041, (0.022, -0.04, 0.037), damping=1.9, resistance=0.9),
            Joint(
                "cutter",
                (0, 0, 1),
                2 * pi,
                (-0.017, 0, 0.074),
                (-0.043, 0, 0.074),
                damping=0.001,
                resistance=0.004,
            ),
            Joint(
                "power",
                (0, 0, -1),
                0.0018,
                (0.061, 0, 0.076),
                spring=Spring(420, rest=-0.001),
                damping=0.49,
                resistance=0.12,
            ),
        ],
        sites=[
            Site("empty", "tab", ("pull", "push")),
            Site("rotate", "motor", ("turn",)),
            Site("start", "power_key", ("press",)),
        ],
        markings=[Marking("name", "badge", "VIOLET", style="key")],
    )


design = Original(
    "violet_fabric_shaver",
    build,
    family="electronics",
    environment="home",
    interactions=("press", "spin", "empty", "pull", "push", "turn"),
    materials=("steel", "polymer", "rubber"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    shells=shells,
    fine_turning=True,
    coated_parts=("cell", "body", "grip"),
    notes="Violet fabric shaver. Toggle the motor to turn the three vanes under the perforated foil. Slide the lint cup out to stop. The unit rests on its back with a stationary body and captive bin. Native joints move independently. Solid guard contact. No fabric cutting, fibers or battery model.",
)
