"""Personal care, dosing and sample-handling stock."""

from ..construction import Block as B
from ..construction import glass, linen, rod, row, rubber, steel, white
from .parts import banded_grip, grip, label, lathe, light, rounded, shaped, slate, target


def soap_dishes(w, d, h, coat, n):
    yield from grip(
        shaped(
            coat,
            w,
            d,
            0.697 * h,
            (
                (0, 0.773, 0.739, 0.212),
                (0.134, 0.819, 0.771, 0.225),
                (0.692, 0.977, 0.958, 0.231),
                (0.927, 1, 1, 0.23),
                (1, 0.99, 0.989, 0.227),
            ),
        ),
        widest=True,
    )
    yield from row(
        n,
        0.756 * w / n,
        rounded(coat, 0.312 * w / n, 0.664 * d, 0.303 * h, z=0.697 * h, corner=0.484, lip=0.178),
    )


def bath_caddies(w, d, h, coat, n):
    yield rounded(coat, w, d, 0.073 * h, corner=0.118)
    yield from row(2, w - 7, B(coat, 7, d - 5, 0.475 * h, z=0.073 * h))
    yield B(coat, w - 14, 6, 0.475 * h, y=d / 2 - 4, z=0.073 * h)
    yield B(coat, w - 14, 6, 0.115 * h, y=3 - d / 2, z=0.073 * h)
    pitch = (w - 14) / n
    yield from row(
        n - 1,
        pitch,
        rounded(coat, 0.474 * pitch, 6, 0.305 * h, y=3 - d / 2, z=0.174 * h, corner=0.391),
    )
    yield B(coat, w - 14, 7, 0.08 * h, y=3.5 - d / 2, z=0.468 * h)
    yield B(coat, 5, d - 12, 0.311 * h, x=0.137 * w, z=0.073 * h)
    yield from row(
        2,
        w - 17,
        shaped(
            coat,
            14,
            0.171 * d,
            0.402 * h,
            ((0, 1, 1, 0.325), (0.764, 0.813, 0.557, 0.426), (1, 0.953, 0.677, 0.454)),
            z=0.534 * h,
        ),
    )
    yield from row(2, w - 10, rod(white, "x", 10, 0.114 * d, z=0.423 * h))
    yield from grip(rod(coat, "x", w - 4, 0.084 * h, z=0.916 * h))


def pill_sorters(w, d, h, coat, n):
    days = ("M", "T", "W", "T", "F", "S", "S")
    captions = {3: ("AM", "NOON", "PM"), 4: ("1", "2", "3", "4"), 5: days[:5], 7: days}
    names = captions.get(n, tuple(str(i + 1) for i in range(n)))
    yield from grip(rounded(coat, w, d, 0.721 * h, corner=0.125))
    pitch = (w - 4) / n
    for i, name in enumerate(names):
        x = (i - (n - 1) / 2) * pitch
        key = f"lid_{i + 1}"
        yield rounded(
            white if i % 2 else light,
            pitch - 1,
            0.819 * d,
            0.226 * h,
            x=x,
            y=0.018 * d,
            z=0.721 * h,
            name=key,
            corner=0.144,
        )
        yield label(key, name, style="paper", size=(0.72, 0.397))
        yield rod(coat, "x", pitch * 0.739, 0.221 * h, x=x, y=0.421 * d, z=0.779 * h)
        yield rounded(
            coat, 0.504 * pitch, 0.098 * d, 0.178 * h, x=x, y=-0.447 * d, z=0.667 * h, corner=0.24
        )


def ointment_tubes(w, d, h, coat, n):
    # The crimp flattens the back end and the shoulder narrows into the cap.
    tube = shaped(
        coat,
        0.954 * w,
        0.731 * d,
        h,
        (
            (0, 0.568, 0.611, 0.462),
            (0.061, 0.788, 0.935, 0.435),
            (0.24, 0.841, 1, 0.399),
            (0.69, 0.936, 0.874, 0.327),
            (0.894, 0.989, 0.311, 0.209),
            (1, 1, 0.134, 0.243),
        ),
        y=0.09 * d,
        axis="y",
    )
    yield from grip(tube, "x")
    yield B(coat, w, 0.046 * d, 0.153 * h, y=0.477 * d, z=0.4235 * h)
    yield from row(
        3, 0.011 * d, B(white, 0.952 * w, 0.003 * d, 0.029 * h, y=0.476 * d, z=0.564 * h), "y"
    )
    dia = min(0.777 * w, 0.876 * h)
    yield rod(white, "y", 0.056 * d, dia * 0.75, y=-0.302 * d, z=h / 2 - dia * 0.375)
    yield rod(coat, "y", 0.173 * d, dia * 0.957, y=-0.4135 * d, z=h / 2 - dia * 0.4785)
    yield from row(
        n, 0.144 * d / n, rod(white, "y", 0.057 * d / n, dia, y=-0.414 * d, z=h / 2 - dia / 2), "y"
    )
    yield rounded(white, 0.468 * w, 0.138 * d, 0.041 * h, y=-0.075 * d, z=0.951 * h, name="band")
    yield label(
        "band",
        {2: "BALM", 3: "HAND", 4: "SUN", 5: "GEL", 6: "CARE", 7: "CALM"}[n],
        style="paper",
        size=(0.88, 0.511),
    )


