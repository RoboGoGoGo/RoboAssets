"""Closed retail bottles and rigid pump dispensers. Dimensions are in metres."""

from .finishes import BRASS, INK, IVORY, STEEL, TEAL
from .model import Marking, Part


def _label(spec, band, color, bottom, top, radius):
    finish = TEAL if color == IVORY else IVORY
    if radius == 1:
        band("heel", 1, 0.049, 0.087, color, 0.28)
    # The decal sits 0.12 mm outside its cylinder. Leave room inside the
    # maximum diameter for the print and for floating point round-off.
    radius = min(radius, 1 - 0.26 / spec.size[0])
    band("label", radius, bottom, top, finish, 0.011)
    text = spec.product.removesuffix("_bottle").replace("_", " ").upper()
    if len(text) > 7:
        text = text.replace(" ", "\n", 1)
    height = min(0.734, 0.81 * spec.size[0] / ((top - bottom) * spec.size[1]))
    return Marking(
        "product",
        "label",
        text,
        size=(0.885, height),
        language="en",
        style="badge" if finish == TEAL else "paper",
    )


def _squeeze(spec, color, band, turn):
    """Closed squeeze pack with a recessed waist and a tapered twist tip."""
    neck = spec.feature / spec.size[0]
    cap = {"sriracha_squeeze_bottle": TEAL, "glue_squeeze_bottle": BRASS}.get(spec.product, color)
    turn(
        "body",
        color,
        (0, 0),
        (0.85, 0),
        (0.965, 0.011),
        (1, 0.04),
        (1, 0.115),
        (0.951, 0.225),
        (0.906, 0.347),
        (0.914, 0.406),
        (0.975, 0.498),
        (0.975, 0.691),
        (0.952, 0.733),
        (0.874, 0.779),
        (neck + 0.071, 0.822),
        (neck, 0.844),
        (neck, 0.891),
        (0, 0.891),
    )
    band("label", 0.986, 0.507, 0.685, color, 0.015)
    band("ring", neck + 0.051, 0.841, 0.859, IVORY)
    band("cap", neck + 0.083, 0.859, 0.915, cap, 0.092)
    turn(
        "nozzle",
        cap,
        (0, 0.912),
        (neck * 0.741, 0.912),
        (neck * 0.679, 0.927),
        (neck * 0.376, 0.982),
        (neck * 0.376, 0.999),
        (neck * 0.305, 1),
        (0, 1),
    )
    title = spec.product.removesuffix("_squeeze_bottle").upper()
    return Marking("product", "label", title, size=(0.87, 0.85), style="badge", language="en")


def _cleaner(spec, color, band, turn):
    neck = spec.feature / spec.size[0]
    turn(
        "body",
        color,
        (0, 0),
        (0.875, 0),
        (0.975, 0.012),
        (1, 0.06),
        (0.966, 0.15),
        (0.968, 0.592),
        (0.94, 0.676),
        (0.83, 0.751),
        (neck + 0.07, 0.841),
        (neck, 0.865),
        (neck, 0.92),
        (0, 0.92),
    )
    band("label", 0.982, 0.17, 0.583, color, 0.012)
    band("seal", neck + 0.052, 0.88, 0.899, TEAL)
    band("cap", neck + 0.074, 0.899, 0.984, IVORY)
    band("plug", neck * 0.846, 0.977, 1, TEAL)
    text = spec.product.removesuffix("_bottle").replace("_", "\n").upper()
    return Marking("product", "label", text, size=(0.85, 0.63), style="badge", language="en")


