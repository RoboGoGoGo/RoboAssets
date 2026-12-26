"""Bracken. Hinged tabletop reflection screen with cut foam wedges."""

from math import pi

import numpy as np

from ..model import Asset, Finish, Joint, Marking, Site
from ..surfaces import loft
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    result = {}
    for p in asset.parts:
        if "_wedge_" not in p.name:
            continue
        w, d, h = p.size
        # A blunt crest on each wedge, with a long taper down to the foam backing.
        sections = tuple(
            (t * d, r * w, h - 2 * t * t * w, min(0.085, r * 0.42) * w, 0, 0)
            for t, r in ((-0.5, 1), (-0.38, 1), (0.41, 0.29), (0.49, 0.20), (0.5, 0.13))
        )
        v, f, n = loft(sections)
        rotation = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
        result[p.name] = (v @ rotation, f, n @ rotation, p.finish)
    return result


def build():
    d = Drawing()
    b = d.block
    foam = Finish((62, 71, 76), 0.93)
    maple = Finish((196, 144, 89), 0.48, 0, "oak_cross")
    rust = Finish((165, 65, 33), 0.31, 0.4)
    joints = []
    sites = []
    for j, x in enumerate((-93, 93)):
        b(f"rail_{j}", BLACK, (x, -40, 15), (31, 233, 19), 8, solid=True)
        for k, y in enumerate((-137, 57)):
            b(f"shoe_{j}_{k}", RUBBER, (x, y, 3), (26, 32, 6), 2.9, solid=True)
        b(f"brace_{j}", rust, (x, 12, 37), (24, 28, 35), 5, solid=True)
    for name, sign, count in (("fixed", 0, 10), ("left", -1, 6), ("right", 1, 6)):
        x = 233 * sign
        w = 25 * count + 13
        fixed = not sign
        b(
            name + "_back",
            maple,
            (x, 10, 190),
            (w, 13, 282),
            5,
            link=name,
            solid=fixed,
            grams=0 if fixed else 294,
        )
        b(
            name + "_pad",
            foam,
            (x, -1, 190),
            (w - 6, 11, 250),
            4,
            link=name,
            solid=fixed,
            grams=0 if fixed else 59,
        )
        for i in range(count):
            b(
                f"{name}_wedge_{i}",
                foam,
                (x + 25 * (i - (count - 1) / 2), -22, 190),
                (24, 34, 248),
                link=name,
                solid=fixed,
                grams=0 if fixed else 7,
            )
        for j, z in enumerate((56, 324)):
            b(
                f"{name}_hem_{j}",
                maple,
                (x, -6, z),
                (w, 27, 15),
                3,
                link=name,
                solid=fixed,
                grams=0 if fixed else 34,
            )
        for j in range(count // 2):
            b(
                f"{name}_slat_{j}",
                BLACK,
                (x + 50 * (j - (count / 2 - 1) / 2), 16.5, 190),
                (15, 2, 209),
                0.95,
                link=name,
            )
        if fixed:
            continue
        # Pins sit ahead of the ridges. Moving leaves stay outboard through 90 degrees.
        b(name + "_pin", NICKEL, (sign * 142, -42, 190), (4.5, 273), 1.95)
        for k, z in enumerate((59, 321)):
            b(f"{name}_stop_{k}", rust, (sign * 142, -42, z), (8, 10), 1.86)
            b(f"{name}_fixed_{k}", rust, (sign * 133, -13, z), (17, 61, 10), 3.4)
            z += 13 if not k else -13
            b(f"{name}_sleeve_{k}", BLACK, (sign * 142, -42, z), (8, 14), 2.6, link=name)
            b(f"{name}_leaf_{k}", BLACK, (sign * 153, -13, z), (21, 61, 12), 3.4, link=name)
        for j, z in enumerate((125, 255)):
            b(f"{name}_post_{j}", rust, (sign * 329, 8, z), (39, 13, 13), 5, link=name, grams=17)
        b(name + "_grip", rust, (sign * 344, 8, 190), (10, 143), 4.9, link=name, grams=76)
        b(name + "_rubber", RUBBER, (sign * 344, 8, 190), (11, 106), 4, link=name)
        joints.append(
            Joint(
                name,
                (0, 0, -sign),
                pi / 2,
                metres((sign * 344, 0, 190)),
                metres((sign * 142, -42, 190)),
                damping=0.078,
                resistance=0.12,
            )
        )
        sites.append(Site(name + "_swing", name + "_rubber", ("fold", "open")))
    b("label", BLACK, (0, -20, 56), (103, 2, 13), 0.91)
    return Asset(
        "bracken_reflection_shield",
        d.parts,
        joints,
        sites=sites,
        markings=[Marking("brand", "label", "B R A C K E N", style="key")],
    )


design = Original(
    "bracken_reflection_shield",
    build,
    family="stage_equipment",
    environment="recording_studio",
    interactions=("fold", "open"),
    materials=("wood", "steel", "foam"),
    mechanisms=("hinge",),
    mapped=True,
    coated_parts=("left_grip", "right_grip"),
    shells=shells,
    notes="Bracken reflection shield. Bring either wing forward independently by its rubber grip to surround a tabletop microphone or open both to flatten the screen. Fixed rails. Foam contacts use the full wedge envelopes. No acoustic response or compression.",
)
