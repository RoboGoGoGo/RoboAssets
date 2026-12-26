"""Chirp. A captive restaurant pager on a two-position pickup track."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    lemon = Finish((227, 177, 49), 0.27)
    denim = Finish((31, 54, 78), 0.34, 0.18)
    cloud = Finish((216, 215, 201), 0.41)
    berry = Finish((183, 29, 38), 0.21)
    b("pad", RUBBER, (0, 0, 3), (324, 144, 6), 2.7, solid=True)
    b("tray", denim, (0, 0, 15), (337, 155, 21), 9, solid=True)
    b("saddle", cloud, (38, 0, 26), (239, 119, 8), 3.9, solid=True)
    for i, y in enumerate((-48, 48)):
        b(f"runner_{i}", NICKEL, (37, y, 32), (229, 7, 6), 2.86, solid=True)
        b(f"fence_{i}", denim, (38, y * 1.32, 36), (245, 18, 29), 8.9, solid=True)
        for j, x in enumerate((-72, 148)):
            b(f"stud_{i}_{j}", NICKEL, (x, y * 1.32, 51), (4, 2), 0.89)
    for i, x in enumerate((-84, 159)):
        b(f"bumper_{i}", RUBBER, (x, 0, 35), (16, 72, 25), 7.8, solid=True)
    b("charger", BLACK, (-22, 0, 31), (38, 5), 2.4, solid=True)
    for i, y in enumerate((-11, 11)):
        b(f"contact_{i}", BRASS, (-22, y, 34), (25, 8, 2), 0.89)
    b("stand", denim, (-127, 0, 50), (74, 145, 68), 16, solid=True)
    b("inlay", BLACK, (-127, -8, 84), (62, 113, 6), 2.8)
    b("screen", denim, (-127, 32, 87), (57, 27, 3), 1.4)
    b("mast", NICKEL, (-127, 58, 89), (10, 15), 2, solid=True)
    b("whip", BLACK, (-127, 58, 139), (6, 93), 2.8, solid=True)
    b("tip", lemon, (-127, 58, 185), (7, 10), 3, solid=True)
    b("coaster", denim, (-22, 0, 45), (51, 20), 3, link="pager", grams=116)
    b("lens", berry, (-22, 0, 54), (52, 9), 4, link="pager", grams=20)
    b("rim", denim, (-22, 0, 60), (49, 8), 3.92, link="pager", grams=22)
    b("face", lemon, (-22, 0, 64), (43, 4), 1.91, link="pager", grams=15)
    for i, y in enumerate((-33, 33)):
        for j in range(5):
            b(f"aperture_{i}_{j}", BLACK, (-38 + 8 * j, y, 66), (2.4, 1), 0.46, link="pager")
    marks = [
        Marking("number", "face", "17", "top", (0.66, 0.49), style="key"),
        Marking("state", "screen", "---", "top", (0.93, 0.78), style="display"),
    ]
    joints = [Joint("pager", (1, 0, 0), 0.118, (-0.022, 0, 0.066), damping=1.9, resistance=1.15)]
    sites = [Site("checkout", "face", ("slide", "return"))]
    for key, label, y, mat in (("page", "CALL", -8, lemon), ("clear", "END", -44, cloud)):
        b(key + "_cap", mat, (-127, y, 96), (47, 29, 17), 6, link=key, grams=26)
        marks.append(Marking(key + "_title", key + "_cap", label, "top", (0.85, 0.61), style="key"))
        joints.append(
            Joint(
                key,
                (0, 0, -1),
                0.003,
                metres((-127, y, 104)),
                damping=0.8,
                resistance=0.12,
                spring=Spring(490, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",)))
    return Asset("chirp_pickup_pager", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "chirp_pickup_pager",
    build,
    family="electronics",
    environment="cafe",
    interactions=("slide", "press", "signal", "return"),
    materials=("polymer", "rubber", "steel"),
    mechanisms=("slide",),
    mapped=True,
    fine_turning=True,
    coated_parts=("tray", "stand", "coaster", "rim"),
    notes="Chirp pickup pager. Slide 17 right to check out. Call flashes its perimeter lens in Studio. End cancels the call. Return the puck to the contact pad to clear it. The pager is captive for training. No wireless link, actual charging, sound or vibration.",
)