def bottle(spec, parts, color, band, turn):
    name = spec.product
    neck = spec.feature / spec.size[0]
    r, h = spec.size[0] / 2000, spec.size[1] / 1000
    if name.endswith("_squeeze_bottle"):
        return _squeeze(spec, color, band, turn)
    if name in (
        "cleaner_bottle",
        "dishwashing_liquid_bottle",
        "laundry_detergent_bottle",
        "fabric_softener_bottle",
        "bleach_bottle",
        "rubbing_alcohol_bottle",
        "contact_solution_bottle",
        "baby_powder_bottle",
        "vitamin_bottle",
    ):
        return _cleaner(spec, color, band, turn)
    oil = name in ("olive_oil", "sesame_oil", "chili_oil", "vinegar")
    water = name in (
        "mineral_water",
        "sparkling_water",
        "cola_bottle",
        "ginger_ale_bottle",
        "sports_drink_bottle",
    )
    gravy = name in ("soy_sauce", "hot_sauce", "teriyaki_sauce", "vanilla_extract", "maple_syrup")
    flip = name in (
        "sunscreen_bottle",
        "dish_soap",
        "shampoo_bottle",
        "conditioner_bottle",
        "ketchup",
        "salad_dressing",
    )
    shoulder = 0.572 if oil else 0.658 if not flip else 0.711
    if water:
        turn(
            "body",
            color,
            (0, 0),
            (0.809, 0),
            (0.964, 0.019),
            (0.989, 0.074),
            (0.967, 0.114),
            (0.972, 0.647),
            (0.939, 0.704),
            (0.883, 0.742),
            (0.691, 0.811),
            (neck, 0.875),
            (neck, 0.954),
            (0, 0.954),
        )
        for i in range(5 if name == "mineral_water" else 3):
            z = 0.121 + i * 0.044
            band(f"rib_{i}", 1, z, z + 0.034, color, 0.343)
        band("seal", neck + 0.173, 0.879, 0.894, IVORY)
        band("cap", neck + 0.063, 0.913, 1, INK, 0.096)
        return _label(spec, band, color, 0.381, 0.623, 0.992)
    if gravy:
        shoulder = 0.48 if name == "maple_syrup" else 0.627
        waist = 0.927 if name == "hot_sauce" else 0.986
        turn(
            "body",
            color,
            (0, 0),
            (0.819, 0),
            (1, 0.032),
            (0.981, 0.106),
            (waist, 0.127),
            (waist, shoulder),
            (1, shoulder + 0.049),
            (0.91, shoulder + 0.089),
            (neck, 0.806),
            (neck, 0.917),
            (0, 0.917),
        )
        band("seal", neck + 0.104, 0.866, 0.891, BRASS)
        band("cap", neck + 0.069, 0.897, 0.993, INK)
        band("disk", neck, 0.984, 1, STEEL)
        return _label(spec, band, color, 0.155, shoulder - 0.03, waist + 0.012)
    if flip:
        turn(
            "body",
            color,
            (0, 0),
            (0.814, 0),
            (0.989, 0.032),
            (0.989, shoulder),
            (0.946, 0.762),
            (neck + 0.09, 0.823),
            (neck, 0.873),
            (neck, 0.925),
            (0, 0.925),
        )
        band("seal", neck + 0.095, 0.845, 0.892, INK)
        band("cap", neck + 0.119, 0.896, 0.988, IVORY)
        # Living hinge at the back of the flip cap.
        parts.append(
            Part(
                "hinge",
                (0, neck * r, h * 0.965),
                (neck * r * 0.727, r * 0.25, 0.07 * h),
                IVORY,
                "body",
                collision=False,
                bevel=h * 0.006,
            )
        )
        return _label(spec, band, color, 0.171, 0.626, 1)
    if name == "travel_flask":
        turn(
            "body",
            color,
            (0, 0),
            (0.94, 0),
            (0.973, 0.032),
            (0.973, 0.755),
            (0.89, 0.79),
            (neck, 0.817),
            (neck, 0.874),
            (0, 0.874),
        )
        band("base", 1, 0, 0.051, INK)
        band("collar", 0.89, 0.753, 0.822, STEEL)
        band("seal", neck + 0.071, 0.804, 0.832, INK)
        band("cap", neck + 0.179, 0.836, 1, color, 0.161)
        for i in range(3):
            band(f"rib_{i}", 1, 0.551 + i * 0.041, 0.586 + i * 0.041, INK, 0.233)
        return _label(spec, band, color, 0.217, 0.441, 0.991)
    steep = name in ("olive_oil", "chili_oil")
    slope = 0.095 if steep else 0.147
    turn(
        "body",
        color,
        (0, 0),
        (0.867, 0),
        (0.981, 0.018),
        (0.987, shoulder),
        (0.946, shoulder + slope * 0.317),
        (neck + 0.075, shoulder + slope),
        (neck, shoulder + slope + 0.031),
        (neck, 0.922),
        (0, 0.922),
    )
    band("seal", neck + 0.049, 0.872, 0.896, INK)
    band("cap", neck + 0.061, 0.903, 1, BRASS if oil else IVORY)
    if oil:
        band("collar", neck + 0.04, 0.817, 0.862, BRASS)
    else:
        band("lip", neck + 0.128, 0.833, 0.857, IVORY)
    return _label(spec, band, color, 0.125, shoulder - 0.049, 1)


