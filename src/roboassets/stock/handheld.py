"""Small rigid devices. Printed keys and target locations use the same layout."""

from ..construction import Block as B
from ..construction import green, red, rod, row, steel, white
from ..model import Site
from .parts import amber, grip, label, lathe, rounded, screen, shaped, slate

_KEYS = {
    "calculator": ("AC MC MR M- M+", "7 8 9 ÷ %", "4 5 6 × √", "1 2 3 − +/−", "0 00 . + ="),
    "desk_phone": ("1 2 3", "4 5 6", "7 8 9", "* 0 #"),
    "card_terminal": ("1 2 3 X", "4 5 6 DEL", "7 8 9 CLR", "* 0 # OK"),
    "label_maker": ("A B C D E F", "G H I J K L", "M N O P Q R", "S T U V W X", "Y Z . _ DEL OK"),
    "kitchen_timer": ("MIN SEC START",),
    "parcel_scanner": ("1 2 3", "4 5 6", "7 8 9", "CLR 0 OK"),
    "digital_meter": ("Hz HOLD REL MAX",),
    "radio_handset": ("+ −",),
}


def _pad(line, columns, x, top, w, d, z, height):
    rows = _KEYS[line]
    pitch = w / columns
    step = d / len(rows)
    for i, row_text in enumerate(rows):
        keys = row_text.split()
        if len(keys) != columns:
            raise ValueError(f"Key count mismatch for {line}")
        for j, text in enumerate(keys):
            paint = white if text.isdecimal() or len(text) == 1 else slate
            if text in ("CLR", "DEL", "AC"):
                paint = amber
            if text in ("OK", "START", "="):
                paint = green
            if text == "X" and line == "card_terminal":
                paint = red
            name = f"key_{i}_{j}"
            yield rounded(
                paint,
                0.836 * pitch,
                0.809 * step,
                height,
                x + pitch * (j - (columns - 1) / 2),
                top - (i + 0.5) * step,
                z,
                name,
                corner=0.21,
                lip=0.128,
            )
            yield label(
                name,
                text,
                style="paper" if paint == white else "key",
                size=(0.311, 0.325) if text == "." else (0.812, 0.726),
            )
            yield Site("press_" + name, name, ("press",), (0, 0, 1))


