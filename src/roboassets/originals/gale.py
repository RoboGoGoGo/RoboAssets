"""Gale. Four-cup anemometer with bench readout."""

from math import pi

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from ..surfaces import revolved
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    """Hollow cups. The mouth of each cup faces against its direction of travel."""
    meshes = {}
    for part in asset.parts:
        if not part.visible or not part.name.startswith("cup_"):
            continue
        index = int(part.name[-1])
        r = max(part.size) / 2
        t = np.linspace(0, pi / 2, 19)
        path = [(0, -r / 2)]
        path.extend((r * np.sin(a), r * (0.5 - np.cos(a))) for a in t[1:-1])
        path.extend(
            [(r, 0.47 * r), (0.972 * r, 0.5 * r), (0.946 * r, 0.5 * r), (0.928 * r, 0.49 * r)]
        )
        path.extend((0.925 * r * np.sin(a), r * (0.5 - 0.925 * np.cos(a))) for a in t[-2:0:-1])
        path.append((0, -0.425 * r))
        v, f, n = revolved(tuple(path), 64)
        # Local Z maps to the horizontal, leaving the radial coordinate on X.
        mat = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
        v, n = v @ mat, n @ mat
        for _ in range(index):
            v[:, :2] = v[:, [1, 0]] * [-1, 1]
            n[:, :2] = n[:, [1, 0]] * [-1, 1]
        meshes[part.name] = (v, f, n, part.finish)
    return meshes


def build():
    d = Drawing()
    b = d.block
    zinc = Finish((74, 95, 100), 0.33, 0.53, "brushed")
    red = Finish((192, 62, 22), 0.23)
    slate = Finish((39, 52, 61), 0.31)
    ivory = Finish((239, 236, 207), 0.25)
    for i, x in enumerate((-73, 73)):
        for j, y in enumerate((-60, 65)):
            b(f"pad_{i}_{j}", RUBBER, (x, y, 3), (12, 6), 1, solid=True)
    b("base", slate, (0, 0, 16), (181, 164, 20), 8, solid=True)
    b("plaque", NICKEL, (0, -81.9, 16), (91, 1, 12), 0.45)
    b("console", ivory, (0, -32, 57), (164, 88, 70), 12, solid=True)
    b("lower_seam", BLACK, (0, -32, 38), (165, 89, 3), 1.35)
    b("frame", zinc, (0, -76, 64), (144, 5, 39), 2.45)
    b("display", Finish((12, 29, 33), 0.13), (0, -79, 64), (128, 2, 31), 0.98)
    marks = [
        Marking("brand", "plaque", "GALE  /  WS", style="badge"),
        Marking("speed", "display", "OFF", style="display"),
    ]
    joints = [
        Joint(
            "rotor",
            (0, 0, 1),
            2 * pi,
            (0.102, 0.054, 0.245),
            (0, 0.04, 0.245),
            damping=0.00013,
            resistance=0.00008,
        )
    ]
    sites = [Site("spin", "cup_0", ("turn",), (1, 0, 0))]
    b("mount", NICKEL, (0, 40, 28), (27, 6), 2, solid=True)
    b("socket", slate, (0, 40, 49), (23, 40), 4, solid=True)
    b("mast", NICKEL, (0, 40, 146), (11, 166), 2, solid=True)
    b("seal", BLACK, (0, 40, 68), (17, 6), 1.25)
    for i in range(3):
        b(f"groove_{i}", RUBBER, (0, 40, 44 + 5 * i), (23.3, 2), 0.91)
    b("bearing", zinc, (0, 40, 218), (18, 25), 3, solid=True)
    b("shaft", BLACK, (0, 40, 232), (7, 6), 1, link="rotor", grams=6)
    b("hub", slate, (0, 40, 245), (21, 24), 4, link="rotor", grams=58)
    b("bead", NICKEL, (0, 40, 257), (19, 3), 1.35, link="rotor")
    b("finial", red, (0, 40, 260), (12, 6), 2.9, link="rotor", grams=9)
    for i, (dx, dy) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        x, y = 102 * dx - 14 * dy, 40 + 102 * dy + 14 * dx
        size = (56, 28, 56) if dx else (28, 56, 56)
        b(f"cup_{i}", red if i == 0 else slate, (x, y, 245), size, link="rotor", grams=13)
        axis = "x" if dx else "y"
        b(
            f"rod_{i}",
            NICKEL,
            (47 * dx - 8 * dy, 40 + 47 * dy + 8 * dx, 245),
            (62, 6, 6) if dx else (6, 62, 6),
            axis=axis,
            link="rotor",
            grams=8,
        )
        b(
            f"bush_{i}",
            BLACK,
            (71 * dx - 8 * dy, 40 + 71 * dy + 8 * dx, 245),
            (11, 12, 12) if dx else (12, 11, 12),
            1,
            axis=axis,
            link="rotor",
            grams=4,
        )
    for i, (key, label) in enumerate(
        (("power", "ON"), ("wind", "WIND"), ("hold", "HOLD"), ("units", "UNIT"))
    ):
        x = -54 + 36 * i
        b(key + "_rim", zinc, (x, -43, 92), (33, 24, 3), 1.45)
        b(key + "_cap", red if i == 0 else slate, (x, -43, 97), (29, 20, 9), 4, link=key, grams=9)
        marks.append(Marking(key + "_label", key + "_cap", label, "top", (0.8, 0.7), style="key"))
        joints.append(
            Joint(
                key,
                (0, 0, -1),
                0.004,
                metres((x, -43, 101.5)),
                damping=0.6,
                resistance=0.08,
                spring=Spring(400, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, 0, 1)))
    return Asset("gale_cup_anemometer", d.parts, joints, markings=marks, sites=sites)


design = Original(
    "gale_cup_anemometer",
    build,
    family="electronics",
    environment="workplace",
    interactions=("press", "turn", "measure", "stop"),
    materials=("steel", "polymer", "rubber"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    shells=shells,
    coated_parts=("base", "console", "socket"),
    notes="Gale cup anemometer. Power the meter, cycle the simulated wind, hold a reading or change units. The red cup marks one revolution. Fixed mast. Cup contacts use box envelopes. No aerodynamic forces or instrument calibration.",
)
