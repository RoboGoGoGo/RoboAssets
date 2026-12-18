"""Rigid cases, in their closed position, with a clear bridge for a gripper."""

from ..construction import Block as B
from ..construction import green, iron, rod, row, rubber, steel, white
from .parts import grip, rounded, shaped, tube


def _clasp(x, d, h, seam, width):
    # The lever captures a keeper on the lid. Its pin spans both ears.
    yield B(steel, width, 0.046 * d, 0.241 * h, x, -0.455 * d, seam - 0.135 * h)
    yield B(iron, 0.718 * width, 0.04 * d, 0.15 * h, x, -0.48 * d, seam - 0.056 * h)
    yield rod(steel, "x", width, 0.041 * d, x, -0.478 * d, seam - 0.073 * h)


def _trays(w, d, h, coat, layers):
    pitch = 0.531 * h / layers
    for i in range(layers):
        bottom = 0.063 * h + i * pitch
        yield B(iron, 0.944 * w, 0.872 * d, pitch * 0.11, 0, 0, bottom)
        yield rounded(
            coat, 0.981 * w, 0.907 * d, pitch * 0.89, 0, 0, bottom + pitch * 0.11, corner=0.053
        )
    for side in (-1, 1):
        for end in (-1, 1):
            x = side * (0.499 * w - 0.028 * d)
            y = end * 0.211 * d
            # Cantilever links, one at each corner with a pivot on each tray.
            yield tube(
                steel,
                (x, y - 0.091 * d, 0.063 * h + 0.5 * pitch),
                (x, y + 0.091 * d, 0.594 * h - 0.5 * pitch),
                0.056 * d,
            )
            for j in range(layers):
                yield rod(
                    iron,
                    "x",
                    0.032 * w,
                    0.064 * d,
                    side * 0.484 * w,
                    y + 0.182 * d * (j / (layers - 1) - 0.5),
                    0.063 * h + (j + 0.5) * pitch - 0.032 * d,
                )


