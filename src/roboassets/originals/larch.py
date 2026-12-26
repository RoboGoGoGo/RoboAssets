"""Larch parcel gauge. Three stops converge on a datum corner."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    blue = Finish((45, 69, 82), 0.34, 0.48)
    zinc = Finish((176, 183, 183), 0.38, 0.78, "brushed")
    paper = Finish((224, 220, 196), 0.39)
    orange = Finish((220, 98, 30), 0.3)
    for i, x in enumerate((-22, 420)):
        for j, y in enumerate((-332, 15)):
            b(f"foot_{i}_{j}", RUBBER, (x, y, 6), (22, 12), 3, solid=True)
    b("base", blue, (197, -152, 34), (512, 403, 45), 13, solid=True)
    b("bed", zinc, (197, -152, 60), (499, 389, 12), 5, solid=True)
    b("corner", blue, (-17, 16, 103), (34, 32, 85), 6, solid=True)
    b("side", blue, (-13, -166, 82), (26, 334, 34), 6, solid=True)
    b("rear", blue, (219, 12, 82), (440, 24, 34), 6, solid=True)
    b("mast", blue, (26, 24, 255), (51, 46, 378), 9, solid=True)
    b("cap", orange, (26, 24, 443), (55, 49, 12), 5)
    b("ruler_z", NICKEL, (26, 1.5, 265), (24, 3, 336), 1.4)
    b("ruler_y", NICKEL, (-13, -166, 100), (16, 321, 3), 1.4)
    b("ruler_x", NICKEL, (249, 12, 100), (377, 16, 3), 1.4)
    for i in range(1, 43):
        length = 11 if i % 5 == 0 else 6
        if 7 <= i <= 42:
            b(f"tick_x_{i}", BLACK, (i * 10, 12, 101.6), (1.2, length, 0.4))
        if i <= 32:
            b(f"tick_y_{i}", BLACK, (-13, -i * 10, 101.6), (length, 1.2, 0.4))
        if 4 <= i <= 36:
            b(f"tick_z_{i}", BLACK, (26, -0.2, 66 + 10 * i), (length, 0.4, 1.2))
    # The jaws occupy disjoint regions even at the minimum readings.
    b("right_pad", orange, (407, -27, 102), (14, 50, 68), 4, link="width", grams=164)
    b("right_block", blue, (420, 4, 121), (36, 48, 31), 5, link="width", grams=90)
    b("right_grip", BLACK, (420, 11, 148), (17, 29), 6, link="width", grams=36)
    b("front_pad", orange, (26, -307, 99), (47, 14, 62), 4, link="depth", grams=154)
    b("front_block", blue, (-7, -319, 121), (54, 31, 31), 5, link="depth", grams=85)
    b("front_grip", BLACK, (-12, -319, 148), (17, 29), 6, link="depth", grams=36)
    b("top_pad", orange, (26, -22, 133), (44, 40, 14), 4, link="height", grams=131)
    b("top_block", blue, (26, -17, 155), (46, 30, 32), 5, link="height", grams=83)
    b("top_grip", BLACK, (26, -42, 156), (32, 29, 32), 6, axis="y", link="height", grams=38)
    b("width_shoe", BLACK, (420, 12, 104.2), (29, 20, 5.4), 1, link="width")
    b("depth_shoe", BLACK, (-13, -319, 104.2), (21, 26, 5.4), 1, link="depth")
    b("height_shoe", BLACK, (26, -2.2, 155), (29, 3.6, 24), 1, link="height")
    b("fascia", BLACK, (190, -353, 34), (332, 7, 40), 3.4)
    b("display", Finish((23, 42, 41), 0.17), (158, -357, 34), (229, 4, 30), 1.9)
    marks = [Marking("reading", "display", "400x300x60", style="display")]
    joints = [
        Joint("width", (-1, 0, 0), 0.3, (0.420, 0.011, 0.16), damping=2, resistance=1.2),
        Joint("depth", (0, 1, 0), 0.24, (-0.012, -0.319, 0.16), damping=2, resistance=1.2),
        Joint("height", (0, 0, 1), 0.26, (0.026, -0.055, 0.156), damping=3, resistance=3.7),
    ]
    sites = [
        Site("across", "right_grip", ("slide",)),
        Site("along", "front_grip", ("slide",)),
        Site("above", "top_grip", ("raise", "lower")),
    ]
    for key, x, color, label in (("mode", 294, orange, "VOL"), ("hold", 334, paper, "H")):
        b(key + "_cap", color, (x, -361, 34), (34, 15, 26), 5, link=key, grams=16)
        marks.append(
            Marking(key + "_text", key + "_cap", label, "front", (0.82, 0.52), style="key")
        )
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.005,
                metres((x, -368, 34)),
                damping=0.54,
                resistance=0.07,
                spring=Spring(470, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
    return Asset("larch_parcel_gauge", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "larch_parcel_gauge",
    build,
    family="electronics",
    environment="workplace",
    interactions=("slide", "measure", "raise", "lower", "press"),
    materials=("steel", "polymer", "rubber"),
    mechanisms=("slide",),
    mapped=True,
    coated_parts=("base", "mast", "side", "rear"),
    notes="Larch parcel gauge. Lift the height stop to load the corner. Align the three jaws by hand. Studio shows nominal dimensions in mm or volume in liters. Hold freezes the reading. No parcel or automatic contact detection.",
)