def pump_bottles(w, d, h, coat, n):
    y = 0.079 * d
    cross = (
        (0, 0.867, 0.853, 0.284),
        (0.021, 0.968, 0.961, 0.329),
        (0.085, 1, 1, 0.332),
        (0.807, 0.985, 0.987, 0.326),
        (0.889, 0.957, 0.937, 0.343),
        (0.951, 0.811, 0.794, 0.388),
        (1, 0.477, 0.492, 0.474),
    )
    yield from grip(shaped(coat, w, 0.842 * d, 0.731 * h, cross, y=y), "x")
    yield label(
        "grip",
        {2: "LOTION", 3: "SHAMPOO", 4: "CLEAN", 5: "SHOWER", 6: "WASH", 7: "SUN"}[n],
        face="front",
        style="paper",
        size=(0.535, 0.303),
        offset=(0, -0.023),
    )
    dia = min(w, d)
    yield rod(white, "z", 0.108 * h, 0.439 * dia, y=y, z=0.731 * h)
    for i in range(n):
        yield rod(coat, "z", 0.048 * h / n, 0.461 * dia, y=y, z=(0.736 + 0.096 * i / n) * h)
    yield rod(slate, "z", 0.099 * h, 0.145 * dia, y=y, z=0.839 * h)
    spout = shaped(
        white,
        0.321 * w,
        0.735 * d,
        0.073 * h,
        (
            (0, 0.491, 0.596, 0.264, 0, -0.195),
            (0.417, 0.569, 0.793, 0.277, 0, 0.003),
            (0.718, 0.903, 1, 0.331),
            (1, 1, 0.941, 0.264),
        ),
        y=-0.1325 * d,
        z=0.927 * h,
        axis="y",
    )
    yield from target(spout, "press", (0, 0.55, 1))
    yield rod(white, "z", 0.041 * h, 0.105 * dia, y=-0.436 * d, z=0.894 * h)


def pocket_combs(w, d, h, coat, n):
    yield from grip(rounded(coat, 0.292 * w, 0.606 * d, h, x=-0.354 * w, y=0.197 * d, corner=0.311))
    yield rounded(
        coat, 0.747 * w, 0.259 * d, 0.83 * h, x=0.1265 * w, y=0.37 * d, z=0.085 * h, corner=0.329
    )
    pitch = 0.696 * w / n
    tooth = shaped(
        coat,
        0.548 * pitch,
        0.774 * d,
        0.599 * h,
        (
            (0, 0.222, 0.366, 0.421),
            (0.079, 0.516, 0.719, 0.365),
            (0.891, 0.788, 0.932, 0.292),
            (1, 1, 1, 0.224),
        ),
        x=0.146 * w,
        y=-0.113 * d,
        z=0.2005 * h,
        axis="y",
    )
    yield from row(n, pitch, tooth)


def shaving_brushes(w, d, h, coat, n):
    dia = min(w, d)
    yield from grip(
        lathe(
            coat,
            dia,
            0.444 * h,
            (
                (0, 0),
                (0, 0.863),
                (0.049, 0.959),
                (0.129, 1),
                (0.228, 0.937),
                (0.331, 0.779),
                (0.554, 0.729),
                (0.76, 0.867),
                (0.914, 0.979),
                (1, 0.973),
                (1, 0),
            ),
        )
    )
    yield rod(steel, "z", 0.065 * h, 0.951 * dia, z=0.444 * h)
    yield rod(coat, "z", 0.028 * h, 0.983 * dia, z=0.509 * h)
    # A fan of soft fibers above a narrow bound knot.
    yield shaped(
        linen,
        w,
        d,
        0.463 * h,
        (
            (0, 0.63, 0.61, 0.469),
            (0.419, 0.813, 0.806, 0.471),
            (0.692, 1, 1, 0.464),
            (0.849, 0.931, 0.954, 0.477),
            (0.958, 0.661, 0.683, 0.472),
            (1, 0.379, 0.333, 0.485),
        ),
        z=0.537 * h,
    )
    for i in range(n):
        t = (i + 0.5) / n - 0.5
        yield rod(
            linen,
            "z",
            (0.419 - 0.174 * abs(t)) * h,
            0.569 * w / n,
            x=t * 0.756 * w,
            y=-(0.244 - 0.319 * abs(t)) * d,
            z=0.537 * h,
        )


