"""Geometry for tools, equipment and kitchenware. Local Z is up."""

from .finishes import BRASS, INK, IVORY, OAK, STEEL, TEAL
from .model import Part, Radial
from .series import OPEN, RECIPES


def vessel(recipe):
    """One section list drives both the visual profile and the collision hulls."""
    r, h = recipe.size[0] / 2000, recipe.size[1] / 1000
    foot = recipe.feature / 100
    if recipe.family in RECIPES.vessels:
        from .stock.vessels import sections

        rows = sections(recipe.family, foot)
    elif recipe.family == "mixing_bowls":
        rows = ((0.09, foot + 0.13, foot), (0.46, 0.88, 0.82), (1.0, 1.0, 0.95))
    elif recipe.family == "planters":
        rows = ((0.08, foot + 0.012, foot - 0.052), (0.82, 0.942, 0.89), (1.0, 1.0, 0.907))
    elif recipe.family == "ramekins":
        rows = ((0.15, foot + 0.01, foot - 0.11), (1.0, 1.0, 0.90))
    else:
        rows = ((0.052, foot + 0.002, foot - 0.055), (1.0, 1.0, 0.947))
    return Radial(r * foot, tuple((z * h, outer * r, inner * r) for z, outer, inner in rows))


def shell(radial, color):
    outer = [(b, z) for z, b, _ in radial.sections]
    inner = [(a, z) for z, _, a in reversed(radial.sections)]
    profile = [(0, 0), (radial.foot, 0), *outer, *inner, (0, inner[-1][1])]
    return Part.revolved("shell", profile, color, "body")


def round_goods(recipe, parts, color, band, turn):
    family, k = recipe.family, recipe.feature
    r, h = recipe.size[0] / 2000, recipe.size[1] / 1000
    if family in OPEN:
        radial = vessel(recipe)
        parts.append(shell(radial, color))
        if family == "beakers":
            for j in range(1, 10):
                z = j / 10
                a = radial.foot / r
                parts.append(
                    Part(
                        f"tick_{j}",
                        (0, -r * (a + (1 - a) * z), h * z),
                        (r * (0.34 if j % 2 else 0.18), r * 0.027, 0.009 * h),
                        INK,
                        "body",
                        collision=False,
                    )
                )
        else:
            band("foot", radial.foot / r, 0, 0.042, STEEL if family == "ramekins" else color)
    elif family == "drums":
        band("shell", 0.963, 0.025, 0.95, color, 0.04)
        for i in range(k):
            z = 0.16 + 0.58 * i / (k - 1)
            band(f"rib_{i}", 1, z, z + 0.037, color, 0.34)
        band("base", 1, 0, 0.044, STEEL)
        band("lip", 1, 0.931, 0.978, STEEL)
        band("lid", 0.92, 0.965, 0.982, color)
        for i, x in enumerate((-0.63, 0.63)):
            parts.append(
                Part(
                    f"port_{i}",
                    (r * x, 0, h * 0.991),
                    (r * (0.13 + 0.07 * i), h * 0.018),
                    INK,
                    "body",
                    collision=False,
                )
            )
    elif family == "filters":
        band("core", 0.78, 0.04, 0.96, IVORY)
        for i in range(k):
            band(f"pleat_{i}", 0.936, 0.09 + 0.82 * i / k, 0.09 + 0.82 * (i + 0.8) / k, color, 0.16)
        band("heel", 1, 0, 0.09, INK)
        band("cap", 1, 0.91, 0.982, STEEL)
        band("seal", 0.72, 0.974, 1, INK)
        band("inlet", 0.48, 0.995, 1, TEAL)
    elif family == "lenses":
        band("mount", 0.84, 0, 0.13, STEEL)
        band("barrel", 0.951, 0.09, 0.936, color)
        band("index", 0.987, 0.205, 0.244, BRASS)
        for i in range(k):
            band(f"focus_{i}", 1, 0.35 + 0.41 * i / k, 0.35 + 0.41 * (i + 0.84) / k, INK, 0.25)
        band("rim", 1, 0.879, 0.978, INK)
        band("bezel", 0.857, 0.949, 0.993, STEEL)
        band("glass", 0.777, 0.987, 1, TEAL)
    elif family == "knobs":
        band("skirt", 1, 0, 0.19, STEEL)
        band("grip", 0.811, 0.15, 0.943, color, 0.15)
        for i in range(k):
            band(f"groove_{i}", 0.835, 0.24 + 0.53 * i / k, 0.24 + 0.53 * (i + 0.57) / k, INK)
        band("cap", 0.72, 0.89, 0.967, color)
        parts.append(
            Part(
                "pointer",
                (0, r * 0.41, h * 0.98),
                (r * 0.081, r * 0.59, h * 0.04),
                IVORY,
                "body",
                collision=False,
            )
        )
    elif family == "castors":
        band("tyre", 0.923, 0.056, 0.944, color, 0.18)
        for i in range(k):
            band(f"tread_{i}", 1, 0.12 + 0.76 * i / k, 0.12 + 0.76 * (i + 0.78) / k, color, 0.25)
        band("hub", 0.63, 0.023, 0.977, STEEL)
        band("bearing", 0.39, 0, 1, INK)
        band("axle", 0.22, 0.94, 1, BRASS)
    elif family == "flasks":
        turn(
            "shell",
            color,
            (0, 0),
            (0.83, 0),
            (0.97, 0.02),
            (0.99, 0.077),
            (0.99, 0.684),
            (0.959, 0.74),
            (0.68, 0.794),
            (0.63, 0.81),
            (0.63, 0.89),
            (0, 0.89),
        )
        for i in range(k):
            band(f"grip_{i}", 1, 0.21 + 0.34 * i / k, 0.21 + 0.34 * (i + 0.72) / k, INK, 0.17)
        band("seal", 0.73, 0.8, 0.843, STEEL)
        band("stopper", 0.776, 0.842, 0.99, color)
        band("top", 0.609, 0.976, 1, STEEL)
    else:
        raise ValueError(f"Unknown round family {family}")


