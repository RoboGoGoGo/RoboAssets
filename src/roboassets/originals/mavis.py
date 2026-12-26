"""Mavis oversize Braille cell. Two columns of independently latched pins."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    berry = Finish((112, 41, 64), 0.28, 0.19)
    amber = Finish((235, 144, 45), 0.31)
    bone = Finish((240, 228, 197), 0.39)
    teal = Finish((20, 71, 77), 0.23, 0.47)
    b("sole", RUBBER, (0, 0, 3), (138, 208, 6), 2.8, solid=True)
    b("hull", berry, (0, 0, 22), (154, 226, 34), 16, solid=True)
    b("trim", NICKEL, (0, 0, 36), (150, 222, 4), 1.89)
    b("panel", teal, (0, 0, 39), (143, 211, 7), 3.4)
    b("display", BLACK, (0, 84, 43), (113, 37, 6), 2.8, solid=True)
    b("index", amber, (-52, 55, 43), (23, 5, 3), 1.47)
    b("brand", berry, (0, -100, 43), (91, 12, 2), 0.95)
    marks = [
        Marking("maker", "brand", "M A V I S", "top", (0.9, 0.8), style="badge"),
        Marking("output", "display", "---", "top", (0.9, 0.8), style="display"),
    ]
    joints = []
    sites = []
    # Two side rails leave through gaps around the fixed housing.
    for i, x in enumerate((-101, 101)):
        for j, y in enumerate((-78, 78)):
            b(f"arm_{i}_{j}", berry, (0.84 * x, y, 23), (49, 21, 19), 9, solid=True)
            b(f"joint_{i}_{j}", NICKEL, (x, y, 23), (23, 22, 23), 3.3, axis="y", solid=True)
            b(f"screw_{i}_{j}", BLACK, (x, y, 34), (4, 2), 0.9)
        b(f"bar_{i}", amber, (x, 0, 23), (22, 138, 22), 3, axis="y", solid=True)
        for j in range(6):
            b(f"grip_{i}_{j}", berry, (x, 10 * j - 25, 23), (22.6, 2.4, 22.6), 1.1, axis="y")
    for i in range(6):
        n = i + 1
        key = f"dot_{n}"
        x = -26 if i < 3 else 26
        y = 37 - i % 3 * 43
        b(key + "_rim", berry, (x, y, 45), (21, 6), 2.8)
        b(key + "_seal", RUBBER, (x, y, 47), (18, 4), 1.93)
        b(key + "_stem", amber, (x, y, 48), (13, 17), 1.8, link=key, grams=31)
        b(key + "_dome", bone, (x, y, 53), (16, 9), 4.38, link=key, grams=19)
        b(key + "_tag", teal, (x * 2.23, y, 43), (17, 20, 2), 0.9)
        marks.append(
            Marking(key + "_text", key + "_tag", str(n), "top", (0.73, 0.8), style="badge")
        )
        joints.append(
            Joint(key, (0, 0, 1), 0.009, metres((x, y, 57.5)), damping=0.67, resistance=0.89)
        )
        sites.append(Site(key + "_touch", key + "_dome", ("press", "raise", "lower")))
    for key, x, mat, label in (("clear", -36, bone, "CLR"), ("next", 36, amber, "ABC")):
        b(key + "_cap", mat, (x, -83, 49), (54, 20, 14), 6.8, link=key, grams=19)
        marks.append(Marking(key + "_title", key + "_cap", label, "top", (0.8, 0.76), style="key"))
        joints.append(
            Joint(
                key,
                (0, 0, -1),
                0.0025,
                metres((x, -83, 56)),
                spring=Spring(725, rest=-0.001),
                damping=0.77,
                resistance=0.13,
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",)))
    return Asset("mavis_braille_cell", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "mavis_braille_cell",
    build,
    family="electronics",
    environment="education",
    interactions=("press", "raise", "lower", "read"),
    materials=("polymer", "rubber", "steel"),
    mechanisms=("slide",),
    mapped=True,
    fine_turning=True,
    coated_parts=("hull", "panel", "brand"),
    notes="Mavis enlarged tactile trainer. Select individual dots or step through the lowercase English alphabet, then clear all six. The alphabet lookup runs in Studio. The six native slides are independent. Rails are fixed to the mounted body. No contractions, speech or standard-size tactile output.",
)
