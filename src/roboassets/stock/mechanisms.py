"""Single-axis task fixtures. Linear strokes in millimetres, pivots in radians."""

from dataclasses import replace
from math import cos, pi, sin

from ..construction import Block as B
from ..construction import Motion, brass, iron, rim, rod, row, rubber, steel, white, wood
from ..model import Site
from .parts import amber, lathe, light, rounded, slate


def _drive(
    action, axis, travel, grams, handle, *members, pivot=None, offset=(0, 0, 1), resistance=None
):
    """Use the actual moving grip for both the effort lever and the grasp site."""
    members = (replace(handle, name="handle"), *members)
    if resistance is None:
        resistance = 0.16 if pivot else 1.4
    yield Motion(action, axis, travel, grams, members, resistance, pivot)
    yield Site("control", "handle", ("grasp", action), offset)


def _foot(coat, w, d, height):
    yield rounded(coat, w, d, height, corner=0.092)
    for x in (-0.421 * w, 0.421 * w):
        yield from row(
            2, 0.78 * d, rod(steel, "z", 0.14 * height, 0.057 * min(w, d), x=x, z=height), "y"
        )


def _jaw(coat, w, d, h, n, side, face):
    yield rounded(
        coat, 0.185 * w, 0.717 * d, 0.407 * h, x=side * 0.333 * w, z=0.28 * h, corner=0.126
    )
    yield B(steel, 0.143 * w, 0.752 * d, 0.313 * h, x=side * 0.312 * w, z=0.687 * h)
    for y in (-0.247 * d, 0.247 * d):
        yield rod(steel, "x", 0.017 * w, 0.109 * h, x=side * 0.391 * w, y=y, z=0.789 * h)
        yield rod(iron, "x", 0.005 * w, 0.057 * h, x=side * 0.399 * w, y=y, z=0.815 * h)
    pad = B(rubber, 0.039 * w, 0.651 * d / n, 0.269 * h, x=side * 0.221 * w, z=0.707 * h)
    for i, part in enumerate(row(n, 0.726 * d / n, pad, "y")):
        yield replace(part, name=face) if i == n // 2 else part


def bench_vises(w, d, h, coat, n):
    yield from _foot(coat, w, d, 0.177 * h)
    front_rail, rear_rail = row(
        2, 0.381 * d, B(steel, 0.891 * w, 0.11 * d, 0.103 * h, z=0.177 * h), "y"
    )
    yield replace(front_rail, name="front_rail")
    yield replace(rear_rail, name="rear_rail")
    yield Site("bed", "front_rail", ("place",), (0, 0, 1))
    # Recess the spindle under the carriage. The crests are visual rings,
    # while a single prismatic joint models the jaw stroke.
    yield from row(2, 0.761 * w, B(iron, 0.062 * w, 0.173 * d, 0.103 * h, z=0.177 * h))
    profile = [(0, 0), (0, 0.79)]
    turns = round(0.74 * w / 6)
    for i in range(turns):
        profile.extend(((i + t) / turns, r) for t, r in ((0.23, 1), (0.57, 1), (0.8, 0.79)))
    profile.extend([(1, 0.79), (1, 0)])
    yield lathe(steel, 0.086 * h, 0.749 * w, profile, z=0.1855 * h, axis="x")
    fixed = tuple(_jaw(coat, w, d, h, n, -1, "fixed_pad"))
    moving = tuple(_jaw(coat, w, d, h, n, 1, "moving_pad"))
    yield from fixed
    stop = min(p.x - p.width / 2 for p in moving) - max(p.x + p.width / 2 for p in fixed)
    # A through bar has two rubber sleeves with exposed steel end stops.
    front, rear = row(
        2, 0.558 * d, rod(rubber, "y", 0.181 * d, 0.06 * w, x=0.46 * w, z=0.482 * h - 0.03 * w), "y"
    )
    yield from _drive(
        "clamp",
        (-1, 0, 0),
        stop,
        545,
        front,
        rear,
        rod(steel, "y", 0.748 * d, 0.033 * w, x=0.46 * w, z=0.482 * h - 0.0165 * w),
        *row(
            2,
            0.747 * d,
            rod(steel, "y", 0.026 * d, 0.065 * w, x=0.46 * w, z=0.482 * h - 0.0325 * w),
            "y",
        ),
        rod(steel, "x", 0.089 * w, 0.185 * h, x=0.454 * w, z=0.3895 * h),
        rod(iron, "x", 0.006 * w, 0.108 * h, x=0.497 * w, z=0.428 * h),
        *moving,
        offset=(1, 0, 0),
    )
    yield Site("fixed_face", "fixed_pad", ("clamp",), (1, 0, 0))
    yield Site("moving_face", "moving_pad", ("clamp",), (-1, 0, 0))


