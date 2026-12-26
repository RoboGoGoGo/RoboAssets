"""Otter. Opposed pocket doors and a treadle for a small animal passage."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from ..refrigerators import GLASS
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    bone = Finish((218, 209, 188), 0.45)
    oak = Finish((153, 93, 53), 0.39, 0, "oak_cross")
    pine = Finish((29, 75, 75), 0.29, 0.22)
    amber = Finish((224, 139, 35), 0.28)
    b("sill", NICKEL, (0, 0, 10), (824, 118, 20), 7, solid=True)
    b("rail", BLACK, (0, 0, 21), (794, 42, 4), 1.95, solid=True)
    b("head", pine, (0, 0, 415), (828, 124, 77), 12, solid=True)
    b("cap", oak, (0, 0, 452), (847, 135, 17), 7.9, solid=True)
    b("status", amber, (0, -63, 389), (137, 6, 11), 2.92)
    b("display", BLACK, (0, -64, 419), (169, 7, 42), 3.4)
    b("step", pine, (0, -178, 10), (356, 249, 20), 8, solid=True)
    b("bellows", BLACK, (0, -179, 24.6), (335, 213, 11.2), 5.5)
    b("mat", RUBBER, (0, -179, 37), (347, 228, 16), 7.7, link="plate", grams=690)
    for i in range(9):
        b(f"tread_{i}", pine, (0, -92 - 22 * i, 45), (306, 9, 4), 1.95, link="plate")
    b("stripe", amber, (0, -282, 45), (302, 9, 4), 1.96, link="plate")
    sites = [Site("demand", "mat", ("press", "release"))]
    joints = [
        Joint(
            "plate",
            (0, 0, -1),
            0.008,
            (0, -0.179, 0.045),
            spring=Spring(1780, rest=-0.004),
            damping=3,
            resistance=0.2,
        )
    ]
    marks = [Marking("mode", "display", "---", "front", (0.91, 0.8), style="display")]
    for name, s in (("left", -1), ("right", 1)):
        x = 292 * s
        b(name + "_post", pine, (s * 397, 0, 198), (28, 99, 366), 7, solid=True)
        for i, y in enumerate((-41, 41)):
            b(f"{name}_case_{i}", bone, (x, y, 198), (217, 26, 364), 7, solid=True)
            for k in range(5):
                b(
                    f"{name}_flute_{i}_{k}",
                    oak,
                    (x + (k - 2) * 36, y * 1.32, 198),
                    (19, 11, 332),
                    5.36,
                )
        for k, y in enumerate((-57, 57)):
            b(f"{name}_trim_{k}", pine, (s * 191, y, 198), (24, 18, 363), 5)
        cx = s * 94
        b(name + "_glass", GLASS, (cx, 0, 250), (158, 12, 213), 4, link=name, grams=680)
        for k, sign in enumerate((-1, 1)):
            b(
                f"{name}_stile_{k}",
                pine,
                (cx + sign * 81, 0, 200),
                (23, 31, 339),
                6,
                link=name,
                grams=186,
            )
            b(
                f"{name}_rim_{k}",
                pine,
                (cx, 0, 200 + sign * 156),
                (178, 31, 38),
                7,
                link=name,
                grams=151,
            )
        b(name + "_pull", amber, (s * 13, -17, 205), (17, 15, 112), 7, link=name, grams=58)
        b(name + "_plate", oak, (cx, 0, 94), (149, 20, 103), 6, link=name, grams=330)
        b(name + "_belt", NICKEL, (cx, 0, 369), (121, 22, 12), 4, link=name, grams=56)
        joints.append(
            Joint(name, (s, 0, 0), 0.188, metres((s * 13, -24, 205)), damping=12, resistance=6)
        )
        sites.append(Site(name + "_slide", name + "_pull", ("slide", "open", "close"), (0, -1, 0)))
    for key, x, mat, text in (("hold", -151, amber, "HOLD"), ("auto", 151, bone, "AUTO")):
        b(key + "_socket", BLACK, (x, -64, 415), (96, 12, 55), 5.9)
        b(key + "_cap", mat, (x, -82.5, 415), (85, 28, 46), 11, link=key, grams=74)
        marks.append(
            Marking(key + "_label", key + "_cap", text, "front", (0.89, 0.71), style="key")
        )
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.006,
                metres((x, -96.5, 415)),
                damping=1.8,
                resistance=0.18,
                spring=Spring(550, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
    return Asset("otter_pet_passage", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "otter_pet_passage",
    build,
    family="electronics",
    environment="entryway",
    interactions=("press", "release", "slide", "open", "close"),
    materials=("steel", "wood", "glass", "rubber"),
    mechanisms=("slide",),
    mapped=True,
    coated_parts=("head", "left_case_0", "right_case_0", "step"),
    notes="Otter sliding pet passage. Press the treadle to open the two pockets. Studio closes the doors after a clear interval or reopens them on demand. Hold keeps them open. Auto resumes timed operation. A manual slide pauses the drive. Native joints operate independently. No animal, automatic contact sensing or obstruction detection.",
)
