"""Linnet. Chairperson's microphone with a corrugated return and cue ring."""

from math import cos, pi, sin

import numpy as np

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    p = next(v for v in asset.parts if v.name == "swan")
    scale = p.size[0] / 10
    # Sweep the rolled metal jacket around the bend with 39 annular ribs.
    t = np.linspace(0, pi / 2, 39 * 8 + 1)[:, None]
    a = 2 * pi * np.arange(24) / 24
    r = 4.76 + 0.24 * np.cos(156 * t)
    radial = 86 + r * np.sin(a)
    v = np.stack((r * np.cos(a), radial * np.cos(t) - 45.5, radial * np.sin(t) - 45.5), 2)
    u, w = np.gradient(v, axis=0), np.roll(v, -1, axis=1) - np.roll(v, 1, axis=1)
    n = np.cross(w, u)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    i = np.arange(len(t[:-1]) * len(a))
    j = np.where((i + 1) % len(a) == 0, i + 1 - len(a), i + 1)
    f = np.vstack((np.stack((i, j, j + 24), 1), np.stack((i, j + 24, i + 24), 1)))
    start = np.arange(1, 23)
    caps = np.stack((start * 0, start + 1, start), 1)
    f = np.vstack((f, caps, caps[:, ::-1] + len(i)))
    return {"swan": (v.reshape(-1, 3) * scale, f, n.reshape(-1, 3), p.finish)}


def build():
    d = Drawing()
    b = d.block
    green = Finish((32, 89, 81), 0.3, 0.39)
    ivory = Finish((220, 211, 185), 0.29)
    ruby = Finish((199, 34, 28), 0.2)
    dark = Finish((67, 68, 70), 0.39, 0.72, "brushed")
    b("sole", RUBBER, (0, 0, 2), (104, 154, 4), 1.95, solid=True)
    b("block", green, (0, 0, 17), (116, 166, 27), 12, solid=True)
    b("gasket", BLACK, (0, 0, 30), (106, 158, 3), 1.3)
    b("deck", green, (0, 0, 34), (104, 156, 9), 4.4, solid=True)
    b("bushing", NICKEL, (0, 40, 39.25), (28, 3.5), 1)
    b("turret", BLACK, (0, 40, 46), (23, 10), 3, link="aim", grams=52)
    b("nut", dark, (0, 40, 55), (12, 12), 1.7, link="aim", grams=24)
    b("stem", dark, (0, 40, 90), (5, 60), 0.5, link="aim", grams=14)
    b("swan", dark, (0, -0.5, 165.5), (10, 91, 91), link="aim")
    for i in range(16):
        a = (i + 0.5) * pi / 32
        d.parts.append(
            Part(
                f"bend_{i}",
                metres((0, -46 + 86 * cos(a), 120 + 86 * sin(a))),
                metres((8, 9, 9)),
                dark,
                "aim",
                0.002,
                visible=False,
            )
        )
    b("nozzle", dark, (0, -67, 206), (10, 43, 10), 0.8, axis="y", link="aim", grams=15)
    b("sleeve", BLACK, (0, -94, 206), (16, 18, 16), 3, axis="y", link="aim", grams=12)
    b("cue", ruby, (0, -105, 206), (17, 7, 17), 0.9, axis="y", link="aim", grams=6)
    b("capsule", green, (0, -119, 206), (23, 22, 23), 4, axis="y", link="aim", grams=28)
    b("screen", BLACK, (0, -132, 206), (20, 12, 20), 5, axis="y", link="aim", grams=4)
    for i in range(5):
        b(
            f"grille_{i}",
            NICKEL,
            (0, -137.8, 201 + 2.5 * i),
            (14 - i * (i - 4), 1.25, 1.3),
            0.58,
            link="aim",
        )
    b("window", BLACK, (0, -5, 39), (70, 22, 4), 1.89)
    b("surround", BLACK, (0, -44, 40), (88, 41, 6), 2.9)
    b("paddle", ivory, (0, -44, 47), (81, 34, 10), 4.8, link="talk", grams=26)
    b("stripe", ruby, (0, -52, 52), (52, 2, 1), 0.46, link="talk")
    b("badge", BLACK, (0, -83, 17), (60, 3, 13), 1.45)
    return Asset(
        "linnet_conference_mic",
        d.parts,
        [
            Joint(
                "aim",
                (0, 0, 1),
                pi / 2,
                (0, -0.119, 0.206),
                (0, 0.04, 0.046),
                damping=0.009,
                resistance=0.027,
            ),
            Joint(
                "talk",
                (0, 0, -1),
                0.003,
                (0, -0.044, 0.052),
                damping=0.84,
                resistance=0.16,
                spring=Spring(680, rest=-0.001),
            ),
        ],
        sites=[Site("signal", "paddle", ("press",)), Site("swing", "capsule", ("turn",))],
        markings=[
            Marking("tag", "badge", "LINNET", style="key"),
            Marking("state", "window", "OFF", "top", (0.83, 0.74), style="display"),
            Marking("legend", "paddle", "TALK", "top", (0.65, 0.45), style="key"),
        ],
    )


design = Original(
    "linnet_conference_mic",
    build,
    family="electronics",
    environment="office",
    interactions=("turn", "press", "signal"),
    materials=("steel", "polymer", "rubber"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    fine_turning=True,
    shells=shells,
    coated_parts=("deck", "block", "capsule"),
    notes="Linnet conference mic. Swing the rigid swan neck from the chair to a neighbor. The spring key opens and closes a local speaking slot with a live timer and illuminated cue ring. No audio input or output. The curved jacket uses segmented contacts.",
)
