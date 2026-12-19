"""Container profiles, closures and stock labels. Profile dimensions are fractions."""

from .finishes import BRASS, INK, IVORY, OAK, STEEL
from .model import Marking, Part


def _title(product):
    return (
        product.removesuffix("_tin")
        .removesuffix("_jar")
        .removesuffix("_box")
        .replace("_", " ")
        .upper()
    )


def drum(spec, parts, color, band, turn):
    product = spec.product
    r, h = spec.size[0] / 2000, spec.size[1] / 1000
    metal = product in ("oil_drum", "shipping_drum")
    tank = product in ("chemical_drum", "rain_barrel", "water_barrel")
    neck = {"chemical_drum": 0.47, "rain_barrel": 0.73, "water_barrel": 0.295}.get(product, 0.92)
    turn(
        "shell",
        color,
        (0, 0.018),
        (0.89, 0.018),
        (0.96, 0.048),
        (0.96, 0.812),
        (0.926 if tank else 0.96, 0.86),
        (neck, 0.923),
        (neck, 0.941),
        (0, 0.941),
    )
    band("base", 1, 0, 0.049, STEEL if metal else color, 0.188)
    for i in range(spec.feature):
        z = 0.156 + 0.577 * i / (spec.feature - 1)
        band(f"rib_{i}", 1, z, z + 0.037, color, 0.34)
    if metal:
        # Closed head with a rolled chime, one filling bung and a smaller vent.
        turn(
            "lip",
            STEEL,
            (0, 0.922),
            (0.963, 0.922),
            (1, 0.934),
            (1, 0.991),
            (0.977, 1),
            (0.936, 1),
            (0.916, 0.951),
            (0, 0.951),
        )
        band("lid", 0.917, 0.945, 0.956, color)
        for i, x in enumerate((-0.697, 0.636)):
            a = r * (0.117 if i == 0 else 0.193)
            parts.append(
                Part(
                    f"port_{i}",
                    (r * x, 0, h * 0.969),
                    (a, h * 0.029),
                    STEEL,
                    "body",
                    collision=False,
                    bevel=0.002,
                )
            )
            parts.append(
                Part(
                    f"plug_{i}",
                    (r * x, 0, h * 0.984),
                    (a * 0.798, h * 0.022),
                    INK,
                    "body",
                    collision=False,
                    bevel=0.001,
                )
            )
            parts.append(
                Part(
                    f"key_{i}",
                    (r * x, 0, h * 0.994),
                    (a * 0.985, a * 0.213, h * 0.011),
                    STEEL,
                    "body",
                    collision=False,
                    bevel=0.0007,
                )
            )
    elif tank:
        band("seal", neck * 1.092, 0.925, 0.947, IVORY)
        band("cap", neck * 1.124, 0.946, 0.99, INK, 0.132)
        band("disk", neck * 0.861, 0.984, 1, STEEL if product == "chemical_drum" else color)
    else:
        # Open-head style with either a locking band or a wide screw cap.
        clamp = product in ("utility_drum", "storage_barrel", "supply_barrel")
        band("lip", 1, 0.902, 0.949, STEEL if clamp else INK)
        band("lid", 0.966, 0.943, 0.977, color if clamp else IVORY)
        if clamp:
            band("cap", 0.82, 0.973, 0.988, color)
            parts.append(
                Part(
                    "latch",
                    (0, -0.918 * r, h * 0.974),
                    (0.442 * r, 0.122 * r, h * 0.052),
                    STEEL,
                    "body",
                    bevel=0.002,
                    collision=False,
                )
            )
        else:
            band("disk", 0.794, 0.972, 0.985, color)
            parts.append(
                Part(
                    "grip",
                    (0, 0, h * 0.988),
                    (r * 1.235, r * 0.185, h * 0.024),
                    IVORY,
                    "body",
                    bevel=0.0018,
                    collision=False,
                )
            )


