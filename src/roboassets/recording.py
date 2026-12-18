"""Recording booth equipment. The rack and processors share shelf datums."""

from dataclasses import replace
from math import cos, pi, radians, sin

from . import construction as c
from .construction import Block as B
from .construction import Motion, rod, row
from .model import Finish
from .robots.bodywork import panel, turned
from .robots.hardware import amber, coral, cyan, cylinder, pin, shell, slate, visor

SHELVES = (112, 237, 362, 487, 612)
_charcoal = c.Stock("steel", Finish((49, 49, 56), 0.47, 0.36), 0.52)
_caramel = c.Stock("wood", Finish((169, 108, 62), 0.51, pattern="oak"), 0.5)
_nickel = c.Stock("steel", Finish((192, 190, 177), 0.34, 0.61, "brushed"), 0.43)
_mint = c.Stock("polymer", Finish((131, 231, 165), 0.4), 0.4)
_felt = c.Stock("textile", Finish((59, 49, 70), 0.89), 0.76)
_slate = c.Stock("polymer", Finish((42, 62, 82), 0.37), 0.49)


def _cabinet():
    for x in (-218, 218):
        for y in (-147, 147):
            yield rod(c.rubber, "x", 42, 74, x, y)
            yield rod(slate, "x", 45, 48, x, y, 13)
            yield rod(_nickel, "x", 49, 25, x, y, 24.5)
            yield panel(_charcoal, 55, 47, 39, x, y, 73.5, 7)
    yield B(_charcoal, 537, 397, 24, z=88)
    yield from row(2, 516, B(_caramel, 22, 405, 665, z=97))
    for i, z in enumerate(SHELVES):
        yield B(c.iron, 505, 375, 12, 0, 0, z - 12, "shelf_" + str(i + 1))
        for x in (-246, 246):
            yield B(_nickel, 12, 25, 110, x, -185, z)
            yield from row(4, 26, rod(c.iron, "y", 4, 7, x, -198, z + 49), "z")
    yield B(_charcoal, 515, 32, 609, 0, 171, 124)
    yield panel(_caramel, 554, 430, 45, 0, 0, 774.5, 7, "top")
    for x in (-264, 264):
        yield B(_charcoal, 23, 100, 118, x, 0, 381)
        yield panel(c.iron, 11, 78, 62, x * 1.044, 0, 441, 5)


def _case(color):
    yield panel(_charcoal, 432, 300, 78, 0, 0, 39, 7)
    yield B(color, 478, 8, 84, 0, -152, 0, "face")
    for x in (-228, 228):
        yield from row(2, 61, rod(slate, "y", 4, 7, x, -157, 39), "z")
    for x in range(-140, 150, 20):
        yield B(visor, 8, 128, 1, x, 13, 78)


def _gain(x, z, label):
    yield rod(_nickel, "y", 4, 45, x, -158, z - 22.5)
    for i in range(11):
        a = (i - 5) * pi * 0.15
        yield rod(_charcoal, "y", 1.5, 2.3, x + 20 * sin(a), -159.7, z + 20 * cos(a) - 1.15)
    yield Motion(
        label,
        (0, 1, 0),
        radians(270),
        95,
        (
            cylinder(label + "_cap", _charcoal, "y", 21, 30, x, -171, z - 15),
            rod(c.steel, "y", 3, 24, x, -182, z - 12),
            panel(c.iron, 1.5, 1.3, 10, x - 5, -184, z - 5, 0.5, pitch=45),
        ),
        0.16,
        (x, -171, z),
        handle_member=-1,  # Dial marker
    )


def _compressor():
    yield from _case(_nickel)
    for s, key in ((-1, "threshold"), (1, "output")):
        x = 67 * s
        yield panel(_charcoal, 116, 10, 59, x, -160, 43, 4)
        yield panel(shell, 104, 4, 44, x, -165, 43, 1.9)
        for i in range(15):
            a = (i - 7) * pi / 32
            yield panel(
                coral if i >= 11 else _charcoal,
                2,
                2,
                7,
                x + 65 * sin(a),
                -167,
                64 * cos(a) - 3,
                0.9,
                pitch=a * 180 / pi,
            )
        yield panel(c.iron, 2, 1, 31, x - 6 * s, -167.5, 41, 0.45, pitch=-22 * s)
        yield from _gain(171 * s, 43, key)
    yield rod(cyan, "y", 7, 9, 0, -158, 36.5)


def _power():
    yield from _case(_charcoal)
    for s in (-1, 1):
        x = s * 145
        yield from row(13, 8, panel(visor, 4, 3, 53, x, -157, 42, 1.3))
        yield B(_nickel, 7, 23, 72, s * 212, -167, 6)
        yield rod(slate, "y", 14, 37, s * 45, -160, 23.5)
        yield rod(_nickel, "y", 13, 26, s * 45, -171, 29)
        yield from row(5, 10, rod(_mint, "y", 4, 6, s * 15, -157, 39), "z")
    yield panel(coral, 13, 6, 22, 0, -158, 44, 2)


