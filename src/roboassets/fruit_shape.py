"""Upright, whole produce. One meridian drives the skin, finger span and filled hull."""

from functools import lru_cache

from .materials import Material, Reading
from .model import Asset, Finish, Part, Radial, Site

# (radius / equator, elevation / body height), in percent. Follow the outside
# from the blossom scar to the stem. Re-entrant dimples stay out of contact.
# fmt: off
_SHAPES = {
    "hardneck": ((0, 4), (19, 3), (32, 0), (53, 1), (72, 8), (87, 19), (97, 32), (100, 45), (98, 57), (90, 69), (77, 80), (62, 87), (42, 92), (25, 96), (15, 100), (0, 98)),
    "striped_garlic": ((0, 6), (18, 4), (37, 0), (54, 1), (72, 6), (88, 15), (98, 28), (100, 41), (97, 55), (92, 65), (84, 73), (70, 81), (50, 89), (31, 95), (16, 100), (0, 98)),
    "onion": ((0, 4), (16, 1), (21, 0), (38, 2), (59, 9), (77, 19), (91, 32), (98, 44), (100, 54), (98, 64), (91, 75), (79, 84), (64, 91), (47, 95), (27, 98), (17, 100), (0, 98)),
    "flattened": ((0, 5), (15, 2), (24, 0), (38, 1), (56, 5), (76, 13), (90, 24), (97, 36), (100, 49), (98, 62), (91, 74), (79, 83), (63, 89), (39, 94), (23, 97), (14, 100), (0, 99)),
    "elongated": ((0, 2), (18, 0), (34, 2), (56, 6), (74, 12), (91, 21), (98, 29), (100, 36), (96, 46), (86, 56), (70, 66), (56, 74), (39, 83), (23, 94), (17, 100), (0, 98)),
    "teardrop": ((0, 3), (17, 0), (32, 1), (52, 6), (74, 15), (89, 24), (97, 34), (100, 42), (97, 51), (89, 60), (72, 70), (53, 78), (36, 86), (24, 93), (18, 100), (0, 98)),
    "button": ((0, 4), (22, 0), (39, 2), (63, 9), (85, 21), (96, 35), (100, 47), (97, 60), (87, 73), (70, 85), (47, 93), (28, 97), (18, 100), (0, 98)),
    "cherry": ((0, 1), (18, 0), (34, 2), (58, 8), (82, 20), (96, 35), (100, 50), (96, 65), (84, 79), (64, 91), (39, 98), (21, 100), (0, 97)),
    "grape": ((0, 0), (21, 0), (46, 4), (71, 11), (90, 24), (98, 39), (100, 52), (96, 69), (80, 85), (62, 94), (39, 99), (24, 100), (0, 98)),
    "cocktail": ((0, 2), (21, 0), (38, 2), (62, 9), (84, 21), (97, 37), (100, 50), (96, 66), (83, 82), (65, 93), (46, 99), (33, 100), (18, 98), (0, 94)),
    "round": ((0, 2), (22, 0), (42, 3), (63, 10), (84, 23), (97, 39), (100, 51), (97, 65), (88, 79), (72, 92), (54, 99), (40, 100), (25, 98), (13, 94), (0, 91)),
    "roma": ((0, 1), (24, 0), (42, 3), (59, 8), (77, 18), (91, 31), (98, 46), (100, 57), (97, 72), (88, 84), (72, 93), (53, 98), (35, 100), (20, 99), (0, 95)),
    "slicer": ((0, 4), (23, 0), (42, 1), (66, 7), (85, 18), (97, 35), (100, 49), (98, 65), (89, 80), (77, 92), (60, 99), (48, 100), (35, 98), (18, 94), (0, 89)),
    "ribbed": ((0, 4), (21, 0), (46, 2), (70, 9), (87, 21), (97, 37), (100, 52), (98, 69), (91, 84), (81, 94), (65, 100), (49, 99), (32, 95), (17, 88), (0, 84)),
    "gala": ((0, 10), (17, 6), (35, 0), (49, 1), (66, 7), (80, 20), (93, 39), (100, 60), (98, 73), (90, 86), (76, 96), (63, 100), (45, 99), (28, 94), (13, 87), (0, 84)),
    "pippin": ((0, 11), (19, 6), (36, 0), (49, 1), (65, 6), (81, 18), (94, 37), (100, 56), (98, 70), (90, 83), (77, 94), (61, 100), (48, 100), (31, 96), (15, 90), (0, 87)),
    "bartlett": ((0, 5), (28, 0), (49, 1), (69, 5), (86, 12), (97, 23), (100, 32), (97, 42), (87, 54), (67, 68), (55, 81), (47, 91), (34, 98), (22, 100), (0, 98)),
    "conference": ((0, 4), (26, 0), (51, 2), (74, 7), (92, 15), (100, 28), (98, 37), (85, 50), (65, 62), (48, 76), (37, 89), (30, 96), (18, 100), (0, 99)),
    "lemon": ((0, 1), (19, 0), (28, 3), (40, 8), (62, 15), (85, 26), (97, 39), (100, 51), (96, 64), (83, 76), (65, 84), (38, 91), (21, 94), (15, 99), (0, 100)),
    "pointed": ((0, 2), (19, 0), (25, 3), (38, 8), (61, 16), (81, 26), (96, 40), (100, 51), (96, 63), (83, 74), (61, 84), (34, 90), (21, 94), (14, 99), (0, 100)),
    "meyer": ((0, 1), (20, 0), (38, 4), (64, 12), (83, 23), (96, 37), (100, 49), (95, 65), (82, 78), (65, 88), (46, 94), (19, 98), (0, 100)),
    "key": ((0, 2), (21, 0), (38, 3), (62, 10), (84, 23), (96, 37), (100, 50), (96, 63), (82, 78), (64, 89), (42, 96), (23, 100), (0, 99)),
    "tahiti": ((0, 3), (22, 0), (37, 4), (57, 10), (79, 20), (94, 34), (100, 49), (97, 62), (87, 75), (70, 85), (47, 93), (22, 97), (13, 100), (0, 99)),
    "damson": ((0, 1), (20, 0), (42, 4), (69, 13), (88, 25), (98, 41), (100, 54), (94, 72), (76, 88), (53, 96), (28, 100), (0, 95)),
    "plum": ((0, 2), (24, 0), (46, 3), (70, 12), (86, 27), (98, 44), (100, 56), (96, 71), (85, 85), (68, 94), (49, 99), (33, 100), (18, 97), (0, 91)),
    "hass": ((0, 1), (25, 0), (51, 4), (74, 12), (90, 23), (98, 34), (100, 43), (96, 56), (86, 67), (72, 78), (58, 88), (39, 96), (22, 100), (0, 98)),
    "fuerte": ((0, 2), (27, 0), (48, 3), (71, 10), (91, 21), (100, 35), (98, 45), (88, 57), (72, 69), (55, 82), (43, 92), (30, 98), (19, 100), (0, 99)),
}
# fmt: on


