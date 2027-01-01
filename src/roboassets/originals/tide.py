"""Tide. Aquarium rim feeder with a rotating slotted drum and clamp shoe."""

from math import pi

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    p = next(v for v in asset.parts if v.name == "bin")
    # Closed section with a gap between the two lips at the crown.
    path = [(-23, 30.2), (-23, 33), (-22, 34), (22, 34), (23, 33), (23, 30.2)]
    t = np.linspace(0.29, 2 * pi - 0.29, 107)
    v = np.array([[x, -r * np.sin(a), r * np.cos(a)] for a in t for x, r in path])
    f = []
    for j in range(len(t) - 1):
        for i in range(6):
            lo = j * 6 + i
            hi = j * 6 + (i + 1) % 6
            f.extend(((lo, hi, lo + 6), (lo + 6, hi, hi + 6)))
    end = 6 * (len(t) - 1)
    for i in range(1, 5):
        f.extend(((0, i + 1, i), (end, end + i, end + i + 1)))
    f = np.array(f)
    x, y, z = v[f].transpose(1, 0, 2)
    n = np.cross(y - x, z - x)
    if np.sum(x * n) < 0:
        n *= -1
        f = f[:, ::-1]
    normals = np.zeros_like(v)
    for ids in f.T:
        np.add.at(normals, ids, n / np.linalg.norm(n, axis=1)[:, None])
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    return {"bin": (v * p.size[0] / 46, f, normals, p.finish)}


def build():
    d = Drawing()
    b = d.block
    ocean = Finish((24, 74, 101), 0.34)
    cloud = Finish((209, 223, 216), 0.29)
    jade = Finish((55, 152, 146), 0.27)
    orange = Finish((236, 126, 58), 0.26)
    b("saddle", ocean, (-31, 0, 45), (71, 44, 16), 7, solid=True)
    b("heel", ocean, (-10, 0, 23), (13, 42, 46), 6, solid=True)
    b("pad", RUBBER, (-17, 0, 17), (4, 37, 30), 1.94, solid=True)
    b("nut", ocean, (-56, 0, 23), (18, 43, 42), 8)
    for i, y in enumerate((-14, 14)):
        b(f"cheek_{i}", ocean, (-56, y, 23), (18, 14, 42), 6, solid=True)
    b("spindle", NICKEL, (-66, 0, 18), (54, 8, 8), 2, axis="x", link="shoe", grams=22)
    b("pressure", jade, (-39, 0, 18), (7, 34, 28), 3, link="shoe", grams=15)
    b("sole", RUBBER, (-34, 0, 18), (4, 30, 25), 1.89, link="shoe", grams=5)
    b("pull", jade, (-97, 0, 18), (12, 31, 31), 5, link="shoe", grams=19, axis="x")
    for i in range(4):
        b(f"rib_{i}", jade, (-101 + 2.8 * i, 0, 18), (1.4, 32, 32), 0.65, axis="x", link="shoe")
    b("housing", cloud, (-36, 0, 85), (81, 74, 71), 14, solid=True)
    b("face", ocean, (-36, -35, 84), (72, 13, 56), 6.3)
    b("screen", BLACK, (-36, -41, 94), (55, 6, 20), 2.96)
    b("badge", cloud, (-38, 0, 120), (49, 24, 2), 0.97)
    b("bearing", ocean, (4, 0, 85), (9, 53, 53), 4, axis="x", solid=True)
    b("hub", NICKEL, (9, 0, 85), (7, 24, 24), 2, axis="x")
    # End cheeks retain the ration in the annular wall. Both lips turn with it.
    for i, x in enumerate((14, 65)):
        b(f"end_{i}", ocean, (x, 0, 85), (7, 72, 72), 3, axis="x", link="drum")
    b("bin", jade, (39.5, 0, 85), (46, 68, 68), 2, axis="x", link="drum")
    d.round_contact("drum", jade, (39.5, 0, 85), 34, 56, 0, 109)
    for i, s in enumerate((-1, 1)):
        b(f"lip_{i}", orange, (39.5, 10 * s, 116), (47, 3.5, 5.5), 1.6, link="drum", grams=3)
    b("disc", cloud, (68, 0, 85), (4, 58, 58), 1.9, link="drum", axis="x")
    b("grip", jade, (71, 0, 85), (10, 14, 54), 4.9, link="drum", grams=13)
    b("marker", orange, (76, 0, 104), (3, 8, 10), 1.48, link="drum")
    b("stud", NICKEL, (76, 0, 85), (3, 8, 8), 1, axis="x", link="drum")
    marks = [
        Marking("name", "badge", "TIDE", "top", (0.8, 0.61), style="badge"),
        Marking("qty", "screen", "ONE", style="display"),
    ]
    joints = [
        Joint("shoe", (1, 0, 0), 0.012, (-0.102, 0, 0.018), damping=0.95, resistance=1.3),
        Joint(
            "drum",
            (1, 0, 0),
            2 * pi,
            (0.074, 0, 0.105),
            (0.0395, 0, 0.085),
            damping=0.003,
            resistance=0.022,
        ),
    ]
    sites = [Site("fit", "pull", ("slide",)), Site("portion", "grip", ("turn",))]
    for key, x, txt, col in (("count", -51, "SET", cloud), ("run", -21, "FEED", orange)):
        b(key + "_key", col, (x, -42, 71), (24, 11, 16), 5, link=key, grams=7)
        marks.append(Marking(key + "_label", key + "_key", txt, size=(0.81, 0.48), style="key"))
        sites.append(Site(key, key + "_key", ("press",)))
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.003,
                metres((x, -47, 71)),
                spring=Spring(510, rest=-0.0008),
                damping=0.71,
                resistance=0.18,
            )
        )
    return Asset("tide_aquarium_feeder", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "tide_aquarium_feeder",
    build,
    "electronics",
    "home",
    ("mount", "set", "feed", "stop", "turn", "press", "slide"),
    ("polymer", "steel", "rubber"),
    ("hinge", "slide"),
    "Tide rim feeder. Slide the shoe onto a simulated tank rim and select one or two turns of the slotted feed drum. Pause and resume or hand turn the end grip. The fixed saddle has no glass. Native contacts treat the drum as solid. Studio tracks dispensing passes without pellets or water.",
    mapped=True,
    coated_parts=("housing", "bin", "disc"),
    shells=shells,
)