def dispenser(spec, parts, color, band, turn):
    r, h = spec.size[0] / 2000, spec.size[1] / 1000
    name = spec.product
    foam = name in ("foam_soap", "foam_cleanser", "face_cleanser")
    lotion = name in ("conditioner", "body_lotion", "hand_cream", "shampoo", "body_wash")
    long = name in ("syrup_pump", "oil_pump_bottle", "dish_soap")
    if foam:
        turn(
            "body",
            color,
            (0, 0),
            (0.713, 0),
            (0.884, 0.028),
            (0.971, 0.091),
            (0.971, 0.522),
            (0.946, 0.586),
            (0.847, 0.629),
            (0.583, 0.697),
            (0.583, 0.773),
            (0, 0.773),
        )
        band("sleeve", 0.773, 0.706, 0.877, IVORY)
        band("seal", 0.777, 0.713, 0.746, STEEL)
        band("piston", 0.381, 0.861, 0.956, INK)
        band("pump", 0.636, 0.932, 1, IVORY, 0.218)
        parts.append(
            Part(
                "spout",
                (0, -0.655 * r, h * 0.954),
                (r * 0.514, r * 0.628, h * 0.065),
                IVORY,
                "body",
                collision=False,
                bevel=h * 0.011,
            )
        )
        return _label(spec, band, color, 0.142, 0.483, 1)
    if long:
        shoulder = 0.513 if spec.adjustable else 0.652
        if name == "oil_pump_bottle":
            shoulder = 0.419
            band("foot", 1, 0, 0.069, STEEL)
        turn(
            "body",
            color,
            (0, 0),
            (0.812, 0),
            (1, 0.025),
            (0.987, 0.094),
            (0.987, shoulder),
            (0.873, shoulder + 0.039),
            (0.397, 0.747),
            (0.354, 0.783),
            (0.354, 0.834),
            (0, 0.834),
        )
        band("sleeve", 0.458, 0.778, 0.843, INK)
        band("seal", 0.471, 0.791, 0.807, BRASS)
        band("piston", 0.124, 0.837, 0.966, STEEL)
        if name == "syrup_pump":
            band("pump", 0.321, 0.928, 0.977, INK)
            band("pad", 0.537, 0.965, 1, INK)
        else:
            band("pump", 0.321, 0.928, 1, INK)
        end = min(spec.feature / 1000, r * 0.91)
        parts.append(
            Part(
                "nozzle",
                (0, -end / 2, h * 0.951),
                (r * 0.23, end, h * 0.033),
                STEEL,
                "body",
                collision=False,
                bevel=r * 0.041,
            )
        )
        parts.append(
            Part(
                "outlet",
                (0, -end + r * 0.093, h * 0.929),
                (r * 0.128, h * 0.042),
                STEEL,
                "body",
                collision=False,
                bevel=r * 0.015,
            )
        )
        return _label(spec, band, color, 0.176, shoulder - 0.032, 0.998)
    if lotion and not spec.adjustable:
        turn(
            "body",
            color,
            (0, 0),
            (0.758, 0),
            (0.951, 0.021),
            (0.981, 0.097),
            (0.981, 0.613),
            (0.853, 0.694),
            (0.573, 0.748),
            (0.353, 0.806),
            (0.353, 0.85),
            (0, 0.85),
        )
    elif spec.adjustable and name in ("body_lotion", "hand_wash", "gel_pump"):
        turn(
            "body",
            color,
            (0, 0),
            (0.83, 0),
            (0.939, 0.043),
            (0.987, 0.324),
            (0.987, 0.64),
            (0.904, 0.697),
            (0.457, 0.739),
            (0.374, 0.787),
            (0.374, 0.843),
            (0, 0.843),
        )
        for i in range(3):
            band(f"rib_{i}", 1, 0.094 + 0.048 * i, 0.133 + 0.048 * i, color, 0.326)
    else:
        turn(
            "body",
            color,
            (0, 0),
            (0.809, 0),
            (0.954, 0.041),
            (0.985, 0.121),
            (0.985, 0.543),
            (0.949, 0.617),
            (0.843, 0.674),
            (0.573, 0.731),
            (0.353, 0.783),
            (0.353, 0.841),
            (0, 0.841),
        )
    band("sleeve", 0.47, 0.783, 0.877, STEEL if not lotion else IVORY)
    band("seal", 0.488, 0.791, 0.807, INK)
    band("piston", 0.163, 0.871, 0.963, IVORY)
    length = spec.feature / 1000
    mat = IVORY if lotion else INK
    end = min(0.914 * r, length - 0.264 * r)
    parts.append(
        Part(
            "pump",
            (0, length / 2 - end, h * 0.972),
            (r * 0.549, length, h * 0.056),
            mat,
            "body",
            collision=False,
            bevel=h * 0.018,
        )
    )
    parts.append(
        Part(
            "nozzle",
            (0, -end + r * 0.143, h * 0.941),
            (r * 0.129, h * 0.035),
            mat,
            "body",
            collision=False,
            bevel=r * 0.026,
        )
    )
    return _label(spec, band, color, 0.272 if spec.adjustable else 0.156, 0.529, 1)


