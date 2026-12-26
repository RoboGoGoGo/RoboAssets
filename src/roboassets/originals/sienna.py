"""Sienna pigment fan. Six lanes of painted drawdowns on a single shoulder bolt."""

from math import radians

from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    board = Finish((228, 218, 198), 0.61)
    ink = Finish((48, 48, 44), 0.42)
    b("heel", RUBBER, (0, 0, 2.5), (33, 5), 2.25, solid=True)
    b("foot", RUBBER, (183, 0, 2.5), (33, 49, 5), 2.35, solid=True)
    b("spine", ink, (102, 0, 7.5), (215, 62, 5), 2.33, solid=True)
    b("boss", ink, (0, 0, 7.5), (34, 5), 2.34, solid=True)
    b("axle", BRASS, (0, 0, 25), (11, 31), 0.8)
    b("washer", NICKEL, (0, 0, 37), (17, 2.2), 0.81)
    b("button", BRASS, (0, 0, 40.5), (14, 5), 2.4, solid=True)
    b("groove", BLACK, (0, 0, 43), (15, 2, 0.6), 0.26)
    swatches = (
        ("umber", 0, [(228, 205, 174), (189, 149, 101), (138, 96, 61), (91, 55, 32)]),
        ("indigo", 48, [(180, 177, 218), (117, 119, 183), (66, 69, 143), (41, 38, 81)]),
        ("azure", 96, [(159, 210, 225), (79, 164, 199), (19, 108, 154), (21, 62, 94)]),
        ("pine", 144, [(194, 211, 153), (121, 168, 103), (59, 126, 72), (26, 73, 46)]),
        ("ochre", 192, [(250, 225, 166), (244, 190, 83), (207, 133, 35), (156, 91, 16)]),
        ("madder", 240, [(241, 190, 175), (222, 123, 104), (180, 58, 41), (118, 28, 28)]),
    )
    joints = []
    marks = []
    sites = []
    for row, (name, limit, paints) in enumerate(swatches):
        z = 12 + 4.25 * row
        link = name if row else "fixed"
        b(
            name + "_card",
            board,
            (102, 0, z),
            (212, 59, 3),
            1.42,
            link=link,
            grams=0 if not row else 32,
            solid=not row,
        )
        b(name + "_heel", board, (0, 0, z), (29.5, 3), 1.4, link=link, grams=0 if not row else 4)
        b(name + "_shim", NICKEL, (0, 0, z + 2.125), (13, 1.25), 0.44, link=link)
        b(name + "_stamp", ink, (57, 0, z + 1.55), (46, 15, 0.4), 0.19, link=link)
        marks.append(
            Marking(
                name + "_title", name + "_stamp", name.upper(), "top", (0.92, 0.84), style="badge"
            )
        )
        for i, rgb in enumerate(paints):
            x = 102 + 30 * i
            b(
                f"{name}_chip_{i}",
                Finish(rgb, 0.47),
                (x, 4, z + 1.63),
                (29, 44, 0.56),
                0.26,
                link=link,
            )
            b(f"{name}_plate_{i}", board, (x, -23, z + 1.55), (23, 8, 0.42), 0.2, link=link)
            marks.append(
                Marking(
                    f"{name}_code_{i}",
                    f"{name}_plate_{i}",
                    f"{name[0].upper()}-{i + 1}",
                    "top",
                    (0.86, 0.89),
                    style="key",
                )
            )
        if row:
            x = 4 + 35 * row
            tab = name + "_tab"
            b(tab, Finish(paints[2], 0.29), (x, -36, z), (31, 19, 3.3), 1.55, link=link, grams=6)
            b(name + "_rib", ink, (x, -41, z + 1.67), (22, 2, 0.9), 0.42, link=link)
            joints.append(
                Joint(
                    name,
                    (0, 0, 1),
                    radians(limit),
                    metres((x, -44, z)),
                    metres((0, 0, z)),
                    damping=0.009,
                    resistance=0.027,
                )
            )
            sites.append(Site(name + "_select", tab, ("turn", "sort"), (0, -1, 0)))
    return Asset("sienna_pigment_fan", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "sienna_pigment_fan",
    build,
    family="artists_tools",
    environment="art_studio",
    interactions=("turn", "compare", "sort"),
    materials=("polymer", "brass", "steel"),
    mechanisms=("hinge",),
    mapped=True,
    fine_turning=True,
    coated_parts=("boss", "spine"),
    notes="Sienna pigment fan. Open each indexed tab or fan all leaves for comparison. Umber is fixed. Drawdowns are illustrative colors under scene lighting, not calibrated samples. No paint transfer.",
)
