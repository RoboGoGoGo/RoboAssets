"""Relay countertop handoff hatch. Separate front and rear shutter pockets."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from ..refrigerators import GLASS
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    blue = Finish((38, 67, 103), 0.31, 0.27)
    orange = Finish((213, 91, 34), 0.27, 0.24)
    pale = Finish((205, 213, 209), 0.32, 0.07)
    steel = Finish((171, 178, 181), 0.37, 0.68, "brushed")
    green = Finish((34, 121, 83), 0.25)
    red = Finish((184, 47, 30), 0.28)
    b("seal", RUBBER, (0, 0, 4), (510, 322, 8), 3.6, solid=True)
    b("sill", blue, (0, 0, 23), (526, 334, 30), 9, solid=True)
    b("deck", steel, (-22, 0, 39), (373, 253, 2), 0.9, solid=True)
    b("ceiling", pale, (-22, 0, 310), (372, 250, 22), 6, solid=True)
    b("top", blue, (0, 0, 581), (526, 334, 28), 8, solid=True)
    b("drum", steel, (-22, 0, 444), (372, 236, 245), 12, solid=True)
    b("left", pale, (-237, 0, 303), (50, 320, 530), 9, solid=True)
    b("right", pale, (214, 0, 303), (92, 320, 530), 9, solid=True)
    for sign, side in ((-1, "left"), (1, "right")):
        for j, y in enumerate((-95, 95)):
            b(f"{side}_bumper_{j}", BLACK, (-22 + sign * 188, y, 166), (5, 30, 230), 2.3)
    joints = []
    sites = []
    marks = []
    b("service_seal", RUBBER, (260, 0, 212), (2, 237, 252), 0.9)
    b("service_panel", pale, (261, 0, 212), (3, 230, 244), 1.45)
    for i in range(6):
        b(f"louver_{i}", BLACK, (262.5, 0, 133 + 13 * i), (1.4, 142, 6), 0.62)
        b(f"shield_{i}", pale, (263.4, 0, 138 + 13 * i), (4, 148, 6), 1.95)
    b("serial_plate", steel, (263, -28, 287), (2, 122, 48), 0.99)
    marks.append(
        Marking("serial", "serial_plate", "RELAY  /  PH-4", "right", (0.9, 0.54), style="badge")
    )
    for i, yy in enumerate((-98, 98)):
        for j, z in enumerate((106, 317)):
            b(f"stud_{i}_{j}", NICKEL, (263, yy, z), (4, 10, 10), 1.7, axis="x")
            b(f"slot_{i}_{j}", BLACK, (265, yy, z), (0.27, 6, 1.4))
    for name, sign, coat, caption in (
        ("front", -1, blue, "DISPATCH"),
        ("rear", 1, orange, "RECEIVE"),
    ):
        y = 139 * sign
        b(name + "_cover", coat, (-22, sign * 161, 436), (384, 16, 262), 7, solid=True)
        b(name + "_brand", steel, (-22, sign * 170, 463), (225, 3, 45), 1.4)
        face = "front" if sign == -1 else "back"
        marks.append(
            Marking(name + "_sign", name + "_brand", caption, face, (0.94, 0.84), style="badge")
        )
        for i in range(6):
            b(f"{name}_vent_{i}", BLACK, (-22, sign * 169, 362 + i * 8), (207, 1.2, 3.2), 0.5)
        for i, x in enumerate((-206, 162)):
            b(f"{name}_track_{i}", steel, (x, sign * 156, 173), (11, 10, 266), 3, solid=True)
        b(name + "_beam", coat, (-22, y, 279), (374, 19, 32), 5, link=name, grams=262)
        b(name + "_foot", coat, (-22, y, 57), (374, 19, 34), 5, link=name, grams=277)
        b(name + "_edge", RUBBER, (-22, y, 40), (362, 18, 4), 1.7, link=name, grams=56)
        for i, x in enumerate((-197, 153)):
            b(f"{name}_stile_{i}", coat, (x, y, 169), (24, 19, 198), 4, link=name, grams=149)
        for i, z in enumerate((75, 262)):
            b(f"{name}_bead_{i}", RUBBER, (-22, y, z), (327, 13, 6), 2.5, link=name)
        for i, x in enumerate((-184, 140)):
            b(f"{name}_gasket_{i}", RUBBER, (x, y, 168), (6, 13, 185), 2.5, link=name)
            for j, z in enumerate((327, 544)):
                b(f"{name}_bolt_{i}_{j}", NICKEL, (x, 171 * sign, z), (11, 5, 11), 2, axis="y")
        b(name + "_pane", GLASS, (-22, y, 168), (327, 7, 193), 2.5, link=name, grams=780)
        b(name + "_strip", pale, (-22, y + sign * 10, 57), (291, 2, 9), 0.9, link=name)
        joints.append(
            Joint(name, (0, 0, 1), 0.26, metres((-22, sign * 148, 57)), damping=12, resistance=19)
        )
        sites.append(Site(name, name + "_foot", ("raise", "lower"), (0, sign, 0)))
        x = 215
        b(name + "_bank", blue, (x, sign * 161, 214), (73, 9, 275), 4)
        b(name + "_lens", BLACK, (x, sign * 167, 302), (54, 6, 29), 2.6)
        for key, z, color, label in (
            ("up", 254, green, "UP"),
            ("down", 191, steel, "DOWN"),
            ("halt", 124, red, "STOP"),
        ):
            button = name + "_" + key
            b(button + "_socket", BLACK, (x, sign * 166, z), (51, 9, 51), 2, axis="y")
            b(
                button + "_cap",
                color,
                (x, sign * 178, z),
                (40, 15, 40),
                5.5,
                axis="y",
                link=button,
                grams=24,
            )
            marks.append(
                Marking(button + "_label", button + "_cap", label, face, (0.77, 0.4), style="key")
            )
            joints.append(
                Joint(
                    button,
                    (0, -sign, 0),
                    0.006,
                    metres((x, sign * 185.5, z)),
                    damping=0.74,
                    resistance=0.065,
                    spring=Spring(470, rest=-0.00065),
                )
            )
            sites.append(Site(button, button + "_cap", ("press", "release"), (0, sign, 0)))
    b("display", Finish((18, 30, 30), 0.18), (215, -171, 302), (50, 3, 24), 1.4)
    b("indicator", green, (215, 171, 302), (40, 3, 13), 1.4)
    marks.append(Marking("status", "display", "IDLE", "front", (0.9, 0.79), style="display"))
    return Asset("relay_parcel_hatch", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "relay_parcel_hatch",
    build,
    family="electronics",
    environment="workplace",
    interactions=("press", "open", "close", "stop", "place", "lower", "raise", "release"),
    materials=("steel", "polymer", "glass"),
    mechanisms=("slide",),
    mapped=True,
    coated_parts=("front_cover", "rear_cover", "sill", "top", "right", "left"),
    notes="Relay parcel hatch. Raise one shutter, place a parcel and lower that side before opening the other. Stop holds either position. Studio enforces the interlock. L0 has independent slides. The counter and cabinet are fixed. No occupancy sensor.",
)
