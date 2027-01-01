"""Sloe. Digital fruit refractometer with a flip shade and a stainless sample well."""

from math import pi

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..surfaces import revolved
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    meshes = {}
    # Form a wide sensor head and narrow palm grip on each offset ring.
    for p in asset.parts:
        if p.name not in ("case", "belt", "face"):
            continue
        profile = (
            (0, -1),
            (0.82, -1),
            (0.914, -0.94),
            (0.97, -0.72),
            (1, -0.25),
            (1, 0.18),
            (0.985, 0.65),
            (0.94, 0.92),
            (0.87, 1),
            (0, 1),
        )
        v, f, n = revolved(profile, 128)
        xy = v[:-2, :2]
        x, y = (xy / np.linalg.norm(xy, axis=1)[:, None]).T
        g = np.sqrt(1 + y * y) * (0.91 + 0.17 * y)
        dg = y * (0.91 + 0.17 * y) / np.sqrt(1 + y * y) + 0.17 * np.sqrt(1 + y * y)
        # Surface normal from the inverse transpose of x' = x*g(y/r).
        points = v.copy()
        points[:-2, 0] *= g
        normals = n.copy()
        normals[:-2, 0] /= g - x * x * y * dg
        normals[:-2, 1] -= normals[:-2, 0] * x**3 * dg
        scale = np.array(p.size) / np.ptp(points, axis=0)
        normals /= scale
        normals /= np.linalg.norm(normals, axis=1)[:, None]
        meshes[p.name] = (points * scale, f, normals, p.finish)
    return meshes


def build():
    d = Drawing()
    b = d.block
    plum = Finish((76, 53, 86), 0.35, 0.14)
    oyster = Finish((224, 221, 210), 0.36)
    wine = Finish((160, 49, 78), 0.26)
    lens = Finish((34, 103, 124), 0.11, 0.24)
    for i, y in enumerate((-56, 54)):
        b(f"pad_{i}", RUBBER, (0, y, 3), (42, 18, 6), 2.8, solid=True)
    b("case", plum, (0, 0, 15), (86, 173, 22), 9)
    b("belt", RUBBER, (0, 0, 24), (87, 174, 4), 1.9)
    b("face", oyster, (0, 0, 30), (86, 173, 11), 5)
    for i, (y, x, h) in enumerate(
        [(-65, 48, 24), (-34, 61, 38), (0, 70, 30), (37, 78, 44), (68, 54, 18)]
    ):
        d.parts.append(
            Part(f"contact_{i}", metres((0, y, 20)), metres((x, h, 30)), plum, visible=False)
        )
    d.turn("cup", plum, 0, 40, [(0, 34), (30, 34), (31, 36), (30, 39), (26, 42), (0, 42)])
    d.turn(
        "well",
        NICKEL,
        0,
        40,
        [(0, 41), (27, 41), (27, 43), (25, 45), (22, 45), (13, 42.5), (0, 42.5)],
    )
    b("prism", lens, (0, 40, 42.8), (23, 23, 1.4), 0.6, axis="z", solid=True)
    b("shutter", plum, (0, 40, 50), (58, 58, 8), 3.95, axis="z", link="shade")
    d.round_contact("shade", plum, (0, 40, 50), 29, 8, 2, 21)
    b("seal", BLACK, (0, 40, 46.45), (46, 46, 1.9), 0.89, axis="z", link="shade")
    b("thumb", wine, (0, 13, 51), (24, 13, 7), 3.3, link="shade", grams=3)
    for i in range(3):
        b(f"rib_{i}", wine, (0, 10 + i * 3, 54.4), (18, 1.6, 1.9), 0.75, link="shade")
    b("plate", plum, (0, 40, 54), (34, 12, 1), 0.42, link="shade")
    b("tongue", plum, (0, 69, 50), (21, 15, 7), 3, link="shade", grams=2)
    b("knuckle", plum, (0, 74, 50), (22, 11, 11), 2, axis="x", link="shade")
    for i, x in enumerate((-19.5, 19.5)):
        b(f"hinge_{i}", oyster, (x, 74, 43), (8, 13, 26), 3.8, solid=True)
    b("pin", NICKEL, (0, 74, 50), (49, 6, 6), 1.9, axis="x")
    b("bezel", plum, (0, -17, 36), (62, 35, 5), 2.4)
    b("screen", BLACK, (0, -17, 38.5), (54, 24, 2), 0.93)
    b("scale", oyster, (0, -66, 35.4), (40, 9, 1), 0.45)
    marks = [
        Marking("brand", "plate", "SLOE", "top", (0.89, 0.83), style="key"),
        Marking("units", "scale", "BRIX %", "top", (0.89, 0.9), style="badge"),
        Marking("read", "screen", "0.0", "top", style="display"),
    ]
    joints = [
        Joint(
            "shade",
            (-1, 0, 0),
            0.59 * pi,
            (0, 0.011, 0.053),
            (0, 0.074, 0.05),
            resistance=0.021,
            damping=0.004,
        )
    ]
    sites = [Site("open", "thumb", ("open", "close")), Site("sample", "prism", ("load",))]
    for key, title, x, tint in (("tare", "ZERO", -14, plum), ("start", "READ", 14, wine)):
        b(key + "_ring", BLACK, (x, -49, 35.9), (23, 23, 3), 1.45, axis="z")
        b(key + "_key", tint, (x, -49, 38.4), (20, 20, 5), 2, axis="z", link=key, grams=4)
        marks.append(Marking(key + "_title", key + "_key", title, "top", (0.8, 0.42), style="key"))
        joints.append(
            Joint(
                key,
                (0, 0, -1),
                0.002,
                metres((x, -49, 40.9)),
                spring=Spring(413, rest=-0.0004),
                damping=0.37,
                resistance=0.09,
            )
        )
        sites.append(Site(key, key + "_key", ("press",), (0, 0, 1)))
    return Asset("sloe_fruit_refractometer", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "sloe_fruit_refractometer",
    build,
    "electronics",
    "kitchen",
    ("open", "load", "close", "zero", "measure", "press"),
    ("polymer", "steel", "glass"),
    ("hinge", "slide"),
    "Sloe fruit refractometer. Raise the shade, choose a simulated sample, close, calibrate with water and measure in Studio. The fixed case has segmented contacts. No liquid, optical path simulation or real sensor input.",
    mapped=True,
    coated_parts=("case", "face", "shutter"),
    shells=shells,
)
