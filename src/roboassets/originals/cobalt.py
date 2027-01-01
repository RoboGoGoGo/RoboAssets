"""Cobalt. Oversize logic module and locking socket for bench exercises."""

from math import pi

from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    enamel = Finish((41, 70, 138), 0.29, 0.21)
    mask = Finish((26, 100, 87), 0.42, 0.12)
    trace = Finish((41, 143, 117), 0.32, 0.27)
    pearl = Finish((228, 225, 199), 0.36)
    socket = Finish((57, 143, 166), 0.34)
    amber = Finish((230, 144, 48), 0.32)
    led = Finish((135, 173, 72), 0.24)
    for i, x in enumerate((-81, 81)):
        for j, y in enumerate((-66, 66)):
            k = f"{i}_{j}"
            b("foot_" + k, RUBBER, (x, y, 4), (10, 8), 2, solid=True)
            b("post_" + k, BRASS, (x, y, 20), (6, 14), 1.7, solid=True)
            b("screw_" + k, NICKEL, (x, y, 32), (5, 3), 1.27)
            b("slot_" + k, BLACK, (x, y, 33.5), (7, 1.35, 0.4), 0.17)
    b("base", enamel, (0, 0, 11), (201, 173, 10), 4.96, solid=True)
    b("board", mask, (0, 0, 29), (185, 155, 5), 2.4, solid=True)
    for j in range(4):
        x = -43 - 6 * j
        y = 2 + 15 * j
        b(f"track_{j}", trace, ((x - 30) / 2, y, 31.53), (-30 - x, 2.1, 0.31), 0.14)
        b(f"pad_{j}", BRASS, (x, y, 31.6), (2.1, 0.55), 0.25)
        b(f"route_{j}", trace, (x, (y - 39) / 2, 31.53), (2.1, 39 + y, 0.31), 0.14)
    for j in range(3):
        x = 60 + 7 * j
        b(f"lead_{j}", trace, (x, -9, 31.58), (2.2, 86, 0.4), 0.16)
        b(f"pad_out_{j}", BRASS, (x, 34, 31.6), (2.1, 0.55), 0.25)
    b("bridge", socket, (0, 24, 41), (43, 69, 19), 4, solid=True)
    b("legend", BLACK, (0, 24, 50), (40, 60, 2), 0.98)
    b("chip", BLACK, (0, 24, 71), (40, 61, 15), 4, link="module", grams=91)
    b("label", pearl, (0, 24, 78.3), (32, 19, 1.4), 0.65, link="module")
    b("orient", pearl, (-13, 46, 78.45), (2.3, 0.7), 0.29, link="module")
    marks = [Marking("part", "label", "AND", "top", style="key")]
    for i, s in enumerate((-1, 1)):
        b(f"guard_{i}", socket, (s * 31, 24, 41), (5, 69, 19), 2.36, solid=True)
        for j in range(5):
            b(
                f"tooth_{i}_{j}",
                socket,
                (s * 25, 24 + 15 * (j - 2), 41),
                (10, 8, 19),
                2.3,
                solid=True,
            )
        for j in range(4):
            key = f"{i}_{j}"
            y = 1.5 + 15 * j
            b("well_" + key, BLACK, (s * 25, y, 33), (8, 7, 2), 0.96)
            b("contact_" + key, BRASS, (s * 25, y, 34), (5, 5, 2), 0.9, solid=True)
            b("strap_" + key, NICKEL, (s * 22, y, 69), (9, 4, 3), 1.32, link="module", grams=1.7)
            b("pin_" + key, NICKEL, (s * 25, y, 59), (3, 4, 23), 1.41, link="module", grams=2.6)
    b("bearing", socket, (39, 54, 40), (17, 20, 17), 5, solid=True)
    b("shaft", NICKEL, (45, 54, 47), (19, 8, 8), 2, axis="x", link="cam")
    b("arm", NICKEL, (53, 54, 76), (4, 65), 1.9, link="cam", grams=26)
    b("knob", amber, (53, 54, 108), (10, 29), 4.96, link="cam", grams=20)
    b("plug", BLACK, (53, 54, 122), (6, 2), 0.96, link="cam")
    b("collar", BLACK, (76, 38, 35), (15, 7), 2.3, solid=True)
    d.turn(
        "lamp", led, 76, 38, [(0, 38), (11, 38), (11, 42), (10, 46), (7, 50), (4, 52), (0, 52.6)]
    )
    b("panel", enamel, (0, -48, 37), (145, 43, 11), 5, solid=True)
    b("screen", BLACK, (0, -48, 43), (64, 29, 3), 1.42)
    b("brand", enamel, (-74, 28, 33), (29, 14, 2.5), 1.22)
    marks.extend(
        (
            Marking("value", "screen", "INSERT", "top", style="display"),
            Marking("maker", "brand", "COBALT", "top", style="key"),
        )
    )
    joints = [
        Joint("module", (0, 0, -1), 0.0125, (0, 0.024, 0.078), damping=1.4, resistance=1.4),
        Joint(
            "cam",
            (1, 0, 0),
            pi / 2,
            (0.053, 0.054, 0.108),
            (0.053, 0.054, 0.047),
            damping=0.018,
            resistance=0.044,
        ),
    ]
    sites = [Site("place", "chip", ("lift", "insert")), Site("lock", "knob", ("turn",))]
    for x, key, title in ((-53, "left", "A"), (53, "right", "B")):
        b(key + "_slot", BLACK, (x, -48, 43), (25, 36, 3), 1.44)
        b(key + "_key", pearl, (x, -56, 49.6), (22, 17, 10), 4.94, link=key, grams=10)
        marks.append(Marking(key + "_id", key + "_key", title, "top", (0.67, 0.8), style="key"))
        joints.append(
            Joint(key, (0, 1, 0), 0.016, metres((x, -56, 53)), damping=0.81, resistance=0.73)
        )
        sites.append(Site(key, key + "_key", ("slide",)))
    return Asset("cobalt_logic_trainer", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "cobalt_logic_trainer",
    build,
    family="electronics",
    environment="workshop",
    interactions=("insert", "lock", "switch", "signal", "lift", "slide", "turn"),
    materials=("steel", "polymer", "brass"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    fine_turning=True,
    coated_parts=("base", "panel", "chip"),
    notes="Cobalt AND gate trainer. Seat the enlarged eight-pin module and lower the socket lever. Slide A and B up to light the output lamp. Unlock before lifting. Studio computes Boolean output. Independent native joints, illustrated board traces, no circuit or current simulation.",
)
