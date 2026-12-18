"""Geometry for tools, equipment and kitchenware. Local Z is up."""

from .finishes import BRASS, INK, IVORY, OAK, STEEL, TEAL
from .model import Part, Radial
from .packaging import drum, flask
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
        drum(recipe, parts, color, band, turn)
    elif family == "filters":
        band("core", 0.78, 0.04, 0.96, IVORY)
        for i in range(k):
            band(f"pleat_{i}", 0.936, 0.09 + 0.82 * i / k, 0.09 + 0.82 * (i + 0.8) / k, color, 0.16)
        band("heel", 1, 0, 0.09, INK)
        band("cap", 1, 0.91, 0.982, STEEL)
        band("seal", 0.72, 0.974, 1, INK)
        band("inlet", 0.48, 0.995, 1, TEAL)
    elif family == "lenses":
        fisheye = recipe.product == "fisheye_lens"
        band("mount", 0.84, 0, 0.13, STEEL)
        band("barrel", 0.951, 0.09, 0.81 if fisheye else 0.936, color)
        band("index", 0.987, 0.205, 0.244, BRASS)
        for i in range(k):
            band(f"focus_{i}", 1, 0.35 + 0.41 * i / k, 0.35 + 0.41 * (i + 0.84) / k, INK, 0.25)
        if fisheye:
            band("rim", 1, 0.764, 0.847, INK)
            band("bezel", 0.897, 0.811, 0.861, STEEL)
            turn(
                "glass",
                TEAL,
                (0, 0.839),
                (0.821, 0.839),
                (0.766, 0.881),
                (0.652, 0.927),
                (0.522, 0.959),
                (0.357, 0.983),
                (0.183, 0.996),
                (0, 1),
            )
        else:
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
    elif family == "flasks":
        flask(recipe, parts, color, band, turn)
    else:
        raise ValueError(f"Unknown round family {family}")


def rectangular(recipe, parts, color, box):
    family, k = recipe.family, recipe.feature
    a = k / 100
    w, d, h = (v / 1000 for v in recipe.size)
    accent = TEAL if color == IVORY else IVORY

    def button(name, x, y, z, diameter, height, finish):
        # Preserve the circular surface while giving the assembly an L1 box
        # envelope, just like the transverse pins in the other tool families.
        parts.append(
            Part(
                name,
                (w * x, d * y, h * z),
                (w * diameter, w * diameter, h * height),
                finish,
                "body",
                round_axis="z",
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
    elif family == "squeegees":
        box("blade", (0, 0.46, 0.47), (1, 0.08, 0.21), INK)
        box("channel", (0, 0.42 - a / 2, 0.5), (0.974, a, 0.63), STEEL)
        box("stem", (0, -a / 2 - 0.04, 0.5), (0.128, 0.92 - a, 0.69), color)
        box("grip", (0, -0.287, 0.5), (0.158, 0.426, 1), color, 0.36)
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
    else:
        raise ValueError(f"Unknown rectangular family {family}")
