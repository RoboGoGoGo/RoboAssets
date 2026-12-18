"""Closed books and pads, including wire loops and inset signatures."""

from math import cos, sin, tau

from ..construction import Block as B
from ..construction import fabric, linen, steel
from .parts import grip, label, lathe, paper, rounded


def _loop(diameter, x, y, z, axis):
    wire = min(1.82, 0.135 * diameter)
    radius = diameter / 2
    # A wire loop around the binding, with a continuous opening down its axis.
    profile = [
        (0.5 + 0.5 * sin(tau * i / 12), 1 - (wire / 2) / radius * (1 - cos(tau * i / 12)))
        for i in range(12)
    ]
    yield lathe(steel, diameter, wire, (*profile, profile[0]), x, y, z, axis=axis)


def stationery(w, d, h, coat, n, line):
    spiral = line in (
        "sketchbook@stock",
        "planner",
        "music_notebook",
        "recipe_book",
        "lab_notebook",
    )
    topbound = line in ("desk_planner", "memo_pad", "sketchbook")
    strap = line in ("pocket_diary", "field_journal", "travel_diary", "planner")
    tabs = line in (
        "address_book",
        "address_book@stock",
        "sample_book",
        "recipe_book@stock",
        "planner",
    )
    cloth = linen if sum(coat.finish.rgb) < 420 else fabric
    # Overhanging covers, a rounded cloth spine and individual page blocks.
    margin = 0.46 * h if spiral or topbound else 0.084 * w
    x = 0 if topbound else margin / 2
    y = -margin / 2 if topbound else 0
    cw = w - 2.9 * x if tabs else w - 2 * x
    if tabs:
        x -= 0.45 * x
    cd = d + 2 * y
    cover = min(0.113 * h, 2.72)
    top = h * 0.88 if spiral or topbound else h - 0.96
    yield rounded(coat, cw, cd, cover, x, y, 0, "back", corner=0.041, lip=0.143)
    yield rounded(coat, cw, cd, cover, x, y, top - cover, "cover", corner=0.042, lip=0.143)
    # Place the grasp in the centre of the exposed page edge, clear of tabs.
    count = 3 if h < 25 else 5
    thick = (top - 2 * cover) / count
    for i in range(count):
        pages = rounded(
            paper,
            cw * (0.968 - i % 2 * 0.014),
            cd * (0.963 - i % 2 * 0.012),
            thick,
            x,
            y,
            cover + i * thick,
            corner=0.028,
            lip=0.114,
        )
        if i == count // 2:
            yield from grip(pages, "x" if topbound else "y")
        else:
            yield pages
    if spiral or topbound:
        pitch = (cw if topbound else cd) * 0.853
        rings = max(5, round(pitch / 15))
        for i in range(rings):
            offset = pitch * ((i + 0.5) / rings - 0.5)
            if topbound:
                yield from _loop(h, offset, (d - h) / 2, 0, "x")
            else:
                yield from _loop(h, (h - w) / 2, offset, 0, "y")
    else:
        yield rounded(
            cloth,
            margin * 1.39,
            d,
            top,
            -w / 2 + margin * 0.695,
            0,
            0,
            "spine",
            corner=0.26,
            lip=0.082,
        )
        if strap:
            # Elastic keeper seats in two crimped anchors.
            yield B(cloth, 0.046 * w, cd, h - top, 0.356 * w, y, top, "keeper")
            for side in (-1, 1):
                yield B(steel, 0.06 * w, 0.041 * cd, 0.789, 0.356 * w, y + side * 0.461 * cd, top)
        else:
            for side in (-1, 1):
                # Folded metal protectors sit over both fore-edge corners.
                yield B(
                    steel,
                    cw * 0.105,
                    cd * 0.029,
                    h - top,
                    x + cw * 0.446,
                    y + side * cd * 0.48,
                    top,
                )
                yield B(
                    steel,
                    cw * 0.024,
                    cd * 0.062,
                    h - top,
                    x + cw * 0.486,
                    y + side * cd * 0.434,
                    top,
                )
    if tabs:
        edge = x + cw / 2
        colors = (cloth, coat, paper)
        for i in range(n + 2):
            height = cover + (i + 0.5) * (top - 2 * cover) / (n + 2)
            yield B(
                colors[i % 3],
                w / 2 - edge + 0.052 * cw,
                cd * 0.733 / (n + 2),
                0.77,
                (w / 2 + edge - 0.052 * cw) / 2,
                y + cd * 0.804 * (0.5 - (i + 0.5) / (n + 2)),
                height,
            )
    if line in ("field_journal@stock", "school_notebook", "ledger"):
        yield B(cloth, 0.047 * cw, cd, 0.614, x - cw * 0.431, y, top)
    if line == "photo_album":
        yield B(cloth, 0.653 * cw, 0.369 * cd, 0.624, x, y - cd * 0.121, top)
        yield B(paper, 0.596 * cw, 0.313 * cd, 0.281, x, y - cd * 0.121, top + 0.623)
    title = line.partition("@")[0].replace("_", " ").upper()
    yield rounded(
        paper,
        0.617 * cw,
        0.162 * cd,
        0.553,
        x - cw * 0.036,
        y + cd * 0.222,
        top,
        "title",
        corner=0.041,
    )
    yield label("title", title, style="paper", size=(0.96, 0.866))
    if line != "photo_album":
        for i in range(n):
            yield B(
                cloth,
                cw * (0.535 if line != "music_notebook" else 0.71),
                cd * 0.008,
                0.266,
                x - cw * 0.036,
                y + cd * (0.082 - i * 0.051),
                top,
            )
