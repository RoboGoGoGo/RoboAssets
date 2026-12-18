"""Retail packs. Seams and folded closures stay within the outside dimensions."""

from ..construction import Block as B
from ..construction import Stock, white
from ..finishes import TEAL
from ..model import Site
from .parts import grip, label, lathe, paper, rounded, shaped


def _title(name):
    return (
        name.partition("@")[0]
        .removesuffix("_box")
        .removesuffix("_carton")
        .replace("_", " ")
        .upper()
    )


def pantry_boxes(w, d, h, coat, n, line):
    cream = paper if min(coat.finish.rgb) < 192 else Stock("paper", TEAL, 0.53)
    # Overlapping end flaps with the glue line towards the rear.
    tuck = line in {"tea_box", "herbal_tea", "coffee_pods", "biscuits", "crackers", "wafer_box"}
    window = line in {"rice_box", "pasta_box", "noodle_box", "oats", "granola_box"}
    lip = min(2, 0.017 * h)
    depth = 0.585 if tuck else 0.462
    yield from grip(
        rounded(coat, w, d - 1.6, h - 1.8 * lip, z=0.88 * lip, corner=0.027, lip=0.008), "x"
    )
    yield B(coat, w, d, lip)
    yield B(coat, w, d - 0.6, lip, z=h - 1.92 * lip)
    flap = 0.79 * lip if tuck else lip
    yield B(
        cream if tuck else coat,
        w * 0.994,
        d * depth,
        flap,
        0,
        0.5 * d * (depth - 1),
        h - lip,
        "tab",
    )
    yield B(coat, w * 0.994, d * (0.984 - depth), flap, 0, 0.5 * d * (depth + 0.016), h - lip)
    if tuck:
        yield rounded(
            cream,
            w * 0.253,
            d * 0.197,
            0.61 * lip,
            0,
            d * (depth - 0.474),
            h - lip * 0.61,
            "catch",
            corner=0.46,
        )
    span = w * n / 100
    # Short cartons open across the broad face. Tall cereal boxes have a
    # tear-off band, while grain and pasta packs have a viewing strip.
    front = h * (0.416 if tuck else 0.31 if window else 0.375)
    z = h * (0.312 if tuck else 0.539 if window else 0.432)
    yield rounded(cream, span, 0.66, front, 0, -d / 2 + 0.539, z, "front", corner=0.183)
    yield label(
        "front",
        _title(line),
        face="front",
        style="badge" if tuck else "carton" if not window else "paper",
        size=(0.925, 0.896),
    )
    if window:
        # Tinted viewing strip with a folded paper border.
        frame = Stock("paper", TEAL, 0.53)
        yield B(cream, 0.529 * w, 0.62, h * 0.173, 0, -d / 2 + 0.536, h * 0.183)
        yield B(frame, 0.486 * w, 0.38, h * 0.139, 0, -d / 2 + 0.19, h * 0.2)
    elif tuck:
        yield B(cream, 0.995 * w, 0.87, h * 0.049, 0, -d / 2 + 0.435, h * 0.831)
    else:
        for i in range(2):
            yield B(
                cream,
                w * (0.984 if i == 0 else 0.843),
                0.894,
                (0.062 if i == 0 else 0.016) * h,
                0,
                -d / 2 + 0.447,
                (0.124 + 0.092 * i) * h,
            )


def cartons(w, d, h, coat, n, line):
    # Gable-top cartons have heat-sealed fins. Aseptic rectangular packs have
    # folded corners, a low screw closure and an anti-tamper ring.
    screw = line in (
        "soy_milk",
        "chocolate_milk",
        "coconut_milk",
        "rice_milk",
        "vegetable_stock",
        "peach_nectar",
        "cranberry_carton",
        "lemonade_carton",
    )
    rise = n if not screw else n * 0.394
    top = h - rise
    yield B(coat, w, d, 2.2, name="seam")
    yield rounded(coat, w, d - 1.02, top - 1.58, z=1.68, name="base", corner=0.025, lip=0.007)
    for side, name in ((-1, "left"), (1, "right")):
        yield Site("grasp_" + name, "base", ("grasp",), (side, 0, 0))
    title = _title(line)
    title = (
        title.removesuffix(" MILK") + "\nMILK"
        if title.endswith(" MILK")
        else title.replace(" ", "\n", 1)
    )
    yield label("base", title, face="front", size=(0.826, 0.558), style="carton", offset=(0, 0.05))
    yield B(paper, w * 0.993, 0.59, h * 0.017, 0, -d / 2 + 0.295, 0.077 * h)
    if screw:
        yield B(coat, w, d, 0.178 * rise, z=top - 0.338 * rise)
        yield B(paper, w * 0.99, d * 0.963, 0.19 * rise, z=top - 0.169 * rise)
        for side in (-1, 1):
            yield B(coat, 0.173 * w, 0.932 * d, 0.093 * rise, side * 0.408 * w, 0, top)
        diameter = min(0.398 * w, 0.451 * d, 31)
        x = 0.085 * w
        y = -0.151 * d
        yield lathe(
            white,
            diameter,
            0.524 * rise,
            ((0, 0), (0, 1), (0.28, 1), (0.34, 0.787), (1, 0.787), (1, 0)),
            x,
            y,
            top,
            "neck",
        )
        yield lathe(
            white,
            diameter,
            0.641 * rise,
            ((0, 0), (0, 0.937), (0.123, 1), (0.853, 1), (1, 0.924), (1, 0)),
            x,
            y,
            h - 0.641 * rise,
            "cap",
        )
    else:
        yield shaped(
            paper,
            w,
            d,
            0.766 * rise,
            (
                (0, 1, 1, 0.018),
                (0.04, 1, 1, 0.02),
                (0.949, 0.985, 0.101, 0.135),
                (1, 0.985, 0.039, 0.26),
            ),
            z=top - 0.02 * rise,
            name="gable",
        )
        yield B(coat, 0.986 * w, 0.046 * d, rise * 0.266, z=h - rise * 0.266, name="seal")
        yield B(white, 0.988 * w, 0.053 * d, 0.037 * rise, z=h - 0.086 * rise, name="strip")
