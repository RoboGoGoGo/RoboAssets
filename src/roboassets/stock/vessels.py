"""Revolved vessels with matched visual walls, containment and grasp points."""

from ..finishes import IVORY, TEAL
from ..glassware import PICARDIE
from ..materials import Material, Reading
from ..model import Asset, Part, Site
from ..products import shell, vessel


def sections(family, foot):
    """Height, outer radius and inner radius, normalized by height and radius."""
    if family == "tea_cups":
        belly = 0.789 + 0.226 * foot
        return (
            (0.077, foot, 0.64 * foot),
            (0.112, foot + 0.02, foot - 0.115),
            (0.154, foot + 0.159, foot - 0.033),
            (0.236, belly - 0.097, foot + 0.068),
            (0.438, belly, belly - 0.083),
            (0.73, 0.94, 0.86),
            (0.91, 0.957, 0.883),
            (0.977, 1, 0.936),
            (1, 0.989, 0.952),
        )
    if family == "tumblers":
        waist = foot + 0.066
        return (
            (0.073, foot + 0.017, foot - 0.232),
            (0.104, foot + 0.026, foot - 0.083),
            (0.146, foot + 0.024, foot - 0.036),
            (0.245, waist, waist - 0.043),
            (0.88, 0.978, 0.936),
            (0.968, 1, 0.958),
            (0.992, 1, 0.956),
            (1, 0.989, 0.967),
        )
    if family == "dessert_stems":
        stem = foot * 0.264
        return (
            (0.026, foot, 0.024),
            (0.041, foot - 0.03, 0.024),
            (0.064, 0.319, 0.024),
            (0.091, stem + 0.015, 0.024),
            (0.129, stem, 0.024),
            (0.271, stem, 0.024),
            (0.312, stem + 0.082, 0.024),
            (0.379, 0.487, 0.169),
            (0.46, 0.717, 0.539),
            (0.611, 0.88, 0.777),
            (0.838, 0.966, 0.892),
            (0.967, 0.983, 0.924),
            (0.993, 1, 0.932),
            (1, 0.986, 0.948),
        )
    if family == "dipping_dishes":
        return (
            (0.123, foot, foot - 0.173),
            (0.186, foot + 0.022, foot - 0.052),
            (0.284, foot + 0.122, foot + 0.017),
            (0.461, 0.891, 0.769),
            (0.743, 0.969, 0.888),
            (0.921, 1, 0.918),
            (1, 0.988, 0.933),
        )
    if family == "flower_vases":
        neck = foot * 0.757
        return (
            (0.041, foot + 0.033, foot - 0.091),
            (0.104, foot + 0.129, foot + 0.035),
            (0.226, 0.883, 0.799),
            (0.337, 0.965, 0.906),
            (0.418, 1, 0.939),
            (0.501, 0.994, 0.936),
            (0.588, 0.946, 0.873),
            (0.686, 0.801, 0.722),
            (0.801, neck + 0.086, neck + 0.007),
            (0.848, neck, 0.923 * neck - 0.034),
            (0.937, neck, 0.923 * neck - 0.034),
            (0.979, neck + 0.063, neck - 0.013),
            (1, neck + 0.083, neck + 0.014),
        )
    if family == "storage_crocks":
        return (
            (0.047, foot, foot - 0.103),
            (0.093, 0.884, foot - 0.014),
            (0.148, 0.939, 0.821),
            (0.211, 0.967, 0.879),
            (0.716, 0.967, 0.883),
            (0.783, 0.939, 0.853),
            (0.837, 0.876, 0.797),
            (0.889, 0.881, 0.799),
            (0.914, 0.962, 0.812),
            (0.949, 1, 0.837),
            (0.987, 0.987, 0.863),
            (1, 0.951, 0.881),
        )
    if family == "carafes":
        neck = 0.541 - (foot - 0.73) * 0.77
        return (
            (0.034, foot + 0.067, foot - 0.083),
            (0.071, 0.965, foot + 0.014),
            (0.117, 1, 0.926),
            (0.29, 1, 0.946),
            (0.388, 0.977, 0.927),
            (0.465, 0.917, 0.859),
            (0.594, neck + 0.138, neck + 0.073),
            (0.662, neck + 0.043, neck - 0.014),
            (0.713, neck, neck - 0.057),
            (0.857, neck, neck - 0.057),
            (0.918, neck + 0.03, neck - 0.023),
            (0.972, neck + 0.123, neck + 0.067),
            (0.991, neck + 0.151, neck + 0.091),
            (1, neck + 0.147, neck + 0.113),
        )
    if family == "mortars":
        return (
            (0.137, foot, 0.054),
            (0.168, foot + 0.012, 0.218),
            (0.229, 0.731, 0.381),
            (0.29, 0.839, 0.494),
            (0.419, 0.924, 0.624),
            (0.584, 0.981, 0.729),
            (0.741, 1, 0.787),
            (0.918, 0.991, 0.819),
            (0.978, 0.956, 0.831),
            (1, 0.899, 0.852),
        )
    if family == "catchalls":
        return (
            (0.156, foot + 0.013, foot - 0.113),
            (0.19, foot + 0.035, foot - 0.016),
            (0.278, 0.861, 0.762),
            (0.467, 0.941, 0.864),
            (0.693, 0.978, 0.914),
            (0.903, 1, 0.939),
            (0.981, 0.992, 0.948),
            (1, 0.974, 0.959),
        )
    if family == "cachepots":
        return (
            (0.044, foot + 0.011, foot - 0.126),
            (0.079, foot + 0.028, foot - 0.053),
            (0.248, foot + 0.083, foot + 0.018),
            (0.696, 0.917, 0.845),
            (0.733, 0.981, 0.859),
            (0.752, 1, 0.869),
            (0.807, 1, 0.886),
            (0.833, 0.953, 0.882),
            (0.934, 0.957, 0.89),
            (0.98, 0.982, 0.897),
            (1, 0.965, 0.913),
        )
    raise KeyError(family)


