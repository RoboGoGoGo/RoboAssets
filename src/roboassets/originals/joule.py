"""Joule. Split-level electronic load with a fan above a finned resistor bank."""

from math import cos, pi, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original


def shells(asset):
    # The fan's scoop curves outward and loses pitch at its rounded tips.
    meshes = {}
    for p in asset.parts:
        if not p.name.startswith("blade_"):
            continue
        k = int(p.name[-1])
        v = []
        for s in np.linspace(0, 1, 19):
            a = k * 2 * pi / 7 - 0.48 * s * s
            r = 11 + 30 * s
            for t in np.arange(24) * pi / 12:
                w = sin(t)
                angle = a + w * (0.32 - 0.065 * s + 0.095 * sin(s * pi))
                v.append([r * cos(angle), r * sin(angle), w * (6 - 2 * s) + 1.16 * cos(t)])
        faces = []
        for i in range(18):
            for j in range(24):
                lo = 24 * i + j
                h = 24 * i + (j + 1) % 24
                faces.extend(((lo, h, lo + 24), (h, h + 24, lo + 24)))
        for i in range(1, 23):
            faces.extend(((0, i + 1, i), (432, 432 + i, 433 + i)))
        v = np.array(v) * p.size[0] / 82
        f = np.array(faces)
        x, y, z = v[f].transpose(1, 0, 2)
        n = np.cross(y - x, z - x)
        if np.sum(x * n) < 0:
            f = f[:, ::-1]
            n = -n
        normals = np.zeros_like(v)
        for ids in f.T:
            np.add.at(normals, ids, n)
        normals /= np.linalg.norm(normals, axis=1)[:, None]
        meshes[p.name] = (v, f, normals, p.finish)
    return meshes


def build():
    d = Drawing()
    b = d.block
    ochre = Finish((222, 146, 29), 0.35, 0.22)
    blue = Finish((36, 70, 90), 0.38, 0.13)
    red = Finish((180, 43, 33), 0.31)
    steel = Finish((123, 135, 147), 0.32, 0.75, "brushed")
    teal = Finish((42, 124, 135), 0.28, 0.18)
    for i, x in enumerate((-69, 69)):
        b(f"foot_{i}", RUBBER, (x, 0, 5), (26, 91, 10), 4.9, solid=True)
    b("base", blue, (0, 0, 16), (190, 116, 19), 8, solid=True)
    b("console", ochre, (-56, 0, 44), (78, 115, 57), 11, solid=True)
    b("console_inset", BLACK, (-56, 0, 72), (69, 105, 6), 2.94, solid=True)
    b("display", BLACK, (-56, 22, 75), (62, 39, 3), 1.48)
    b("legend", BLACK, (-56, 46, 75), (43, 9, 1), 0.46)
    b("indicator", red, (-56, -2, 75), (41, 3, 3), 1.4)
    b("sink", steel, (38, 0, 30), (107, 107, 12), 4, solid=True)
    for i in range(15):
        b(f"fin_{i}", steel, (-11 + 7 * i, 0, 50), (3, 104, 34), 1.44, solid=True)
    d.turn(
        "shroud",
        BLACK,
        38,
        0,
        [(43, 68), (48, 68), (49, 69), (49, 92), (48, 93), (43, 93), (43, 68)],
    )
    for i, x in enumerate((-8, 84)):
        for j, y in enumerate((-46, 46)):
            b(f"post_{i}_{j}", BLACK, (x, y, 76), (14, 14, 34), 6, solid=True)
            b(f"bolt_{i}_{j}", NICKEL, (x, y, 94), (8, 8, 4), 1.6, axis="z")
            b(f"slot_{i}_{j}", BLACK, (x, y, 95.95), (4.9, 1.2, 0.2))
            b(f"lug_{i}_{j}", BLACK, (x - 4 * (2 * i - 1), y * 0.91, 81), (20, 20, 24), 6)
    for i in range(7):
        b(f"blade_{i}", teal, (38, 0, 80), (82, 82, 15), 1, axis="z", link="fan")
    d.round_contact("fan", teal, (38, 0, 80), 41, 14, 2, 63)
    b("rotor", BLACK, (38, 0, 80), (29, 29, 21), 5, axis="z", link="fan", grams=48)
    b("mark", ochre, (38, 7, 90), (4, 9, 3), 1.4, link="fan")
    for i in range(5):
        r = 12 + 8 * i
        d.turn(
            f"ring_{i}",
            NICKEL,
            38,
            0,
            [(r, 94), (r + 1, 94), (r + 1.6, 95), (r + 1, 96), (r, 96), (r - 0.5, 95), (r, 94)],
        )
    for i, x in enumerate((28, 48)):
        b(f"bar_{i}", NICKEL, (x, 0, 94), (2.5, 94, 3), 1.2, solid=True)
    b("spindle", NICKEL, (-70, -26, 76), (10, 10, 8), 1, axis="z")
    b("pot", steel, (-70, -26, 82), (31, 31, 13), 5, axis="z", link="current", grams=25)
    b("dial", BLACK, (-70, -26, 87), (27, 27, 7), 3, axis="z", link="current", grams=12)
    b("pointer", ochre, (-70, -34, 90), (3, 9, 2), 0.96, link="current")
    b("enable", red, (-37, -26, 77), (22, 26, 11), 5, link="load", grams=8)
    for i, (x, color) in enumerate(((-74, BLACK), (-41, red))):
        b(f"jack_{i}", color, (x, -60, 40), (23, 22, 23), 4, axis="y")
        b(f"lip_{i}", BRASS, (x, -71, 40), (12, 5, 12), 1.9, axis="y")
        b(f"plug_{i}", BLACK, (x, -73, 40), (8, 3, 8), 1, axis="y")
    joints = [
        Joint(
            "fan",
            (0, 0, 1),
            2 * pi,
            (0.038, 0.007, 0.089),
            (0.038, 0, 0.08),
            damping=0.001,
            resistance=0.004,
        ),
        Joint(
            "current",
            (0, 0, -1),
            1.5 * pi,
            (-0.07, -0.034, 0.09),
            (-0.07, -0.026, 0.08),
            damping=0.002,
            resistance=0.022,
        ),
        Joint(
            "load",
            (0, 0, -1),
            0.004,
            (-0.037, -0.026, 0.082),
            spring=Spring(422, rest=-0.001),
            damping=0.66,
            resistance=0.2,
        ),
    ]
    sites = [
        Site("set", "dial", ("turn",)),
        Site("enable", "enable", ("press",)),
        Site("spin", "rotor", ("turn",)),
    ]
    return Asset(
        "joule_electronic_load",
        d.parts,
        joints,
        sites=sites,
        markings=[
            Marking("name", "legend", "JOULE", "top", style="key"),
            Marking("value", "display", "0 W", "top", style="display"),
            Marking("power", "enable", "ON", "top", (0.69, 0.54), style="key"),
        ],
    )


design = Original(
    "joule_electronic_load",
    build,
    "electronics",
    "workshop",
    ("connect", "adjust", "run", "stop", "spin", "press", "turn"),
    ("polymer", "steel", "brass", "rubber"),
    ("hinge", "slide"),
    "Joule electronic load. Select a simulated source at the terminals and dial in a current. Press On to run the load and vary the guarded fan speed. Native fan, knob and key move independently. Fins and jacks stay fixed. No real wiring, heat transfer or airflow.",
    mapped=True,
    shells=shells,
    coated_parts=("base", "console"),
)