def electronics(w, d, h, coat, n, line):
    def display(text, x, y, width, depth):
        yield rounded(
            slate, w * width, d * depth, 0.091 * h, x * w, y * d, deck, "bezel", corner=0.117
        )
        yield rounded(
            screen,
            w * width * 0.921,
            d * depth * 0.821,
            0.061 * h,
            x * w,
            y * d,
            deck + 0.071 * h,
            "screen",
            corner=0.082,
        )
        yield label("screen", text, style="display", size=(0.891, 0.86))

    def pad(x, top, width, depth):
        yield from _pad(
            line, n, x * w, top * d, width * w, depth * d, deck, min(0.17 * h, h - deck - 0.65)
        )

    def press(name, stock, x, y, diameter, z):
        yield lathe(
            stock,
            diameter * w,
            h - z,
            ((0, 0), (0, 0.92), (0.11, 1), (0.829, 1), (1, 0.883), (1, 0)),
            x * w,
            y * d,
            z,
            name,
        )
        yield Site("press_" + name, name, ("press",), (0, 0, 1))

    # The phone has a raised handset. The radio reserves room for its antenna.
    deck = h * {"desk_phone": 0.461, "radio_handset": 0.727, "digital_meter": 0.697}.get(
        line, 0.771
    )
    reach = 0.789 if line == "radio_handset" else 1
    center = (reach - 1) * d / 2
    if line == "card_terminal":
        reach = 0.988
        center = 0.006 * d
    yield from grip(rounded(coat, w, d * reach, deck, 0, center, corner=0.151, lip=0.104), "x")
    if line == "desk_phone":
        yield from display("12:00", 0.142, 0.278, 0.517, 0.211)
        yield from pad(0.142, 0.099, 0.512, 0.499)
        # A waisted handset and two circular cups resting on the cradle.
        x = -0.293 * w
        for side in (-1, 1):
            yield rod(steel, "z", h * 0.124, w * 0.245, x, side * 0.309 * d, deck)
            yield rod(slate, "z", h * 0.218, w * 0.262, x, side * 0.309 * d, 0.574 * h)
        yield shaped(
            coat,
            w * 0.292,
            d * 0.893,
            h * 0.374,
            (
                (0, 0.661, 0.519, 0.451),
                (0.059, 1, 0.882, 0.4),
                (0.204, 0.949, 0.96, 0.43),
                (0.309, 0.665, 0.684, 0.442, 0, 0.117),
                (0.5, 0.548, 0.559, 0.438, 0, 0.212),
                (0.691, 0.665, 0.684, 0.442, 0, 0.117),
                (0.796, 0.949, 0.96, 0.43),
                (0.941, 1, 0.882, 0.4),
                (1, 0.661, 0.519, 0.451),
            ),
            x,
            0,
            0.626 * h,
            "handset",
            axis="y",
        )
        yield rounded(white, 0.145 * w, 0.287 * d, 0.056 * h, x, 0, 0.944 * h, "inlay")
    elif line == "calculator":
        yield from display("0.00", 0, 0.286, 0.887, 0.216)
        yield from pad(0, 0.138, 0.918, 0.588)
        yield rounded(steel, 0.814 * w, 0.027 * d, h - deck, 0, 0.442 * d, deck, "rim")
        yield from row(
            5, 0.084 * w, B(slate, 0.076 * w, 0.044 * d, 0.036 * h, 0.106 * w, 0.432 * d, deck)
        )
    elif line == "label_maker":
        yield from display("Aa", 0, 0.174, 0.769, 0.172)
        yield from pad(0, 0.031, 0.891, 0.478)
        yield rounded(
            steel, 0.711 * w, 0.099 * d, 0.208 * h, 0, 0.368 * d, deck, "cutter", corner=0.143
        )
        yield rounded(slate, 0.573 * w, 0.031 * d, 0.051 * h, 0, 0.368 * d, 0.949 * h, "slot")
    elif line == "card_terminal":
        yield from display("0.00", 0, 0.233, 0.812, 0.264)
        yield from pad(0, 0.062, 0.861, 0.489)
        yield rod(steel, "x", 0.796 * w, 0.271 * h, 0, 0.418 * d, deck - 0.042 * h)
        yield B(slate, 0.571 * w, 0.032 * d, 0.107 * h, 0, -0.484 * d, 0.357 * h, "reader")
    elif line == "audio_player":
        yield from display("01 / 12", 0, 0.219, 0.881, 0.411)
        radius = 0.354 * w
        y = -0.221
        yield rod(steel, "z", 0.072 * h, 2 * radius, 0, y * d, deck)
        yield rod(white, "z", 0.071 * h, 1.922 * radius, 0, y * d, deck + 0.062 * h)
        yield from press("select", slate, 0, y, 0.269, deck + 0.127 * h)
        for side in (-1, 1):
            yield rounded(
                slate, 0.073 * w, 0.018 * d, 0.029 * h, side * 0.244 * w, y * d, deck + 0.132 * h
            )
    elif line == "kitchen_timer":
        yield from display("00:00", 0, 0.118, 0.838, 0.414)
        yield from pad(0, -0.171, 0.85, 0.224)
        yield rod(steel, "x", 0.582 * w, 0.297 * h, 0, 0.396 * d, deck - 0.068 * h)
    elif line == "parcel_scanner":
        yield from display("SCAN", 0, 0.155, 0.795, 0.252)
        yield from pad(0, -0.061, 0.891, 0.387)
        yield rounded(
            slate, 0.901 * w, d * 0.133, h - deck, 0, d * 0.389, deck, "reader", corner=0.193
        )
        yield B(steel, 0.781 * w, 0.075 * d, 0.17 * h, 0, 0.437 * d, 0.796 * h)
        yield B(red, 0.682 * w, 0.016 * d, 0.085 * h, 0, 0.476 * d, h * 0.851, "window")
    elif line == "digital_meter":
        yield from display("0.00 V", 0, 0.304, 0.849, 0.243)
        yield from pad(0, 0.137, 0.841, 0.078)
        yield rod(steel, "z", 0.117 * h, 0.575 * w, 0, -0.127 * d, deck)
        yield rod(slate, "z", 0.149 * h, 0.492 * w, 0, -0.127 * d, deck + 0.097 * h)
        yield rounded(
            slate, w * 0.127, w * 0.412, h * 0.072, 0, -0.127 * d, h * 0.911, "dial", corner=0.261
        )
        yield B(white, w * 0.034, w * 0.087, 0.024 * h, 0, -0.127 * d + 0.148 * w, 0.976 * h)
        for i in (-1, 0, 1):
            yield rod(
                red if i else slate, "z", 0.106 * h, 0.181 * w, i * 0.26 * w, -0.368 * d, deck
            )
            yield rod(screen, "z", 0.019 * h, 0.109 * w, i * 0.26 * w, -0.368 * d, deck + 0.097 * h)
    elif line == "radio_handset":
        yield from display("CH 01", 0, 0.117, 0.806, 0.169)
        yield from pad(0, 0, 0.653, 0.086)
        yield rod(steel, "y", 0.096 * d, 0.199 * w, -0.241 * w, 0.298 * d, 0.18 * h)
        yield rod(slate, "y", 0.183 * d, 0.138 * w, -0.241 * w, 0.4085 * d, 0.221 * h)
        yield from row(
            6, 0.036 * d, rounded(slate, 0.676 * w, 0.023 * d, 0.081 * h, 0, -0.274 * d, deck), "y"
        )
        yield from press("call", red, 0.248, 0.218, 0.187, deck)
    elif line == "pocket_game":
        yield from display("01", 0, 0.214, 0.903, 0.392)
        yield rounded(
            slate, 0.296 * w, 0.103 * w, h - deck, -0.251 * w, -0.139 * d, deck, corner=0.167
        )
        for side in (-1, 1):
            yield rounded(
                slate,
                0.101 * w,
                0.103 * w,
                h - deck - 0.13,
                -0.251 * w,
                -0.139 * d + side * 0.097 * w,
                deck,
                corner=0.167,
            )
        yield from press("a", red, 0.337, -0.088, 0.137, deck)
        yield from press("b", red, 0.157, -0.158, 0.137, deck)
        yield from row(
            2, 0.194 * w, rounded(steel, 0.141 * w, 0.031 * d, 0.053 * h, 0, -0.293 * d, deck)
        )
        yield from row(
            4, 0.067 * w, B(slate, 0.032 * w, 0.082 * d, 0.023 * h, 0.258 * w, -0.396 * d, deck)
        )
    else:
        raise ValueError(f"Unknown device {line}")