@lru_cache(maxsize=64)
def profile(spec):
    return tuple(
        (spec.diameter_mm * r / 200000, spec.body_mm * z / 100000) for r, z in _SHAPES[spec.shape]
    )


def _hull(points):
    """Outside envelope of the meridian, preserving the true support and equator."""
    foot = max(r for r, z in points if z == 0)
    rows = [(0, foot)]
    for z in sorted({z for _, z in points if z > 0}):
        radius = max(r for r, h in points if h == z)
        if not radius:
            # A blunt sub-millimetre cap replaces a mathematical point.
            radius = 0.0008
        while len(rows) > 1:
            a, r = rows[-2]
            b, s = rows[-1]
            if (radius - s) * (b - a) < (s - r) * (z - b):
                break
            rows.pop()
        rows.append((z, radius))
    return Radial(foot, tuple((z, r, 0) for z, r in rows[1:]), sides=16)


@lru_cache(maxsize=64)
def components(spec):
    """Canonical physical and visual data for a saved specimen key."""
    points = profile(spec)
    radius, grip = max(points)
    h = spec.body_mm / 1000
    surface = Finish(spec.rgb, spec.roughness)
    kind = "bulb" if spec.bulb else "fruit"
    weight = Reading(spec.mass_g / 1000, reference=f"Representative whole {kind}, docs/fresh.md")
    material = Material(f"{kind}_skin", Reading(0.55, reference="Dry finger contact estimate"))
    proxy = Part(
        "proxy",
        (0, 0, h / 2),
        (radius, h),
        surface,
        "body",
        weight.value,
        friction=material.friction.value,
        visible=False,
        mass_source=weight,
        material=material,
    )
    skin = Part.revolved("skin", points, surface, "body")
    parts = [proxy, skin]
    if spec.crown_mm:
        vine = spec.food == "tomato"
        tip = h + spec.crown_mm / 1000
        # Bury the flared end of the dry collar in the shoulders.
        base = h * 0.895 if spec.bulb else points[-1][1] - 0.00085
        if vine:
            parts.append(
                Part(
                    "calyx",
                    (0, 0, (base + tip) / 2),
                    (radius * 0.69, tip - base),
                    Finish((71, 100, 28), 0.69),
                    "body",
                    collision=False,
                )
            )
        color = (85, 113, 35) if vine else (96, 69, 40)
        if spec.bulb:
            color = (209, 188, 151) if spec.food == "garlic" else (153, 104, 64)
        parts.append(
            Part(
                "stem",
                (0, 0, (base + tip) / 2),
                (radius * (0.54 if spec.bulb else 0.19), tip - base),
                Finish(color, 0.77),
                "body",
                collision=False,
            )
        )
    if spec.bulb:
        parts.append(
            Part(
                "roots",
                (0, 0, 0.05 * h),
                (radius * 0.53, h * 0.10),
                Finish((154, 117, 73), 0.83),
                "body",
                collision=False,
            )
        )
    sites = tuple(
        Site(key + "_side", "skin", ("grasp",), (sign, 0, 2 * grip / h - 1))
        for key, sign in (("left", -1), ("right", 1))
    )
    return tuple(parts), sites, _hull(points)


@lru_cache(maxsize=96)
def build(spec, name, fidelity):
    parts, sites, hull = components(spec)
    return Asset(
        name, parts, radial=hull if fidelity == "L1" else None, sites=sites, specimen=spec.key
    )
