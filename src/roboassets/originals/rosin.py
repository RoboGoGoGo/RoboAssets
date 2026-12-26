"""Rosin. Hands-free transcription transport with a broad central rocker."""

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    zinc = Finish((71, 77, 85), 0.32, 0.46, "brushed")
    sky = Finish((51, 123, 144), 0.3, 0.27)
    chalk = Finish((194, 193, 181), 0.48)
    lime = Finish((183, 206, 89), 0.35)
    b("sole", RUBBER, (0, 0, 3), (263, 179, 6), 2.97, solid=True)
    b("tray", zinc, (0, 1, 11), (273, 187, 13), 6.34, solid=True)
    b("heel", BLACK, (0, -76, 18), (247, 27, 4), 1.91)
    b("housing", BLACK, (0, 71, 32), (271, 49, 37), 12, solid=True)
    b("dash", zinc, (0, 69, 49), (242, 37, 7), 3.42)
    b("glass", BLACK, (0, 68, 52), (89, 27, 4), 1.95)
    b("screen", BLACK, (0, 68, 54), (82, 22, 1), 0.46)
    b("badge", BLACK, (-83, 68, 53), (56, 19, 2), 0.96)
    b("pilot", lime, (64, 68, 53), (16, 5, 3), 1.45)
    for i in range(6):
        b(f"grille_{i}", BLACK, (84 + 5 * i, 68, 52.6), (2, 19, 1), 0.44)
    marks = [
        Marking("name", "badge", "ROSIN", "top", style="key"),
        Marking("count", "screen", "00:00", "top", style="display"),
    ]
    for j, x in enumerate((-125, -53, 53, 125)):
        b(f"lug_{j}", BLACK, (x, 33, 32), (12, 23, 34), 5, solid=True)
        b(f"boss_{j}", zinc, (x, 32, 40), (13, 23, 23), 4, axis="x")
        b(f"bolt_{j}", NICKEL, (x, 32, 40), (16, 13, 13), 2, axis="x")
        b(f"nut_{j}", BLACK, (x, 32, 40), (17, 7, 7), 1, axis="x")
    joints = []
    sites = []
    for key, title, x, width, span in (
        ("rewind", "- 5", -89, 52, 66),
        ("play", "RUN", 0, 87, 91),
        ("skip", "+ 5", 89, 52, 66),
    ):
        central = key == "play"
        y = -span / 2 + 9
        b(key + "_pin", NICKEL, (x, 32, 40), (width + 13, 12, 12), 2, axis="x", link=key)
        b(key + "_hinge", BLACK, (x, 32, 40), (width - 9, 20, 20), 3, axis="x", link=key, grams=22)
        b(key + "_neck", zinc, (x, 19, 40), (width - 16, 38, 11), 5, link=key, grams=30)
        b(
            key + "_shoe",
            sky if central else chalk,
            (x, y, 40),
            (width, span, 15),
            7.45,
            link=key,
            grams=90 if central else 64,
        )
        b(key + "_pad", RUBBER, (x, y - 8, 48), (width - 6, span - 16, 7), 3.47, link=key, grams=31)
        b(key + "_label", BLACK, (x, 1, 47.5), (37, 12, 2), 0.94, link=key)
        marks.append(
            Marking(key + "_text", key + "_label", title, "top", (0.87, 0.86), style="key")
        )
        for i in range(8 if central else 5):
            b(key + f"_rib_{i}", RUBBER, (x, -15 - 8 * i, 51.5), (width - 16, 4, 3), 1.47, link=key)
        b(
            key + "_nose",
            sky if central else chalk,
            (x, 9 - span, 41),
            (width - 20, 4, 7),
            1.88,
            link=key,
        )
        joints.append(
            Joint(
                key,
                (1, 0, 0),
                0.103 if central else 0.132,
                metres((x, 16 - span, 51.5)),
                metres((x, 32, 40)),
                spring=Spring(5, rest=-0.024),
                damping=0.087,
                resistance=0.006,
            )
        )
        sites.append(Site(key, key + "_pad", ("press", "release"), (0, 0, 1)))
    return Asset("rosin_transcription_pedals", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "rosin_transcription_pedals",
    build,
    family="electronics",
    environment="office",
    interactions=("press", "release", "seek", "pause"),
    materials=("steel", "rubber", "polymer"),
    mechanisms=("hinge",),
    mapped=True,
    coated_parts=("play_shoe", "rewind_shoe", "skip_shoe"),
    notes="Rosin transcription pedals. Toggle a ninety-second practice timeline on the wide center pedal. The wings jump five seconds in either direction, playing or paused. Individual torsion returns in native. No file playback or audio.",
)
