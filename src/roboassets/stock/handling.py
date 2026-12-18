"""Registration pairs and reusable parts for assembly or material handling."""

from ..construction import Block as B
from ..construction import iron, rim, rod, row, rubber, steel, white
from ..model import Site
from .parts import grip, lathe, rounded, shaped


def _dowel_pitch(w, d, n):
    pitch = w / n
    return pitch, min(0.46 * pitch, 0.48 * d)


def dowel_arrays(w, d, h, coat, n):
    pitch, dia = _dowel_pitch(w, d, n)
    yield from grip(rounded(coat, w, d, 0.416 * h, z=0.54 * h, corner=0.082))
    yield Site("insert", "grip", ("align", "insert"), (0, 0, -1))
    pin = lathe(
        steel, dia, 0.54 * h, ((0, 0), (0, 0.669), (0.094, 0.926), (0.161, 1), (1, 1), (1, 0))
    )
    yield from row(n, pitch, pin)
    yield from row(n, pitch, rod(steel, "z", 0.044 * h, 0.796 * dia, z=0.956 * h))
    yield from row(n, pitch, rod(iron, "z", 0.013 * h, 0.206 * dia, z=0.987 * h))


def dowel_sockets(w, d, h, coat, n):
    # Leave 0.5 mm on each side of each pin's L1 contact envelope.
    pitch, dia = _dowel_pitch(w, d, n)
    gap = dia + 1
    edge = (d - gap) / 2
    front, back = row(2, (d + gap) / 2, B(coat, w, edge, h), "y")
    yield from grip(front, opposite=back)
    yield from row(n - 1, pitch, B(coat, pitch - gap, gap, h))
    # Seat the thin end walls inside the rounded outside corners.
    yield from row(2, w - (pitch - gap) / 2, B(coat, (pitch - gap) / 2, gap + 2, h))
    yield Site("mouth", "grip", ("align", "receive"), (0, 1, 1))
    # A narrow witness mark at each edge identifies the center of each hole.
    for sign in (-1, 1):
        yield from row(
            n,
            pitch,
            B(
                white,
                0.097 * dia,
                edge * 0.63,
                0.041 * h,
                y=sign * (gap / 2 + 0.41 * edge),
                z=0.959 * h,
            ),
        )


def _keyways(w, n):
    """A wider first channel keys the pair against reversed insertion."""
    pitch = w / n
    for i in range(n):
        yield (i + 0.5) * pitch - w / 2, (0.62 if i == 0 else 0.34) * pitch


def keyway_plugs(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.31 * h, z=0.48 * h, corner=0.057))
    yield Site("insert", "grip", ("align", "insert"), (0, 1, -1))
    yield rounded(white, 0.626 * w, 0.22 * d, 0.21 * h, y=-0.27 * d, z=0.79 * h, corner=0.214)
    for x, width in _keyways(w, n):
        yield shaped(
            steel,
            width,
            d,
            0.48 * h,
            ((0, 1, 1, 0.084), (0.927, 1, 1, 0.084), (1, 0.806, 0.816, 0.097, 0, 0.092)),
            x=x,
            axis="y",
        )
        yield B(steel, 0.41 * width, 0.107 * d, 0.033 * h, x=x, y=0.293 * d, z=0.79 * h)


def keyway_beds(w, d, h, coat, n):
    yield from grip(B(coat, w, d, 0.31 * h))
    yield Site("mouth", "grip", ("align", "receive"), (0, -1, 1))
    start = -w / 2
    for x, width in _keyways(w, n):
        stop = x - width / 2 - 0.65
        yield B(steel, stop - start, d, 0.69 * h, x=(start + stop) / 2, z=0.31 * h)
        start = x + width / 2 + 0.65
    yield B(steel, w / 2 - start, d, 0.69 * h, x=(start + w / 2) / 2, z=0.31 * h)
    yield from row(
        2,
        0.753 * d,
        rod(iron, "z", 0.032 * h, 0.119 * w / n, x=w / 2 - 0.154 * w / n, z=0.968 * h),
        "y",
    )


