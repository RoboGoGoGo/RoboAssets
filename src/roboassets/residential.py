"""Furnished residential rooms in metres. The right-hand aisle leads to the entry."""

from dataclasses import dataclass, replace
from functools import lru_cache
from math import cos, pi, prod, sin, sqrt

from .finishes import INK, IVORY, STEEL
from .kitchen_design import (
    _SLOTS,
    FINISHES,
    WALL,
    _box,
    _ceiling,
    _furnish,
    _shell,
    _window,
    park_robot,
)
from .kitchen_stock import DENSITIES, Slot, article
from .model import Asset, Finish, Joint, Part
from .scene import Place

# Compact footprints. Larger rooms add floor area between the stations.
ROOMS = {
    "dining_room": (4.8, 3.9),
    "living_room": (5.0, 4.2),
    "bedroom": (4.6, 4.2),
    "bathroom": (4.2, 3.1),
    "laundry_room": (4.6, 3.3),
    "garage": (5.6, 6.1),
}
SIZES = ("compact", "standard", "generous")
ORDER = tuple((room, size) for size in SIZES for room in ROOMS)
SURFACES = {
    "floor": FINISHES["floor"],
    "fronts": FINISHES["fronts"],
    "uppers": {
        name: Finish(rgb, 0.85)
        for name, rgb in {
            "plaster": (236, 232, 223),
            "linen": (220, 208, 185),
            "fog": (205, 217, 220),
            "sage": (197, 211, 191),
        }.items()
    },
    "hardware": FINISHES["hardware"],
}
PALETTES = prod(map(len, SURFACES.values()))
VARIATIONS = len(ORDER) * PALETTES
HOUSEHOLDS = 12
AISLE = 1.22


