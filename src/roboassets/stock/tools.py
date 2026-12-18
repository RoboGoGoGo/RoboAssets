"""Portable bench, construction and maintenance tools."""

from ..construction import Block as B
from ..construction import brass, iron, rod, row, rubber, steel, wood
from ..robots.bodywork import panel
from .parts import banded_grip, grip, lathe, paper, rounded, shaped, slate, target


def _handle(stock, w, d, h, x, y, z):
    return shaped(
        stock,
        w,
        d,
        h,
        (
            (0, 0.713, 0.547, 0.339),
            (0.041, 0.978, 0.886, 0.346),
            (0.109, 1, 1, 0.399),
            (0.634, 0.787, 0.881, 0.411),
            (0.809, 0.753, 0.813, 0.379),
            (0.946, 0.972, 0.961, 0.431),
            (1, 0.971, 0.902, 0.426),
        ),
        x,
        y,
        z,
        axis="y",
    )


def pipe_wrenches(w, d, h, coat, n):
    yield from grip(_handle(rubber, 0.351 * w, 0.464 * d, h, -0.229 * w, -0.268 * d, 0), "x")
    yield shaped(
        coat,
        0.391 * w,
        0.274 * d,
        0.718 * h,
        ((0, 0.571, 0.744, 0.177), (0.716, 0.697, 0.844, 0.148), (1, 1, 1, 0.178)),
        x=-0.239 * w,
        y=0.097 * d,
        z=0.141 * h,
        axis="y",
    )
    yield B(coat, 0.419 * w, 0.151 * d, 0.877 * h, x=-0.2905 * w, y=0.211 * d, z=0.0615 * h)
    yield B(steel, 0.179 * w, 0.348 * d, 0.589 * h, x=-0.291 * w, y=0.325 * d, z=0.2055 * h)
    yield B(iron, 0.846 * w, 0.073 * d, 0.722 * h, x=0.077 * w, y=0.4635 * d, z=0.139 * h)
    yield B(coat, 0.746 * w, 0.069 * d, 0.742 * h, x=0.023 * w, y=0.241 * d, z=0.129 * h)
    # Opposed rows of teeth leave a clear throat between the two jaws.
    for side in (-1, 1):
        tooth = shaped(
            steel,
            0.401 * w / n,
            0.027 * d,
            0.69 * h,
            ((0, 1 if side < 0 else 0.247, 1, 0.131), (1, 0.247 if side < 0 else 1, 1, 0.131)),
            x=0.131 * w,
            y=(0.351 + 0.066 * side) * d,
            z=0.155 * h,
            axis="y",
        )
        yield from row(n, 0.466 * w / n, tooth)
    yield rod(iron, "y", 0.071 * d, 0.947 * h, x=-0.248 * w, y=0.136 * d, z=0.0265 * h)
    yield from row(
        5,
        0.012 * d,
        rod(steel, "y", 0.004 * d, 0.989 * h, x=-0.248 * w, y=0.136 * d, z=0.0055 * h),
        "y",
    )


def hand_planes(w, d, h, coat, n):
    yield rounded(steel, w, d, 0.079 * h, corner=0.091)
    yield rounded(coat, 0.968 * w, 0.941 * d, 0.138 * h, z=0.079 * h, corner=0.101)
    yield from row(2, 0.843 * w, B(coat, 0.099 * w, 0.811 * d, 0.119 * h, z=0.217 * h))
    yield lathe(
        wood,
        0.613 * w,
        0.491 * h,
        (
            (0, 0),
            (0, 0.811),
            (0.091, 0.866),
            (0.27, 0.537),
            (0.444, 0.515),
            (0.592, 0.87),
            (0.774, 1),
            (0.914, 0.897),
            (1, 0.623),
            (1, 0),
        ),
        y=0.334 * d,
        z=0.217 * h,
    )
    yield rod(brass, "z", 0.039 * h, 0.193 * w, y=0.334 * d, z=0.708 * h)
    yield shaped(
        iron,
        0.71 * w,
        0.267 * d,
        0.329 * h,
        ((0, 1, 1, 0.079), (1, 0.87, 0.49, 0.125, 0, -0.221)),
        y=0.018 * d,
        z=0.217 * h,
    )
    yield panel(steel, 0.671 * w, 0.319 * d, 0.064 * h, 0, 0.006 * d, 0.461 * h, 1.4, roll=-24)
    yield from row(
        n,
        0.118 * d / n,
        B(brass, 0.409 * w, 0.066 * d / n, 0.039 * h, y=-0.043 * d, z=0.546 * h),
        "y",
    )
    yield rod(brass, "z", 0.136 * h, 0.187 * w, y=0.031 * d, z=0.463 * h)
    tote = shaped(
        wood,
        0.468 * w,
        0.201 * d,
        0.783 * h,
        (
            (0, 0.826, 0.823, 0.211, 0, 0.039),
            (0.089, 0.916, 0.656, 0.242, 0, -0.053),
            (0.231, 0.796, 0.422, 0.299, 0, -0.141),
            (0.537, 0.913, 0.503, 0.402, 0, 0.017),
            (0.779, 1, 0.722, 0.362, 0, -0.05),
            (0.931, 0.813, 0.921, 0.371, 0, 0.0395),
            (1, 0.671, 0.437, 0.384, 0, 0.117),
        ),
        y=-0.299 * d,
        z=0.217 * h,
    )
    yield from grip(tote, "x")