def roller_massagers(w, d, h, coat, n):
    y = (d - h) / 2
    yield from grip(
        lathe(
            coat,
            0.654 * h,
            0.551 * d,
            (
                (0, 0),
                (0, 0.71),
                (0.068, 0.952),
                (0.185, 1),
                (0.71, 0.749),
                (0.915, 0.859),
                (1, 0.78),
                (1, 0),
            ),
            y=-0.2245 * d,
            z=0.173 * h,
            axis="y",
        ),
        "x",
    )
    yield rod(steel, "y", y - 0.05 * d, 0.249 * h, y=(y + 0.05 * d) / 2, z=0.3755 * h)
    yield rod(steel, "x", w, 0.189 * h, y=y, z=0.4055 * h)
    pitch = 0.448 * w / n
    tread = (
        (0, 0),
        (0, 0.564),
        (0.132, 0.841),
        (0.273, 0.956),
        (0.5, 1),
        (0.727, 0.956),
        (0.868, 0.841),
        (1, 0.564),
        (1, 0),
    )
    for i in range(n):
        x = (i - (n - 1) / 2) * pitch
        roller = lathe(rubber, h, 0.916 * pitch, tread, x=x, y=y, axis="x")
        yield from row(2, 0.535 * w, roller)
    yield from row(2, 0.97 * w, rod(steel, "x", 0.03 * w, 0.318 * h, y=y, z=0.341 * h))


def reflex_hammers(w, d, h, coat, n):
    y = (d - h) / 2
    yield rod(steel, "y", y, 0.29 * h, y=y / 2, z=0.355 * h)
    handle = lathe(
        slate,
        0.723 * h,
        0.5 * d,
        (
            (0, 0),
            (0, 0.586),
            (0.045, 0.997),
            (0.31, 1),
            (0.62, 0.926),
            (0.859, 0.842),
            (1, 0.729),
            (1, 0),
        ),
        y=-0.25 * d,
        z=0.1385 * h,
        axis="y",
    )
    bands = row(
        n, 0.298 * d / n, rod(coat, "y", 0.129 * d / n, 0.778 * h, y=-0.277 * d, z=0.111 * h), "y"
    )
    yield from banded_grip(handle, bands, "x")
    yield rod(steel, "x", 0.502 * w, 0.684 * h, y=y, z=0.158 * h)
    yield lathe(
        coat,
        0.68 * h,
        0.253 * w,
        ((0, 0), (0.029, 0.33), (0.433, 0.818), (0.894, 1), (1, 0.943), (1, 0)),
        x=-0.3735 * w,
        y=y,
        z=0.16 * h,
        axis="x",
    )
    head = lathe(
        coat,
        h,
        0.253 * w,
        ((0, 0), (0, 0.543), (0.485, 0.935), (0.691, 1), (0.88, 0.943), (0.98, 0.71), (1, 0)),
        x=0.3735 * w,
        y=y,
        axis="x",
    )
    yield from target(head, "tap", (1, 0, 0))


def specimen_racks(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.093 * h, corner=0.113))
    yield from row(2, w - 8, B(coat, 6, d - 7, 0.564 * h, z=0.093 * h))
    pitch = (w - 14) / n
    dia = min(0.725 * pitch, d * 0.613)
    yield from row(2, (d + dia) / 2, B(coat, w - 14, (d - dia) / 2, 0.069 * h, z=0.588 * h), "y")
    yield from row(n - 1, pitch, B(coat, pitch - dia, dia, 0.069 * h, z=0.588 * h))
    tubes = lathe(
        glass,
        0.932 * dia,
        0.773 * h,
        (
            (0, 0),
            (0.021, 0.51),
            (0.063, 0.817),
            (0.129, 0.964),
            (0.209, 1),
            (0.911, 1),
            (0.961, 0.796),
            (1, 0.782),
            (1, 0),
        ),
        z=0.093 * h,
    )
    yield from row(n, pitch, tubes)
    yield from row(n, pitch, rod(white, "z", 0.045 * h, 0.871 * dia, z=0.841 * h))
    yield from row(n, pitch, rod(coat, "z", 0.114 * h, dia, z=0.886 * h))
    yield from row(n, pitch, rod(white, "z", 0.014 * h, 1.038 * dia, z=0.914 * h))
    yield from row(
        n, pitch, B(white, 0.417 * dia, 0.045 * dia, 0.225 * h, y=-0.458 * dia, z=0.253 * h)
    )
