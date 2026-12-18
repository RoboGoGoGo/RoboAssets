"""Stage instruments and recording equipment. All dimensions in mm."""

from dataclasses import replace
from math import radians

from . import construction as c
from .construction import Block as B
from .construction import Motion, rod, row
from .model import Finish
from .robots.bodywork import panel
from .robots.hardware import amber, coral, cyan, cylinder, pin, shell, slate, visor

KEY_PITCH = 23
KEY_TRAVEL = 6
KEY_HEIGHT = 88
STAND_HEIGHT = 712
_NATURALS = "cdefgab"
_SHARPS = "cdfga"
_black = c.Stock("polymer", Finish((34, 36, 41), 0.35), 0.52)
_white = c.Stock("polymer", Finish((250, 246, 232), 0.27), 0.43)
_walnut = c.Stock("wood", Finish((149, 79, 43), 0.45, pattern="oak"), 0.45)
_painted = c.Stock("steel", Finish((150, 59, 45), 0.38, 0.15), 0.45)
_alloy = c.Stock("steel", Finish((167, 174, 173), 0.29, 0.64, "brushed"), 0.43)


def natural(index):
    """C2 through C7, ordered from the player's left."""
    if not 0 <= index < 36:
        raise ValueError("A 61-key manual has 36 white keys")
    return f"{_NATURALS[index % 7]}{2 + index // 7}"


def _manual():
    # The backs of the white keys are cut away under the raised keys. The
    # resulting 61 independent strokes stay clear through the full 6 mm.
    for i in range(36):
        name = natural(i)
        x = (i - 17.5) * KEY_PITCH
        black_left = i > 0 and natural(i - 1)[0] in _SHARPS
        black_right = i < 35 and name[0] in _SHARPS
        left = x - (5 if black_left else 11.2)
        right = x + (5 if black_right else 11.2)
        key = "key_" + name
        yield Motion(
            key,
            (0, 0, -1),
            KEY_TRAVEL,
            53,
            (
                panel(_white, 22.4, 78, 21, x, -85, KEY_HEIGHT - 10.5, 1.6, key + "_front"),
                panel(_white, right - left, 82, 21, (left + right) / 2, -5, KEY_HEIGHT - 10.5, 1),
            ),
            1.5,
        )
        if black_right:
            key = f"key_{name[0]}s{name[1]}"
            yield Motion(
                key,
                (0, 0, -1),
                KEY_TRAVEL,
                39,
                (
                    panel(
                        _black,
                        11.6,
                        81,
                        35,
                        x + KEY_PITCH / 2,
                        -5,
                        KEY_HEIGHT - 3.5,
                        2.5,
                        key + "_sharp",
                    ),
                ),
                1.3,
            )


def _piano():
    for x in (-370, 370):
        yield from row(2, 183, rod(c.rubber, "z", 9, 39, x, 0, 0), "y")
    yield panel(_black, 1064, 304, 48, 0, 0, 33, 10)
    yield panel(_painted, 1054, 115, 61, 0, 95, 77.5, 7)
    yield B(c.iron, 848, 166, 4, 0, -42, 57)
    yield B(_black, 845, 16, 21, 0, -135, 56)
    yield B(c.red, 858, 2, 19, 0, 37, 69)
    for s in (-1, 1):
        yield panel(_walnut, 24, 312, 112, 529 * s, 0, 60, 11)
        yield panel(_black, 100, 195, 48, 466 * s, -45, 78, 7)
        for x in (-28, 28):
            yield rod(_alloy, "z", 3, 8, 466 * s + x, -122, 102)
    for x in (-484, -446):
        yield panel(visor, 28, 85, 6, x, -41, 104, 2)
        yield rod(c.rubber, "x", 19, 51, x, -44, 80)
        yield B(coral, 14, 4, 2, x, -44, 130)
    yield from row(5, 11, B(c.iron, 81, 4, 2, 469, -51, 102), "y")
    yield panel(visor, 156, 65, 6, -79, 94, 109, 2, "display")
    yield B(cyan, 83, 5, 2, -101, 111, 112)
    for i, length in enumerate((116, 88, 43)):
        yield B(shell, length, 3, 2, -142 + length / 2, 99 - i * 10, 112)
    for i in range(8):
        x = -411 + 31 * i
        yield rod(_black, "z", 17, 18, x, 94, 108)
        yield B(c.white, 2, 7, 1, x, 99, 125)
    for y in (80, 109):
        for i in range(11):
            color = amber if i == 0 else coral if i == 10 else _black
            yield panel(color, 24, 18, 7, 42 + 31 * i, y, 111.5, 3)
    yield rod(_alloy, "z", 11, 52, 412, 96, 108)
    yield cylinder("volume", _black, "z", 17, 46, 412, 96, 119)
    yield B(shell, 3, 14, 2, 412, 109, 136)
    yield from _manual()


