"""Portable input panels. Key legends and press sites share one layout."""

from ..construction import Block as B
from ..construction import green, red, rod, row, steel, white
from ..model import Site
from .parts import amber, grip, label, light, rounded, screen, slate

_PHONE = ("1 2 3", "4 5 6", "7 8 9", "* 0 #")
_KEYS = {
    "door_keypad": _PHONE,
    "alarm_keypad": _PHONE,
    "access_pad": _PHONE,
    "cash_keypad": ("7 8 9 TAX", "4 5 6 −", "1 2 3 +", "0 00 . PAY"),
    "numeric_pad": ("NUM / × −", "7 8 9 +", "4 5 6 =", "1 2 3 DEL", "0 . ENT"),
    "macro_pad": ("F1 F2 F3 F4 F5", "F6 F7 F8 F9 F10", "M1 M2 M3 M4 M5"),
    "pin_pad": ("1 2 3 X", "4 5 6 DEL", "7 8 9 CLR", "* 0 # OK"),
    "control_pad": ("A B C D SET", "7 8 9 UP +", "4 5 6 DN −", "1 2 3 ESC OK"),
    "editing_pad": ("IN OUT CUT ADD DEL", "J K L I O", "1 2 3 4 5"),
    "machine_keypad": ("X Y Z REF", "7 8 9 +", "4 5 6 −", "1 2 3 ENT", "0 . CLR ESC"),
}
_STATUS = {
    "cash_keypad": "0.00",
    "door_keypad": "CODE",
    "numeric_pad": "NUM",
    "macro_pad": "BANK 1",
    "access_pad": "TAP",
    "control_pad": "CH 01",
    "alarm_keypad": "HOME",
    "pin_pad": "PIN",
    "editing_pad": "00:00",
    "machine_keypad": "X 0.00",
}


def _grid(w, d, h, n, line, top):
    rows = _KEYS[line]
    height = (top + 0.451) * d / len(rows)
    pitch = (0.795 if line == "pin_pad" else 0.893) * w / n
    for j, keys in enumerate(rows):
        y = top * d - (j + 0.5) * height
        i = 0
        for text in keys.split():
            cells = 2 if line == "numeric_pad" and text == "0" else 1
            x = (i - (n - cells) / 2) * pitch
            key = f"key_{j}_{i}"
            i += cells
            paint = white if text.isdecimal() or text == "." else slate
            if text in ("OK", "PAY", "ENT"):
                paint = green
            elif text in ("ESC", "DEL") or text == "X" and line == "pin_pad":
                paint = red
            elif text in ("TAX", "SET", "CLR", "REF", "CUT"):
                paint = amber
            width = (cells - 0.138) * pitch
            if line == "door_keypad":
                size = min(width, 0.883 * height)
                width = key_depth = size
                corner = 0.453
            else:
                key_depth = 0.853 * height
                corner = 0.123
            yield rounded(
                paint, width, key_depth, 0.31 * h, x, y, 0.669 * h, key, corner=corner, lip=0.134
            )
            legend = {".": (0.235, 0.229), "−": (0.541, 0.244)}.get(text, (0.696, 0.638))
            yield label(key, text, size=legend, style="paper" if paint == white else "key")
            yield Site(f"press_{j}_{i - cells}", key, ("press",), (0, 0, 1))
        if i != n:
            raise ValueError(f"Invalid {line} row {j}")


def keypads(w, d, h, coat, n, line):
    # The rear strip holds the indicator window, reader or encoder pair.
    top = {
        "numeric_pad": 0.326,
        "editing_pad": 0.094,
        "macro_pad": 0.145,
        "machine_keypad": 0.186,
        "alarm_keypad": 0.084,
        "control_pad": 0.154,
        "access_pad": 0.049,
        "pin_pad": 0.074,
    }.get(line, 0.2)
    yield from grip(rounded(coat, w, d, 0.663 * h, corner=0.092), "x")
    yield rounded(slate, 0.938 * w, 0.933 * d, 0.058 * h, 0, 0, 0.626 * h, corner=0.051)
    yield from _grid(w, d, h, n, line, top)
    center = (0.46 + top) * d / 2
    space = (0.46 - top) * d
    display_width = 0.706 * w
    display_depth = 0.74 * space
    x = 0
    if line in ("editing_pad", "machine_keypad", "macro_pad"):
        count = 2 if line == "macro_pad" else 1
        diameter = min(0.251 * w, 0.812 * space)
        for i in range(count):
            dial = (1 - 2 * i) * 0.313 * w
            yield rod(steel, "z", 0.13 * h, diameter, dial, center, 0.673 * h)
            yield rod(slate, "z", 0.18 * h, 0.879 * diameter, dial, center, 0.781 * h)
            yield B(
                white,
                0.061 * diameter,
                0.284 * diameter,
                0.059 * h,
                dial,
                center + 0.257 * diameter,
                0.941 * h,
            )
        x = 0 if count == 2 else -0.151 * w
        display_width = (0.311 if count == 2 else 0.516) * w
        display_depth = 0.43 * space
    elif line == "alarm_keypad":
        center += 0.133 * space
        display_depth = 0.481 * space
        for j, (text, paint) in enumerate((("STAY", green), ("AWAY", amber), ("OFF", red))):
            key = f"mode_{j}"
            yield B(
                paint,
                0.231 * w,
                0.076 * d,
                0.301 * h,
                (j - 1) * 0.277 * w,
                0.151 * d,
                0.662 * h,
                key,
            )
            yield label(key, text)
            yield Site("press_" + text.lower(), key, ("press",), (0, 0, 1))
    elif line == "access_pad":
        display_width = 0.528 * w
        display_depth = 0.666 * space
        for side in (-1, 1):
            yield from row(
                3,
                0.041 * w,
                B(light, 0.014 * w, 0.122 * d, 0.08 * h, side * 0.349 * w, center, 0.674 * h),
            )
    elif line == "pin_pad":
        yield from row(
            2, 0.883 * w, B(coat, 0.067 * w, 0.598 * d, 0.352 * h, y=-0.157 * d, z=0.648 * h)
        )
    elif line == "control_pad":
        display_width = 0.48 * w
        x = -0.156 * w
        for i, paint in enumerate((red, green)):
            yield rod(paint, "z", 0.229 * h, 0.117 * w, (0.204 + 0.15 * i) * w, center, 0.681 * h)
    elif line == "numeric_pad":
        x = -0.292 * w
        display_width = 0.268 * w
        yield rod(light, "z", 0.171 * h, 0.05 * w, -0.102 * w, center, 0.682 * h)
    yield B(
        steel, display_width + 0.048 * w, display_depth + 0.024 * d, 0.246 * h, x, center, 0.676 * h
    )
    # The top lip protects the printed display when the unit is face down.
    yield B(
        slate,
        display_width + 0.048 * w,
        0.026 * d,
        0.257 * h,
        x,
        center + display_depth / 2 + 0.012 * d,
        0.743 * h,
    )
    yield B(screen, display_width, display_depth, 0.127 * h, x, center, 0.842 * h, "readout")
    yield label("readout", _STATUS[line], style="display", size=(0.862, 0.72))