def wood_rasps(w, d, h, coat, n):
    yield from grip(_handle(wood, 0.927 * w, 0.346 * d, h, 0, -0.327 * d, 0), "x")
    yield rod(coat, "y", 0.055 * d, 0.896 * h, y=-0.1265 * d, z=0.052 * h)
    blade = shaped(
        steel,
        w,
        0.606 * d,
        0.301 * h,
        (
            (0, 0.321, 0.744, 0.284),
            (0.134, 1, 1, 0.119),
            (0.91, 1, 1, 0.11),
            (1, 0.816, 0.761, 0.163),
        ),
        y=0.197 * d,
        z=0.3495 * h,
        axis="y",
    )
    yield from target(blade, "file")
    tooth_pitch = 0.489 * d / n
    for j in range(n):
        y = (-0.009 + 0.479 * (j + 0.5) / n) * d
        yield panel(iron, 0.813 * w, 0.176 * tooth_pitch, 0.064 * h, 0, y, 0.682 * h, 0.177, yaw=21)
        yield panel(
            coat, 0.813 * w, 0.116 * tooth_pitch, 0.042 * h, 0, y, 0.708 * h, 0.143, yaw=-21
        )


def socket_rails(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.159 * h, corner=0.174))
    yield B(iron, 0.953 * w, 0.393 * d, 0.063 * h, z=0.159 * h)
    pitch = 0.95 * w / n
    for i in range(n):
        x = pitch * (i - (n - 1) / 2)
        dia = min(0.895 * pitch, 0.889 * d) * (0.651 + 0.349 * i / (n - 1))
        # Blind tool recess, chamfered mouth and recessed knurling band.
        socket = lathe(
            steel,
            dia,
            0.778 * h,
            (
                (0, 0),
                (0, 0.839),
                (0.032, 0.963),
                (0.274, 0.963),
                (0.301, 0.91),
                (0.41, 0.91),
                (0.439, 1),
                (0.963, 1),
                (1, 0.946),
                (1, 0.727),
                (0.96, 0.661),
                (0.543, 0.661),
                (0.543, 0),
            ),
            x=x,
            z=0.222 * h,
        )
        yield socket
        yield rod(coat, "z", 0.052 * h, 0.951 * dia, x=x, z=0.48 * h)


def feeler_gauges(w, d, h, coat, n):
    yield from grip(rounded(coat, w, 0.456 * d, 0.196 * h, y=-0.272 * d, corner=0.469), "x")
    for i in range(n):
        length = d * (0.964 - 0.219 * i / n)
        yield rounded(
            steel,
            0.813 * w,
            length,
            0.61 * h / n,
            y=(length - d) / 2 + 0.036 * d,
            z=h * (0.196 + 0.61 * i / n),
            corner=0.483,
        )
    yield rounded(coat, w, 0.456 * d, 0.134 * h, y=-0.272 * d, z=0.806 * h, corner=0.471)
    yield rod(brass, "z", 0.06 * h, 0.521 * w, y=-0.367 * d, z=0.94 * h)
    yield B(iron, 0.29 * w, 0.015 * d, 0.017 * h, y=-0.367 * d, z=0.983 * h)


def tap_handles(w, d, h, coat, n):
    yield lathe(
        steel,
        0.753 * d,
        0.451 * h,
        (
            (0.709, 0),
            (0.709, 0.257),
            (0, 0.257),
            (0, 0.559),
            (0.206, 0.902),
            (0.324, 1),
            (0.679, 1),
            (0.757, 0.929),
            (0.871, 0.752),
            (1, 0.753),
            (1, 0),
        ),
    )
    yield rounded(coat, 0.269 * w, d, 0.453 * h, z=0.451 * h, corner=0.175)
    yield rod(steel, "z", 0.096 * h, 0.537 * d, z=0.904 * h)
    dia = 0.322 * h
    yield rod(steel, "x", w, dia, z=0.512 * h)
    for sign in (-1, 1):
        sleeve = rod(rubber, "x", 0.273 * w, 0.394 * h, x=sign * 0.341 * w, z=0.476 * h)
        bands = row(
            n,
            0.239 * w / n,
            rod(steel, "x", 0.081 * w / n, 0.418 * h, sign * 0.341 * w, z=0.464 * h),
        )
        if sign == 1:
            yield from banded_grip(sleeve, bands)
        else:
            yield sleeve
            yield from bands


