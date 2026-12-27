"""Seeded North American kitchen layouts. Local X follows a run, -Y faces the cook."""

from dataclasses import dataclass, replace
from functools import lru_cache
from math import pi, prod

from . import appliances
from .catalog import storage
from .finishes import BRASS, INK, IVORY, STEEL, STONE
from .kitchens import _cold_storage
from .library import load
from .model import Asset, Finish, Part
from .scene import Place

INCH = 0.0254
DEPTH = 24 * INCH
TOP = 36 * INCH
CORNER = 30 * INCH
UPPER = 54 * INCH

TEMPLATES = (
    "one_wall",
    "galley",
    "l_shape",
    "u_shape",
    "prep_island",
    "l_island",
    "wet_island",
    "peninsula",
)
SIZES = ("compact", "standard", "generous")


def _wood(rgb):
    return Finish(rgb, 0.44, pattern="oak")


def _stone(rgb):
    return Finish(rgb, 0.28, pattern="stone")


def _metal(rgb):
    return Finish(rgb, 0.26, 0.86, "brushed")


_PAINT = {
    "linen": Finish((239, 235, 220), 0.37),
    "navy": Finish((39, 59, 80), 0.32),
    "sage": Finish((128, 150, 130), 0.42),
    "charcoal": Finish((55, 59, 63), 0.38),
    "clay": Finish((162, 102, 79), 0.38),
    "maple": _wood((218, 177, 125)),
    "walnut": _wood((119, 78, 53)),
    "white_oak": _wood((191, 156, 114)),
}
FINISHES = {
    "fronts": _PAINT,
    "uppers": {k: _PAINT[k] for k in ("linen", "sage", "maple", "white_oak", "walnut")},
    "counter": {
        "quartz": _stone((235, 233, 226)),
        "soapstone": _stone((67, 72, 73)),
        "granite": _stone((169, 160, 149)),
        "butcher_block": _wood((199, 146, 90)),
    },
    "floor": {
        "natural": _wood((188, 145, 101)),
        "smoked": _wood((129, 96, 73)),
        "limestone": _stone((203, 199, 186)),
        "slate": _stone((103, 112, 115)),
    },
    "tile": {
        "cream": Finish((235, 231, 216), 0.18),
        "sea_glass": Finish((152, 185, 181), 0.22),
        "mist": Finish((179, 189, 198), 0.21),
    },
    "hardware": {"brass": BRASS, "nickel": _metal((181, 181, 176)), "black": _metal((43, 44, 45))},
    "appliances": {"stainless": STEEL, "graphite": _metal((81, 85, 90))},
}
# Distinct placeholders keep identically coloured surfaces independently editable.
_SLOTS = {name: Finish((40 + i, 99, 100)) for i, name in enumerate(FINISHES)}
_ROLES = {finish: name for name, finish in _SLOTS.items()}
_LAYOUTS = len(TEMPLATES) * len(SIZES)
_PALETTES = prod(map(len, FINISHES.values()))
VARIATIONS = _LAYOUTS * _PALETTES


@dataclass(frozen=True)
class Kitchen:
    seed: int
    template: str
    size: str
    finishes: dict[str, str]
    places: tuple[Place, ...]
    aisle: float

    def recipe(self):
        return {
            "seed": self.seed,
            "template": self.template,
            "size": self.size,
            "finishes": dict(self.finishes),
        }


