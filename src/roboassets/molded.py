"""Broad-faced packages for grasping across the narrow axis. Units are mm and g."""

from . import construction as c
from .model import Marking, Site
from .stock.parts import grip, lathe, rounded, shaped

# ID, width, depth, height, gross mass, pigment, closure, waist fraction, neck offset
_STOCK = (
    ("oval_mustard_squeeze_bottle", 86, 52, 190, 505, c.yellow, "tip", 0.84, 0),
    ("oval_ketchup_squeeze_bottle", 82, 56, 224, 620, c.red, "tip", 0.91, 0),
    ("oval_mayonnaise_squeeze_bottle", 91, 61, 198, 565, c.white, "flip", 0.82, 0),
    ("mustard_flip_cap_bottle", 76, 48, 158, 321, c.yellow, "flip", 0.89, 0),
    ("surface_cleaner_bottle", 89, 53, 241, 708, c.white, "trigger", 0.97, 0.07),
    ("window_cleaner_bottle", 101, 58, 267, 809, c.blue, "trigger", 0.82, -0.08),
    ("stain_remover_bottle", 95, 60, 254, 790, c.orange, "trigger", 0.92, 0.04),
    ("oval_shampoo_bottle", 78, 43, 201, 437, c.teal, "flip", 0.94, 0.04),
    ("oval_hand_lotion_bottle", 75, 45, 184, 365, c.mint, "flip", 0.85, 0),
    ("squeeze_glue_bottle", 68, 32, 146, 165, c.white, "tip", 0.99, 0),
)


def _package(name, w, d, h, grams, stock, closure, waist, offset):
    spray = closure == "trigger"
    b = h * (0.77 if spray else 0.89 if closure == "flip" else 0.80)
    neck = d * 0.61
    x = w * offset
    # A flat label panel between the grip and shoulder allows an unwarped print.
    low, high = (0.12, 0.61) if spray else (0.54, 0.79)
    stations = [
        (0, 0.86, 0.84, 0.31),
        (0.018, 0.965, 0.96, 0.33),
        (0.061, 1, 1, 0.35),
        (low, 1, 1, 0.31),
        (high, 1, 1, 0.31),
        (0.843, 0.955, 0.93, 0.35),
        (0.91, 0.79, 0.82, 0.38, offset * 0.5, 0),
        (0.977, neck / w + 0.058, neck / d + 0.04, 0.47, offset, 0),
        (1, neck / w, neck / d, 0.49, offset, 0),
    ]
    if spray:
        stations.insert(5, (0.72, waist, 0.96, 0.32))
    else:
        stations[3:3] = [
            (0.17, 0.98, 0.97, 0.35),
            (0.345, waist, 0.88, 0.39),
            (0.45, 0.94, 0.96, 0.35),
        ]
    body = shaped(stock, w, d, b, stations)
    parts = list(grip(body, "y"))
    parts.append(
        rounded(
            c.white,
            w * 0.61,
            1.1,
            b * (high - low) * 0.96,
            0,
            -d / 2,
            b * (low + 0.02 * (high - low)),
            "label",
            corner=0.3,
        )
    )
    left = h - b
    cap = c.blue if spray else c.orange if "glue" in name else stock
    parts.extend(
        [
            c.rod(c.white, "z", left * 0.12, neck, x=x, z=b),
            c.rod(cap, "z", left * 0.39, neck * 1.13, x=x, z=b + left * 0.12),
        ]
    )
    if spray:
        parts.extend(
            [
                rounded(
                    c.white,
                    w * 0.84,
                    d * 0.52,
                    left * 0.49,
                    x - w * 0.08,
                    0,
                    b + left * 0.51,
                    "head",
                    corner=0.34,
                ),
                rounded(
                    cap, w * 0.13, d * 0.49, left * 0.35, x - w * 0.54, 0, b + left * 0.56, "nozzle"
                ),
                rounded(
                    cap,
                    w * 0.1,
                    d * 0.34,
                    left * 0.61,
                    x - w * 0.345,
                    0,
                    b - left * 0.09,
                    "trigger",
                ),
            ]
        )
    elif closure == "flip":
        parts.extend(
            [
                c.rod(c.iron, "z", left * 0.07, neck * 1.06, x=x, z=b + left * 0.51),
                c.rod(c.white, "z", left * 0.42, neck * 1.13, x=x, z=b + left * 0.58),
            ]
        )
    else:
        parts.append(
            lathe(
                cap,
                neck,
                left * 0.49,
                ((0, 0), (0, 0.77), (0.14, 0.64), (0.76, 0.39), (0.92, 0.39), (1, 0.33), (1, 0)),
                x=x,
                z=b + left * 0.51,
                name="nozzle",
            )
        )
    title = (
        name.removeprefix("oval_")
        .removesuffix("_bottle")
        .replace("squeeze", "")
        .replace("_", " ")
        .strip()
    )
    # The spray label covers the front of the grip. Put the opposing contacts
    # below it on the widest ring instead of inside the raised print.
    if spray:
        parts = [
            Site(p.name, p.part, p.actions, (0, p.offset[1], 2 * 0.061 - 1))
            if isinstance(p, Site)
            else p
            for p in parts
        ]
    return c.Design(
        "bottles",
        "household" if spray else "retail",
        ("grasp", "place"),
        grams,
        tuple(p for p in parts if isinstance(p, c.Block)),
        (),
        None,
        tuple(p for p in parts if isinstance(p, Site)),
        (Marking("product", "label", title.upper(), style="badge", language="en"),),
    )


MOLDED = {row[0]: _package(*row) for row in _STOCK}
