"""Badger. Recessed sole brush with a toe switch and a captive debris pan."""

from math import pi

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original


def shells(asset):
    """Staggered helical rows of bundled fibres around the spindle."""
    p = next(p for p in asset.parts if p.name == "tufts")
    length, diameter, _ = p.size
    r = diameter / 2
    i, j, strand = np.indices((19, 36, 3)).reshape((3, -1))
    twist = strand * 2 * pi / 3 + np.sin(12 * i + 5 * j)
    theta = (j + i / 4) * pi / 18
    radial = np.column_stack((np.zeros_like(i), np.cos(theta), np.sin(theta)))
    tangent = np.column_stack((np.zeros_like(i), np.sin(theta), -np.cos(theta)))
    x = ((i - 9) / 20 * length)[:, None] * np.array([1, 0, 0])
    a = 2 * pi * np.arange(5) / 5
    rim = tangent[:, None, :] * np.sin(a)[None, :, None] + np.cos(a)[None, :, None] * np.array(
        [1, 0, 0]
    )
    tip = r * (0.949 + 0.045 * np.cos(8 * theta + i + twist))[:, None]
    verts = []
    normals = []
    for height, radius in ((0.42 * r, 0.021 * r), (tip, 0.028 * r)):
        splay = np.cos(twist[:, None]) * tangent + np.sin(twist[:, None]) * np.array([1, 0, 0])
        pts = (x + height * (radial + 0.044 * splay))[:, None, :] + rim * radius
        verts.append(pts)
        normals.append(rim)
    verts.extend(verts[:])
    normals.extend([np.broadcast_to(n[:, None, :], rim.shape) for n in (-radial, radial)])
    f = []
    for k in range(5):
        q = (k + 1) % 5
        f.extend([(k, q, k + 5), (k + 5, q, q + 5)])
    for k in range(1, 4):
        f.extend([(10, k + 11, k + 10), (15, k + 15, k + 16)])
    faces = np.array(f)[None, :, :] + 20 * np.arange(len(i))[:, None, None]
    v, n = [np.concatenate(parts, axis=1).reshape(-1, 3) for parts in (verts, normals)]
    # Trim the brush to its specified radius and park the longest fibre upright.
    radii = np.linalg.norm(v[:, 1:], axis=1)
    y, z = v[radii.argmax(), 1:] / radii.max()
    park = np.array([[z, y], [-y, z]])
    v[:, 1:] = v[:, 1:] @ park * (r / radii.max())
    n[:, 1:] = n[:, 1:] @ park
    return {"tufts": (v, faces.reshape(-1, 3), n, p.finish)}


def build():
    d = Drawing()
    b = d.block
    shale = Finish((54, 60, 60), 0.4, 0.28)
    enamel = Finish((108, 72, 44), 0.29, 0.23)
    tawny = Finish((143, 94, 48), 0.79)
    orange = Finish((231, 137, 34), 0.28)
    b("mat", RUBBER, (0, 0, 5), (382, 281, 10), 4.6, solid=True)
    b("bed", shale, (0, 0, 17), (398, 293, 16), 5, solid=True)
    b("case", enamel, (147, 0, 75), (99, 271, 103), 14, solid=True)
    b("bearing", shale, (-147, 0, 75), (99, 271, 103), 13, solid=True)
    b("pad", RUBBER, (-147, 0, 127), (88, 244, 9), 4.4, solid=True)
    for i in range(10):
        b(f"rib_{i}", BLACK, (-147, -104 + i * 23, 132), (71, 9, 3), 1.45)
    for i in range(12):
        b(f"vent_{i}", BLACK, (196.7, -66 + 12 * i, 75), (1, 6, 52), 0.49)
    for i, sign in enumerate((-1, 1)):
        y = sign * 106
        b(f"bridge_{i}", enamel, (0, y, 97), (198, 68, 36), 6, solid=True)
        b(f"sole_{i}", RUBBER, (0, y, 121), (192, 58, 14), 5, solid=True)
        for k in range(13):
            b(f"land_{i}_{k}", BLACK, (-84 + 14 * k, y, 129), (7, 41, 4), 1.8)
    b("motor", BLACK, (0, 0, 114), (205, 57, 57), 5, axis="x", link="brush")
    b("tufts", tawny, (0, 0, 114), (166, 124, 124), link="brush")
    d.round_contact("brush", tawny, (0, 0, 114), 60, 162, 0, 402)
    for i, x in enumerate((-87, 87)):
        b(f"ring_{i}", NICKEL, (x, 0, 114), (9, 68, 68), 2.8, axis="x", link="brush", grams=31)
        b(f"mark_{i}", orange, (x, 0, 148), (8, 14, 2), 0.9, link="brush")
    b("fascia", shale, (0, -129, 73), (191, 16, 11), 3, solid=True)
    b("pan", NICKEL, (0, 0, 29), (185, 260, 6), 2, link="tray", grams=181)
    for i, sign in enumerate((-1, 1)):
        b(f"rim_{i}", shale, (90 * sign, 0, 39), (5, 260, 18), 2, link="tray", grams=30)
        b(f"end_{i}", shale, (0, 128 * sign, 39), (180, 5, 18), 2, link="tray", grams=22)
    b("front", enamel, (0, -135, 46), (190, 11, 41), 5, link="tray", grams=102)
    b("pull", NICKEL, (0, -151, 49), (92, 15, 15), 4, axis="x", link="tray", grams=46)
    for i, x in enumerate((-34, 34)):
        b(f"spacer_{i}", BLACK, (x, -145, 49), (12, 15, 12), 2, axis="y", link="tray")
    b("well", BLACK, (147, -64, 127), (73, 98, 7), 3.4)
    b("pedal", orange, (147, -64, 140), (67, 89, 17), 8, link="switch", grams=95)
    for i in range(5):
        b(f"tread_{i}", RUBBER, (147, -90 + 13 * i, 148.5), (53, 6, 2), 0.98, link="switch")
    b("plate", shale, (147, -135, 80), (76, 4, 26), 1.95)
    b("active", orange, (147, 14, 127), (45, 10, 4), 1.9)
    return Asset(
        "badger_boot_cleaner",
        d.parts,
        (
            Joint("tray", (0, -1, 0), 0.21, (0, -0.151, 0.049), damping=2.2, resistance=1.3),
            Joint(
                "brush",
                (1, 0, 0),
                pi * 2,
                (0, 0, 0.173),
                (0, 0, 0.114),
                damping=0.01,
                resistance=0.03,
            ),
            Joint(
                "switch",
                (0, 0, -1),
                0.005,
                (0.147, -0.064, 0.1485),
                damping=2.5,
                resistance=0.23,
                spring=Spring(1050, rest=-0.0016),
            ),
        ),
        markings=(Marking("brand", "plate", "BADGER", style="badge"),),
        sites=(
            Site("empty", "pull", ("pull", "push"), (0, -1, 0)),
            Site("toggle", "pedal", ("press",), (0, 0, 1)),
        ),
    )


design = Original(
    "badger_boot_cleaner",
    build,
    family="electronics",
    environment="workplace",
    interactions=("pull", "push", "press", "stop", "turn"),
    materials=("rubber", "steel", "polymer"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    shells=shells,
    coated_parts=("bed", "case", "bearing", "front"),
    notes="Badger boot cleaner. Tap the foot switch to start or stop a 30 second cycle. Pull the catch tray to empty it. Opening stops the brush. Studio simulates rotation. Native contacts use a rigid roller. No bristle flex or dirt transfer.",
)