def putty_knives(w, d, h, coat, n):
    yield from grip(_handle(slate, 0.384 * w, 0.484 * d, h, 0, -0.258 * d, 0), "x")
    yield from row(
        n,
        0.297 * d / n,
        B(coat, 0.261 * w, 0.074 * d / n, 0.25 * h, y=-0.262 * d, z=0.746 * h),
        "y",
    )
    # The pin head sits flush with the thickest part of the grip.
    yield rod(steel, "z", 0.171 * h, 0.129 * w, y=-0.458 * d, z=0.829 * h)
    blade = shaped(
        steel,
        w,
        0.527 * d,
        0.212 * h,
        (
            (0, 0.286, 1, 0.118),
            (0.419, 0.743, 0.853, 0.186),
            (0.718, 0.939, 0.714, 0.217),
            (0.974, 1, 0.438, 0.164),
            (1, 1, 0.133, 0.196),
        ),
        y=0.2365 * d,
        z=0.394 * h,
        axis="y",
    )
    yield from target(blade, "spread", (0, 1, 0))


def notched_trowels(w, d, h, coat, n):
    yield B(steel, w, 0.912 * d, 0.043 * h, y=0.044 * d)
    yield from row(n, w / n, B(steel, 0.568 * w / n, 0.088 * d, 0.043 * h, y=-0.456 * d))
    yield rounded(coat, 0.759 * w, 0.159 * d, 0.109 * h, z=0.043 * h, corner=0.319)
    yield from row(2, 0.483 * w, B(coat, 0.067 * w, 0.115 * d, 0.672 * h, z=0.152 * h))
    diameter = 0.316 * h
    yield from grip(
        lathe(
            rubber,
            diameter,
            0.582 * w,
            (
                (0, 0),
                (0, 0.922),
                (0.062, 1),
                (0.261, 0.83),
                (0.52, 0.771),
                (0.816, 0.876),
                (0.953, 1),
                (1, 0.897),
                (1, 0),
            ),
            z=h - diameter,
            axis="x",
        )
    )
    yield from row(2, 0.606 * w, rod(steel, "x", 0.024 * w, 0.129 * h, z=0.7795 * h))


def pin_vises(w, d, h, coat, n):
    yield from grip(_handle(coat, w, 0.502 * d, h, 0, -0.164 * d, 0), "x")
    yield rounded(steel, 0.849 * w, 0.093 * d, 0.912 * h, y=-0.4535 * d, z=0.044 * h, corner=0.301)
    dia = min(w, h)
    yield rod(brass, "y", 0.153 * d, 0.778 * dia, y=0.161 * d, z=h / 2 - 0.389 * dia)
    yield from row(
        n,
        0.139 * d / n,
        rod(coat, "y", 0.057 * d / n, 0.938 * dia, y=0.161 * d, z=h / 2 - 0.469 * dia),
        "y",
    )
    yield lathe(
        steel,
        0.873 * dia,
        0.123 * d,
        ((0, 0), (0, 0.977), (0.14, 1), (0.337, 0.966), (0.881, 0.522), (1, 0.486), (1, 0)),
        y=0.2975 * d,
        z=h / 2 - 0.4365 * dia,
        axis="y",
    )
    yield from target(
        rod(iron, "y", 0.142 * d, 0.127 * dia, y=0.429 * d, z=h / 2 - 0.0635 * dia),
        "drill",
        (0, 1, 0),
    )


def sanding_blocks(w, d, h, coat, n):
    yield from target(B(paper, w, d, 0.096 * h), "sand", (0, 0, -1))
    yield rounded(rubber, w, d, 0.242 * h, z=0.096 * h, corner=0.058)
    grip_shell = shaped(
        coat,
        0.91 * w,
        0.969 * d,
        0.551 * h,
        (
            (0, 0.949, 0.929, 0.079),
            (0.37, 0.811, 0.874, 0.094),
            (0.619, 0.897, 0.953, 0.134),
            (0.894, 1, 1, 0.143),
            (1, 0.924, 0.903, 0.134),
        ),
        z=0.338 * h,
    )
    yield from grip(grip_shell, "x", widest=True)
    yield from row(
        n + 1,
        0.872 * d / (n + 1),
        rounded(coat, 0.782 * w, 0.541 * d / (n + 1), 0.111 * h, z=0.889 * h, corner=0.423),
        "y",
    )
