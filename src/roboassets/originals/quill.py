"""Quill. Thermal spine binder with a slide-in booklet and sprung controls."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    indigo = Finish((46, 56, 85), 0.3, 0.22)
    grey = Finish((185, 193, 197), 0.28)
    coral = Finish((206, 72, 42), 0.34)
    ivory = Finish((227, 221, 201), 0.74)
    leaf = Finish((58, 115, 95), 0.42)
    b("tread", RUBBER, (0, 0, 3), (367, 165, 6), 2.9, solid=True)
    b("plinth", indigo, (0, 0, 21), (386, 187, 31), 14, solid=True)
    b("pad", BLACK, (0, 15, 37), (331, 73, 6), 2.9, solid=True)
    b("heater", coral, (0, 22, 42), (311, 27, 5), 2.4, solid=True)
    b("spine", indigo, (0, 47, 100), (329, 21, 128), 8, solid=True)
    b("backstop", NICKEL, (0, 36, 105), (308, 4, 114), 1.9, solid=True)
    for j, s in enumerate((-1, 1)):
        x = 176 * s
        b(f"tower_{j}", grey, (x, 29, 94), (30, 116, 137), 13, solid=True)
        b(f"side_{j}", indigo, (x, 31, 153), (32, 81, 28), 8)
        for k in range(5):
            b(f"fin_{j}_{k}", BLACK, (x, 8 + 10 * k, 167), (19, 5, 2), 0.97)
        b(f"rail_{j}", NICKEL, (s * 151, -24, 46), (12, 62, 10), 4, solid=True)
        b(f"track_{j}", BLACK, (158.5 * s, 24, 101), (7, 28, 111), 3, solid=True)
        b(f"carriage_{j}", coral, (151 * s, 24, 120), (7, 14, 12), 1.6, link="booklet", grams=4)
    b("book", ivory, (0, 24, 218), (291, 16, 203), 4, link="booklet", grams=290)
    b("binding", leaf, (0, 24, 120), (299, 19, 13), 3, link="booklet", grams=18)
    b("cover", leaf, (0, 15.5, 217), (298, 2, 207), 0.93, link="booklet", grams=26)
    b("board", leaf, (0, 32.5, 217), (298, 2, 207), 0.93, link="booklet", grams=26)
    b("panel", ivory, (-40, 14.4, 273), (167, 0.71, 42), 0.31, link="booklet")
    for j in range(3):
        b(f"rule_{j}", ivory, (-69, 14.4, 237 - 8 * j), (110, 0.71, 2), 0.32, link="booklet")
    b("clamp", grey, (0, -28, 88), (319, 25, 73), 10, link="jaw", grams=363)
    b("lip", RUBBER, (0, -15.5, 89), (293, 5, 58), 2.43, link="jaw", grams=38)
    b("relief", indigo, (0, -40, 93), (228, 4, 45), 1.92, link="jaw")
    b("handle", indigo, (0, -53, 97), (106, 20, 20), 8, link="jaw", grams=71)
    for i, x in enumerate((-44, 44)):
        b(f"stem_{i}", indigo, (x, -44, 97), (16, 13, 21), 5, link="jaw", grams=11)
    for i in range(9):
        b(f"rib_{i}", BLACK, (0, -58 + i * 1.4, 107), (77, 0.72, 0.89), 0.34, link="jaw")
    b("display", BLACK, (0, -93, 21), (114, 6, 23), 2.85)
    b("pilot", coral, (-74, -93, 21), (18, 7, 13), 3)
    b("badge", grey, (-133, -93, 21), (73, 5, 19), 2.43)
    marks = [
        Marking("maker", "badge", "QUILL", style="key"),
        Marking("status_text", "display", "LOAD", style="display"),
        Marking("title", "panel", "FIELD NOTES", style="key"),
    ]
    joints = [
        Joint("booklet", (0, 0, -1), 0.068, (0, 0.024, 0.311), damping=2.1, resistance=3.9),
        Joint("jaw", (0, 1, 0), 0.0265, (0, -0.053, 0.097), damping=2.8, resistance=2.2),
    ]
    sites = [
        Site("insert", "cover", ("lift", "slide")),
        Site("tighten", "handle", ("push", "pull")),
    ]
    for x, key, label, finish in ((94, "start", "BIND", grey), (151, "stop", "STOP", coral)):
        b(key + "_rim", BLACK, (x, -93, 21), (55, 6, 23), 2.92)
        b(key + "_key", finish, (x, -100, 21), (48, 11, 19), 4.86, link=key, grams=13)
        marks.append(
            Marking(key + "_text", key + "_key", label, "front", (0.81, 0.64), style="key")
        )
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.003,
                metres((x, -105, 21)),
                spring=Spring(360, rest=-0.001),
                damping=0.76,
                resistance=0.13,
            )
        )
        sites.append(Site(key + "_push", key + "_key", ("press",), (0, -1, 0)))
    return Asset("quill_spine_binder", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "quill_spine_binder",
    build,
    family="electronics",
    environment="office",
    interactions=("insert", "clamp", "press", "heat", "lift", "pull", "push", "slide"),
    materials=("paper", "polymer", "steel"),
    mechanisms=("slide",),
    mapped=True,
    coated_parts=("plinth", "tower_0", "tower_1"),
    notes="Quill thermal spine binder. Seat the captive manuscript, push the clamp home and start a short heating and cooling cycle. Stop or open the jaw to interrupt. Native links are independent. Studio models the sequence without heat transfer or glue.",
)