def _equalizer():
    yield from _case(_slate)
    for i, f in enumerate((31, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000)):
        x = (i - 4.5) * 38
        yield B(c.iron, 7, 4, 60, x, -157, 12)
        yield from row(7, 8, B(shell, 6, 1, 1.5, x - 10, -156.5, 41), "z")
        yield Motion(
            f"band_{f}",
            (0, 0, 1),
            46,
            32,
            (
                panel(_nickel, 25, 14, 12, x, -166, 19, 3),
                B(_mint, 23, 2, 3, x, -173, 17.5),
            ),
            0.8,
        )
    yield rod(amber, "y", 4, 11, 203, -158, 54)
    yield B(coral, 17, 11, 20, 203, -161, 17)


def _patchbay():
    yield from _case(_charcoal)
    for j in range(2):
        z = 18 + 39 * j
        yield B(_nickel, 416, 3, 10, 0, -157, z + 12)
        for i in range(16):
            x = (i - 7.5) * 26
            yield rod(c.steel, "y", 9, 17, x, -159, z - 8.5)
            yield cylinder(f"jack_{j}_{i}", visor, "y", 2, 11, x, -164, z - 5.5)
            yield B(coral if j else cyan, 14, 1, 4, x, -159, z + 15)


def _preamp():
    yield from _case(_caramel)
    yield panel(visor, 193, 9, 64, 0, -159, 42, 4)
    for x in (-58, 0, 58):
        yield panel(_charcoal, 40, 6, 50, x, -164, 42, 2)
        yield from row(3, 8, rod(amber, "z", 31, 4, x, -168, 27))
        yield from row(2, 36, B(_nickel, 32, 6, 6, x, -169, 39), "z")
        yield from row(3, 11, B(slate, 29, 2, 2, x, -170.5, 41), "z")
    for s in (-1, 1):
        yield rod(_charcoal, "y", 6, 46, s * 147, -158, 19)
        yield rod(_nickel, "y", 21, 34, s * 147, -169, 25)
        yield from row(3, 16, rod(c.steel, "y", 9, 8, s * 192, -159, 38), "z")


def _microphone():
    # Floor stand, shock mount, perforated grille and a separate pop screen.
    yield turned(
        _charcoal, 0, 0, 0, ((0, 0), (171, 0), (171, 15), (163, 23), (71, 30), (38, 50), (0, 50))
    )
    yield rod(c.iron, "z", 769, 37, z=47)
    yield turned(slate, 0, 0, 786, ((0, 0), (30, 0), (30, 24), (24, 32), (24, 49), (0, 49)))
    yield rod(_nickel, "z", 336, 23, z=824)
    yield rod(c.iron, "y", 143, 27, 0, -58, 1133)
    yield rod(_charcoal, "z", 33, 54, 0, -113, 1130)
    yield cylinder("capsule", _nickel, "z", 214, 67, 0, -113, 1160)
    yield rod(_charcoal, "z", 81, 69, 0, -113, 1169)
    yield rod(c.brass, "z", 8, 70, 0, -113, 1230)
    yield turned(slate, 0, -113, 1254, ((0, 0), (35, 0), (35, 107), (31, 117), (16, 125), (0, 126)))
    for i in range(14):
        yield rod(_nickel, "z", 2, 72, 0, -113, 1260 + i * 7)
    for x in (-1, 1):
        yield panel(_charcoal, 8, 9, 120, 19 * x, -144, 1313, 3)
        yield panel(_charcoal, 9, 31, 114, x * 44, -105, 1187, 4, pitch=x * 13)
    yield from row(2, 82, rod(c.rubber, "x", 32, 4, 0, -113, 1192))
    yield turned(_charcoal, 0, -113, 1188, ((49, 0), (69, 0), (69, 13), (49, 13), (49, 0)))
    yield rod(_charcoal, "y", 218, 9, 0, -116, 1085)
    yield rod(c.iron, "z", 207, 9, 0, -221, 1085)
    for color, diam, depth in ((_charcoal, 181, 12), (_felt, 158, 14)):
        yield rod(color, "y", depth, diam, 0, -221, 1306 - diam / 2)


def _equipment():
    items = {}
    add = c.register(items, "music", "recording_equipment")
    add("studio_rack", 0, "support install", *_cabinet())
    add("rack_amplifier", 7800, "move install", *_power())
    add("valve_preamp", 2900, "move install", *_preamp())
    add("stereo_compressor", 0, "turn adjust", *_compressor())
    add("graphic_equalizer", 0, "tune slide", *_equalizer())
    add("audio_patchbay", 2100, "connect install", *_patchbay())
    add("condenser_microphone", 6500, "record position", *_microphone())
    items["audio_patchbay"] = replace(
        items["audio_patchbay"],
        sites=tuple(
            pin(f"{side}_{i + 1}", f"jack_{j}_{i}", "connect", (0, -1, 0))
            for j, side in enumerate(("input", "output"))
            for i in range(16)
        ),
    )
    items["condenser_microphone"] = replace(
        items["condenser_microphone"], sites=(pin("capture", "capsule", "record", (0, -1, 0.65)),)
    )
    return items


RECORDING = _equipment()