def rectangular(recipe, parts, color, box):
    family, k = recipe.family, recipe.feature
    a = k / 100
    w, d, h = (v / 1000 for v in recipe.size)
    accent = TEAL if color == IVORY else IVORY

    def button(name, x, y, z, diameter, height, finish):
        parts.append(
            Part(
                name,
                (w * x, d * y, h * z),
                (w * diameter / 2, h * height),
                finish,
                "body",
                collision=False,
                bevel=min(w * diameter / 2, h * height) * 0.13,
            )
        )

    if family == "mallets":
        box("shaft", (-a * 0.25, 0, 0.5), (1 - a * 0.5, 0.225, 0.46), OAK, 0.33)
        box("grip", (-0.322, 0, 0.5), (0.356, 0.29, 0.581), INK, 0.38)
        box("head", (0.5 - a / 2, 0, 0.5), (a, 0.79, 1), color, 0.12)
        for i, sign in enumerate((-1, 1)):
            box(
                f"face_{i}",
                (0.5 - a / 2, 0.44 * sign, 0.5),
                (a * 0.96, 0.12, 0.94),
                INK if color != INK else STEEL,
                0.16,
            )
    elif family == "brushes":
        box("handle", (-a / 2, 0, 0.5), (1 - a, 0.435, 1), color, 0.36)
        box("ferrule", (0.433 - a, 0, 0.5), (0.16, 0.97, 0.925), STEEL)
        for i in range(9):
            box(
                f"tuft_{i}",
                (0.5 - a / 2, (i - 4) / 9, 0.5),
                (a, 1 / 9, 0.77),
                OAK if i % 3 else BRASS,
                0.16,
            )
    elif family in ("scrapers", "chisels"):
        edge = family == "scrapers"
        cut = a if edge else 0.48
        box("handle", (-cut / 2, 0, 0.5), (1 - cut, 0.39 if edge else 1, 1), color, 0.34)
        box("ferrule", (0.5 - cut, 0, 0.5), (0.073, 0.42 if edge else 0.92, 0.86), STEEL, 0.19)
        box(
            "blade",
            (0.5 - cut / 2, 0, 0.45),
            (cut, 1 if edge else a, 0.083 if edge else 0.24),
            STEEL,
            0.035,
        )
        if edge:
            for sign in [-1, 1]:
                button(
                    "rivet_left" if sign < 0 else "rivet_right",
                    0.46 - cut,
                    sign * 0.106,
                    0.925,
                    0.036,
                    0.15,
                    BRASS,
                )
        else:
            box("bevel", (0.48, 0, 0.571), (0.04, a, 0.026), IVORY)
    elif family == "rules":
        box("rule", (0, 0, 0.44), (1, 1, 0.88), color, 0.05)
        for i in range(k + 1):
            y = 0.53 if i % 5 == 0 else 0.28
            box(f"mark_{i}", (0.94 * (i / k - 0.5), 0.5 - y / 2, 0.94), (0.005, y, 0.12), INK, 0)
        box("datum", (0, -0.35, 0.94), (0.96, 0.032, 0.12), INK)
    elif family == "levels":
        box("frame", (0, 0, 0.43), (1, 0.86, 0.86), color)
        for i, sign in enumerate((-1, 1)):
            box(f"rail_{i}", (0, sign * 0.451, 0.46), (0.98, 0.098, 0.92), STEEL)
            box(f"cap_{i}", (sign * 0.472, 0, 0.46), (0.056, 1, 0.92), INK)
        for i in range(k):
            x = 0.81 * ((i + 0.5) / k - 0.5)
            box(f"window_{i}", (x, 0, 0.9), (0.72 / k, 0.53, 0.08), INK)
            box(f"vial_{i}", (x, 0, 0.97), (0.61 / k, 0.34, 0.06), IVORY)
            box(f"bubble_{i}", (x, 0, 0.996), (0.15 / k, 0.31, 0.008), TEAL)
    elif family == "bar_clamps":
        box("rail", (0, 0.39, 0.48), (1, 0.159, 0.39), STEEL)
        for i, x in enumerate((-0.444, a - 0.44)):
            box(f"jaw_{i}", (x, 0, 0.5), (0.112, 1, 1), color, 0.12)
            box(
                f"pad_{i}",
                (x + (0.063 if i == 0 else -0.063), -0.364, 0.5),
                (0.014, 0.27, 0.94),
                INK,
            )
        box("screw", (a - 0.305, -0.361, 0.5), (0.24, 0.137, 0.35), STEEL)
        box("grip", (a - 0.194, -0.361, 0.5), (0.126, 0.253, 0.666), INK, 0.35)
    elif family == "floats":
        box("sole", (0, 0, 0.095), (1, 1, 0.19), INK)
        box("plate", (0, 0, 0.22), (0.985, 0.962, 0.075), STEEL)
        for i, sign in enumerate((-1, 1)):
            box(f"post_{i}", (sign * (a - 0.11) / 2, 0, 0.55), (0.094, 0.259, 0.63), color)
        box("handle", (0, 0, 0.832), (a, 0.31, 0.336), color, 0.32)
    elif family == "pliers":
        for i, sign in enumerate((-1, 1)):
            box(
                f"grip_{i}",
                (-a * 0.5 - 0.058, sign * 0.364, 0.5),
                (0.884 - a, 0.272, 0.88),
                color,
                0.35,
            )
            box(f"arm_{i}", (0.389 - a, sign * 0.183, 0.5), (0.128, 0.51, 0.65), STEEL)
            box(f"jaw_{i}", (0.5 - a / 2, sign * 0.105, 0.5), (a, 0.196, 0.71), STEEL)
        button("pivot", 0.426 - a, 0, 0.5, 0.115, 1, INK)
        button("bolt", 0.426 - a, 0, 0.943, 0.062, 0.114, BRASS)
    elif family == "squeegees":
        box("blade", (0, 0.46, 0.47), (1, 0.08, 0.21), INK)
        box("channel", (0, 0.42 - a / 2, 0.5), (0.974, a, 0.63), STEEL)
        box("stem", (0, -a / 2 - 0.04, 0.5), (0.128, 0.92 - a, 0.69), color)
        box("grip", (0, -0.287, 0.5), (0.158, 0.426, 1), color, 0.36)
    else:
        equipment(family, k, color, accent, box, button, w, d)


