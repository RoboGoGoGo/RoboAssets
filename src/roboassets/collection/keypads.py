"""Product key maps from the Space Gray Satechi and gray B0 Max top views.

Rows run from the rear edge to the user. Repeated tokens span adjacent
switch positions. A dot is an empty position, not a decimal key.
"""

import numpy as np

from .forms import _strip
from .housewares import corners

SLIM = (
    "clear / * backspace",
    "7 8 9 -",
    "4 5 6 +",
    "1 2 3 enter",
    "0 0 decimal enter",
)
EXTENDED = (
    "F13 F14 F15 esc tab = del",
    "prtscn home page_up clear / * -",
    "delete end page_down 7 8 9 +",
    ". . . 4 5 6 +",
    ". up . 1 2 3 enter",
    "left down right 0 0 decimal enter",
)
B0_MAX = (
    "knob esc del tab back",
    "M1 num_clear / * -",
    "M2 7 8 9 +",
    "M3 4 5 6 +",
    "M4 1 2 3 enter",
    "fn 0 0 decimal enter",
)


def _keys(rows):
    grid = [line.split() for line in rows]
    for j, row in enumerate(grid):
        for i, word in enumerate(row):
            if word == "." or (i and row[i - 1] == word) or (j and grid[j - 1][i] == word):
                continue
            across = int(row[i + 1 : i + 2] == [word])
            down = int(j + 1 < len(grid) and grid[j + 1][i] == word)
            yield word, i + across / 2, j + down / 2, across, down


def _rounded(w, d, r):
    # Sample all four radiused corners including their tangent points.
    angle = np.linspace(0, np.pi / 2, 7) + np.arange(4)[:, None] * np.pi / 2
    centers = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)]) * [w / 2 - r, d / 2 - r]
    return (centers[:, None, :] + r * np.stack([np.cos(angle), np.sin(angle)], axis=-1)).reshape(
        -1, 2
    )


def _deck(w, d, r, bottom, front, back):
    edge = _rounded(w, d, r)
    rings = []
    for inset, z, tilt in (
        (0.52, bottom, 0),
        (0, bottom + 0.52, 0),
        (0, front - 0.4, 1),
        (0.16, front - 0.1, 1),
        (0.46, front, 1),
    ):
        xy = edge * [1 - 2 * inset / w, 1 - 2 * inset / d]
        rings.append(np.c_[xy, z + tilt * (back - front) * (0.5 + xy[:, 1] / d)])
    return _strip(rings, ends=True)


def _cap(x, y, z, w, d, r, h, slope, dish):
    # A stepped skirt, rolled shoulder and a shallow finger dish. The key
    # and its surrounding reveal follow the same incline as the deck.
    edge = _rounded(w, d, r)
    rings = []
    for inset, level in ((0.1, 0), (0, 0.15), (0, 0.58), (0.18, 0.87), (0.57, 1)):
        xy = edge * [1 - 2 * inset / w, 1 - 2 * inset / d]
        rings.append(np.c_[xy, h * level + slope * xy[:, 1]])
    if dish:
        for scale, drop in ((0.82, 0.05), (0.66, 0.2), (0.45, 0.33), (0.24, 0.39)):
            xy = edge * scale
            rings.append(np.c_[xy, h - drop + slope * xy[:, 1]])
    pts, faces = _strip(rings, ends=True)
    return pts + [x, y, z], faces


def _dial(m, x, y, z):
    m.cylinder("steel", x, y, z + 0.42, 6.8, 1.25)
    m.cylinder("blackmetal", x, y, z + 1.3, 5.6, 1.6)
    # Recessed centre, narrow highlight on the lip and a dark cylindrical grip.
    m.turn(
        "29292b",
        x,
        y,
        z + 1.7,
        [
            (0, 0),
            (5.45, 0),
            (5.85, 0.32),
            (5.85, 8.84),
            (5.66, 9.08),
            (5, 9.08),
            (4.48, 8.99),
            (3, 8.67),
            (1.5, 8.51),
            (0, 8.47),
        ],
        sides=64,
    )