def toolboxes(w, d, h, coat, n, line):
    # Depth includes the hinge barrels and front clasps. The common handle
    # leaves a physical opening in L1 between its two supports.
    seam = 0.594 * h
    roof = 0.774 * h
    latch = 0.089 * w
    if line in ("tackle_box", "sewing_box"):
        yield rounded(coat, w, 0.90 * d, 0.063 * h, corner=0.051)
        yield from _trays(w, d, h, coat, 2 if line == "tackle_box" else 3)
    else:
        yield rounded(coat, w, 0.88 * d, seam, corner=0.093 if line == "first_aid_box" else 0.052)
    yield B(iron, 0.993 * w, 0.89 * d, 0.032 * h, z=seam)
    if line in ("mechanic_box", "site_toolbox"):
        ridge = 0.544 if line == "mechanic_box" else 0.761
        yield shaped(
            coat,
            w,
            0.912 * d,
            0.148 * h,
            (
                (0, 1, 1, 0.04),
                (0.274, 1, 1, 0.04),
                (0.891, 0.998, ridge + 0.063, 0.041),
                (1, 0.982, ridge, 0.05),
            ),
            z=0.626 * h,
        )
    else:
        yield rounded(coat, 0.996 * w, 0.90 * d, 0.148 * h, z=0.626 * h, corner=0.071, lip=0.112)
    for i in range(n):
        x = 0.862 * w * ((i + 0.5) / n - 0.5)
        yield from _clasp(x, d, h, seam, latch)
    for sign in (-1, 1):
        yield rod(steel, "x", 0.173 * w, 0.084 * d, sign * 0.284 * w, 0.458 * d, seam - 0.026 * d)
        yield B(iron, 0.082 * w, 0.166 * d, 0.068 * h, sign * 0.172 * w, 0, roof)
        yield B(steel, 0.054 * w, 0.097 * d, 0.13 * h, sign * 0.172 * w, 0, 0.824 * h)
    yield from grip(
        rounded(rubber, 0.408 * w, 0.136 * d, 0.109 * h, z=0.891 * h, corner=0.19, lip=0.16)
    )

    if line == "mechanic_box":
        for i in range(2):
            z = (0.054 + i * 0.206) * h
            yield B(iron, 0.891 * w, 0.016 * d, 0.189 * h, 0, -0.444 * d, z)
            yield B(coat, 0.861 * w, 0.016 * d, 0.153 * h, 0, -0.455 * d, z + 0.014 * h)
            yield B(steel, 0.593 * w, 0.047 * d, 0.048 * h, 0, -0.476 * d, z + 0.089 * h)
    elif line == "tackle_box":
        # Shallow organizers moulded into the lid to either side of the handle.
        for sign in (-1, 1):
            x = sign * 0.344 * w
            yield rounded(iron, 0.217 * w, 0.676 * d, 0.052 * h, x, 0, roof)
            yield from row(
                4, 0.152 * d, B(white, 0.178 * w, 0.132 * d, 0.028 * h, x, 0, 0.819 * h), "y"
            )
    elif line == "art_supply_box":
        yield B(steel, 0.927 * w, 0.837 * d, 0.021 * h, z=roof)
        for sign in (-1, 1):
            yield from row(
                3,
                0.073 * d,
                rod(coat, "x", 0.837 * w, 0.067 * d, 0, sign * 0.281 * d, 0.789 * h),
                "y",
            )
            yield rod(iron, "z", 0.03 * h, 0.089 * d, sign * 0.349 * w, 0, 0.795 * h)
    elif line == "first_aid_box":
        # Inlaid first-aid sign and a green, continuous sealing strip.
        yield B(green, 0.998 * w, 0.915 * d, 0.052 * h, z=0.51 * h)
        span = min(0.411 * h, 0.423 * w)
        yield B(green, span, 0.039 * d, span, 0, -0.453 * d, 0.245 * h - span / 2)
        yield B(
            white, 0.705 * span, 0.023 * d, 0.203 * span, 0, -0.48 * d, 0.245 * h - 0.1015 * span
        )
        yield B(
            white, 0.203 * span, 0.025 * d, 0.705 * span, 0, -0.48 * d, 0.245 * h - 0.3525 * span
        )
    elif line == "instrument_case":
        # Flight case with an extrusion around each half and metal corners.
        for z in (0.018, 0.512, 0.715):
            yield B(steel, 0.997 * w, 0.922 * d, 0.047 * h, z=z * h)
        for sign in (-1, 1):
            for side in (-1, 1):
                for z in (0, 0.648):
                    yield rounded(
                        steel,
                        0.108 * w,
                        0.131 * d,
                        0.13 * h,
                        sign * 0.446 * w,
                        side * 0.411 * d,
                        z * h,
                        corner=0.218,
                    )
    elif line == "electrical_box":
        for sign in (-1, 1):
            yield from row(
                6,
                0.114 * d,
                B(iron, 0.081 * w, 0.047 * d, 0.042 * h, sign * 0.347 * w, 0, roof),
                "y",
            )
            yield rod(iron, "y", 0.061 * d, 0.175 * h, sign * 0.32 * w, -0.464 * d, 0.162 * h)
            yield rod(rubber, "y", 0.026 * d, 0.113 * h, sign * 0.32 * w, -0.487 * d, 0.193 * h)
    elif line in ("repair_kit", "field_case", "site_toolbox"):
        for sign in (-1, 1):
            for side in (-1, 1):
                yield rounded(
                    rubber,
                    0.083 * w,
                    0.147 * d,
                    0.745 * h,
                    sign * 0.4585 * w,
                    side * 0.395 * d,
                    corner=0.22,
                )
            if line == "field_case":
                # Stacking ribs and pressure relief valve on the front wall.
                yield from row(
                    3,
                    0.069 * w,
                    B(coat, 0.035 * w, 0.731 * d, 0.072 * h, sign * 0.337 * w, 0, roof),
                )
                yield B(coat, 0.065 * w, 0.927 * d, 0.507 * h, sign * 0.147 * w, 0, 0.043 * h)
            elif line == "site_toolbox":
                yield B(iron, 0.193 * w, 0.532 * d, 0.062 * h, sign * 0.347 * w, 0, roof)
                yield B(
                    iron, 0.142 * w, 0.052 * d, 0.318 * h, sign * 0.2155 * w, -0.463 * d, 0.163 * h
                )
        if line == "repair_kit":
            for z in (0.134, 0.243, 0.352):
                yield B(coat, 0.674 * w, 0.918 * d, 0.044 * h, z=z * h)
        if line == "field_case":
            yield rod(iron, "y", 0.047 * d, 0.148 * h, 0, -0.457 * d, 0.171 * h)
            yield rod(steel, "y", 0.027 * d, 0.089 * h, 0, -0.485 * d, 0.201 * h)