def slotted_shims(w, d, h, coat, n):
    yield from grip(B(coat, w, 0.338 * d, h, y=-0.331 * d), "x")
    pitch = w / (n + 0.57)
    finger = shaped(
        coat,
        0.57 * pitch,
        0.662 * d,
        h,
        (
            (0, 1, 1, 0.088),
            (0.906, 1, 1, 0.088),
            (0.989, 0.81, 0.817, 0.122),
            (1, 0.649, 0.762, 0.21),
        ),
        y=0.169 * d,
        axis="y",
    )
    yield from row(n + 1, pitch, finger)
    yield from row(n, pitch, B(iron, 1, 0.171 * d, 0.062 * h, y=-0.289 * d, z=0.938 * h))


def roller_guides(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.153 * h, corner=0.096))
    yield from row(2, 0.914 * d, B(coat, w, 0.086 * d, 0.847 * h, z=0.153 * h), "y")
    pitch = 0.93 * w / n
    dia = min(0.78 * pitch, 0.729 * h)
    yield from row(n, pitch, rod(steel, "y", d, 0.376 * dia, z=0.604 * h - 0.188 * dia))
    yield from row(n, pitch, rod(rubber, "y", 0.705 * d, dia, z=0.604 * h - 0.5 * dia))
    for sign in (-1, 1):
        yield from row(
            n,
            pitch,
            rod(steel, "y", 0.058 * d, 0.826 * dia, y=0.381 * d * sign, z=0.604 * h - 0.413 * dia),
        )


def heat_sinks(w, d, h, coat, n):
    yield from grip(B(coat, w, d, 0.187 * h))
    pitch = 0.881 * w / n
    yield from row(
        n,
        pitch,
        shaped(
            coat,
            0.389 * pitch,
            d,
            0.813 * h,
            (
                (0, 1, 1, 0.103),
                (0.077, 0.727, 1, 0.142),
                (0.948, 0.623, 1, 0.146),
                (1, 0.541, 0.987, 0.164),
            ),
            z=0.187 * h,
        ),
    )
    for x in (-0.463 * w, 0.463 * w):
        yield from row(2, 0.792 * d, rod(iron, "z", 0.023 * h, 0.048 * w, x=x, z=0.164 * h), "y")


def cable_combs(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.236 * h, corner=0.093))
    pitch = w / (n + 0.48)
    finger = shaped(
        coat,
        0.48 * pitch,
        d,
        0.764 * h,
        (
            (0, 0.851, 1, 0.091),
            (0.402, 0.538, 0.934, 0.198),
            (0.613, 0.644, 0.917, 0.213),
            (0.773, 1, 0.934, 0.218),
            (0.937, 0.942, 0.866, 0.298),
            (1, 0.679, 0.847, 0.322),
        ),
        z=0.236 * h,
    )
    yield from row(n + 1, pitch, finger)


def pallet_collars(w, d, h, coat, n):
    yield from row(2, w - 19, B(coat, 19, d - 38, 0.936 * h, z=0.032 * h))
    for y in (10 - d / 2, d / 2 - 10):
        for i in range(n):
            rail = B(coat, w - 38, 16, 0.881 * h / n, y=y, z=(i + 0.0595) * h / n)
            if i == n - 1 and y < 0:
                yield from grip(rail)
            else:
                yield rail
    for sign in (-1, 1):
        x = sign * (w / 2 - 10)
        yield from row(2, d - 20, rod(steel, "z", h, 20, x=x), "y")
        for ysign in (-1, 1):
            y = ysign * (d / 2 - 4)
            yield B(steel, 51, 5, 0.871 * h, x=sign * (w / 2 - 31), y=y, z=0.0645 * h)
            yield from row(
                3,
                0.324 * h,
                rod(iron, "y", 2, 9, x=sign * (w / 2 - 43), y=ysign * (d / 2 - 1), z=0.5 * h - 4.5),
                "z",
            )


def transit_trays(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.139 * h, corner=0.076))
    yield from rim(coat, w - 7, d - 7, 0.733 * h, 5, z=0.139 * h)
    yield from rim(coat, w, d, 0.128 * h, 9, z=0.872 * h)
    pitch = (w - 17) / n
    yield from row(
        n, pitch, rounded(rubber, pitch - 4, d - 17, 0.163 * h, z=0.139 * h, corner=0.214)
    )
    yield from row(
        n - 1,
        pitch,
        shaped(
            coat,
            5,
            d - 17,
            0.647 * h,
            ((0, 1, 1, 0.132), (0.709, 0.848, 1, 0.189), (1, 0.747, 0.947, 0.26)),
            z=0.139 * h,
        ),
    )
