"""Build loose objects from the dimensioned stock. All geometry is local to the asset."""

from math import sqrt

from .bottles import bottle, dispenser, lab_bottle
from .finishes import BRASS, INK, IVORY, OAK, STEEL, TEAL
from .model import Asset, Part, Site
from .packaging import jar, tin
from .presets import RETAIL
from .products import rectangular, round_goods
from .series import RECIPES
from .spindles import spindle


def build_item(name, finish=None, *, spec=None):
    if spec is None:
        spec = RECIPES[name]
    if spec.family == "mallets":
        from .stock.striking import _design

        return _design(spec).build(name, finish)
    if spec.family in RECIPES.facets:
        from .stock import build

        return build(name, spec, finish)
    color = spec.material if finish is None else finish
    accent = IVORY if color != IVORY else TEAL
    size = tuple(mm / 1000 for mm in spec.size)
    if len(size) == 1:
        r = size[0] / 2
        proxy = (r,)
        h = 2 * r
    elif len(size) == 2:
        r, h = size[0] / 2, size[1]
        proxy = (r, h)
    else:
        w, d, h = size
        proxy = size
    parts = [Part("proxy", (0, 0, h / 2), proxy, INK, "body", spec.grams / 1000, visible=False)]

    def band(key, radius, bottom, top, mat, rounding=0.12):
        # Radial dimensions are fractions of the maximum radius, heights of H.
        dims = (radius * r, (top - bottom) * h)
        parts.append(
            Part(
                key,
                (0, 0, (bottom + top) * h / 2),
                dims,
                mat,
                "body",
                bevel=min(dims) * rounding,
                collision=False,
            )
        )

    def turn(key, mat, *points):
        parts.append(Part.revolved(key, [(x * r, z * h) for x, z in points], mat, "body"))

    def box(key, center, dims, mat, rounding=0.08):
        # Same convention as band, with separate X and Y spans.
        lengths = tuple(a * b for a, b in zip(dims, (w, d, h), strict=True))
        parts.append(
            Part(
                key,
                (center[0] * w, center[1] * d, center[2] * h),
                lengths,
                mat,
                "body",
                bevel=min(lengths) * rounding,
                collision=False,
            )
        )

    family = spec.family
    product = spec.product
    markings = []
    k = spec.feature
    if family == "produce":
        a = k / 100
        turn(
            "skin",
            color,
            (0, 0),
            (0.34, 0),
            (0.61, 0.045),
            (0.83, 0.134),
            (0.96, 0.25),
            (1, 0.39),
            (0.98, 0.49),
            ((1 + a) * 0.5, 0.59),
            (a, 0.705),
            (a * 0.92, 0.79),
            (a * 0.75, 0.873),
            (a * 0.51, 0.913),
            (a * 0.26, 0.926),
            (0, 0.88),
        )
        band("stem", 0.064, 0.87, 1, OAK)
    elif family == "lab_bottles":
        markings.append(lab_bottle(spec, color, band, turn))
    elif family == "bottles":
        markings.append(bottle(spec, parts, color, band, turn))
    elif family == "tins":
        markings.append(tin(product, spec, parts, color, band, turn))
    elif family == "jars":
        markings.append(jar(product, spec, color, band, turn))
    elif family == "dispensers":
        markings.append(dispenser(spec, parts, color, band, turn))
    elif family in ("dishes", "drinkware"):
        a = k / 100
        if family == "dishes":
            turn(
                "glaze",
                color,
                (0, 0),
                (a, 0),
                (a, 0.09),
                (a + 0.025, 0.14),
                (a + (1 - a) * 0.52, 0.30),
                (0.966, 0.695),
                (1, 0.942),
                (0.987, 1),
                (0.954, 1),
                (0.924, 0.774),
                (a + (1 - a) * 0.42, 0.46),
                (a, 0.295),
                (0, 0.295),
            )
            band("foot", a + 0.01, 0.015, 0.065, accent)
        else:
            turn(
                "glaze",
                color,
                (0, 0),
                (a - 0.05, 0),
                (a, 0.03),
                (a + 0.02, 0.14),
                (0.982, 0.883),
                (1, 0.972),
                (0.99, 1),
                (0.931, 1),
                (0.913, 0.962),
                (a - 0.064, 0.146),
                (a - 0.12, 0.093),
                (0, 0.093),
            )

    elif family == "ceramics":
        a = k / 100
        turn(
            "stoneware",
            color,
            (0, 0),
            (0.608, 0),
            (0.693, 0.017),
            (0.906, 0.147),
            (0.99, 0.30),
            (1, 0.401),
            (0.972, 0.534),
            ((1 + a) * 0.5, 0.695),
            (a, 0.837),
            (a, 0.975),
            (a * 0.99, 1),
            (a * 0.865, 1),
            (a * 0.835, 0.846),
            ((1 + a) * 0.45, 0.69),
            (0.88, 0.522),
            (0.927, 0.391),
            (0.91, 0.298),
            (0.807, 0.16),
            (0.59, 0.06),
            (0, 0.06),
        )
        band("foot", 0.695, 0.007, 0.021, BRASS)
    elif family in ("spools", "castors"):
        spindle(spec, parts=parts, color=color, turn=turn)
    elif family == "candles":
        a = 0.94 * k / 100
        band("holder", 1, 0, a, BRASS if a < 0.4 else STEEL, 0.055)
        band("wax", 0.93, a * 0.92, 0.934, color, 0.018)
        band("wick", 0.052, 0.93, 1, INK)
    elif family == "balls":
        parts.append(Part("ball", (0, 0, r), (r,), color, "body", collision=False))
        if k:
            # Follow the sphere rather than drawing a flat cylinder through it.
            b = k / spec.size[0]
            points = [(0, 0.5 - b * 0.5)]
            for i in range(-4, 5):
                z = i * b / 4
                points.append((sqrt(1 - z * z) + 0.001, 0.5 + z * 0.5))
            turn("stripe", accent, *points, (0, 0.5 + b * 0.5))
    elif len(size) == 2:
        round_goods(spec, parts, color, band, turn)
    else:
        rectangular(spec, parts, color, box)
    sites = ()
    if name == "salad_tomato":
        sites = (
            Site("left_side", "skin", ("grasp",), (-1, 0, 2 * 0.39 / 0.926 - 1)),
            Site("right_side", "skin", ("grasp",), (1, 0, 2 * 0.39 / 0.926 - 1)),
        )
    elif family == "lab_bottles":
        sites = (
            Site("grasp_left", "body", ("grasp",), (-1, 0, -0.16)),
            Site("grasp_right", "body", ("grasp",), (1, 0, -0.16)),
            Site("lid", "cap", ("turn", "lift"), (1, 0, 0)),
        )
    elif name in RETAIL:
        grip = "wrap" if family == "tins" else "label"
        sites = (
            Site("grasp_left", grip, ("grasp",), (-1, 0, 0)),
            Site("grasp_right", grip, ("grasp",), (1, 0, 0)),
        )
    return Asset(name, parts, markings=markings, sites=sites)
