"""Loudspeaker cabinets. Driver elevations and clearances refer to the baffle."""

from ..construction import Block as B
from ..construction import iron, red, rod, row, rubber, steel
from .parts import amber, grip, lathe, light, rounded, shaped, slate


def _driver(d, z, dia, cone):
    # Surround, sloping diaphragm and dust cap. The axis points into the
    # cabinet, so the low end of the profile is closest to the listener.
    bottom = z - dia / 2
    yield rod(iron, "y", 0.027 * d, dia, 0, -0.466 * d, bottom)
    yield lathe(
        cone,
        0.887 * dia,
        0.027 * d,
        (
            (0.667, 0),
            (0.623, 0.253),
            (0.149, 0.839),
            (0, 0.917),
            (0.078, 0.968),
            (0.228, 1),
            (0.538, 0.991),
            (0.767, 0.938),
            (1, 0.888),
            (1, 0),
        ),
        0,
        -0.4865 * d,
        z - 0.4435 * dia,
        axis="y",
    )
    yield lathe(
        rubber,
        0.308 * dia,
        0.019 * d,
        ((0, 0), (0.061, 0.458), (0.31, 0.837), (0.716, 1), (1, 1), (1, 0)),
        0,
        -0.4895 * d,
        z - 0.154 * dia,
        axis="y",
    )


def speakers(w, d, h, coat, n, line):
    # (height, maximum diameter in cabinet widths, available height).
    drivers = {
        "bookshelf_speaker": ((0.388, 0.792, 0.523), (0.796, 0.396, 0.211)),
        "desk_speaker": ((0.596, 0.793, 0.592),),
        "monitor_speaker": ((0.375, 0.852, 0.521), (0.817, 0.463, 0.222)),
        "portable_speaker": ((0.475, 0.729, 0.635),),
        "outdoor_speaker": ((0.354, 0.735, 0.465), (0.757, 0.568, 0.302)),
        "tower_speaker": ((0.248, 0.816, 0.274), (0.565, 0.816, 0.274), (0.842, 0.442, 0.152)),
        "satellite_speaker": ((0.6, 0.719, 0.549),),
        "stage_speaker": ((0.328, 0.847, 0.461), (0.772, 0.516, 0.279)),
        "column_speaker": ((0.248, 0.673, 0.218), (0.512, 0.673, 0.218), (0.776, 0.673, 0.218)),
        "mini_subwoofer": ((0.53, 0.885, 0.708),),
    }[line]
    if len(drivers) != n:
        raise ValueError(f"Unexpected driver count for {line}")
    portable = line == "portable_speaker"
    radius = (
        0.266 if line in ("portable_speaker", "outdoor_speaker", "satellite_speaker") else 0.062
    )
    base = 0.136 if line == "satellite_speaker" else 0.058
    if line == "satellite_speaker":
        yield rod(steel, "z", 0.047 * h, 0.824 * min(w, d), 0, 0, 0)
        yield rod(iron, "z", 0.108 * h, 0.227 * w, 0, 0, 0.041 * h)
    else:
        yield rounded(rubber, w if line == "tower_speaker" else 0.887 * w, 0.828 * d, base * h)
    body = 0.932 * w if line == "stage_speaker" else w
    top = 0.928 if portable else 1
    yield from grip(
        rounded(coat, body, 0.907 * d, (top - base) * h, 0, 0.0055 * d, base * h, corner=radius),
        "x",
    )
    if line in ("stage_speaker", "mini_subwoofer", "monitor_speaker"):
        yield B(slate, 0.921 * w, 0.02 * d, 0.871 * h, 0, -0.452 * d, 0.084 * h)
        for sign in (-1, 1):
            for level in (0.124, 0.909):
                yield rod(
                    steel,
                    "y",
                    0.016 * d,
                    0.042 * w,
                    0.414 * w * sign,
                    -0.465 * d,
                    level * h - 0.021 * w,
                )
    else:
        yield shaped(
            slate,
            0.856 * w,
            0.021 * d,
            (0.84 - base) * h,
            ((0, 0.993, 0.994, 0.11), (1, 1, 1, 0.11)),
            0,
            -0.452 * d,
            (base + 0.052) * h,
            axis="y",
        )
    for i, (level, width, height) in enumerate(drivers):
        cone = (
            steel
            if i == 0 and line in ("monitor_speaker", "bookshelf_speaker", "desk_speaker")
            else slate
        )
        yield from _driver(d, level * h, min(width * w, height * h), cone)
    if line == "desk_speaker":
        for sign in (-1, 1):
            yield rod(
                steel,
                "y",
                0.048 * d,
                0.124 * w,
                sign * 0.187 * w,
                -0.473 * d,
                0.181 * h - 0.062 * w,
            )
        yield rod(light, "y", 0.025 * d, 0.031 * w, 0, -0.464 * d, 0.169 * h)
    elif portable:
        yield rounded(rubber, 0.794 * w, 0.456 * d, 0.046 * h, 0, 0, 0.928 * h)
        yield from row(3, 0.181 * w, rod(steel, "z", 0.026 * h, 0.097 * w, 0, 0, 0.974 * h))
        yield B(light, 0.313 * w, 0.016 * d, 0.026 * h, 0, -0.466 * d, 0.834 * h)
    elif line == "monitor_speaker":
        yield B(rubber, 0.531 * w, 0.021 * d, 0.042 * h, 0, -0.463 * d, 0.649 * h)
        yield rod(amber, "y", 0.025 * d, 0.029 * w, 0.362 * w, -0.466 * d, 0.804 * h)
    elif line == "outdoor_speaker":
        for side in (-1, 1):
            yield B(steel, 0.059 * w, 0.05 * d, 0.743 * h, side * 0.386 * w, -0.456 * d, 0.141 * h)
        yield from row(
            9, 0.08 * h, B(iron, 0.819 * w, 0.019 * d, 0.016 * h, 0, -0.489 * d, 0.51 * h), "z"
        )
    elif line == "stage_speaker":
        for side in (-1, 1):
            yield B(iron, 0.033 * w, 0.284 * d, 0.241 * h, side * 0.467 * w, 0.043 * d, 0.628 * h)
            yield B(steel, 0.066 * w, 0.227 * d, 0.051 * h, side * 0.467 * w, 0.043 * d, 0.776 * h)
    # The back plate and the terminal pair share the last 4.1% of the depth.
    yield B(iron, 0.379 * w, 0.028 * d, 0.123 * h, 0, 0.462 * d, 0.215 * h)
    for side, colour in ((-1, rubber), (1, red)):
        yield rod(
            colour, "y", 0.029 * d, 0.073 * w, side * 0.087 * w, 0.4855 * d, 0.275 * h - 0.0365 * w
        )
    if line in ("tower_speaker", "column_speaker"):
        yield B(steel, 0.918 * w, 0.899 * d, 0.046 * h, 0, 0, 0.047 * h)
    elif line == "mini_subwoofer":
        yield B(rubber, 0.61 * w, 0.019 * d, 0.054 * h, 0, -0.467 * d, 0.103 * h)
