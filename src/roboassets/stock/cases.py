"""Closed protective equipment cases, zip pouches and compartment boxes."""

from ..construction import Block as B
from ..construction import rod, row, steel, white
from .parts import grip, label, rounded, shaped, slate


def _zip(w, d, h, coat, n, line):
    soft = line in ("pencil_case", "brush_case", "cable_case@stock", "camera_case@stock")
    corner = 0.241 if soft else 0.386
    seam = h * (0.69 if line == "camera_case@stock" else 0.514)
    yield from grip(
        shaped(
            coat,
            w,
            d * 0.926,
            seam,
            (
                (0, 0.826, 0.739, corner),
                (0.126, 0.963, 0.89, corner),
                (0.459, 1, 1, corner),
                (0.871, 1, 1, corner),
                (1, 0.989, 0.992, corner),
            ),
        ),
        "x",
    )
    yield rounded(
        slate, w * 0.993, d * 0.94, 0.066 * h, z=seam - h * 0.021, name="welt", corner=corner
    )
    yield shaped(
        coat,
        w,
        d * 0.93,
        h - seam - 0.031 * h,
        (
            (0, 0.979, 0.982, corner),
            (0.094, 1, 1, corner),
            (0.471, 0.992, 0.971, corner),
            (0.823, 0.912, 0.827, corner),
            (1, 0.741, 0.639, corner),
        ),
        z=seam + 0.031 * h,
        name="lid",
    )
    x = w * 0.237 if soft else 0
    if soft:
        # A zip slider and a stamped pull with a raised grip.
        yield B(steel, n * 0.487, 0.104 * d, 0.12 * h, x, -0.448 * d, seam - 0.049 * h, "zip")
        yield rounded(
            steel, n, 0.041 * d, 0.073 * h, x - n * 0.443, -0.474 * d, seam - 0.029 * h, "pull"
        )
        yield B(
            slate, n * 0.464, d * 0.023, h * 0.043, x - n * 0.613, -d * 0.4885, seam - 0.016 * h
        )
    else:
        yield B(steel, n, d * 0.083, h * 0.18, 0, -d * 0.4585, seam - h * 0.088, "catch")
        yield rod(steel, "x", w * 0.51, d * 0.072, 0, d * 0.464, seam - h * 0.022)
    # Reserved clearance on the opposite side of the welt for the hinge or piping.
    if soft:
        yield rounded(
            slate, 0.331 * w, d * 0.071, 0.064 * h, 0, d * 0.4645, seam - 0.018 * h, "binding"
        )
    if line == "camera_case@stock":
        yield rounded(
            slate, 0.611 * w, d * 0.078, h * 0.542, 0, -0.444 * d, h * 0.081, "pocket", corner=0.203
        )
    elif line in ("pencil_case", "brush_case"):
        yield from row(
            2, 0.059 * h, B(slate, 0.626 * w, 0.013 * d, 0.022 * h, 0, -0.459 * d, 0.294 * h), "z"
        )