def build_keypad(m, v):
    b0 = v.form == "b0_max"
    extended = v.form == "extended_pad"
    w, d = v.width, v.depth
    if b0:
        layout = B0_MAX
        x0, y0, pitch = -38, 45, 19
        bottom, front, back, r = 2, 7, 13, 12
        size, lift = 16.45, 2.45
    elif extended:
        layout = EXTENDED
        x0, y0, pitch = -61.1, 45.6, 18.6
        bottom, front, back, r = 0.52, 4.1, 9.15, 5.3
        size, lift = 16.0, 1.52
    else:
        layout = SLIM
        x0, y0, pitch = -28.2, 28.5, 18.8
        bottom, front, back, r = 0.45, 2.4, 7.55, 4.6
        size, lift = 16.25, 1.16
    slope = (back - front) / d

    def height(y):
        return (front + back) / 2 + slope * y

    m.sculpt(
        v.coat if b0 else "space_gray",
        _deck,
        w,
        d,
        r,
        bottom,
        front,
        back,
        legend=(v.form, "SATECHI") if layout is SLIM else None,
    )
    for x, y in corners(w - 19, d - 17):
        m.cylinder("rubber", x, y, bottom * 0.55, 3.5, bottom * 1.1)
    for key, i, j, across, down in _keys(layout):
        x = x0 + i * pitch
        if extended and i >= 3:
            x += 10.5
        y = y0 - j * (18.2 if extended else pitch)
        z = height(y)
        width = size + pitch * across
        depth = size + (18.2 if extended else pitch) * down
        radius = 2.1 if b0 else 1.75
        m.sculpt(
            "0c0d10",
            _cap,
            x,
            y,
            z - 0.24,
            width + 0.86,
            depth + 0.86,
            radius + 0.38,
            0.46,
            slope,
            False,
        )
        if key == "knob":
            m.sculpt(v.coat, _cap, x, y, z + 0.09, width, depth, radius, 0.4, slope, False)
            _dial(m, x, y, z + 0.42)
        else:
            m.sculpt(
                v.accent,
                _cap,
                x,
                y,
                z + 0.08,
                width,
                depth,
                radius,
                lift,
                slope,
                b0,
                legend=(v.form, key),
            )

    # Rear connections and power switch, with the front edge facing -Y.
    z = (bottom + back) / 2
    if b0:
        m.box("50545e", 0, d / 2, z, 81, 5, 6, 1.5)
        for x in (-7, 8, 23):
            m.cylinder("screen", x, 57, height(57), 0.72, 0.45)
        m.box("black", 15, d / 2 + 2, z, 9, 1.5, 3)
        m.box("iron", 17, d / 2 + 2.9, z, 4, 1, 2.5)
    else:
        m.box("screen", w * 0.29, d / 2, z, 13, 0.65, 1.6)
        m.cylinder("screen", -w * 0.265, d / 2, z, 1.04, 1.1, "y")
        m.box("iron", -w * 0.36, d / 2, z, 5, 1, 2.2)
        m.box("6d9941", -w * 0.35, d / 2 + 0.5, z, 2, 1, 1.3)
        if not extended:
            m.cylinder("screen", 31, 40, height(40), 0.76, 0.42)
    edge = d / 2 + (2.5 if b0 else 0)
    m.box("iron", 0, edge, z, 9, 0.8, 3, 0.39)
    m.box("070708", 0, edge + 0.39, z, 7.8, 0.45, 2.4)
    m.box("88898a", 0, edge + 0.6, z, 5.5, 0.25, 0.65)


def draw_legend(draw, label, form, text, width, height):
    """Print the key legends at consistent physical sizes, including multi-unit keys."""
    x, y = width / 2, height / 2
    ink = "#ececed"
    if form == "b0_max" and text not in ("enter", "+", "num_clear"):
        # These caps carry the main glyph above the dish centre, with
        # secondary wireless legends on the lower right of the top row.
        label(x, 52, "." if text == "decimal" else text, 31 if len(text) == 1 else 27)
        if text in ("esc", "del", "tab"):
            draw.line(
                [(93, 100), (111, 116), (102, 123), (102, 94), (111, 101), (93, 118)],
                fill=ink,
                width=3,
            )
        elif text == "back":
            for r in (6, 12, 18):
                draw.arc((102 - r, 119 - r, 102 + r, 119 + r), 225, 315, fill=ink, width=3)
        elif text == "5":
            draw.rounded_rectangle((59, 123, 89, 127), radius=2, fill="#131315")
    elif text == "SATECHI":
        label(x, 94, "S A T E C H I", 32, "#3b3b40")
    elif text in ("up", "down", "left", "right"):
        dx, dy = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}[text]
        draw.polygon(
            [(x + dx * t - dy * u, y + dy * t + dx * u) for t, u in ((11, 0), (-8, -12), (-8, 12))],
            fill=ink,
        )
    elif text in ("backspace", "delete"):
        if text == "delete":
            label(x, y + 17, "delete", 23)
            y -= 17
        r = 19 if text == "backspace" else 11
        draw.line(
            [
                (x + a * r, y + b * r)
                for a, b in [(-1.7, 0), (-0.7, -1), (1.6, -1), (1.6, 1), (-0.7, 1), (-1.7, 0)]
            ],
            fill=ink,
            width=3,
        )
        for sign in (-1, 1):
            draw.line(
                (x - 0.2 * r, y + sign * 0.44 * r, x + 0.7 * r, y - sign * 0.44 * r),
                fill=ink,
                width=3,
            )
    elif "_" in text:
        first, second = text.split("_")
        label(x, y - 14, first, 24)
        label(x, y + 14, second, 24)
    elif text == "enter":
        label(x, height - 34, text, 24)
    elif text.startswith("F"):
        label(x, height - 30, text, 18)
    elif text == "decimal":
        draw.ellipse((x - 4, y + 9, x + 4, y + 17), fill=ink)
    else:
        label(x, y, text, 43 if len(text) == 1 else 24)
