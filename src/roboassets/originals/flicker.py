"""Flicker. Desktop digital timecode slate with a scissoring striped clapstick."""

from math import radians

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from ..surfaces import loft
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    stripes = {}
    for p in asset.parts:
        if not p.name.startswith("stripe_"):
            continue
        w, d, h = p.size
        sweep = w * 0.2 if p.link == "fixed" else -w * 0.2
        ends = tuple((s * h / 2, 0.6 * w, d, 0.33 * d, s * sweep, 0) for s in (-1, 1))
        stripes[p.name] = (*loft(ends, 3), p.finish)
    return stripes


def build():
    d = Drawing()
    b = d.block
    white = Finish((235, 231, 215), 0.41)
    dark = Finish((37, 40, 43), 0.29, 0.45)
    red = Finish((190, 49, 41), 0.31)
    frost = Finish((179, 195, 190), 0.48)
    walnut = Finish((106, 60, 31), 0.38, 0, "oak_cross")
    for i, x in enumerate((-115, 115)):
        b(f"pad_{i}", RUBBER, (x, 0, 3), (48, 82, 6), 2.9, solid=True)
    b("stand", walnut, (0, 0, 17), (298, 96, 23), 8, solid=True)
    b("socket", dark, (0, 0, 28), (280, 55, 13), 6, solid=True)
    b("board", white, (0, 0, 108), (338, 26, 163), 7, solid=True)
    b("frame", BLACK, (0, -14, 152), (311, 7, 58), 3)
    b("display", Finish((28, 16, 19), 0.14), (0, -18, 152), (281, 3, 45), 1.45)
    b("lamp", red, (-148, -18, 152), (7, 4, 23), 1.89)
    b("operator", dark, (0, -15, 64), (311, 7, 41), 3.4)
    b("nameplate", NICKEL, (-104, -19, 64), (81, 2, 24), 0.91)
    b("card", white, (0, -13.5, 104), (293, 2, 32), 0.9)
    labels = [
        Marking("name", "nameplate", "FLICKER", style="key"),
        Marking("timer", "display", "00:00:00:00", style="display"),
    ]
    for i, (x, text) in enumerate(((-99, "CAMERA   A"), (0, "ROLL   01"), (99, "SYNC   INT"))):
        b(f"field_{i}", frost, (x, -15, 104), (96, 2, 24), 0.94)
        labels.append(Marking(f"print_{i}", f"field_{i}", text, style="paper"))
    for i, x in enumerate((-155, 155)):
        for k, z in enumerate((38, 113)):
            b(f"rivet_{i}_{k}", NICKEL, (x, -13, z), (7, 3, 7), 1.42, axis="y")
    # Recess beneath the overhanging hinge end keeps the two sticks from fouling.
    b("stop", BLACK, (12, 0, 198), (314, 31, 22), 3, solid=True)
    b("clapper", BLACK, (0, 0, 220), (338, 31, 22), 3, link="stick", grams=161)
    b("grip", dark, (155, 0, 221), (26, 33, 23), 4, link="stick", grams=22)
    for j, z in enumerate((198, 220)):
        for i, mat in enumerate((white, white, white, white, white, red)):
            for k, s in enumerate((-1, 1)):
                b(
                    f"stripe_{j}_{i}_{k}",
                    mat,
                    (-107 + 46 * i, s * 15.55, z),
                    (39, 1, 18),
                    link="stick" if j else "fixed",
                )
    for i, y in enumerate((-19, 19)):
        b(f"cheek_{i}", dark, (-150, y, 202), (42, 6, 55), 2.9, solid=True)
        b(f"pivot_{i}", NICKEL, (-154, y * 1.2, 220), (16, 7, 16), 3, axis="y")
        for k, x in enumerate((-161, -140)):
            b(f"bolt_{i}_{k}", NICKEL, (x, y * 1.21, 183), (9, 4, 9), 1.87, axis="y")
    b("pin", NICKEL, (-154, 0, 220), (14, 42, 14), 2, axis="y", link="stick", grams=19)
    joints = [
        Joint(
            "stick",
            (0, -1, 0),
            radians(48),
            (0.155, 0, 0.221),
            (-0.154, 0, 0.220),
            damping=0.038,
            resistance=0.46,
        )
    ]
    sites = [Site("clap", "grip", ("open", "close"))]
    for key, x, mat, label in (
        ("rate", -31, frost, "FPS"),
        ("run", 39, red, "RUN"),
        ("clear", 109, white, "ZERO"),
    ):
        b(key + "_rim", BLACK, (x, -19, 64), (56, 6, 31), 2.9)
        b(key + "_cap", mat, (x, -24, 64), (48, 12, 24), 5, link=key, grams=10)
        labels.append(
            Marking(key + "_text", key + "_cap", label, "front", (0.81, 0.67), style="key")
        )
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.005,
                metres((x, -30, 64)),
                damping=0.58,
                resistance=0.06,
                spring=Spring(460, rest=-0.001),
            )
        )
        sites.append(Site(key + "_press", key + "_cap", ("press",), (0, -1, 0)))
    return Asset("flicker_timecode_slate", d.parts, joints, sites=sites, markings=labels)


design = Original(
    "flicker_timecode_slate",
    build,
    family="electronics",
    environment="workplace",
    interactions=("open", "close", "press", "time", "stop"),
    materials=("wood", "steel", "polymer"),
    mechanisms=("slide", "hinge"),
    mapped=True,
    shells=shells,
    coated_parts=("operator", "board", "clapper"),
    notes="Flicker timecode slate. Set the frame rate before running. Open the stick then close to stop on a frame. Zero resets the clock. Studio simulates a local frame count. The camera, roll and sync captions are fixed. No external sync or audio. Native joints are independent.",
)
