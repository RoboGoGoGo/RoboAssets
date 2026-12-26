"""Marten. Rotary reference file with eight numbered tabs."""

from math import cos, pi, sin

import numpy as np

from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..surfaces import housing
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def spin(i):
    a = i * pi / 4
    return np.array([[1, 0, 0], [0, cos(a), sin(a)], [0, -sin(a), cos(a)]])


def shells(asset):
    result = {}
    for p in asset.parts:
        if not p.name.startswith("folio_"):
            continue
        mat = spin(int(p.name.split("_")[1]))
        m = housing("box", p.size, None, p.bevel)
        result[p.name] = (m.vertices @ mat, m.faces, m.vertex_normals @ mat, p.finish)
    return result


# Seven raised strokes let the tab number rotate with its tilted sheet.
NUMERALS = ("bc", "abged", "abgcd", "fgbc", "afgcd", "afgecd", "abc", "abcdefg")
STROKES = {
    "a": (0, 4),
    "b": (2.5, 2),
    "c": (2.5, -2),
    "d": (0, -4),
    "e": (-2.5, -2),
    "f": (-2.5, 2),
    "g": (0, 0),
}


def build():
    d = Drawing()
    b = d.block
    iron = Finish((59, 69, 77), 0.36, 0.68, "brushed")
    pale = Finish((233, 228, 207), 0.64)
    jade = Finish((42, 108, 104), 0.28, 0.18)
    saffron = Finish((213, 156, 51), 0.32)
    ink = Finish((103, 130, 134), 0.63)
    veneer = Finish((110, 69, 43), 0.45, 0, "oak_cross")
    for j, s in enumerate((-1, 1)):
        x = 82 * s
        b(f"tread_{j}", RUBBER, (x, 0, 3), (25, 151, 6), 2.94, solid=True)
        b(f"panel_{j}", veneer, (x, 0, 50), (17, 56, 90), 8, solid=True)
        b(f"boss_{j}", iron, (x, 0, 103), (21, 49, 49), 8, axis="x", solid=True)
        b(f"bead_{j}", jade, (x, 0, 19), (23, 166, 19), 8, solid=True)
        b(f"shaft_{j}", NICKEL, (s * 84, 0, 103), (45, 16, 16), 2.5, axis="x", link="index")
        b(f"wheel_{j}", BLACK, (s * 106, 0, 103), (19, 61, 61), 6, axis="x", link="index", grams=89)
        for k in range(20):
            a = k * pi / 10
            b(
                f"knurl_{j}_{k}",
                BLACK,
                (s * 106, 30 * cos(a), 103 + 30 * sin(a)),
                (13, 4, 4),
                1.79,
                axis="x",
                link="index",
            )
        b(f"coin_{j}", NICKEL, (s * 116, 0, 103), (4, 37, 37), 1.91, axis="x", link="index")
        b(f"tick_{j}", jade, (s * 118, 0, 112), (1, 3, 15), 0.43, link="index")
    for j, y in enumerate((-58, 58)):
        b(f"tie_{j}", iron, (0, y, 16), (164, 12, 12), 4, axis="x", solid=True)
    b("barrel", iron, (0, 0, 103), (132, 46, 46), 3, axis="x", link="index")
    d.round_contact("index", iron, (0, 0, 103), 23, 132, 0, 226)
    for i, digit in enumerate(NUMERALS):
        mat = spin(i)

        def add(label, matte, x, y, r, size, edge, i=i, mat=mat):
            center = np.array([x, y, r]) @ mat + [0, 0, 103]
            b(f"folio_{i}_{label}", matte, center, size, edge, link="index")

        tint = jade if i % 2 else saffron
        tab = -38 + 25 * (i % 4)
        add("card", pale, 0, 0, 45, (123, 2, 47), 0.93)
        add("clip", BLACK, 0, 0, 25, (128, 6, 7), 1.9)
        add("tab", tint, tab, 0, 72, (23, 2.1, 15), 1)
        for stroke in digit:
            x, z = STROKES[stroke]
            size = (4, 0.35, 1) if stroke in "adg" else (1, 0.35, 3.2)
            add(stroke, BLACK, tab + x, -1.1, 73 + z, size, 0.13)
        for j in range(4):
            add(f"rule_{j}", ink, 0, -1.05, 36 + 8 * j, (106, 0.24, 0.73), 0.1)
        add("column", ink, -18, -1.08, 47, (1, 0.22, 33), 0.1)
        for j, r in enumerate((25, 36, 49, 62)):
            center = np.array([0, 0, r]) @ mat + [0, 0, 103]
            d.parts.append(
                Part(
                    f"sheet_{i}_{j}",
                    metres(center),
                    metres((121, 3, 3)),
                    pale,
                    "index",
                    0.003,
                    visible=False,
                )
            )
    b("name", BLACK, (0, -64, 16), (88, 4, 14), 1.85)
    return Asset(
        "marten_rotary_index",
        d.parts,
        [
            Joint(
                "index",
                (1, 0, 0),
                2 * pi,
                (0.115, -0.023, 0.103),
                (0, 0, 0.103),
                damping=0.013,
                resistance=0.031,
            )
        ],
        sites=[
            Site("turn", "wheel_1", ("turn", "index"), (1, 0, 0)),
            Site("reverse", "wheel_0", ("turn",), (-1, 0, 0)),
        ],
        markings=[Marking("title", "name", "M A R T E N", style="key")],
    )


design = Original(
    "marten_rotary_index",
    build,
    family="desk_supplies",
    environment="office",
    interactions=("turn", "index"),
    materials=("steel", "wood", "paper"),
    mechanisms=("hinge",),
    mapped=True,
    shells=shells,
    notes="Marten rotary index. Roll either knurled wheel to bring one of eight numbered dividers upright. Each divider is a rigid ruled panel fixed in the drum. Native motion is continuous with strip contacts on the panels. Tabs, bearings and wheel ridges are visual details. No loose cards or writing.",
)