def _stand():
    for x in (-411, 411):
        yield from row(2, 369, rod(c.rubber, "z", 19, 66, x, 0, 0), "y")
        yield rod(_black, "y", 431, 43, x, 0, 19)
        yield B(_black, 72, 395, 43, x, 0, 634)
    for i in (-1, 1):
        yield panel(_black, 46, 46, 1033, 0, 30 * i, 349, 11, pitch=52 * i)
        yield rod(_alloy, "y", 9, 45, 391 * i, 56 * i, 634)
    yield rod(slate, "y", 131, 132, 0, 0, 283)
    yield rod(_black, "y", 15, 111, 0, -69, 293.5)
    yield rod(_painted, "y", 9, 68, 0, -78, 315)
    yield rod(c.steel, "y", 6, 36, 0, -84, 331)
    yield panel(_black, 1154, 405, 35, 0, 0, STAND_HEIGHT - 17.5, 6, "top")


def _pedal():
    yield panel(c.rubber, 84, 204, 19, 0, 0, 9.5, 8)
    yield panel(_black, 80, 60, 34, 0, 69, 29, 9)
    # Support the pivot at the sides, leaving the shoe free between the pins.
    yield from row(2, 68, B(_black, 11, 34, 38, 0, 40, 19))
    yield from row(2, 67, rod(slate, "x", 12, 26, 0, 34, 33))
    yield Motion(
        "press",
        (1, 0, 0),
        radians(8),
        184,
        (
            panel(_alloy, 55, 135, 11, 0, -31, 46, 5, "shoe"),
            *row(3, 10, B(c.rubber, 43, 4, 3, 0, -70, 51), "y"),
        ),
        0.6,
        (0, 34, 46),
    )


def _click():
    yield panel(_black, 108, 116, 17, 0, 0, 8.5, 6)
    yield panel(_walnut, 93, 95, 67, 0, 0, 47.5, 8)
    yield panel(_walnut, 66, 68, 111, 0, 0, 125.5, 7)
    yield panel(_black, 44, 58, 32, 0, 0, 190, 8)
    yield panel(_white, 43, 7, 117, 0, -36, 130, 3)
    for i in range(12):
        yield B(_black, 28 if i % 3 == 0 else 17, 1, 2, 0, -40, 78 + 9 * i)
    yield rod(_alloy, "y", 19, 29, 0, -46, 42.5)
    yield Motion(
        "beat",
        (0, 1, 0),
        radians(32),
        45,
        (
            panel(_alloy, 8, 5, 148, 0, -59, 121, 2, "pendulum"),
            panel(_black, 34, 13, 27, 0, -59, 146, 4),
            B(_alloy, 26, 3, 8, 0, -66, 142),
        ),
        0.1,
        (0, -59, 57),
    )


def _monitor_post():
    yield panel(_black, 368, 403, 28, 0, 0, 14, 10)
    yield rod(c.iron, "z", 31, 172, z=28)
    yield rod(_black, "z", 611, 88, z=59)
    yield rod(_painted, "z", 21, 97, z=670)
    yield rod(_alloy, "z", 256, 64, z=691)
    yield rod(_black, "z", 35, 132, z=947)
    for z in range(733, 910, 32):
        yield rod(visor, "y", 6, 9, 0, -32, z)
    yield rod(c.iron, "x", 64, 12, 73, 0, 673)
    yield rod(_black, "x", 23, 41, 112, 0, 659)
    yield panel(slate, 276, 347, 24, 0, 0, 994, 7)
    yield B(c.rubber, 262, 333, 7, z=1006, name="top")


def _screen():
    # Five different block depths break up the surface of the wooden face.
    yield from row(2, 610, panel(_black, 72, 469, 42, 0, 0, 21, 14))
    for s in (-1, 1):
        yield B(_black, 47, 82, 1650, s * 304, 26, 42)
        yield B(_walnut, 28, 123, 1557, s * 333, 21, 235)
    yield B(c.fabric, 626, 88, 1595, 0, 49, 216)
    yield B(_black, 701, 177, 39, 0, 2, 1792, "top")
    yield B(_black, 701, 177, 39, 0, 2, 199)
    depths = (29, 52, 84, 113, 66, 35, 105, 45, 90, 60, 32)
    for i in range(11):
        for j in range(5):
            d = depths[(i + j * j) % 11]
            yield B(
                _walnut if (i + j) % 3 else c.wood,
                54,
                d,
                307,
                (i - 5) * 56,
                6 - d / 2,
                240 + j * 310,
            )


def _catalog():
    index = {}
    add = c.register(index, "music", "stage_equipment")
    add("stage_piano", 0, "play press", *_piano())
    keys = index["stage_piano"]
    index["stage_piano"] = replace(
        keys,
        sites=tuple(
            pin(j.name.removeprefix("key_"), j.members[0].name, "press") for j in keys.drives
        ),
    )
    add("keyboard_cross_stand", 0, "support", *_stand())
    add("sustain_pedal", 0, "press release", *_pedal())
    add("pendulum_metronome", 0, "swing", *_click())
    add("nearfield_stand", 0, "support", *_monitor_post())
    add("wood_diffuser_screen", 0, "partition", *_screen())
    return index


STAGE = _catalog()
