"""Bench tools with separate working ends, finger clearances and pickup surfaces."""

from ..construction import Block as B
from ..construction import iron, rod, row, steel, white
from .parts import grip, light, rounded, shaped


def pliers(w, d, h, coat, n, line):
    """Closed rigid tools. The handles and jaws both run into the pivot boss."""
    nose = n * w / 100
    pivot = 0.425 * w - nose
    handle = pivot + 0.432 * w

    def sleeve(side):
        return shaped(
            coat,
            handle,
            0.29 * d,
            h,
            (
                (0, 0.51, 0.57, 0.38),
                (0.04, 0.92, 0.94, 0.37),
                (0.12, 1, 1, 0.39),
                (0.51, 0.94, 0.927, 0.41, side * 0.03, 0),
                (0.81, 0.78, 0.85, 0.402, -side * 0.098, 0),
                (0.9, 1, 1, 0.35),
                (0.958, 1, 1, 0.35),
                (1, 0.75, 0.81, 0.34, -side * 0.12, 0),
            ),
            (handle - w) / 2,
            side * 0.355 * d,
            axis="x",
        )

    yield from grip(sleeve(-1), opposite=sleeve(1))
    hub = min(0.168 * w, 0.511 * d)
    yield rod(steel, "z", 0.74 * h, hub, pivot, 0, 0.12 * h)
    yield rod(iron, "z", 0.13 * h, 0.7 * hub, pivot, 0, 0.827 * h)
    yield rod(steel, "z", 0.068 * h, 0.405 * hub, pivot, 0, 0.924 * h)
    yield B(iron, 0.25 * hub, 0.054 * hub, 0.021 * h, pivot, 0, 0.979 * h)
    # Width at the tip and height of the ground faces relative to the joint.
    tip, face = {
        "long_nose_pliers": (0.21, 0.33),
        "chain_nose_pliers": (0.15, 0.29),
        "jewelers_pliers": (0.092, 0.19),
        "precision_pliers": (0.11, 0.24),
        "flat_nose_pliers": (0.71, 0.855),
        "linesman_pliers": (0.83, 0.862),
        "combination_pliers": (0.56, 0.73),
        "gripping_pliers": (0.58, 0.68),
        "groove_pliers": (0.44, 0.816),
        "crimping_pliers": (0.93, 0.88),
    }[line]
    for side in (-1, 1):
        yield shaped(
            steel,
            0.166 * w,
            0.459 * d,
            0.54 * h,
            (
                (0, 0.414, 0.84, 0.13, side * 0.255, 0),
                (0.43, 0.439, 1, 0.12, side * 0.198, 0),
                (0.79, 0.589, 1, 0.17, -side * 0.14, 0),
                (1, 0.517, 1, 0.16, -side * 0.24, 0),
            ),
            pivot - 0.077 * w,
            side * 0.228 * d,
            0.222 * h,
            axis="x",
        )
        span = 0.236 * d
        length = nose + 0.054 * w
        # Profile the inside of the combination jaws for tubing, and cut
        # three separate compression seats into the crimping die.
        stations = [(0, 1, 1, 0.15), (0.193, 1, 1, 0.15)]
        if line in ("combination_pliers", "gripping_pliers", "groove_pliers"):
            for t, relief in (
                (0.26, 0.03),
                (0.3, 0.27),
                (0.39, 0.46),
                (0.49, 0.49),
                (0.56, 0.27),
                (0.6, 0.03),
            ):
                stations.append((t, 1 - relief, 1, 0.067, side * relief / 2, 0))
        elif line == "crimping_pliers":
            for i in range(3):
                x = 0.24 + 0.214 * i
                cut = 0.484 - 0.092 * i
                stations.extend(
                    (
                        (x, 1, 1, 0.07),
                        (x + 0.037, 1 - cut, 1, 0.07, side * cut / 2, 0),
                        (x + 0.109, 1 - cut, 1, 0.07, side * cut / 2, 0),
                        (x + 0.146, 1, 1, 0.07),
                    )
                )
        stations.append((1, tip, face, 0.11, side * (tip - 1) / 2, 0))
        yield shaped(
            steel,
            length,
            span,
            0.686 * h,
            stations,
            (w - length) / 2,
            side * (0.022 * d + span / 2),
            0.157 * h,
            "jaw_left" if side < 0 else "jaw_right",
            axis="x",
        )
        if line in ("combination_pliers", "linesman_pliers", "groove_pliers", "gripping_pliers"):
            yield from row(
                6,
                0.049 * length,
                B(
                    iron,
                    0.023 * length,
                    0.024 * d,
                    0.44 * h,
                    w / 2 - 0.168 * length,
                    side * 0.016 * d,
                    0.28 * h,
                ),
            )