def flask(spec, parts, color, band, turn):
    r, h = spec.size[0] / 2000, spec.size[1] / 1000
    food = spec.product in ("soup_flask", "food_flask")
    sport = spec.product in ("hiking_flask", "sports_flask")
    drink = spec.product in ("commuter_flask", "coffee_flask")
    neck = 0.908 if food or drink else 0.479 if sport else 0.644
    shoulder = 0.812 if drink else 0.649 if sport else 0.704
    turn(
        "shell",
        color,
        (0, 0.009),
        (0.83, 0.009),
        (0.958, 0.029),
        (0.971, 0.078),
        (0.971, shoulder - 0.037),
        (0.947, shoulder),
        (neck + 0.035, shoulder + 0.064),
        (neck, shoulder + 0.081),
        (neck, shoulder + 0.127),
        (0, shoulder + 0.127),
    )
    band("foot", 0.962, 0, 0.051, INK if sport else STEEL, 0.29)
    for i in range(spec.feature):
        z = 0.237 + 0.311 * i / spec.feature
        band(f"grip_{i}", 1, z, z + 0.225 / spec.feature, INK if sport else color, 0.225)
    band("seal", neck + 0.059, shoulder + 0.079, shoulder + 0.119, STEEL)
    if food:
        # A broad twist lid, deep enough to double as a serving cup.
        band("stopper", 0.984, 0.817, 0.988, color, 0.109)
        band("cap", 0.988, 0.857, 0.897, INK, 0.12)
        band("top", 0.839, 0.976, 1, STEEL)
    elif sport:
        band("stopper", 0.613, 0.764, 0.879, INK)
        band("collar", 0.449, 0.863, 0.902, IVORY)
        turn(
            "spout",
            INK,
            (0, 0.89),
            (0.253, 0.89),
            (0.216, 0.951),
            (0.282, 0.967),
            (0.282, 0.989),
            (0.249, 1),
            (0.112, 1),
            (0.112, 0.946),
            (0, 0.946),
        )
    elif drink:
        # Recessed sipping well and a sliding closure inside a raised lip.
        turn(
            "stopper",
            INK,
            (0, 0.92),
            (0.958, 0.92),
            (1, 0.931),
            (1, 0.991),
            (0.967, 1),
            (0.862, 1),
            (0.787, 0.964),
            (0, 0.964),
        )
        parts.append(
            Part(
                "slide",
                (0, 0.243 * r, h * 0.976),
                (0.518 * r, 0.904 * r, h * 0.026),
                color,
                "body",
                collision=False,
                bevel=h * 0.005,
            )
        )
        parts.append(
            Part(
                "slot",
                (0, -0.566 * r, h * 0.965),
                (0.514 * r, 0.197 * r, h * 0.004),
                STEEL,
                "body",
                collision=False,
                bevel=h * 0.001,
            )
        )
    else:
        band("stopper", 0.779, 0.815, 0.985, INK if spec.product == "thermal_carafe" else color)
        band("rim", 0.798, 0.817, 0.846, STEEL)
        band("top", 0.648, 0.975, 1, STEEL)