def lab_bottle(spec, color, band, turn):
    """Use the specified outside diameter, closed height, closure and bore.
    Shoulder curvature, thread engagement and label artwork are illustrative.
    """
    from .presets import LAB_BOTTLES

    lab = LAB_BOTTLES[spec.product]
    d, h = spec.size
    cap = lab.closure_mm / d
    neck = (lab.bore_mm + 0.54 * (lab.closure_mm - lab.bore_mm)) / d
    wide = lab.material == "HDPE"
    seat = 1 - min(0.25, (4 + lab.closure_mm * 0.27) / h)
    shoulder = seat - (0.025 if wide else 0.048)
    barrel = shoulder - (1 - neck) * d * (0.45 if wide else 0.64) / h
    turn(
        "body",
        color,
        (0, 0),
        (0.88, 0),
        (0.94, 0.004),
        (0.985, 0.015),
        (1, 0.041),
        (1, barrel),
        (0.99, barrel + (shoulder - barrel) * 0.19),
        (0.96, barrel + (shoulder - barrel) * 0.38),
        (neck + (1 - neck) * 0.63, barrel + (shoulder - barrel) * 0.68),
        (neck + (1 - neck) * 0.15, shoulder - 0.007),
        (neck, shoulder),
        (neck, seat + min(0.55 * (1 - seat), 8 / h)),
        (0, seat + min(0.55 * (1 - seat), 8 / h)),
    )
    band("neck_ring", neck * 1.055, shoulder, shoulder + 0.009, color)
    # An inset pad on the lid carries the capacity and moves with the cap.
    band("cap", cap, seat, 1 - (1 - seat) * 0.035, IVORY, 0.055)
    band("disk", cap * 0.87, 1 - (1 - seat) * 0.065, 1, color, 0.14)
    return Marking(
        "capacity", "disk", f"{lab.capacity_ml} mL", "top", (0.75, 0.25), style="key", language="en"
    )