def cases(w, d, h, coat, n, line):
    if line in (
        "pencil_case",
        "glasses_case",
        "brush_case",
        "cable_case@stock",
        "camera_case@stock",
    ):
        yield from _zip(w, d, h, coat, n, line)
        return
    trays = line in ("craft_box", "hardware_case", "parts_case", "drill_bit_case")
    tub = line in ("storage_tote", "snack_box", "tea_chest")
    travel = line in ("travel_case", "microphone_case", "camera_case", "meter_case", "cable_case")
    seam = h * (0.53 if travel else 0.766 if tub else 0.685)
    body = shaped(
        coat,
        w,
        0.912 * d,
        seam,
        (
            (0, 0.834 if tub else 0.913, 0.851 if tub else 0.925, 0.068),
            (0.068, 0.882 if tub else 0.975, 0.89 if tub else 0.978, 0.087),
            (0.451, 1, 1, 0.076),
            (0.978, 1, 1, 0.076),
            (1, 0.972, 0.976, 0.073),
        ),
    )
    yield from grip(body, "x")
    yield rounded(
        slate, w * 0.992, 0.932 * d, 0.061 * h, z=seam - 0.016 * h, name="gasket", corner=0.077
    )
    roof = h * (0.819 if travel else 0.891 if trays else 0.931)
    yield rounded(
        coat,
        w,
        0.934 * d,
        roof - seam - h * 0.026,
        z=seam + h * 0.026,
        name="lid",
        corner=0.083,
        lip=0.095,
    )
    for side in (-1, 1):
        yield rod(steel, "x", w * 0.185, d * 0.079, side * 0.307 * w, 0.4605 * d, seam - 0.036 * d)
    count = 2 if travel or trays else 1
    for i in range(count):
        x = (i - (count - 1) / 2) * w * 0.53
        yield B(steel, n, d * 0.058, h * 0.259, x, -d * 0.465, seam - h * 0.137)
        yield B(slate, 0.794 * n, d * 0.034, h * 0.154, x, -d * 0.483, seam - h * 0.034)
    if travel:
        # Lifting handle with two pivots above a reinforced lid.
        for side in (-1, 1):
            yield B(steel, 0.078 * w, 0.117 * d, h * 0.135, side * w * 0.181, 0, roof - 0.006 * h)
        yield rounded(
            slate, w * 0.428, 0.107 * d, h * 0.077, 0, 0, 0.923 * h, "handle", corner=0.329
        )
        ribs = {
            "camera_case": 4,
            "meter_case": 3,
            "cable_case": 2,
            "microphone_case": 1,
            "travel_case": 5,
        }[line]
        for side in (-1, 1):
            for i in range(ribs):
                distance = 0.301 + 0.157 * (i + 0.5) / ribs
                yield rounded(
                    steel if line == "microphone_case" else coat,
                    w * 0.024,
                    d * 0.749,
                    h * 0.049,
                    side * w * distance,
                    0,
                    roof,
                    corner=0.291,
                )
        if line == "meter_case":
            for side in (-1, 1):
                for end in (-1, 1):
                    yield rounded(
                        slate,
                        w * 0.127,
                        d * 0.156,
                        h * 0.274,
                        side * w * 0.433,
                        end * d * 0.403,
                        0.022 * h,
                        corner=0.389,
                    )
        if line == "travel_case":
            yield B(white, 0.231 * w, 0.031 * d, h * 0.165, 0, -0.449 * d, 0.174 * h)
    elif trays:
        columns = {"hardware_case": 5, "drill_bit_case": 8, "craft_box": 3, "parts_case": 4}[line]
        for i in range(columns):
            width = 0.846 * w / columns
            x = (i - (columns - 1) / 2) * width
            yield rounded(
                slate, 0.957 * width, d * 0.553, h * 0.071, x, d * 0.113, roof, corner=0.089
            )
            yield rounded(
                coat,
                0.819 * width,
                d * 0.474,
                h * 0.059,
                x,
                d * 0.113,
                roof + 0.05 * h,
                corner=0.121,
            )
        yield rounded(white, w * 0.551, d * 0.139, h * 0.067, 0, -d * 0.289, roof, "plate")
        yield label("plate", line.replace("_", " ").upper(), style="paper")
    elif tub:
        if line == "tea_chest":
            yield from row(3, 0.298 * w, rounded(coat, w * 0.281, d * 0.81, h * 0.069, 0, 0, roof))
        elif line == "snack_box":
            yield rounded(white, w * 0.826, d * 0.788, h * 0.069, 0, 0, roof, corner=0.264)
        else:
            for side in (-1, 1):
                yield rounded(coat, w * 0.852, d * 0.068, h * 0.069, 0, side * d * 0.346, roof)
            for x in (-0.372, -0.208, 0.208, 0.372):
                yield B(coat, w * 0.041, d * 0.068, h * 0.576, x * w, -d * 0.423, h * 0.119)
    elif line == "watch_case":
        yield rounded(steel, w * 0.736, d * 0.678, h * 0.046, 0, 0, roof, corner=0.151)
        yield rounded(slate, w * 0.667, d * 0.553, h * 0.032, 0, 0, roof + 0.037 * h, corner=0.147)
    else:
        yield rounded(slate, 0.633 * w, d * 0.221, h * 0.044, 0, 0, roof, "plate")
        yield label("plate", line.replace("_", " ").upper())
        if line == "lens_case":
            yield rod(steel, "z", h * 0.069, d * 0.163, 0, d * 0.279, roof)
        else:
            yield from row(2, d * 0.621, B(coat, w * 0.852, d * 0.047, h * 0.069, 0, 0, roof), "y")