def _laundry(dryer):
    # Separate the hinged window from the stainless basket. The basket
    # has an open mouth, a rear plate and three raised tumbling vanes.
    side = 1 if dryer else -1
    z = 0.482
    case = IVORY if dryer else _SLOTS["fronts"]
    rubber = Finish((64, 70, 73))
    stainless = Finish((169, 177, 182), 0.32, 0.76, "brushed")
    parts = [
        _box("plinth", (0, 0, 0.061), (0.664, 0.65, 0.122), rubber),
        _box("base", (0, 0, 0.146), (0.686, 0.676, 0.048), case),
        _box("rear", (0, 0.328, 0.56), (0.644, 0.02, 0.78), case),
        _box("console", (0, 0, 0.873), (0.686, 0.676, 0.166), case),
        _box("readout", (0.15, -0.343, 0.879), (0.183, 0.01, 0.064), INK),
        _box("digits", (0.15, -0.35, 0.879), (0.08, 0.004, 0.012), Finish((119, 202, 209))),
        Part(
            "knob",
            (-0.038, -0.358, 0.878),
            (0.092, 0.04, 0.092),
            STEEL,
            "selector",
            0.09,
            round_axis="y",
        ),
        Part("index", (-0.038, -0.38, 0.909), (0.005, 0.004, 0.018), INK, "selector", 0.001),
        Part("porthole", (0, -0.363, z), (0.55, 0.046, 0.55), rubber, "door", 2.3, round_axis="y"),
        Part("rim", (0, -0.394, z), (0.496, 0.016, 0.496), STEEL, "door", 0.3, round_axis="y"),
        Part(
            "window",
            (0, -0.411, z),
            (0.445, 0.018, 0.445),
            Finish((49, 66, 74), 0.12, 0.4),
            "door",
            0.75,
            round_axis="y",
        ),
        Part(
            "handle",
            (-side * 0.276, -0.401, z),
            (0.038, 0.054, 0.146),
            _SLOTS["hardware"],
            "door",
            0.12,
            bevel=0.006,
        ),
        Part(
            "back_plate",
            (0, 0.275, z),
            (0.404, 0.014, 0.404),
            stainless,
            "drum",
            1.5,
            round_axis="y",
        ),
    ]
    for sign in (-1, 1):
        parts.append(
            _box("side_" + str(sign + 1), (sign * 0.332, 0, 0.48), (0.022, 0.676, 0.62), case)
        )
        parts.append(
            _box("jamb_" + str(sign + 1), (sign * 0.281, -0.323, 0.48), (0.08, 0.03, 0.62), case)
        )
        parts.append(
            _box(
                "rail_" + str(sign + 1), (0, -0.323, 0.48 + sign * 0.275), (0.482, 0.03, 0.07), case
            )
        )
    # Fill the front panel to the circular gasket. The full central bore
    # stays clear even with the door open and the basket in motion.
    for i in range(48):
        dz = (i + 0.5) * 0.01 - 0.24
        edge = sqrt(max(0, 0.211**2 - dz**2))
        opening = sqrt(max(0, 0.18**2 - dz**2))
        for side_index, direction in enumerate((-1, 1)):
            for low, high, material, label in (
                (edge, 0.241, case, "face"),
                (opening, edge, rubber, "seal"),
            ):
                if high > low:
                    parts.append(
                        Part(
                            f"{label}_{i}_{side_index}",
                            (direction * (low + high) / 2, -0.323, 0.48 + dz),
                            (high - low, 0.03, 0.01),
                            material,
                        )
                    )
    for i in range(72):
        angle = i * pi / 36
        x, up = cos(angle), sin(angle)
        parts.append(
            Part(
                "stave_" + str(i),
                (0.204 * x, -0.017, z + 0.204 * up),
                (0.018, 0.568, 0.018),
                stainless,
                "drum",
                0.05,
                bevel=0.004,
            )
        )
        if i % 24 == 0:
            parts.append(
                Part(
                    "vane_" + str(i),
                    (0.18 * x, -0.017, z + 0.18 * up),
                    (0.034, 0.49, 0.034),
                    rubber,
                    "drum",
                    0.07,
                    bevel=0.008,
                )
            )
    if dryer:
        for i in range(5):
            parts.append(
                _box("vent_" + str(i), (0.13, -0.34, 0.128 + i * 0.009), (0.205, 0.004, 0.004), INK)
            )
    else:
        parts.append(
            Part(
                "detergent_tray",
                (-0.214, -0.211, 0.852),
                (0.182, 0.268, 0.006),
                IVORY,
                "dispenser",
                0.12,
            )
        )
        for i, x in enumerate((-0.302, -0.232, -0.166, -0.126)):
            parts.append(
                Part(
                    f"partition_{i}",
                    (x, -0.211, 0.88),
                    (0.006, 0.25, 0.05),
                    IVORY,
                    "dispenser",
                    0.031,
                )
            )
        for i, y in enumerate((-0.341, -0.081)):
            parts.append(
                Part(
                    f"tray_end_{i}",
                    (-0.214, y, 0.883),
                    (0.182, 0.008, 0.056),
                    IVORY,
                    "dispenser",
                    0.05,
                )
            )
        parts.append(
            Part(
                "tray_pull", (-0.214, -0.355, 0.88), (0.125, 0.02, 0.018), STEEL, "dispenser", 0.06
            )
        )
        # Leave the dispenser well empty behind the sliding face.
        parts = [b for b in parts if b.name != "console"]
        parts.extend(
            [
                _box("console", (0.113, 0, 0.873), (0.46, 0.676, 0.166), case),
                _box("lower_lip", (-0.23, 0, 0.818), (0.226, 0.676, 0.056), case),
                _box("upper_lip", (-0.23, 0, 0.935), (0.226, 0.676, 0.042), case),
            ]
        )
    joints = [
        Joint("door", (0, 0, side), 1.49, (-side * 0.276, -0.423, z), (side * 0.297, -0.363, z)),
        Joint("drum", (0, 1, 0), 2 * pi, (0.18, -0.24, z), (0, 0, z)),
        Joint("selector", (0, -1, 0), 1.8 * pi, (-0.038, -0.38, 0.909), (-0.038, -0.358, 0.878)),
    ]
    if not dryer:
        joints.append(Joint("dispenser", (0, -1, 0), 0.188, (-0.214, -0.365, 0.88)))
    return Asset("dryer" if dryer else "washer", parts, joints)


def _decor(asset):
    def color(b):
        if b.finish == WALL:
            return _SLOTS["uppers"]
        if b.finish.rgb == (180, 121, 71):
            return _SLOTS["fronts"]
        if b.finish.rgb == (176, 183, 188):
            return _SLOTS["hardware"]
        return b.finish

    return replace(asset, parts=[replace(b, finish=color(b)) for b in asset.parts])


def dimensions(template, size):
    w, d = ROOMS[template]
    step = SIZES.index(size)
    return w + step * 0.48, d + step * 0.42