def equipment(family, k, color, accent, box, button, w, d):
    if family == "boards":
        for i in range(k):
            box(f"strip_{i}", ((i + 0.5) / k - 0.5, 0, 0.5), (1 / k, 1, 1), color, 0.065)
        for i, sign in enumerate((-1, 1)):
            box(f"inlay_{i}", (sign * 0.402, 0, 0.995), (0.011, 0.97, 0.01), BRASS)
    elif family in ("baking_trays", "crates", "baskets"):
        pan = family == "baking_trays"
        box("base", (0, 0, 0.067), (1, 1, 0.134), color)
        for i, sign in enumerate((-1, 1)):
            box(f"end_{i}", (0.478 * sign, 0, 0.556), (0.044, 1, 0.888), color)
            if pan:
                box(f"side_{i}", (0, 0.48 * sign, 0.556), (0.92, 0.04, 0.888), color)
                box(f"lip_{i}", (0, 0.459 * sign, 0.953), (0.937, 0.082, 0.094), STEEL)
            elif family == "crates":
                for j in range(k):
                    box(
                        f"slat_{i}_{j}",
                        (0, 0.471 * sign, 0.134 + 0.866 * (j + 0.5) / k),
                        (0.92, 0.058, 0.706 / k),
                        color,
                    )
            else:
                for j in range(k):
                    box(
                        f"rib_{i}_{j}",
                        (0.914 * ((j + 0.5) / k - 0.5), 0.471 * sign, 0.54),
                        (0.63 / k, 0.054, 0.843),
                        color,
                    )
                box(f"rim_{i}", (0, 0.464 * sign, 0.952), (0.93, 0.072, 0.096), color)
        if pan:
            for i in range(k):
                box(
                    f"ridge_{i}",
                    (0.85 * ((i + 0.5) / k - 0.5), 0, 0.155),
                    (0.051, 0.813, 0.05),
                    color,
                )
    elif family == "toolboxes":
        box("bin", (0, 0, 0.306), (1, 1, 0.612), color)
        box("seam", (0, 0, 0.611), (0.998, 0.994, 0.053), INK)
        box("lid", (0, 0, 0.705), (0.995, 0.974, 0.161), color, 0.18)
        for i in range(k):
            box(
                f"latch_{i}",
                (0.9 * ((i + 0.5) / k - 0.5), -0.489, 0.612),
                (0.099, 0.022, 0.241),
                STEEL,
            )
        for i, sign in enumerate((-1, 1)):
            box(f"bracket_{i}", (0.156 * sign, 0, 0.849), (0.056, 0.13, 0.148), INK)
        box("handle", (0, 0, 0.948), (0.374, 0.135, 0.104), INK, 0.29)
    elif family == "cameras":
        box("chassis", (0, 0, 0.27), (1, 1, 0.54), color, 0.18)
        box("finder", (-0.31, 0.33, 0.554), (0.24, 0.19, 0.06), INK)
        box("flash", (-0.31, 0.332, 0.60), (0.17, 0.135, 0.032), IVORY)
        k = min(k, 96 * d / w)
        button("mount", 0.089, 0, 0.607, k / 100, 0.154, STEEL)
        button("lens", 0.089, 0, 0.79, k / 112, 0.254, INK)
        button("ring", 0.089, 0, 0.914, k / 125, 0.092, STEEL)
        button("glass", 0.089, 0, 0.968, k / 149, 0.064, TEAL)
        box("grip", (-0.397, -0.12, 0.579), (0.17, 0.68, 0.197), INK, 0.32)
    elif family == "speakers":
        box("enclosure", (0, 0, 0.5), (1, 0.941, 1), color)
        for i in range(k):
            z = (i + 0.5) / k
            length = 0.53 if i == k - 1 and k > 1 else 0.786
            box(f"surround_{i}", (0, -0.478, z), (length, 0.044, length / k), INK, 0.36)
            box(
                f"cone_{i}",
                (0, -0.497, z),
                (length * 0.67, 0.006, length * 0.67 / k),
                TEAL if color == INK else STEEL,
            )
            box(f"cap_{i}", (0, -0.499, z), (0.19, 0.002, 0.19 / k), INK)
    elif family == "radios":
        box("housing", (0, 0.02, 0.454), (1, 0.96, 0.908), color, 0.16)
        box("dial", (0.234, -0.47, 0.626), (0.416, 0.036, 0.206), INK)
        box("needle", (0.29, -0.49, 0.626), (0.014, 0.02, 0.155), BRASS)
        for i in range(8):
            box(f"grille_{i}", (-0.256, -0.478, 0.18 + 0.077 * i), (0.37, 0.04, 0.03), INK)
        for i in range(k):
            button(f"knob_{i}", 0.68 * ((i + 0.5) / k - 0.5), 0, 0.95, 0.095, 0.10, STEEL)
    elif family == "scales":
        box("body", (0, 0, 0.355), (1, 1, 0.71), color, 0.19)
        box("display", (-0.192, -0.345, 0.734), (0.329, 0.174, 0.048), INK)
        for i in range(k):
            button(f"key_{i}", 0.039 + 0.37 * (i + 0.5) / k, -0.345, 0.748, 0.052, 0.076, accent)
        disk = min(0.92, 0.627 * d / w)
        button("stem", 0, 0.133, 0.789, disk * 0.55, 0.158, INK)
        button("platform", 0, 0.133, 0.928, disk, 0.144, STEEL)
    elif family == "keypads":
        box("housing", (0, 0, 0.372), (1, 1, 0.744), color, 0.2)
        box("readout", (0, 0.327, 0.754), (0.81, 0.196, 0.091), INK)
        for i in range(4):
            for j in range(k):
                box(
                    f"key_{i}_{j}",
                    (0.89 * ((j + 0.5) / k - 0.5), 0.113 - i * 0.156, 0.852),
                    (0.746 / k, 0.121, 0.296),
                    BRASS if j == k - 1 and i == 3 else accent,
                    0.19,
                )
    else:
        raise ValueError(f"Unknown rectangular family {family}")