def tin(product, spec, parts, color, band, turn):
    r, h = spec.size[0] / 2000, spec.size[1] / 1000
    # A seamed food can, a slip lid and a paint tin have different rim profiles.
    seam = min(0.057, 0.0025 / h)
    slip = product in {
        "coffee_can",
        "coffee_tin",
        "biscuit_tin",
        "cocoa_tin",
        "tea_tin",
        "matcha_tin",
        "mint_tin",
    }
    pull = product in {
        "tomato_soup_tin",
        "chicken_soup_tin",
        "dog_food_tin",
        "tuna_tin",
        "sardine_tin",
        "salmon_tin",
        "pet_food_tin",
        "corn_tin",
        "soup_tin",
        "peach_tin",
        "chili_tin",
    }
    paint = product == "paint_tin"
    closure = min(0.253, 0.017 / h) if slip else 1.74 * seam
    end = 1 - closure
    band("metal", 0.958, seam * 0.36, end + 0.11 * closure, STEEL, 0.025)
    band("foot", 1, 0, seam, STEEL, 0.274)
    band("wrap", 0.974, seam * 0.942, end, color, 0.009)
    n = spec.feature
    for i in range(n):
        z = 0.093 + i * 0.174 / n
        band(f"bead_{i}", 0.989, z, z + min(0.023, seam), STEEL if paint else color, 0.38)
    band("rule", 0.981, end - 0.066, end - 0.041, IVORY)
    if slip:
        band(
            "rim", 1, end, 1 - seam, BRASS if product in ("tea_tin", "matcha_tin") else color, 0.087
        )
        band("lid", 0.98, 1 - seam * 1.28, 1 - 0.222 * seam, color, 0.294)
        band("cap", 0.789, 1 - 0.344 * seam, 1, STEEL)
    elif paint:
        # Double groove for a pry-off lid.
        turn(
            "rim",
            STEEL,
            (0, end),
            (0.98, end),
            (1, end + 0.004),
            (1, 1),
            (0.927, 1),
            (0.883, end + 0.21 * closure),
            (0.837, end + 0.21 * closure),
            (0.808, 0.985),
            (0.752, 0.985),
            (0.711, end + 0.421 * closure),
            (0, end + 0.421 * closure),
        )
        band("lid", 0.778, end + 0.32 * closure, 1 - 0.22 * closure, color)
    else:
        turn(
            "rim",
            STEEL,
            (0, end),
            (0.968, end),
            (1, end + 0.42 * closure),
            (1, 1 - 0.161 * closure),
            (0.984, 1),
            (0.931, 1),
            (0.902, 1 - 0.819 * closure),
            (0, 1 - 0.819 * closure),
        )
        band("lid", 0.843, end + 0.12 * closure, end + 0.3 * closure, STEEL)
        if pull:
            # A pierced finger ring, tang and rivet inside the raised double seam.
            bottom = (end + 0.27 * closure) * h
            depth = 0.324 * closure * h
            radius = min(0.011, r * 0.294)
            bore = radius * 0.664
            loop = (
                (bore, bottom),
                (radius, bottom),
                (radius, bottom + depth),
                (bore, bottom + depth),
                (bore, bottom),
            )
            parts.append(Part.revolved("tab", loop, STEEL, "body", xy=(0, radius * 1.124)))
            parts.append(
                Part(
                    "tongue",
                    (0, -0.081 * radius, bottom + depth * 0.41),
                    (1.313 * radius, 0.952 * radius, 0.82 * depth),
                    STEEL,
                    "body",
                    bevel=0.17 * depth,
                    collision=False,
                )
            )
            band("rivet", 0.077, end + 0.41 * closure, end + 0.821 * closure, INK)
        else:
            # A pressed stiffening step on cans opened with a separate tool.
            band("cap", 0.683, end + 0.233 * closure, end + 0.536 * closure, STEEL)
    return Marking(
        "product",
        "wrap",
        _title(product),
        size=(0.83, 0.337),
        offset=(0, 0.079),
        style="warning" if paint else "paper",
        language="en",
    )


def jar(product, spec, color, band, turn):
    cap = spec.feature / 100
    # Pantry crocks seat a knobbed lid. Retail jars use a short metal lug cap.
    knob = product in ("flour_jar", "sugar_jar", "cookie_jar", "coffee_jar", "bath_salt_jar")
    squat = product in ("pesto_jar", "jam_jar", "cream_jar", "marmalade_jar")
    shoulder = 0.602 if knob else 0.718 if squat else 0.665
    neck = 0.757 if knob else 0.854
    turn(
        "body",
        color,
        (0, 0),
        (0.819, 0),
        (0.943, 0.014),
        (1, 0.054),
        (0.991, 0.092),
        (0.991, shoulder),
        (0.959, shoulder + 0.059),
        (cap * 0.89, neck - 0.036),
        (cap * 0.89, neck + 0.054),
        (0, neck + 0.054),
    )
    band("label", 0.995, 0.196, shoulder - 0.035, IVORY)
    band("lip", cap, neck - 0.018, neck + 0.023, INK)
    if knob:
        turn(
            "lid",
            OAK if product in ("cookie_jar", "coffee_jar") else STEEL,
            (0, 0.785),
            (cap, 0.785),
            (cap, 0.84),
            (cap * 0.883, 0.865),
            (0.263, 0.895),
            (0, 0.895),
        )
        if spec.adjustable:
            turn(
                "knob",
                OAK,
                (0, 0.879),
                (0.25, 0.879),
                (0.23, 0.912),
                (0.293, 0.968),
                (0.271, 0.993),
                (0.206, 1),
                (0, 1),
            )
        else:
            turn(
                "knob",
                BRASS,
                (0, 0.873),
                (0.12, 0.873),
                (0.118, 0.926),
                (0.229, 0.937),
                (0.229, 0.978),
                (0.166, 1),
                (0, 1),
            )
    else:
        # Lid skirts have a physical grip depth across the width range.
        top = 1 - min(0.096, 8 / spec.size[1])
        band("lid", cap, 0.886, 0.995, BRASS if not spec.adjustable else STEEL, 0.091)
        band("skirt", cap * 1.013, 0.898, top, INK, 0.26)
        band("disk", cap * 0.818, 0.964, 1, STEEL if not spec.adjustable else color)
    return Marking(
        "product", "label", _title(product), size=(0.884, 0.568), style="paper", language="en"
    )
