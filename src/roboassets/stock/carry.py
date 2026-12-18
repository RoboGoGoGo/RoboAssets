"""Open wooden crates and moulded baskets with bridges for grasping."""

from ..construction import Block as B
from ..construction import rim, rod, row, steel, white, wood
from .parts import grip, rounded, shaped, slate


def crates(w, d, h, coat, n, line):
    # Side slats overlap the four corner uprights. The space below each
    # end rail is open from the outside of the crate to the interior.
    skid = line in ("harvest_crate", "orchard_crate")
    z = 0.08 * h if skid else 0
    top = 0.927 * h if line == "orchard_crate" else h
    if skid:
        yield from row(2, 0.683 * w, B(wood, 0.096 * w, 0.958 * d, z))
    if line in ("produce_crate", "fish_crate"):
        # Transverse runners tie the drain slats to the four uprights.
        yield from row(2, 0.819 * d, B(wood, 0.976 * w, 0.112 * d, 0.061 * h), "y")
        yield from row(8, 0.122 * w, B(coat, 0.108 * w, 0.921 * d, 0.054 * h, z=0.061 * h))
    else:
        yield B(coat, 0.985 * w, 0.973 * d, 0.065 * h, z=z)
    pitch = (top - z - 0.066 * h) / n
    thickness = 0.921 if line in ("fish_crate", "wine_crate") else 0.745
    for side in (-1, 1):
        x = 0.467 * w * side
        yield B(coat, 0.056 * w, 0.937 * d, 0.564 * (top - z), x, 0, z + 0.055 * h)
        yield from row(
            2,
            0.672 * d,
            B(coat, 0.056 * w, 0.265 * d, 0.314 * (top - z), x, 0, z + 0.591 * (top - z)),
            "y",
        )
        for sign in (-1, 1):
            y = sign * 0.422 * d
            yield B(
                wood, 0.067 * w, 0.113 * d, top - z - 0.031 * h, side * 0.421 * w, y, z + 0.031 * h
            )
            if line == "orchard_crate":
                yield B(wood, 0.058 * w, 0.082 * d, h - top, side * 0.421 * w, y, top)
            for level in (0.196, 0.834):
                yield rod(steel, "x", 0.061 * w, 0.043 * h, side * 0.4695 * w, y, level * h)
        for i in range(n):
            yield B(
                coat,
                0.928 * w,
                0.043 * d,
                pitch * thickness,
                0,
                side * 0.4785 * d,
                top - pitch * (i + thickness),
            )
    a, b = row(2, 0.942 * w, B(coat, 0.058 * w, 0.935 * d, 0.134 * h, z=top - 0.134 * h))
    yield from grip(a, "x", opposite=b)
    if line in ("wine_crate", "soda_crate"):
        # Interlocking bottle dividers, two by three or three by four.
        count = 2 if line == "wine_crate" else 3
        yield from row(
            count, 0.892 * w / (count + 1), B(wood, 0.024 * w, 0.916 * d, 0.666 * h, z=0.065 * h)
        )
        yield from row(
            count - 1, 0.916 * d / count, B(wood, 0.891 * w, 0.028 * d, 0.664 * h, z=0.065 * h), "y"
        )
    elif line == "milk_crate":
        for side in (-1, 1):
            yield from row(
                6,
                0.141 * w,
                B(coat, 0.045 * w, 0.037 * d, 0.916 * h, 0, side * 0.461 * d, 0.061 * h),
            )
    elif line == "farm_crate":
        for side in (-1, 1):
            yield shaped(
                wood,
                0.716 * w,
                0.042 * d,
                0.803 * h,
                ((0, 1, 0.214, 0.151, 0, -0.393), (1, 1, 0.214, 0.151, 0, 0.393)),
                0,
                side * 0.449 * d,
                0.081 * h,
                axis="x",
            )
    elif line == "fish_crate":
        yield from rim(wood, 0.924 * w, 0.947 * d, 0.069 * h, 0.046 * d, z=0.891 * h)
    elif line == "harvest_crate":
        yield from row(2, 0.919 * d, B(wood, 0.069 * w, 0.032 * d, 0.848 * h, z=0.143 * h), "y")