def kitchen_recipe(seed=0, *, template=None, size=None, finishes=None):
    """Generate a replayable kitchen. Seeds 0..VARIATIONS-1 enumerate the full product."""
    if type(seed) is not int or not 0 <= seed < VARIATIONS:
        raise ValueError(f"Choose an integer seed from 0 to {VARIATIONS - 1}")
    if template is None:
        template = TEMPLATES[seed % len(TEMPLATES)]
    if size is None:
        size = SIZES[seed // len(TEMPLATES) % len(SIZES)]
    if template not in TEMPLATES or size not in SIZES:
        raise ValueError("Unknown kitchen template or size")
    # A coprime stride visits every palette once for each geometry.
    value = (seed // _LAYOUTS * 7919 + (seed % _LAYOUTS) * 3571) % _PALETTES
    choices = {}
    for role, options in FINISHES.items():
        value, index = divmod(value, len(options))
        choices[role] = tuple(options)[index]
    if finishes is not None:
        for role, name in finishes.items():
            if role not in FINISHES or name not in FINISHES[role]:
                raise ValueError(f"Invalid kitchen finish {role}={name}")
            choices[role] = name
    return {"seed": seed, "template": template, "size": size, "finishes": choices}


def kitchen(seed=0, *, template=None, size=None, finishes=None):
    """Materialize the specified kitchen as editable, independent placements."""
    options = kitchen_recipe(seed, template=template, size=size, finishes=finishes)
    template, size, choices = options["template"], options["size"], options["finishes"]
    palette = {_SLOTS[k]: FINISHES[k][v] for k, v in choices.items()}
    places, aisle = _layout(template, SIZES.index(size))
    updated = []
    for p in places:
        if not any(part.finish in palette for part in p.asset.parts):
            updated.append(p)
            continue
        parts = [
            replace(part, finish=palette[part.finish]) if part.finish in palette else part
            for part in p.asset.parts
        ]
        updated.append(replace(p, asset=replace(p.asset, parts=parts)))
    return Kitchen(seed, template, size, choices, tuple(updated), aisle)


def _box(name, xyz, dims, surface, *, decor=False):
    material = _SLOTS[surface] if isinstance(surface, str) else surface
    return Part(name, xyz, dims, material, collision=not decor, bevel=min(0.002, min(dims) / 5))


def _case(w, kind, hinge):
    upper = kind == "upper"
    material = _SLOTS["uppers" if upper else "fronts"]
    drawers = kind == "drawers"
    case = storage(
        width=w,
        depth=15 * INCH if upper else DEPTH,
        height=0.838 if upper else TOP,
        drawers=3 if drawers else 0,
        finish=material,
        hinge="left" if drawers else hinge,
        shelves=2 if upper else None,
        pull_height=None if drawers else 0.265 if upper else 0.71,
    )
    parts = []
    for b in case.parts:
        if upper and b.name == "plinth":
            continue
        if b.name.startswith("door_hinge_"):
            # The knuckle turns about the pin, not the face of the frame.
            pin = case.joints[0].pivot
            b = replace(b, center=(*pin[:2], b.center[2]), size=(0.003, b.size[1]), bevel=0.0005)
        if b.finish == BRASS:
            b = replace(b, finish=_SLOTS["hardware"])
        if b.name == "cap":
            b = replace(b, finish=material if upper else _SLOTS["counter"])
        parts.append(b)
    return replace(case, name="wall_cabinet" if upper else case.name, parts=parts)


def _appliance(kind):
    # Keep hinge axes, handle heights and tray clearance. The range is a 30-inch
    # installation, with circular zones on wider centres. The sink has a 30-inch deck.
    if kind == "sink":
        asset = appliances.sink(finish=_SLOTS["fronts"])
        factor = 30 * INCH / 0.66
    elif kind == "range":
        asset = appliances.oven(finish=_SLOTS["appliances"])
        factor = 30 * INCH / 0.6
    else:
        asset = appliances.dishwasher(finish=_SLOTS["appliances"])
        factor = 1
    parts = []
    for b in asset.parts:
        x, y, z = b.center
        dims = b.size
        if len(dims) == 3:
            dims = (dims[0] * factor, *dims[1:])
        color = _SLOTS["counter"] if b.finish == STONE else b.finish
        parts.append(replace(b, center=(x * factor, y, z), size=dims, finish=color))
    return replace(asset, parts=parts)


def _hood():
    return Asset(
        "vent_hood",
        [
            _box("canopy", (0, -0.25, 0.046), (0.75, 0.5, 0.092), "appliances"),
            _box("chimney", (0, -0.145, 0.386), (0.31, 0.29, 0.588), "appliances"),
            _box("filter", (0, -0.25, -0.003), (0.51, 0.32, 0.006), INK, decor=True),
            *(
                _box(
                    f"key_{i}",
                    (0.18 + i * 0.028, -0.503, 0.045),
                    (0.018, 0.006, 0.012),
                    INK,
                    decor=True,
                )
                for i in range(5)
            ),
            *(
                _box(f"light_{i}", (x, -0.44, -0.003), (0.13, 0.035, 0.006), IVORY, decor=True)
                for i, x in enumerate((-0.22, 0.22))
            ),
        ],
    )


def _window():
    trim = Finish((246, 244, 236))
    return Asset(
        "sink_window",
        [
            _box(
                "glass",
                (0, -0.008, 0.455),
                (1.08, 0.016, 0.91),
                Finish((153, 195, 213), 0.12, 0.25),
            ),
            *(
                _box(f"mullion_{i}", (x, -0.037, 0.455), (0.043, 0.042, 0.91), trim)
                for i, x in enumerate((-0.515, 0, 0.515))
            ),
            *(
                _box(f"rail_{i}", (0, -0.062, z), (1.1, 0.018, 0.045), trim)
                for i, z in enumerate((0.0225, 0.455, 0.8875))
            ),
            _box("sill", (0, -0.065, -0.019), (1.16, 0.13, 0.038), trim),
        ],
    )


def _shell(width, depth, left, galley):
    # Open cutaway on the camera side. Floor boards and tile joints have real seams.
    wall = Finish((236, 231, 221))
    parts = [_box("subfloor", (width / 2, -depth / 2, -0.03), (width, depth, 0.036), INK)]
    n = round(depth / 0.18)
    for i in range(n):
        parts.append(
            _box(
                f"board_{i}",
                (width / 2, -(i + 0.5) * depth / n, -0.006),
                (width, depth / n - 0.001, 0.012),
                "floor",
            )
        )
    parts.append(_box("back_wall", (width / 2, 0.05, 1.27), (width, 0.1, 2.54), wall))
    if left:
        parts.append(_box("side_wall", (-0.05, -depth / 2, 1.27), (0.1, depth, 2.54), wall))
    if galley:
        parts.append(_box("half_wall", (width / 2, -depth - 0.05, 0.51), (width, 0.1, 1.02), wall))
    return Asset("kitchen_shell", parts)


def _splash(length):
    parts = []
    for row in range(4):
        n = round(length / 0.31)
        breaks = (
            [0] + [(j + 0.5 * (row % 2)) * length / n for j in range(1 - row % 2, n)] + [length]
        )
        for i, (start, end) in enumerate(zip(breaks, breaks[1:], strict=False)):
            parts.append(
                _box(
                    f"tile_{row}_{i}",
                    ((start + end) / 2, -0.005, TOP + 0.056 + row * 0.112),
                    (end - start - 0.003, 0.01, 0.109),
                    "tile",
                )
            )
    return Asset("backsplash", parts)


def _outlet():
    return Asset(
        "outlet",
        [
            _box("plate", (0, -0.015, 1.11), (0.074, 0.01, 0.116), IVORY),
            *(
                _box(f"slot_{i}_{j}", (x, -0.021, z), (0.004, 0.002, 0.013), INK, decor=True)
                for i, x in enumerate((-0.008, 0.008))
                for j, z in enumerate((1.09, 1.135))
            ),
        ],
    )


@lru_cache(maxsize=_LAYOUTS)
def _layout(template, index):
    # Runs start on the back line of the cases. Rotation keeps all placements
    # in the local frame of their supporting surface, including stored objects.
    places = []
    counts = {}

    def add(asset, x, y, z=0, turn=0):
        if isinstance(asset, str):
            asset = load(asset, fidelity="L1" if load(asset).movable else "L0")
        k = asset.name
        counts[k] = counts.get(k, 0) + 1
        label = k if counts[k] == 1 else f"{k}_{counts[k]}"
        places.append(Place(label, asset, (x, y, z), turn * pi / 2))

    w = (18 + index * 3) * INCH
    aisle = (60 + index * 9) * INCH
    fridge = ("refrigerator_top_freezer", "refrigerator_panel_ready", "refrigerator_french_door")[
        index
    ]
    sizes = {
        "fridge": (0.75, 0.75, 0.96)[index],
        "coffee": 24 * INCH,
        "range": 30 * INCH,
        "washer": 0.60,
        "sink": 30 * INCH,
        "prep": 24 * INCH + index * 3 * INCH,
        "drawers": w,
        "store": w,
        "serve": 24 * INCH,
    }
    gap = 0.019

    def length(keys):
        return sum(sizes[k] for k in keys) + gap * (len(keys) - 1)

    wet = ["drawers", "sink", "washer", "prep"]
    cook = ["fridge", "coffee", "range", "prep", "drawers"]
    side = ["drawers", "range", "prep"]
    left = template in ("l_shape", "l_island", "u_shape", "peninsula")
    island = template in ("prep_island", "l_island", "wet_island", "peninsula")
    double = template == "u_shape"
    galley = template == "galley"
    back = ["fridge", "coffee", "washer", "sink", "prep", "range", "drawers"]
    if double:
        back = ["drawers", "sink", "washer", "coffee"]
    elif galley or template in ("l_shape", "l_island", "wet_island"):
        back = cook
    elif template == "peninsula":
        back = ["drawers", "range", "prep", "coffee", "fridge"]
    start = CORNER if left else 0
    width = start + length(back) + (CORNER if double else 0)
    # The galley extends beyond the two facing runs for a robot parking bay.
    if galley:
        width += 1.22
    depth = DEPTH + aisle + (DEPTH if galley else 2.14 if island else 1.25)
    if left:
        depth = max(depth, CORNER + length(wet) + 1.25)
    if template == "peninsula":
        depth = CORNER + length(wet) + 2.20
    add(_shell(width + 1.22 if island else width, depth, left, galley), 0, 0)
    add(_splash(width), 0, 0)
    if left:
        add(_splash(depth - 0.01), 0, -depth, 0, 1)

    def run(keys, x, y, turn=0, *, wall=True, seating=False):
        dx, dy = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn]
        cursor = 0
        for i, kind in enumerate(keys):
            if i:
                if "fridge" not in keys[i - 1 : i + 1]:
                    overhang = 0.32 if seating else 0
                    filler = Asset(
                        "scribe",
                        [
                            _box(
                                "strip", (0, -DEPTH / 2, 0.48), (gap, DEPTH - 0.08, 0.80), "fronts"
                            ),
                            _box(
                                "top",
                                (0, (overhang - DEPTH) / 2, TOP - 0.016),
                                (gap, DEPTH + overhang, 0.032),
                                "counter",
                            ),
                        ],
                    )
                    add(filler, x + dx * (cursor + gap / 2), y + dy * (cursor + gap / 2), 0, turn)
                cursor += gap
            span = sizes[kind]
            mid = cursor + span / 2
            cursor += span

            def put(asset, u=0, v=-DEPTH / 2, z=0, yaw=0, *, mid=mid):
                add(
                    asset,
                    x + dx * (mid + u) - dy * v,
                    y + dy * (mid + u) + dx * v,
                    z,
                    (turn + yaw) % 4,
                )

            if kind == "fridge":
                # The top-freezer keeps the fresh compartment below the partition.
                bottom = "base" if index == 0 else "floor_partition"
                for key, u, v, z, _ in _cold_storage(
                    fridge,
                    0,
                    0,
                    0,
                    (
                        ("egg_dozen", 2, -135, -100),
                        ("jam_jar", 2, 115, -90),
                        ("whole_milk", 1, -150, -120),
                        ("kefir", 1, -35, -120),
                        ("orange_juice", 1, 135, -120),
                        ("heavy_cream", 1, 245, -95),
                        ("cheddar_block", 0, 25, -105),
                        ("yogurt_four_pack", 0, -175, -90),
                        ("tofu_pack", 0, 205, -110),
                        ("apple", bottom, -85, -70),
                        ("juice_bottle", bottom, 130, -95),
                    ),
                ):
                    unit = load(key) if key.startswith("refrigerator_") else key
                    put(unit, u / 1000, v / 1000 - (0.36, 0.334, 0.362)[index], z / 1000)
                continue
            if kind in ("sink", "range", "washer"):
                put(_appliance(kind), v=-DEPTH + 0.30, z=TOP - 0.90)
                put(
                    Asset(
                        "toe_block",
                        [
                            _box(
                                "support",
                                (0, 0, (TOP - 0.90) / 2),
                                (span - 0.06, 0.53, TOP - 0.90),
                                INK,
                            )
                        ],
                    )
                )
            else:
                hinge = "left" if i == 0 or i > 0 and keys[i - 1] == "fridge" else "right"
                case = _case(span, kind, hinge)
                put(case)
                if kind != "drawers":
                    shelf = next(b for b in case.parts if b.name == "shelf_0")
                    level = shelf.center[2] + shelf.half[2]
                    if kind == "coffee":
                        put("tea_tin", -0.12, -0.41, level)
                        put("sugar_jar", 0.10, -0.41, level)
                        put("pbr_enameled_dutch_oven", z=0.096)
                    elif kind == "prep":
                        put("pbr_steel_wok", z=0.096)
                        put("plate", -0.126, -0.37, level)
                        put("bowl", 0.118, -0.37, level)
                    else:
                        put("pbr_cast_iron_skillet", z=0.096, yaw=1)
                        put("tea_cup", -0.09, -0.42, level)
                        put("tea_cup", 0.09, -0.42, level)
            if kind == "range":
                put(_hood(), v=-0.013, z=TOP + 0.78)
                offset = 0.145 * sizes["range"] / 0.60
                if index == 0:
                    put("pbr_cast_iron_skillet", 0.070 - offset, -DEPTH + 0.157, TOP + 0.0004)
                else:
                    put("pbr_frying_pan", 0.087 - offset, -DEPTH + 0.157, TOP + 0.0004)
                put("pbr_hemlagad_saucepan", offset - 0.10575, -DEPTH + 0.443, TOP + 0.0004, 2)
            if wall and kind == "sink":
                put(_window(), v=0, z=1.41)
            if wall and kind in ("coffee", "prep", "drawers", "store"):
                next_to_sink = "sink" in keys[max(0, i - 1) : i + 2]
                if not next_to_sink:
                    put(
                        _case(span, "upper", "left" if i % 2 else "right"),
                        v=-0.012 - 7.5 * INCH,
                        z=UPPER - 0.076,
                    )
                put(_outlet(), u=span * 0.31, v=0)
            if kind == "coffee":
                put("coffee_grinder", -0.157, -0.135, TOP)
                put("espresso_beans", 0.04, -0.135, TOP)
                put("cortado_mug", 0.13, -0.505, TOP, 2)
            elif kind == "prep":
                put("cutting_board", -0.057, -0.32, TOP)
                put("tomato", -0.12, -0.119, TOP)
                put("lemon", 0.018, -0.108, TOP)
                tool = ("pbr_swivel_peeler", "pbr_garlic_press", "pbr_balloon_whisk")[index]
                put(tool, 0.185, -0.35, TOP)
            elif kind == "washer":
                put("dish_soap", 0.18, -0.145, TOP)
                put("kitchen_towel", 0.015, -0.40, TOP)
            elif kind == "drawers":
                if seating:
                    put("bowl", v=-0.26, z=TOP)
                    put("apple", 0.145, -0.15, TOP)
                elif not wall:
                    put("tea_cloth", v=-0.34, z=TOP)
                else:
                    put("olive_oil", -0.085, -0.10, TOP)
                    put("salt_jar", 0.035, -0.125, TOP)
            elif kind == "serve":
                put("pbr_moka_pot", -0.11, -0.213, TOP)
                put("espresso_cup", 0.08, -0.32, TOP)
                put("espresso_cup", 0.19, -0.32, TOP)
            elif kind == "store":
                put("herb_pot", v=-0.15, z=TOP)
            if seating:
                put(
                    Asset(
                        "bar_top",
                        [
                            _box(
                                "overhang", (0, 0.16, TOP - 0.016), (span, 0.32, 0.032), "counter"
                            ),
                            _box("panel", (0, 0.013, 0.436), (span, 0.026, 0.872), "fronts"),
                        ],
                    ),
                    v=0,
                )
        if seating:
            for pos in (0.325, cursor - 0.325):
                add(
                    "counter_stool",
                    x + dx * pos - dy * 0.64,
                    y + dy * pos + dx * 0.64,
                    0,
                    (turn + 2) % 4,
                )

    run(back, start, 0)
    if left:
        for right in range(1 + int(double)):
            edge = width - CORNER if right else 0
            centre = CORNER - DEPTH / 2 if right else DEPTH / 2
            add(
                Asset(
                    "corner_counter",
                    [
                        _box("carcass", (centre, -DEPTH / 2, 0.44), (DEPTH, DEPTH, 0.88), "fronts"),
                        _box(
                            "top",
                            (CORNER / 2, -DEPTH / 2, TOP - 0.016),
                            (CORNER, DEPTH, 0.032),
                            "counter",
                        ),
                        _box(
                            "return_top",
                            (centre, -(CORNER + DEPTH) / 2, TOP - 0.016),
                            (DEPTH, CORNER - DEPTH, 0.032),
                            "counter",
                        ),
                    ],
                ),
                edge,
                0,
            )
        wing = side if double else wet
        run(wing, 0, -CORNER - length(wing), 1)
        if double:
            run(["store", "drawers", "fridge"], width, -CORNER, 3, wall=False)
    if galley:
        run(wet, length(wet), -depth, 2, wall=False)
    if island:
        keys = wet if template == "wet_island" else ["serve", "drawers", "store"]
        end = width - 0.20 if template == "l_island" else (width + length(keys)) / 2
        front = DEPTH + aisle
        if template == "peninsula":
            end = length(keys) + CORNER
            front = CORNER + length(wet) + 0.14
            add(
                Asset(
                    "peninsula_corner",
                    [
                        _box("storage_end", (0, 0, 0.44), (DEPTH, DEPTH, 0.88), "fronts"),
                        _box(
                            "top",
                            ((CORNER - DEPTH) / 2, -0.09, TOP - 0.016),
                            (CORNER, DEPTH + 0.46, 0.032),
                            "counter",
                        ),
                    ],
                ),
                DEPTH / 2,
                -front - DEPTH / 2,
            )
        run(keys, end, -front - DEPTH, 2, wall=False, seating=True)
    park = (width - 0.56, -DEPTH - aisle / 2) if galley else (width / 2, -depth + 0.56)
    if island:
        park = (width + 0.60, -DEPTH - aisle / 2)
    add(load("mobile_panda", fidelity="L1"), *park, turn=2)
    return tuple(places), aisle