@lru_cache(maxsize=len(ORDER))
def slots(template, size):
    w, d = dimensions(template, size)
    entry = w - AISLE / 2
    items = []
    names = {}

    def add(key, x, y, z=0, turn=0, level=0):
        choices = key.split() if isinstance(key, str) else [key]

        def resolve(k):
            a = article(k) if isinstance(k, str) else k
            return a if a.movable else _decor(a)

        assets = [resolve(k) for k in choices]
        base = assets[0].name
        n = names.get(base, 0)
        names[base] = n + 1
        name = base if not n else f"{base}_{n}"
        items.append(
            Slot(
                tuple(Place(name, a, (x, y, z), turn * pi / 2) for a in assets),
                level,
                offset=len(items) % len(choices),
            )
        )

    def window(x):
        add(_window(), x, 0, 1.21)

    def print_on_wall(y):
        # Framed landscape on the return wall, facing into the room.
        add(
            Asset(
                "landscape",
                [
                    _box("frame", (0, -0.017, 0.37), (1.04, 0.034, 0.74), "fronts"),
                    _box("mat", (0, -0.036, 0.37), (0.982, 0.004, 0.682), IVORY),
                    _box("sky", (0, -0.039, 0.38), (0.86, 0.002, 0.54), Finish((136, 172, 182))),
                    Part(
                        "sun",
                        (-0.21, -0.041, 0.49),
                        (0.164, 0.002, 0.164),
                        Finish((235, 178, 100)),
                        round_axis="y",
                    ),
                    _box("ridge", (0, -0.041, 0.24), (0.86, 0.002, 0.26), Finish((53, 94, 92))),
                    _box("water", (0, -0.043, 0.19), (0.86, 0.002, 0.16), Finish((83, 132, 149))),
                    _box(
                        "shore",
                        (0.14, -0.045, 0.137),
                        (0.58, 0.002, 0.054),
                        Finish((220, 193, 158)),
                    ),
                ],
            ),
            0,
            y,
            1.18,
            1,
        )

    if template == "dining_room":
        print_on_wall(-d / 2)
        add("floor_vase", 0.31, -0.45)
        add("pbr_lauters_floor_lamp", 0.49, -d + 0.44)
        x = (w - AISLE) / 2 + 0.30
        _furnish(add, "dining", x - 1.3, 2.6, d)
        add("sideboard", 0.33, -d / 2, 0, 1)
        add("bud_vase", 0.32, -d / 2 - 0.32, 0.90)
        add("tea_tin coffee_tin sugar_jar", 0.29, -d / 2, 0.90, level=1)
        add("rice_bowl soup_bowl", 0.36, -d / 2 + 0.3, 0.90, level=2)
        add("jam_jar honey_jar", x - 0.54, -d / 2, 0.766, level=3)
        add("apple pear plum", x + 0.54, -d / 2, 0.766, level=4)
    elif template == "living_room":
        x = (w - AISLE) / 2
        window(x)
        print_on_wall(-d * 0.53)
        add("sectional_sofa", x, -0.47)
        add("pbr_lauters_floor_lamp", 0.41, -0.66)
        add("reading_armchair", 0.49, -d * 0.53, 0, 1)
        add("tv_stand", x, -d + 0.29, 0, 2)
        add("coffee_table", x - 0.22, -d * 0.53)
        add("television_remote streaming_remote climate_remote", x - 0.49, -d * 0.53, 0.428)
        add("end_table", x + 1.39, -0.48)
        add("lamp", x + 1.39, -0.43, 0.582)
        add("field_journal pocket_diary", x + 0.06, -d * 0.53, 0.428, level=1)
        add("tea_cup juice_cup", x - 0.2, -d * 0.53 + 0.06, 0.428, level=2)
        add("soup_bowl rice_bowl", x - 0.2, -d * 0.53 - 0.13, 0.428, level=3)
        add("glasses_case", x - 0.57, -d * 0.53 - 0.155, 0.428, level=4)
    elif template == "bedroom":
        x = (w - AISLE) / 2
        window(x)
        add("double_bed", x, -1.12)
        for s in (-1, 1):
            add("bedside_drawers", x + s * 1.14, -0.26)
        add("lamp", x - 1.14, -0.21, 0.521)
        add("bedside_radio_120mm bedside_radio_150mm", x + 1.14, -0.19, 0.521)
        add("laundry_basket", x, -d + 0.43)
        print_on_wall(-1.22)
        add("wardrobe_rail", 0.34, -d + 0.82, 0, 1)
        for pos in [-0.21, 0.12]:
            add("folded_tee folded_jeans", 0.34, -d + 0.82 + pos, 0.159, 1, 1)
        add("dresser", w - AISLE - 0.37, -d + 0.82, 0, -1)
        add("juice_cup tea_cup", x + 1.18, -0.365, 0.521, level=1)
        add("folded_tee folded_jeans", w - AISLE - 0.37, -d + 0.52, 0.907, level=2)
        add("field_journal pocket_diary", w - AISLE - 0.37, -d + 0.89, 0.907, level=3)
        add("bud_vase", w - AISLE - 0.37, -d + 1.16, 0.907, level=4)
    elif template == "bathroom":
        window(1.13)
        add("pbr_umbra_touch_trash_can", 0.19, -d + 0.23)
        add(
            Asset(
                "shower",
                [
                    _box("rail", (-0.012, 0, 0.76), (0.024, 0.035, 1.5), STEEL),
                    _box("extension", (0.103, 0, 1.49), (0.206, 0.029, 0.029), STEEL),
                    Part("head", (0.205, 0, 1.46), (0.094, 0.031), _SLOTS["hardware"]),
                    Part("valve", (0.037, 0, 0.28), (0.074, 0.134, 0.134), STEEL, round_axis="x"),
                    Part(
                        "lever",
                        (0.087, 0, 0.24),
                        (0.026, 0.034, 0.134),
                        _SLOTS["hardware"],
                        "mixer",
                        0.08,
                        bevel=0.006,
                    ),
                ],
                [Joint("mixer", (1, 0, 0), 1.68, (0.1, 0, 0.19), (0.087, 0, 0.28))],
            ),
            0.024,
            -0.435,
            0.63,
        )
        add("bath_tub", 1.06, -0.43)
        add("toilet", w - AISLE - 0.51, -0.37)
        add(
            Asset(
                "vanity_mirror",
                [
                    _box("frame", (0, -0.018, 0.40), (0.71, 0.036, 0.8), "hardware"),
                    _box(
                        "glass",
                        (0, -0.041, 0.40),
                        (0.664, 0.01, 0.754),
                        Finish((161, 184, 192), 0.09, 0.7),
                    ),
                    _box("bar", (0, -0.082, 0.87), (0.59, 0.09, 0.045), IVORY),
                ],
            ),
            0,
            -d + 0.71,
            1.07,
            1,
        )
        add("wash_basin", 0.30, -d + 0.71, 0, 1)
        add("bath_cabinet", 0.25, -d + 1.43, 0, 1)
        add("towel_tree", w - AISLE - 0.42, -d + 0.43)
        add("shampoo hand_wash", 0.47, -0.415, 0.108)
        add("washcloth", 0.25, -d + 1.28, 0.904, level=1)
        add("soap_dish", 0.25, -d + 1.575, 0.904, level=2)
        add("pbr_toilet_paper", w - AISLE - 0.61, -0.174, 0.877, level=3)
        add("pbr_toilet_brush", w - AISLE - 0.18, -0.38, level=4)
    elif template == "laundry_room":
        window(1.31)
        add(_laundry(False), 0.83, -0.38)
        add(_laundry(True), 1.56, -0.38)
        add("drying_shoebox_laundry_unit", w - AISLE - 0.65, -0.35)
        add("pbr_umbra_grand_trash_can", 0.25, -1.22)
        add(
            Asset(
                "folding_shelf",
                [
                    _box("deck", (0, -0.18, 0), (1.22, 0.36, 0.038), "fronts"),
                    _box("cleat", (0, -0.024, -0.081), (1.18, 0.048, 0.124), "hardware"),
                ],
            ),
            0,
            -d + 0.86,
            2.02,
            1,
        )
        for pos in (-0.29, 0.19):
            add("bath_towel", 0.18, -d + 0.86 + pos, 2.039)
        add("rowan_ironing_station", 0.019, -d + 0.87, 0.78, 1)
        add("laundry_basket", w - AISLE - 0.58, -d + 0.53)
        add("detergent_carton laundry_pod_tub", 0.69, -0.36, 0.956)
        add("stain_remover", 0.96, -0.36, 0.956, level=1)
        add("folded_jeans folded_tee", 1.45, -0.34, 0.956, level=2)
        add("pbr_steam_iron", 1.69, -0.38, 0.956, 1, 3)
        add("washcloth", w - AISLE - 0.58, -d + 0.53, 0.008, level=4)
    else:
        window(1.21)
        add("cairn_split_lid_tool_chest", w - AISLE - 0.66, -0.25, 1.195)
        add("tray_top_shop_cart", 0.43, -d * 0.46, 0, 1)
        add("pbr_umbra_grand_trash_can", 0.22, -1.41)
        add("pbr_vindsikt_broom", 0.20, -1.8)
        add("repair_bench", 1.24, -0.46)
        add("supply_rack", w - AISLE - 0.66, -0.25)
        add("sideboard", 0.34, -d + 0.96, 0, 1)
        add("bench_vise", 0.35, -d + 0.96, 0.90, 1)
        add("mechanic_box_360mm", w - AISLE - 0.66, -0.25, 0.085)
        add("cordless_drill", 0.8, -0.64, 0.919)
        add("battery_charger", 1.65, -0.61, 0.919)
        add("mechanic_box_300mm", w - AISLE - 0.68, -0.25, 0.9175)
        add("pbr_bicycle_helmet", 0.34, -d + 1.28, 0.90)
        add("tool_battery", 1.87, -0.61, 0.919, level=1)
        add("pbr_adjustable_wrench pbr_ratchet_wrench", 1.24, -0.64, 0.919, 1, 2)
        add("flat_pad_bottle_jack", w - AISLE - 0.68, -0.25, 0.3625, level=3)
        add("mechanic_box_240mm", w - AISLE - 0.66, -0.25, 0.64, level=4)
    fixed = [s.choices[0] for s in items]
    windows = [p for p in fixed if p.asset.name == "sink_window"]
    add(replace(_shell(w, d, entry, windows, False, w), name="home_shell"), 0, 0)
    add(_ceiling(w, d, [p.center for p in fixed if p.asset.name == "pendant"]), 0, 0)
    return tuple(items[-2:] + items[:-2])