def linear_shuttles(w, d, h, coat, n):
    yield from _foot(coat, w, d, 0.169 * h)
    yield from row(2, 0.532 * d, B(steel, 0.942 * w, 0.103 * d, 0.199 * h, z=0.169 * h), "y")
    yield from row(2, 0.914 * w, B(slate, 0.06 * w, 0.731 * d, 0.32 * h, z=0.169 * h))
    x = -0.247 * w
    yield from _drive(
        "transfer",
        (1, 0, 0),
        0.494 * w,
        438,
        B(slate, 0.178 * w, 0.083 * d, 0.383 * h, x=x, y=-0.454 * d, z=0.494 * h),
        B(steel, 0.108 * w, 0.109 * d, 0.204 * h, x=x, y=-0.381 * d, z=0.508 * h),
        rounded(coat, 0.356 * w, 0.733 * d, 0.336 * h, x=x, z=0.368 * h, corner=0.071, name="tray"),
        *row(n, 0.296 * w / n, B(steel, 0.123 * w / n, 0.591 * d, 0.296 * h, x=x, z=0.704 * h)),
        offset=(0, -1, 0),
    )
    yield Site("load", "tray", ("place",), (0, 0, 1))


def ticket_presses(w, d, h, coat, n):
    yield rounded(coat, w, d, 0.107 * h, corner=0.111)
    yield rounded(rubber, 0.731 * w, 0.58 * d, 0.053 * h, y=-0.08 * d, z=0.107 * h, corner=0.106)
    yield from row(
        2, 0.843 * w, B(steel, 0.089 * w, 0.391 * d, 0.764 * h, y=0.157 * d, z=0.107 * h)
    )
    yield rounded(coat, 0.936 * w, 0.402 * d, 0.129 * h, y=0.18 * d, z=0.871 * h, corner=0.081)
    yield from row(
        2, 0.759 * w, B(steel, 0.031 * w, 0.287 * d, 0.578 * h, y=0.083 * d, z=0.293 * h)
    )
    y = -0.083 * d
    yield from _drive(
        "stamp",
        (0, 0, -1),
        0.193 * h,
        348,
        rounded(amber, 0.582 * w, 0.177 * d, 0.123 * h, y=-0.313 * d, z=0.693 * h, corner=0.257),
        B(coat, 0.371 * w, 0.312 * d, 0.126 * h, y=-0.137 * d, z=0.642 * h),
        B(slate, 0.712 * w, 0.355 * d, 0.241 * h, y=y, z=0.47 * h),
        rod(steel, "x", 0.727 * w, 0.103 * h, y=y, z=0.389 * h),
        *row(n, 0.619 * w / n, rod(iron, "x", 0.577 * w / n, 0.179 * h, y=y, z=0.353 * h)),
        B(rubber, 0.681 * w, 0.141 * d, 0.041 * h, y=y, z=0.353 * h),
        # The heaviest ram weighs 4.25 N. A 5 N guide holds it at rest at L0.
        resistance=5.0,
    )


def slide_bolts(w, d, h, coat, n):
    yield from _foot(coat, w, d, 0.133 * h)
    # The tenon passes through three actual four-sided guides.
    for x in (-0.363 * w, 0.091 * w, 0.367 * w):
        yield B(coat, 0.096 * w, 0.616 * d, 0.137 * h, x=x, z=0.133 * h)
        yield from row(2, 0.411 * d, B(coat, 0.096 * w, 0.124 * d, 0.301 * h, x=x, z=0.27 * h), "y")
        yield B(coat, 0.096 * w, 0.535 * d, 0.085 * h, x=x, z=0.571 * h)
    x = -0.226 * w
    dia = 0.224 * h
    yield from _drive(
        "lock",
        (1, 0, 0),
        0.209 * w,
        143,
        rod(brass, "z", 0.216 * h, 0.113 * w, x=x, z=0.784 * h),
        rod(steel, "z", 0.376 * h, 0.077 * w, x=x, z=0.41 * h),
        rod(brass, "x", 0.622 * w, dia, x=-0.139 * w, z=0.421 * h - dia / 2),
        *(
            rod(iron, "z", 0.066 * h / n, 0.118 * w, x=x, z=(0.808 + 0.158 * i / n) * h)
            for i in range(n)
        ),
    )