def _vial(x, axis, span, h):
    # A cylindrical spirit vial, bubble and two reading rings seated in a bezel.
    diameter = 0.22 * h
    yield rod(light, axis, span, diameter * 0.92, x, 0, 0.784 * h)
    yield rod(white, axis, span * 0.186, diameter * 0.964, x, 0, 0.781 * h)
    yield from row(2, 0.317 * span, rod(iron, axis, 0.038 * span, diameter, x, 0, 0.78 * h), axis)
    yield from row(2, 0.978 * span, rod(iron, axis, 0.074 * span, diameter, x, 0, 0.78 * h), axis)


def levels(w, d, h, coat, n, line):
    taper = line == "torpedo_level"
    body = 0.72 * w if taper else 0.906 * w

    # Opposite machined reference faces leave the viewing windows free.
    def rail(side):
        return B(steel, body, 0.119 * d, 0.825 * h, 0, side * 0.4405 * d)

    yield from grip(rail(-1), opposite=rail(1))
    if line in ("beam_level", "frame_level"):
        # Open web with a flange at each edge. Leave through slots between
        # the vial supports so a hook can pick up the level.
        yield from row(2, 0.644 * d, B(coat, body, 0.144 * d, 0.688 * h), "y")
    elif line == "pipe_level":
        yield from row(2, 0.411 * d, B(coat, body, 0.405 * d, 0.506 * h, z=0.18 * h), "y")
    else:
        yield B(coat, body, 0.805 * d, 0.686 * h)
    for side in (-1, 1):
        cap = (w - body) / 2
        if taper:
            stations = [(0, 1, 1, 0.138), (0.67, 0.78, 0.97, 0.158), (1, 0.354, 0.78, 0.21)]
            if side < 0:
                stations = [(1 - t, a, b, c) for t, a, b, c in reversed(stations)]
            yield shaped(iron, cap, d, 0.916 * h, stations, side * (w - cap) / 2, axis="x")
        else:
            yield rounded(iron, cap, d, 0.94 * h, side * (w - cap) / 2)
    # The sight line for a wall or post is orthogonal to the one for a shelf.
    transverse = {
        "pocket_level": (),
        "torpedo_level": (0,),
        "beam_level": (2,),
        "box_level": (0, 3),
        "post_level": (0, 1),
        "mason_level": (0, 2),
        "pipe_level": (0, 1),
        "frame_level": (0, 2),
        "shelf_level": (),
        "utility_level": (1,),
    }[line]
    pitch = 0.907 * body / n
    for i in range(n):
        x = (i - (n - 1) / 2) * pitch
        vertical = i in transverse
        span = 0.528 * d if vertical else min(0.79 * d, 0.718 * pitch)
        pad = 0.762 * d if vertical else 0.536 * d
        length = min(0.928 * pitch, 0.39 * d) if vertical else span * 1.23
        yield rounded(coat, length, 0.786 * d, 0.47 * h, x, 0, 0.265 * h)
        yield rounded(iron, length, pad, 0.096 * h, x, 0, 0.712 * h)
        yield from _vial(x, "y" if vertical else "x", span, h)
    if line == "post_level":
        yield B(coat, 0.516 * w, 0.109 * d, 0.175 * h, 0, 0.441 * d, 0.825 * h)
    elif line == "mason_level":
        # A short engraved rule on the front rail.
        for i in range(31):
            tick = 0.087 if i % 5 else 0.208
            yield B(
                iron,
                0.61,
                tick * d,
                0.02 * h,
                (i - 15) * w * 0.028,
                (-0.494 + tick / 2) * d,
                0.817 * h,
            )
    elif line == "utility_level":
        # Replaceable timber stock retained by two through fasteners.
        for side in (-1, 1):
            yield rod(steel, "z", 0.068 * h, 0.193 * d, side * 0.156 * w, 0, 0.674 * h)
            yield B(iron, 0.113 * d, 0.019 * d, 0.02 * h, side * 0.156 * w, 0, 0.733 * h)