@dataclass(frozen=True)
class Residential:
    seed: int
    template: str
    size: str
    household: int
    density: str
    finishes: dict
    places: tuple
    robot: str | None = None

    def recipe(self):
        return {
            key: getattr(self, key)
            for key in ("seed", "template", "size", "household", "density", "finishes")
        } | ({"robot": self.robot} if self.robot else {})


def residential(
    seed=0, *, template=None, size=None, household=None, density=None, finishes=None, robot=None
):
    """Build one of six furnished spaces with a clear approach from the entry."""
    if type(seed) is not int or not 0 <= seed < VARIATIONS:
        raise ValueError("Invalid room seed")
    cycle, number = divmod(seed, len(ORDER))
    default, scale = ORDER[number]
    template = default if template is None else template
    size = scale if size is None else size
    if (template, size) not in ORDER:
        raise ValueError("Unknown room or size")
    if household is None:
        household = cycle % HOUSEHOLDS
    if density is None:
        density = DENSITIES[(cycle + 2) % len(DENSITIES)]
    if type(household) is not int or not 0 <= household < HOUSEHOLDS or density not in DENSITIES:
        raise ValueError("Invalid inventory")
    overrides = {} if finishes is None else finishes
    if not isinstance(overrides, dict) or overrides.keys() - SURFACES.keys():
        raise ValueError("Invalid finish role")
    value = (cycle * 7919 + number * 3571) % PALETTES
    choices = {}
    for role, colors in SURFACES.items():
        value, i = divmod(value, len(colors))
        choices[role] = overrides.get(role, tuple(colors)[i])
        if choices[role] not in colors:
            raise ValueError("Unknown finish")
    palette = {_SLOTS[k]: SURFACES[k][v] for k, v in choices.items()}
    places = []
    for slot in slots(template, size):
        if slot.minimum > DENSITIES.index(density):
            continue
        p = slot.pick(household)
        if any(b.finish in palette for b in p.asset.parts):
            parts = [replace(b, finish=palette.get(b.finish, b.finish)) for b in p.asset.parts]
            p = replace(p, asset=replace(p.asset, parts=parts))
        places.append(p)
    if robot is not None:
        w, d = dimensions(template, size)
        places.append(park_robot(robot, (w - AISLE / 2, -d + 0.64)))
    return Residential(seed, template, size, household, density, choices, tuple(places), robot)
