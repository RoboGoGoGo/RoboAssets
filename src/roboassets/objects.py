"""Build loose objects from the dimensioned stock. All geometry is local to the asset."""

from math import sqrt

from .finishes import BRASS, INK, IVORY, OAK, STEEL, TEAL
from .model import Asset, Part
from .products import rectangular, round_goods
from .series import RECIPES


def build_item(name, finish=None, *, spec=None):
    if spec is None:
        spec = RECIPES[name]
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
    elif family == "bottles":
        a = k / spec.size[0]
        turn(
            "body",
            color,
            (0, 0),
            (0.87, 0),
            (0.95, 0.014),
            (0.988, 0.041),
            (0.988, 0.645),
            (0.97, 0.69),
            (0.81, 0.737),
            (a + 0.06, 0.79),
            (a, 0.815),
            (a, 0.935),
            (0, 0.935),
        )
        band("label", 1, 0.185, 0.51, accent)
        band("stripe", 1, 0.52, 0.551, BRASS)
        band("seal", a + 0.042, 0.888, 0.912, INK)
        band("cap", a + 0.07, 0.915, 1, STEEL)
    elif family == "tins":
        band("metal", 0.965, 0.01, 0.975, STEEL, 0.035)
        band("wrap", 0.973, 0.057, 0.938, color, 0.012)
        for i in range(k):
            low = 0.15 + i * 0.095
            band(f"bead_{i}", 0.987, low, low + 0.035, color)
        band("rule", 0.986, 0.73, 0.78, accent)
        band("foot", 1, 0, 0.058, STEEL)
        band("rim", 1, 0.932, 0.989, STEEL)
        band("lid", 0.84, 0.968, 0.996, INK)
        band("cap", 0.8, 0.982, 1, STEEL)
    elif family == "jars":
        a = k / 100
        turn(
            "body",
            color,
            (0, 0),
            (0.86, 0),
            (0.96, 0.018),
            (0.99, 0.054),
            (0.99, 0.702),
            (0.972, 0.761),
            (a * 0.89, 0.833),
            (a * 0.88, 0.909),
            (0, 0.909),
        )
        band("label", 1, 0.236, 0.588, accent)
        band("lip", a, 0.84, 0.873, INK)
        band("lid", a, 0.878, 0.99, BRASS)
        band("disk", a * 0.83, 0.96, 1, STEEL)
    elif family == "dispensers":
        turn(
            "body",
            color,
            (0, 0),
            (0.86, 0),
            (0.966, 0.032),
            (1, 0.092),
            (1, 0.606),
            (0.953, 0.674),
            (0.84, 0.714),
            (0.57, 0.755),
            (0.394, 0.79),
            (0.38, 0.85),
            (0, 0.85),
        )
        band("sleeve", 0.45, 0.788, 0.875, STEEL)
        band("piston", 0.16, 0.87, 0.955, IVORY)
        length = k / 1000
        parts.append(
            Part(
                "pump",
                (0, r * 0.32 - length / 2, h * 0.974),
                (r * 0.5, length, h * 0.052),
                INK,
                "body",
                collision=False,
                bevel=h * 0.012,
            )
        )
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
    elif family == "spools":
        band("core", 0.52, 0.01, 0.99, OAK)
        for i in range(k):
            band(f"coil_{i}", 0.91, 0.09 + i * 0.82 / k, 0.09 + (i + 1) * 0.82 / k, color, 0.22)
        band("base", 1, 0, 0.091, INK)
        band("flange", 1, 0.908, 0.995, INK)
        band("hub", 0.46, 0.99, 1, STEEL)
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
    elif family == "pantry_boxes":
        box("pack", (0, 0, 0.495), (1, 0.995, 0.99), color, 0.033)
        box("front", (0, -0.497, 0.56), (k / 100, 0.004, 0.48), accent)
        for i in range(3):
            box(
                f"mark_{i}", (0, -0.5, 0.61 - i * 0.059), (k / 146 - i * 0.078, 0.002, 0.026), color
            )
        box("tab", (0, 0, 0.994), (0.99, 0.49, 0.012), accent)
    elif family == "cartons":
        a = k / spec.size[-1]
        box("base", (0, 0, (1 - a) / 2), (1, 1, 1 - a), color, 0.028)
        box("label", (0, -0.5, 0.44), (0.74, 0.008, 0.36), accent)
        for i in range(8):
            box(
                f"fold_{i}",
                (0, 0, 1 - a + (i + 0.5) * a * 0.106),
                (0.994, 1 - (i + 0.5) / 8, a * 0.109),
                accent,
                0.025,
            )
        box("seal", (0, 0, 1 - a * 0.076), (0.99, 0.065, a * 0.152), color, 0.1)
    elif family == "linens":
        for i in range(k):
            z = (i + 0.5) / k
            box(f"layer_{i}", (0, 0, z), (1, 1, 1 / k), color, 0.33)
            box(f"stripe_{i}", (-0.32, -0.493, z), (0.059, 0.015, 0.6 / k), accent, 0.22)
            box(f"welt_{i}", (-0.244, -0.493, z), (0.016, 0.015, 0.6 / k), accent, 0.22)
    elif family == "stationery":
        box("pages", (0.015, 0, 0.5), (0.919, 0.941, 0.784), IVORY)
        box("binding", (-0.453, 0, 0.5), (0.094, 1, 1), color, 0.25)
        for i, z in enumerate((0.054, 0.938)):
            box(f"cover_{i}", (0.017, 0, z), (0.966, 1, 0.108), color)
        box("title", (0, 0.249, 0.994), (0.702, 0.168, 0.012), BRASS)
        for i in range(k):
            box(f"line_{i}", (0, 0.093 - 0.049 * i, 0.994), (0.53, 0.016, 0.012), accent)
    elif family == "electronics":
        box("body", (0, 0, 0.416), (1, 1, 0.832), color, 0.21)
        box("bezel", (0, 0.238, 0.842), (0.86, 0.376, 0.052), INK)
        box("screen", (0, 0.238, 0.87), (0.758, 0.315, 0.025), TEAL)
        for i in range(4):
            for j in range(k):
                x = 0.86 * ((j + 0.5) / k - 0.5)
                box(
                    f"key_{i}_{j}",
                    (x, -0.043 - 0.112 * i, 0.899),
                    (0.676 / k, 0.084, 0.202),
                    BRASS if i == 3 and j == k - 1 else accent,
                    0.23,
                )
    elif family == "cases":
        box("shell", (0, 0, 0.389), (0.931, 0.977, 0.778), color, 0.115)
        box("gasket", (0, 0, 0.748), (0.945, 0.99, 0.071), INK)
        box("lid", (0, 0, 0.88), (0.946, 1, 0.22), color, 0.203)
        for i, sign in enumerate((-1, 1)):
            box(
                f"clamp_{i}", (0.47 * sign, 0, 0.713), (0.06, k / spec.size[1], 0.427), STEEL, 0.168
            )
        box("inlay", (0, 0, 0.995), (0.59, 0.593, 0.010), accent)
    elif family == "shipping":
        a = k / spec.size[0]
        box("carton", (0, 0, 0.495), (0.997, 0.992, 0.99), color, 0.014)
        box("tape", (0, 0, 0.5), (a, 1, 0.998), BRASS, 0.013)
        box("label", (0.281, 0, 0.989), (0.214, 0.541, 0.016), IVORY)
        for i in range(9):
            box(
                f"bar_{i}",
                (0.2 + i * 0.020, -0.079, 0.998),
                (0.006 + 0.003 * (i % 3), 0.18, 0.004),
                INK,
                0,
            )
    elif len(size) == 2:
        round_goods(spec, parts, color, band, turn)
    else:
        rectangular(spec, parts, color, box)
    return Asset(name, parts)
