"""Cove. Recessed entry intercom with a sliding privacy shield."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    zinc = Finish((116, 126, 131), 0.29, 0.79, "brushed")
    almond = Finish((213, 209, 189), 0.36, 0.25)
    red = Finish((184, 46, 27), 0.23)
    graphite = Finish((33, 40, 43), 0.32, 0.54)
    green = Finish((53, 158, 121), 0.19)
    glass = Finish((23, 55, 76), 0.07, 0.49)
    b("mount", BLACK, (0, 19, 148), (124, 11, 278), 5, solid=True)
    b("can", graphite, (0, 0, 148), (135, 34, 296), 7, solid=True)
    b("gasket", RUBBER, (0, -17, 146), (126, 6, 281), 2.9)
    b("fascia", zinc, (0, -20, 145), (124, 7, 277), 3.4, solid=True)
    b("visor", almond, (0, -27, 295), (152, 94, 8), 3.9, solid=True)
    for i, x in enumerate((-72, 72)):
        b(f"wing_{i}", almond, (x, -13, 236), (8, 65, 119), 3.9, solid=True)
        b(f"trim_{i}", almond, (x, 0, 92), (8, 36, 179), 3.9, solid=True)
        for j, z in enumerate((17, 275)):
            b(f"screw_{i}_{j}", NICKEL, (x * 0.71, -24, z), (9, 3, 9), 1, axis="y")
            b(f"socket_{i}_{j}", BLACK, (x * 0.71, -25.6, z), (4, 0.5, 1.4))
    b("window", graphite, (0, -24, 233), (115, 5, 66), 2.4)
    for name, f, y, diam, h in (
        ("ring", zinc, -27, 43, 4),
        ("bezel", BLACK, -30, 38, 6),
        ("lens", glass, -33, 27, 3),
        ("pupil", BLACK, -34.7, 18, 1.2),
        ("coat", glass, -35.5, 11, 0.8),
    ):
        b(name, f, (-27, y, 233), (diam, h, diam), h * 0.45, axis="y")
    for i, z in enumerate((205, 261)):
        b(f"way_{i}", BLACK, (0, -33, z), (116, 19, 7), 3, solid=True)
        b(f"edge_{i}", NICKEL, (0, -42.6, z), (112, 1, 2), 0.46)
    b("shield", almond, (27, -40, 233), (50, 6, 48), 2.9, link="shutter", grams=43)
    b("finger", graphite, (43, -46, 233), (11, 10, 34), 3, link="shutter", grams=13)
    for i in range(5):
        b(f"ridge_{i}", zinc, (43, -51, 221 + 6 * i), (9, 1.4, 1.5), 0.64, link="shutter")
    b("warning", red, (21, -43.3, 233), (24, 1.4, 24), 0.63, axis="y", link="shutter")
    b("dash", almond, (21, -44.2, 233), (15, 0.7, 4), 0.33, link="shutter")
    b("display", Finish((9, 26, 26), 0.13), (0, -24, 177), (101, 5, 29), 2.4)
    b("grille", BLACK, (0, -23.7, 125), (95, 2, 57), 0.9)
    for i in range(10):
        b(f"bar_{i}", zinc, (0, -25, 100 + 5.5 * i), (96, 3, 3.2), 1.45)
    b("lamp", green, (0, -25, 88), (42, 4, 6), 1.9)
    b("tag", graphite, (0, -24, 17), (71, 2, 14), 0.94)
    marks = [
        Marking("maker", "tag", "COVE", style="badge"),
        Marking("status", "display", "READY", style="display"),
    ]
    joints = [
        Joint("shutter", (-1, 0, 0), 0.054, (0.043, -0.051, 0.233), damping=0.71, resistance=0.63)
    ]
    sites = [Site("privacy", "finger", ("slide",), (0, -1, 0))]
    for key, x, r, f, label in (
        ("call", 0, 22, green, "CALL"),
        ("talk", -43, 13, graphite, "MIC"),
        ("end", 43, 13, red, "END"),
    ):
        b(key + "_well", BLACK, (x, -25, 54), (2 * r + 5, 6, 2 * r + 5), 2.8, axis="y")
        b(key + "_rim", NICKEL, (x, -28, 54), (2 * r + 2, 3, 2 * r + 2), 1, axis="y")
        b(
            key + "_cap",
            f,
            (x, -31, 54),
            (2 * r, 9, 2 * r),
            4,
            axis="y",
            link=key,
            grams=0.04 * r * r,
        )
        marks.append(
            Marking(key + "_label", key + "_cap", label, "front", (0.74, 0.43), style="key")
        )
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.004,
                metres((x, -35.5, 54)),
                damping=0.8,
                resistance=0.09,
                spring=Spring(470, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
    return Asset("cove_entry_intercom", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "cove_entry_intercom",
    build,
    family="electronics",
    environment="workplace",
    interactions=("slide", "press", "call", "mute", "stop"),
    materials=("steel", "glass", "rubber"),
    mechanisms=("slide",),
    mapped=True,
    coated_parts=("can", "visor", "wing_0", "wing_1", "shield"),
    notes="Cove entry intercom. Call connects a simulated session after two seconds. Mic alternates between talk and mute. End cancels. Slide the shutter for privacy. Fixed camera. No network, recording or audio.",
)