def lift_stages(w, d, h, coat, n):
    yield from _foot(coat, w, d, 0.162 * h)
    yield from rim(coat, 0.564 * w, 0.623 * d, 0.465 * h, 0.044 * w, z=0.162 * h)
    yield from rim(steel, 0.58 * w, 0.641 * d, 0.049 * h, 0.049 * w, z=0.627 * h)
    yield from _drive(
        "raise",
        (0, 0, 1),
        0.354 * h,
        792,
        rod(rubber, "x", 0.413 * w, 0.094 * h, y=-0.441 * d, z=0.779 * h),
        *row(2, 0.311 * w, B(steel, 11, 0.152 * d, 0.056 * h, y=-0.38 * d, z=0.794 * h)),
        B(steel, 0.413 * w, 0.351 * d, 0.541 * h, z=0.211 * h),
        rounded(coat, 0.842 * w, 0.741 * d, 0.159 * h, z=0.752 * h, name="stage"),
        *row(n, 0.763 * w / n, B(rubber, 0.321 * w / n, 0.664 * d, 0.089 * h, z=0.911 * h)),
    )
    yield Site("platform", "stage", ("position",), (0, 0, 1))


def indexing_dials(w, d, h, coat, n):
    yield from _foot(coat, w, d, 0.311 * h)
    dia = min(w, d)
    yield rod(iron, "z", 0.074 * h, 0.923 * dia, z=0.311 * h)
    yield rod(steel, "z", 0.051 * h, 0.767 * dia, z=0.385 * h)
    start = -0.75 * pi
    sweep = 1.5 * pi
    for i in range(n):
        angle = start + sweep * i / (n - 1)
        x, y = 0.414 * dia * cos(angle), 0.414 * dia * sin(angle)
        yield rod(white if i else amber, "z", 0.043 * h, 0.041 * dia, x, y, 0.385 * h)
    x = 0.216 * dia * cos(start)
    y = 0.216 * dia * sin(start)
    yield from _drive(
        "select",
        (0, 0, 1),
        sweep,
        213,
        rod(brass, "z", 0.216 * h, 0.083 * dia, x=x, y=y, z=0.784 * h),
        rod(slate, "z", 0.354 * h, 0.578 * dia, z=0.436 * h),
        rod(coat, "z", 0.041 * h, 0.514 * dia, z=0.79 * h),
        rod(steel, "z", 0.036 * h, 0.193 * dia, z=0.831 * h),
        pivot=(0, 0, 0.436 * h),
    )


def hand_capstans(w, d, h, coat, n):
    yield rounded(coat, w, d, 0.111 * h, corner=0.096)
    z = 0.573 * h
    # Two cheeks, each with clearance for the axle through its full rotation.
    for side in (-1, 1):
        y = 0.286 * d * side
        yield B(coat, 0.726 * w, 0.112 * d, 0.371 * h, y=y, z=0.111 * h)
        yield from row(2, 0.331 * h, B(steel, 0.16 * h, 0.112 * d, 0.198 * h, y=y, z=0.482 * h))
        yield rounded(coat, 0.493 * h, 0.112 * d, 0.121 * h, y=y, z=0.68 * h, corner=0.167)
        yield from row(2, 0.322 * h, rod(brass, "z", 0.049 * h, 0.069 * h, y=y, z=0.801 * h))
    yield B(steel, 0.418 * w, 0.101 * d, 0.199 * h, y=0.286 * d, z=0.801 * h)
    drum = 0.366 * h
    pitch = 0.333 * d / n
    crank = 0.26 * min(w, h)
    yield from _drive(
        "wind",
        (0, -1, 0),
        2 * pi,
        642,
        rod(wood, "y", 0.122 * d, 0.094 * h, x=crank, y=-0.439 * d, z=z - 0.047 * h),
        B(
            brass,
            crank + 0.067 * h,
            0.049 * d,
            0.083 * h,
            x=crank / 2,
            y=-0.372 * d,
            z=z - 0.0415 * h,
        ),
        rod(steel, "y", 0.777 * d, 0.091 * h, z=z - 0.0455 * h),
        rod(iron, "y", 0.404 * d, drum, z=z - drum / 2),
        *row(2, 0.381 * d, rod(coat, "y", 0.047 * d, 0.564 * h, z=z - 0.282 * h), "y"),
        *row(n, pitch, rod(wood, "y", 0.896 * pitch, 0.437 * h, z=z - 0.2185 * h), "y"),
        pivot=(0, 0, z),
        offset=(0, -1, 0),
    )