def _basket_handle(w, d, h, rise):
    # The hoop has a straight centre section to give both fingers a flat seat.
    for side in (-1, 1):
        yield shaped(
            slate,
            0.318 * w,
            0.087 * d,
            h - rise,
            (
                (0, 0.19, 1, 0.269, side * 0.404, 0),
                (0.48, 0.222, 1, 0.262, side * 0.327, 0),
                (0.79, 0.317, 1, 0.219, side * 0.116, 0),
                (0.936, 0.393, 1, 0.172, -side * 0.18, 0),
                (1, 0.272, 1, 0.17, -side * 0.311, 0),
            ),
            side * 0.336 * w,
            0,
            rise,
        )
    yield from grip(rounded(slate, 0.481 * w, 0.104 * d, 0.099 * h, 0, 0, 0.901 * h, corner=0.26))


def baskets(w, d, h, coat, n, line):
    handle = line in ("shopping_basket", "picnic_basket", "market_basket")
    height = 0.622 * h if handle else h
    foot = 0.079 * height
    wide = line in ("laundry_basket", "bath_basket")
    yield rounded(coat, 0.934 * w, 0.94 * d, foot, corner=0.088)
    for side in (-1, 1):
        y = side * 0.464 * d
        for i in range(n):
            yield shaped(
                coat,
                0.687 * w / n,
                0.069 * d,
                0.902 * height,
                ((0, 0.931, 0.623, 0.124, 0, -side * 0.169), (1, 1, 0.634, 0.144, 0, side * 0.151)),
                0.916 * w * ((i + 0.5) / n - 0.5),
                y,
                0.057 * height,
            )
        # Lower panels and a pair of narrow cheeks leave a carry slot in each end.
        yield B(coat, 0.052 * w, 0.934 * d, 0.569 * height, side * 0.455 * w, 0, 0.057 * height)
        yield from row(
            2,
            0.664 * d,
            B(coat, 0.052 * w, 0.271 * d, 0.333 * height, side * 0.455 * w, 0, 0.593 * height),
            "y",
        )
        yield B(coat, 0.92 * w, 0.057 * d, 0.114 * height, 0, side * 0.4715 * d, 0.886 * height)
        if line in ("picnic_basket", "sewing_basket", "bread_basket"):
            yield from row(
                3,
                0.199 * height,
                B(coat, 0.936 * w, 0.037 * d, 0.082 * height, 0, side * 0.456 * d, 0.269 * height),
                "z",
            )
        elif line == "toy_basket":
            yield B(white, 0.938 * w, 0.041 * d, 0.175 * height, 0, side * 0.47 * d, 0.465 * height)
        elif line == "fruit_basket":
            yield B(coat, 0.944 * w, 0.042 * d, 0.074 * height, 0, side * 0.479 * d, 0.318 * height)
        elif line == "market_basket":
            yield from row(
                2,
                0.329 * height,
                B(slate, 0.914 * w, 0.032 * d, 0.094 * height, 0, side * 0.478 * d, 0.289 * height),
                "z",
            )
    ends = row(2, 0.927 * w, B(coat, 0.073 * w, d, 0.114 * height, z=0.886 * height))
    if handle:
        yield from ends
        yield from _basket_handle(w, d, h, 0.972 * height)
    else:
        yield from grip(ends[0], "x", opposite=ends[1])
    if line == "picnic_basket":
        yield from row(
            2,
            0.433 * w,
            rounded(white, 0.424 * w, 0.904 * d, 0.065 * height, z=0.969 * height, corner=0.057),
        )
    elif line == "sewing_basket":
        yield B(slate, 0.892 * w, 0.91 * d, 0.061 * h, z=0.876 * h)
        yield rounded(coat, 0.861 * w, 0.887 * d, 0.065 * h, z=0.935 * h, corner=0.091)
    elif wide:
        for side in (-1, 1):
            yield B(slate, 0.067 * w, 0.373 * d, 0.083 * h, side * 0.455 * w, 0, 0.827 * h)
        if line == "bath_basket":
            yield B(coat, 0.031 * w, 0.884 * d, 0.673 * h, z=foot)
    elif line == "desk_basket":
        yield from row(2, 0.297 * w, B(coat, 0.023 * w, 0.913 * d, 0.802 * h, z=foot))
