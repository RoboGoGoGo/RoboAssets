"""Sencha. Single cup steeper with a motorized open-wire basket."""

from math import cos, pi, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..surfaces import revolved
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    p = next(p for p in asset.parts if p.name == "mesh")
    r, h = p.size
    fibre = r * 0.027
    vs, fs, ns = [], [], []
    offset = 0

    def add(mesh, xy=(0, 0)):
        nonlocal offset
        v, f, n = mesh
        vs.append(v + (*xy, 0))
        fs.append(f + offset)
        ns.append(n)
        offset += len(v)

    reed = revolved(((0, -h / 2), (fibre, -h / 2), (fibre, h / 2), (0, h / 2)), 8)
    for i in range(52):
        t = i * pi / 26
        add(reed, ((r - fibre) * cos(t), (r - fibre) * sin(t)))
    for z in np.linspace(-h * 0.47, h * 0.47, 16):
        loop = [
            (r - 2.3 * fibre + fibre * cos(t * pi / 4), z + fibre * sin(t * pi / 4))
            for t in range(8)
        ]
        add(revolved(tuple(loop + [loop[0]]), 64))
    return {"mesh": (np.vstack(vs), np.vstack(fs), np.vstack(ns), p.finish)}


def build():
    d = Drawing()
    b = d.block
    cream = Finish((232, 221, 190), 0.22)
    moss = Finish((84, 112, 84), 0.28, 0.26)
    jade = Finish((61, 122, 114), 0.2)
    ash = Finish((172, 115, 67), 0.39, 0, "oak")
    tea = Finish((181, 87, 42), 0.3)
    for i, x in enumerate((-78, 78)):
        b(f"foot_{i}", RUBBER, (x, 0, 4), (20, 128, 8), 3.8, solid=True)
    b("base", moss, (0, 0, 26), (207, 161, 37), 16, solid=True)
    b("band", BRASS, (0, 0, 42), (197, 152, 6), 2.9)
    b("sill", cream, (0, 0, 46), (193, 148, 7), 3.3, solid=True)
    for i, x in enumerate((-78, 14)):
        b(f"rail_{i}", NICKEL, (x, 0, 51), (8, 143, 4), 1.9, solid=True)
        b(f"shoe_{i}", BLACK, (x, 0, 54.5), (14, 127, 3), 1.4, link="cup", grams=11)
    b("tray", ash, (-32, 0, 59), (123, 139, 9), 4, link="cup", grams=141)
    b("saucer", moss, (-32, 0, 64), (57, 5), 2, link="cup", grams=61)
    path = [
        (0, 66),
        (35, 66),
        (37, 68),
        (37, 72),
        (42, 75),
        (45, 81),
        (47, 99),
        (48, 142),
        (47, 144),
        (45, 144),
        (44, 142),
        (43, 102),
        (42, 88),
        (39, 81),
        (32, 77),
        (0, 77),
    ]
    d.parts.append(
        Part.revolved("cup_body", [metres(pair) for pair in path], cream, "cup", xy=(-0.032, 0))
    )
    for i, (dx, dy) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        d.parts.append(
            Part(
                f"cup_contact_{i}",
                metres((-32 + 43 * dx, 43 * dy, 108)),
                metres((7, 32, 70) if dx else (32, 7, 70)),
                cream,
                "cup",
                0.045,
                visible=False,
            )
        )
    d.parts.append(
        Part(
            "cup_floor",
            (-0.032, 0, 0.072),
            (0.055, 0.055, 0.01),
            cream,
            "cup",
            0.051,
            visible=False,
        )
    )
    for i, z in enumerate((89, 130)):
        b(f"lug_{i}", jade, (-32, -60, z), (14, 33 if i == 0 else 30, 12), 5, link="cup", grams=14)
    b("handle", jade, (-32, -75, 110), (15, 15, 52), 7, link="cup", grams=25)
    b("tower", moss, (63, 9, 143), (54, 69, 191), 19, solid=True)
    b("cap", ash, (63, 9, 239), (53, 66, 12), 5)
    b("recess", BLACK, (37, 0, 180), (5, 25, 114), 2.3)
    b("guide", NICKEL, (34, 0, 180), (3, 13, 104), 1.4)
    b("arm", jade, (11, 0, 218), (46, 15, 17), 7, link="basket", grams=82)
    b("post", BRASS, (32, 0, 218), (9, 20, 25), 4, link="basket")
    b("mesh", NICKEL, (-32, 0, 197), (24, 46), link="basket", grams=24)
    b("bottom", NICKEL, (-32, 0, 174), (24, 4), 1.95, link="basket", grams=17)
    path = [(26, 216), (27, 217), (27, 222), (25, 224), (22, 224), (21, 222), (21, 216), (26, 216)]
    d.parts.append(
        Part.revolved("ring", [metres(p) for p in path], BRASS, "basket", xy=(-0.032, 0))
    )
    b("grip", ash, (-32, -28, 220), (20, 10, 12), 4, link="basket", grams=6)
    b("display", BLACK, (64, -27, 170), (41, 5, 23), 2.4)
    labels = [Marking("clock", "display", "2:00", style="display")]
    joints = [
        Joint("basket", (0, 0, -1), 0.064, (-0.032, -0.028, 0.22), damping=3.6, resistance=2.1),
        Joint("cup", (0, -1, 0), 0.092, (-0.032, -0.075, 0.11), damping=3.1, resistance=1.5),
    ]
    sites = [
        Site("brew", "grip", ("lower", "raise")),
        Site("serve", "handle", ("pull", "push"), (0, -1, 0)),
    ]
    for key, z, mat, label in (("time", 131, cream, "MIN"), ("steep", 91, tea, "GO")):
        b(key + "_rim", BRASS, (63, -26, z), (33, 7, 33), 3.4, axis="y")
        b(key + "_cap", mat, (63, -32, z), (26, 12, 26), 4, axis="y", link=key, grams=8)
        labels.append(
            Marking(key + "_icon", key + "_cap", label, "front", (0.78, 0.5), style="key")
        )
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.004,
                metres((63, -38, z)),
                damping=0.5,
                resistance=0.061,
                spring=Spring(450, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
    return Asset("sencha_tea_steeper", d.parts, joints, sites=sites, markings=labels)


design = Original(
    "sencha_tea_steeper",
    build,
    family="countertop_appliances",
    environment="kitchen",
    interactions=("press", "raise", "lower", "time", "pull", "push", "stop"),
    materials=("ceramic", "steel", "wood"),
    mechanisms=("slide",),
    mapped=True,
    shells=shells,
    fine_turning=True,
    coated_parts=("base", "tower", "arm"),
    notes="Sencha tea steeper. Return the sliding cup, select minutes and start. The basket descends, waits and rises in Studio. Stop raises it early. Native slides are independent. Cup stays on its tray. Basket contacts approximate a cylinder. No liquid, heating or extraction is simulated.",
)