def barrier_arms(w, d, h, coat, n):
    x = -0.341 * w
    z = 0.695 * h
    yield rounded(steel, 0.262 * w, d, 0.084 * h, x=-0.369 * w, corner=0.103)
    yield rounded(coat, 0.188 * w, 0.55 * d, 0.781 * h, x=x, y=0.184 * d, z=0.084 * h, corner=0.121)
    yield rounded(
        iron, 0.207 * w, 0.597 * d, 0.076 * h, x=x, y=0.184 * d, z=0.865 * h, corner=0.161
    )
    yield rod(amber, "z", 0.059 * h, 0.241 * d, x=x, y=0.184 * d, z=0.941 * h)
    yield rod(steel, "y", 0.167 * d, 0.289 * h, x=x, y=-0.1745 * d, z=z - 0.1445 * h)
    y = -0.322 * d
    yield from _drive(
        "raise",
        (0, -1, 0),
        pi * 0.485,
        557,
        B(slate, 0.059 * w, 0.136 * d, 0.16 * h, x=0.4705 * w, y=y, z=z - 0.08 * h),
        B(white, 0.843 * w, 0.111 * d, 0.113 * h, x=0.025 * w, y=y, z=z - 0.0565 * h),
        rod(coat, "y", 0.127 * d, 0.193 * h, x=x, y=y, z=z - 0.0965 * h),
        *row(
            n,
            0.703 * w / n,
            B(amber, 0.343 * w / n, 0.116 * d, 0.12 * h, x=0.068 * w, y=y, z=z - 0.06 * h),
        ),
        pivot=(x, y, z),
    )


def swing_diverters(w, d, h, coat, n):
    yield rounded(coat, w, d, 0.147 * h, corner=0.054)
    yield from row(2, 0.931 * w, B(coat, 0.069 * w, d, 0.261 * h, z=0.147 * h))
    dia = min(0.231 * h, 0.862 * d / n)
    yield from row(n, 0.933 * d / n, rod(steel, "x", 0.869 * w, dia, z=0.147 * h), "y")
    x = -0.373 * w
    y = -0.264 * d
    yield B(coat, 0.106 * w, 0.169 * d, 0.103 * h, x=-0.447 * w, y=y, z=0.408 * h)
    yield B(steel, 0.143 * w, 0.149 * d, 0.041 * h, x=-0.413 * w, y=y, z=0.511 * h)
    yield rod(iron, "z", 0.069 * h, 0.111 * w, x=x, y=y, z=0.552 * h)
    yield from _drive(
        "route",
        (0, 0, 1),
        pi * 0.45,
        312,
        rod(amber, "z", 0.159 * h, 0.082 * w, x=0.246 * w, y=y, z=0.841 * h),
        B(slate, 0.697 * w, 0.084 * d, 0.228 * h, x=-0.0415 * w, y=y, z=0.621 * h),
        rod(coat, "z", 0.271 * h, 0.116 * w, x=x, y=y, z=0.621 * h),
        B(light, 0.571 * w, 0.022 * d, 0.128 * h, x=-0.037 * w, y=y - 0.05 * d, z=0.641 * h),
        pivot=(x, y, 0.621 * h),
    )


def hinged_cases(w, d, h, coat, n):
    yield rounded(coat, w, d, 0.109 * h, corner=0.093)
    yield from rim(coat, w, d - 4, 0.524 * h, 10, z=0.109 * h)
    yield B(rubber, w - 20, d - 20, 0.134 * h, z=0.109 * h)
    yield from row(n - 1, (w - 20) / n, B(coat, 5, d - 20, 0.306 * h, z=0.243 * h))
    yield from row(2, 0.93 * w, rod(steel, "x", 0.07 * w, 0.071 * d, y=0.46 * d, z=0.633 * h))
    yield from row(2, 0.93 * w, B(coat, 0.07 * w, 0.91 * d, 0.142 * h, z=0.633 * h))
    yield from row(
        2, 0.381 * w, B(steel, 0.094 * w, 0.041 * d, 0.147 * h, y=-0.4795 * d, z=0.457 * h)
    )
    yield from _drive(
        "open",
        (-1, 0, 0),
        pi * 0.479,
        426,
        rod(rubber, "x", 0.399 * w, 0.077 * h, y=-0.426 * d, z=0.871 * h),
        *row(2, 0.331 * w, B(steel, 12, 0.041 * d, 0.111 * h, y=-0.426 * d, z=0.801 * h)),
        rounded(coat, 0.86 * w, 0.94 * d, 0.171 * h, y=-0.01 * d, z=0.633 * h, corner=0.061),
        *row(3, 0.214 * w, B(coat, 0.033 * w, 0.626 * d, 0.076 * h, z=0.804 * h)),
        B(slate, 0.304 * w, 0.143 * d, 0.196 * h, y=0.213 * d, z=0.804 * h),
        pivot=(0, 0.46 * d, 0.633 * h),
    )
