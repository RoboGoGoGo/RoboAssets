"""Fresno. Four individually adjustable flags on a bi-color studio light."""

from math import radians

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from ..surfaces import loft
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    flags = {}
    for p in asset.parts:
        if not p.name.startswith("flag_"):
            continue
        vertical = p.name in ("flag_left", "flag_right")
        w, h, t = p.size[::-1] if vertical else p.size
        sections = tuple(
            (z * h, width * w, t, 0.42 * t, 0, 0)
            for z, width in ((-0.5, 0.77), (-0.46, 0.8), (0.39, 1), (0.48, 0.96), (0.5, 0.93))
        )
        v, f, n = loft(sections)
        mat = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
        if vertical:
            mat = np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0]])
        flags[p.name] = (v @ mat, f, n @ mat, p.finish)
    return flags


def build():
    d = Drawing()
    b = d.block
    marine = Finish((32, 61, 91), 0.34, 0.56)
    satin = Finish((84, 92, 96), 0.32, 0.79, "brushed")
    yellow = Finish((235, 162, 34), 0.28)
    flag = Finish((32, 32, 35), 0.62, 0.26)
    white = Finish((207, 206, 196), 0.38)
    for i, x in enumerate((-116, 116)):
        b(f"runner_{i}", RUBBER, (x, 0, 5), (22, 172, 10), 4.9, solid=True)
    b("skid", marine, (0, 0, 18), (276, 187, 19), 8, solid=True)
    b("plinth", BLACK, (0, 0, 30), (237, 143, 12), 5, solid=True)
    b("stem", satin, (0, 25, 138), (27, 218), 7, solid=True)
    b("seat", marine, (0, 25, 87), (38, 110), 10, solid=True)
    for i, z in enumerate((113, 122)):
        b(f"groove_{i}", BLACK, (0, 25, z), (38.4, 4), 1.9)
    b("shoulder", BLACK, (0, 25, 233), (44, 35), 7, solid=True)
    b("housing", marine, (0, 0, 353), (309, 95, 219), 20, solid=True)
    b("back", satin, (0, 51, 354), (262, 19, 173), 9, solid=True)
    for i in range(20):
        b(f"fin_{i}", BLACK, (-114 + 12 * i, 66, 354), (5, 18, 151), 2.4)
    b("seal", BLACK, (0, -47, 353), (293, 13, 201), 6)
    b("panel", white, (0, -54, 353), (268, 5, 173), 2.45)
    # Four independent flags with captive hinge pins.
    joints = []
    sites = []
    for key, dx, dz in (("left", -1, 0), ("right", 1, 0), ("top", 0, 1), ("bottom", 0, -1)):
        x = dx * 145
        z = 353 + dz * 99
        axis = (0, 0, dx) if dx else (-dz, 0, 0)
        span = 172 if dx else 273
        for i, s in enumerate((-1, 1)):
            u = x + (span / 2 + 3) * s * abs(dz)
            v = z + (span / 2 + 3) * s * abs(dx)
            b(f"{key}_hinge_{i}", satin, (u, -49, v), (14, 27, 14), 5)
        b(
            key + "_pin",
            NICKEL,
            (x, -60, z),
            (8, 8, span + 18) if dx else (span + 18, 8, 8),
            2,
            axis="z" if dx else "x",
        )
        b(
            "flag_" + key,
            flag,
            (x, -104, z),
            (4, 86, span) if dx else (span, 86, 4),
            link=key,
            grams=109 if dx else 173,
        )
        b(
            key + "_spine",
            BLACK,
            (x, -70, z),
            (8, 26, 131) if dx else (211, 26, 8),
            3.8,
            link=key,
            grams=47,
        )
        b(
            key + "_tab",
            marine,
            (x, -147, z),
            (10, 14, 58) if dx else (58, 14, 10),
            4.9,
            link=key,
            grams=14,
        )
        b(key + "_mark", yellow, (x, -154, z), (4, 1, 26) if dx else (26, 1, 4), 0.49, link=key)
        joints.append(
            Joint(
                key,
                axis,
                radians(86),
                metres((x, -147, z)),
                metres((x, -60, z)),
                damping=0.12,
                resistance=0.18,
            )
        )
        sites.append(Site(key + "_spread", key + "_tab", ("open", "close"), (0, -1, 0)))
    b("console", marine, (0, -51, 63), (239, 65, 64), 14, solid=True)
    b("insert", BLACK, (0, -83, 63), (215, 6, 44), 2.8)
    b("display", Finish((28, 40, 46), 0.17), (-52, -87, 63), (94, 4, 29), 1.9)
    marks = [Marking("status", "display", "OFF", style="display")]
    for key, x, mat, label in (
        ("power", 19, yellow, "ON"),
        ("level", 52, white, "LVL"),
        ("tone", 85, white, "K"),
    ):
        b(key + "_cap", mat, (x, -90, 63), (25, 13, 25), 3.7, axis="y", link=key, grams=11)
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.005,
                metres((x, -96, 63)),
                damping=0.6,
                resistance=0.06,
                spring=Spring(430, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
        marks.append(
            Marking(key + "_label", key + "_cap", label, "front", (0.71, 0.45), style="key")
        )
    return Asset("fresno_panel_light", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "fresno_panel_light",
    build,
    family="electronics",
    environment="workplace",
    interactions=("press", "open", "close", "adjust"),
    materials=("steel", "polymer", "rubber"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    coated_parts=("console", "skid", "housing", "seat"),
    shells=shells,
    notes="Fresno panel light. Spread the four flags individually. Power toggles the diffuser. Level cycles brightness and Tone switches warm and cool. Studio simulates a lit panel. No projected illumination, radiometry or beam simulation. Fixed stand and head.",
)