def _glaze(radial, radius, coat, level):
    """A raised slip band follows a single wall section, clear of the vessel mouth."""
    height = radial.sections[-1][0]
    pairs = zip(radial.sections, radial.sections[1:], strict=False)
    (z0, r0, _), (z1, r1, _) = min(
        ((a, b) for a, b in pairs if max(a[1], b[1]) < radius * 0.992),
        key=lambda pair: abs((pair[0][0] + pair[1][0]) * 0.5 / height - level),
    )
    z = (z0 + z1) / 2
    half = min(0.0017, (z1 - z0) * 0.31)
    dr = (r1 - r0) / (z1 - z0) * half
    r = (r0 + r1) / 2
    relief = radius * 0.006
    profile = (
        (r - dr - relief, z - half),
        (r - dr + relief, z - half),
        (r + dr + relief, z + half),
        (r + dr - relief, z + half),
        (r - dr - relief, z - half),
    )
    finish = IVORY if sum(coat.finish.rgb) < 494 else TEAL
    return Part.revolved("slip_band", profile, finish, "body")


def build(name, spec, coat):
    radial = vessel(spec)
    radius = spec.size[0] / 2000
    height = spec.size[1] / 1000
    proxy = Part(
        "proxy",
        (0, 0, height / 2),
        (radius, height),
        coat.finish,
        "body",
        spec.grams / 1000,
        coat.friction,
        visible=False,
        material=Material(coat.material, Reading(coat.friction)),
    )
    if name in PICARDIE:
        z, r = PICARDIE[name].grasp(radial)
    elif spec.family == "dessert_stems":
        # Grip the upper stem, keeping fingertips above the raised slip band.
        lower, upper = radial.sections[4:6]
        z, r = (lower[0] + 3 * upper[0]) / 4, lower[1]
    elif spec.family in {"cachepots", "dipping_dishes", "catchalls"}:
        z, r, _ = max(radial.sections, key=lambda row: row[1])
    else:
        z, r, _ = min(radial.sections, key=lambda row: abs(row[0] / height - 0.5))
    sites = (
        Site("grasp_left", "shell", ("grasp",), (-r / radius, 0, 2 * z / height - 1)),
        Site("grasp_right", "shell", ("grasp",), (r / radius, 0, 2 * z / height - 1)),
        Site("fill", "shell", ("fill",), (0, 0, 1)),
    )
    parts = [proxy, shell(radial, coat.finish)]
    if coat.material in ("ceramic", "clay"):
        parts.append(_glaze(radial, radius, coat, 0.79 if spec.feature % 2 else 0.22))
    return Asset(name, parts, sites=sites)
