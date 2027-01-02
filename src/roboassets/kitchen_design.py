"""Seeded North American kitchen layouts. Local X follows a run, -Y faces the cook."""

from dataclasses import dataclass, field, replace
from functools import lru_cache
from math import pi, prod

from . import appliances, refrigerators
from .catalog import storage
from .collection.pans import PANS
from .finishes import BRASS, INK, IVORY, STEEL, STONE
from .fresh import kitchen_produce, slot_choices, specimen_info
from .kitchen_plans import ORDER, ORIGINAL, PLANS, SIZES, STATIONS, TEMPLATES
from .kitchen_stock import DENSITIES, HOUSEHOLDS, Slot, article, inventory, supports
from .kitchens import _cold_storage
from .library import load
from .model import Asset, Finish, Part
from .model_info import item_info
from .object_types import object_type
from .scene import Place
from .selection import fit_test
from .selection import pick as _pick

INCH = 0.0254
DEPTH = 24 * INCH
TOP = 36 * INCH
CORNER = 30 * INCH
UPPER = 54 * INCH
_COFFEE_MUG_Y = -0.563

STOCK = {
    "everyday": ("tea_tin", "sugar_jar", "tea_cup"),
    "breakfast": ("whole_milk", "jam_jar", "butter_stick"),
    "produce": ("pear", "avocado", "lime"),
    "baking": ("cocoa_tin", "cinnamon_jar", "egg"),
    "cooking": ("soy_sauce", "spice_jar", "garlic"),
    "cleanup": ("dish_soap", "foam_soap", "sponge"),
}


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
    stock: str
    placement: int
    household: int
    density: str
    robot: str | None = None
    swaps: dict[str, str] = field(default_factory=dict)

    @property
    def produce(self):
        return {p.name: p.asset.specimen for p in self.places if p.asset.specimen}

    def recipe(self):
        produce = self.produce
        return {
            **({"produce": produce} if produce else {}),
            **({"swaps": dict(self.swaps)} if self.swaps else {}),
            **({"robot": self.robot} if self.robot else {}),
            "seed": self.seed,
            "stock": self.stock,
            "placement": self.placement,
            "density": self.density,
            "household": self.household,
            "template": self.template,
            "size": self.size,
            "finishes": dict(self.finishes),
        }


def kitchen_recipe(
    seed=0,
    *,
    template=None,
    size=None,
    finishes=None,
    stock=None,
    placement=None,
    household=None,
    density=None,
    robot=None,
    produce=None,
    swaps=None,
):
    """Resolve a replayable kitchen. Set produce=True to pin compatible produce per slot.

    Use swaps={placement: catalog_id} to set individual loose objects before
    resolving produce. A produce mapping then pins particular specimens.
    """
    if robot is not None and robot not in ROOM_ROBOTS:
        raise ValueError("Unknown room robot")
    if type(seed) is not int or not 0 <= seed < VARIATIONS:
        raise ValueError(f"Choose an integer seed from 0 to {VARIATIONS - 1}")
    original = seed < ORIGINAL * _PALETTES
    start = 0 if original else ORIGINAL
    block = ORIGINAL if original else _LAYOUTS - ORIGINAL
    cycle, offset = divmod(seed - start * _PALETTES, block)
    number = start + offset
    plan, i = ORDER[number]
    if template is None:
        template = plan
    if size is None:
        size = SIZES[i]
    if template not in TEMPLATES or size not in SIZES:
        raise ValueError("Unknown kitchen template or size")
    if household is None:
        household = cycle % HOUSEHOLDS
    if density is None:
        density = DENSITIES[(cycle // 6 + 2) % len(DENSITIES)]
    if type(household) is not int or not 0 <= household < HOUSEHOLDS or density not in DENSITIES:
        raise ValueError("Invalid household or density")
    if stock is None:
        stock = tuple(STOCK)[cycle % len(STOCK)]
    if placement is None:
        placement = cycle // len(STOCK) % 25
    if stock not in STOCK or type(placement) is not int or not 0 <= placement < 25:
        raise ValueError("Invalid kitchen stock or placement")
    # Each block retains the coprime stride over the finish palette.
    value = (cycle * 7919 + number * 3571) % _PALETTES
    choices = {}
    for role, options in FINISHES.items():
        value, index = divmod(value, len(options))
        choices[role] = tuple(options)[index]
    if finishes is not None:
        for role, name in finishes.items():
            if role not in FINISHES or name not in FINISHES[role]:
                raise ValueError(f"Invalid kitchen finish {role}={name}")
            choices[role] = name
    result = {
        **({"robot": robot} if robot else {}),
        "seed": seed,
        "template": template,
        "size": size,
        "finishes": choices,
        "stock": stock,
        "placement": placement,
        "household": household,
        "density": density,
    }
    if swaps is not None and not isinstance(swaps, dict):
        raise ValueError("Expected a placement-to-model mapping for swaps")
    if swaps:
        result["swaps"] = dict(swaps)
    if swaps or produce is not None:
        # Use the actual size, stock and density, including explicit overrides.
        installed = contents(template, SIZES.index(size), household, density, swaps)
    if produce is not None:
        placed = _arrange(installed, stock, placement)
        resolved = kitchen_produce(placed, seed, produce)
        if resolved:
            result["produce"] = resolved
    return result


def plan_seed(number, cycle=0):
    if not 0 <= number < _LAYOUTS or not 0 <= cycle < _PALETTES:
        raise ValueError("Invalid plan or cycle")
    if number < ORIGINAL:
        return cycle * ORIGINAL + number
    return ORIGINAL * _PALETTES + cycle * (_LAYOUTS - ORIGINAL) + number - ORIGINAL


_WASH = {
    "everyday": (),
    "breakfast": ("juice_cup", "tea_cup"),
    "produce": ("granny_smith", "pbr_bell_pepper"),
    "baking": ("bowl", "ramekin"),
    "cooking": ("pbr_potato", "pbr_carrot"),
    "cleanup": ("plate", "coffee_beaker"),
}


def _position_mug(place, placement):
    x, y, z = place.center
    return replace(place, center=(x - 0.013 * (placement % 5), y, z))


def _arrange(places, stock, placement):
    # Coffee is always on the back wall. Produce follows the local preparation
    # run, including when that run is turned through a corner.
    result = []
    for p in places:
        if p.asset.name == "sink":
            for i, key in enumerate(_WASH[stock]):
                x, y = ((-0.155, -0.088), (0.16, -0.078))[i]
                result.append(
                    Place(
                        f"wash_{p.name}_{i}", article(key), (p.root @ [x, y, 0.6944, 1])[:3], p.yaw
                    )
                )
        if p.name == "cortado_mug":
            x, _, z = p.center
            for i, (item, (u, v)) in enumerate(
                zip(STOCK[stock], ((0.08, 0.418), (-0.30, 0.258), (0.06, 0.258)), strict=True)
            ):
                result.append(
                    # A larger mug can sit farther back without moving the supplies.
                    Place(
                        f"coffee_supply_{i}",
                        article(item),
                        (x + u, _COFFEE_MUG_Y + v, z),
                    )
                )
            p = _position_mug(p, placement)
        elif p.asset.name in ("tomato", "lemon"):
            step = placement // 5
            # Place produce on the rear strip, or directly on the cutting board.
            u = (0.138 if p.asset.name == "tomato" else -0.138) if step % 2 else 0
            on_board = step in (2, 3) or (step == 4 and p.asset.name == "tomato")
            v = -0.21 if on_board else (0, 0.01, 0, 0, -0.04)[step]
            p = replace(p, center=(p.root @ [u, v, 0.019 if on_board else 0, 1])[:3])
        result.append(p)
    return tuple(result)


ROOM_ROBOTS = ("mobile_panda", "tray_service_robot", "vacuum_robot")


def park_robot(name, park):
    """Install a mobile robot facing into the room at its reserved floor position."""
    if name not in ROOM_ROBOTS:
        raise ValueError("Unknown room robot")
    return Place(name, load(name, fidelity="L1"), (*park, 0), pi)


def kitchen(
    seed=0,
    *,
    template=None,
    size=None,
    finishes=None,
    stock=None,
    placement=None,
    household=None,
    density=None,
    robot=None,
    produce=None,
    swaps=None,
):
    """Materialize the specified kitchen as editable, independent placements."""
    options = kitchen_recipe(
        seed,
        template=template,
        size=size,
        finishes=finishes,
        stock=stock,
        placement=placement,
        household=household,
        density=density,
        robot=robot,
        produce=produce,
        swaps=swaps,
    )
    template, size, choices = options["template"], options["size"], options["finishes"]
    palette = {_SLOTS[k]: FINISHES[k][v] for k, v in choices.items()}
    _, aisle, park = _layout(template, SIZES.index(size))
    places = contents(
        template, SIZES.index(size), options["household"], options["density"], options.get("swaps")
    )
    places = _arrange(places, options["stock"], options["placement"])
    updated = []
    replacements = options.get("produce", {})
    for p in places:
        if p.name in replacements:
            row = specimen_info(replacements[p.name])
            updated.append(replace(p, asset=row.build(as_name=p.asset.name)))
            continue
        if not any(part.finish in palette for part in p.asset.parts):
            updated.append(p)
            continue
        parts = [
            replace(part, finish=palette[part.finish]) if part.finish in palette else part
            for part in p.asset.parts
        ]
        updated.append(replace(p, asset=replace(p.asset, parts=parts)))
    if robot:
        updated.append(park_robot(robot, park))
    return Kitchen(
        seed,
        template,
        size,
        choices,
        tuple(updated),
        aisle,
        options["stock"],
        options["placement"],
        options["household"],
        options["density"],
        robot,
        options.get("swaps", {}),
    )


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
    # Small cast rosettes follow the pull on the moving front.
    for b in tuple(parts):
        if "_mount_" in b.name:
            x, y, z = b.center
            parts.append(
                Part(
                    b.name + "_rose",
                    (x, y + b.half[1] - 0.003, z),
                    (0.027, 0.006, 0.027),
                    _SLOTS["hardware"],
                    b.link,
                    collision=False,
                    round_axis="y",
                )
            )
        if b.name.startswith("door_hinge_"):
            x, y, z = b.center
            for i, dz in enumerate((-0.019, 0, 0.019)):
                parts.append(
                    Part(
                        b.name + f"_barrel_{i}",
                        (x, y, z + dz),
                        (0.004, 0.016),
                        _SLOTS["hardware"],
                        b.link,
                        collision=False,
                        bevel=0.0008,
                    )
                )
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
        if kind == "sink" and (b.link in {"hot", "cold"} or b.name.startswith("tap_")):
            parts.append(b)
            continue
        if len(dims) == 3 and not b.round_axis and not b.name.endswith("_index"):
            dims = (dims[0] * factor, *dims[1:])
        color = _SLOTS["counter"] if b.finish == STONE else b.finish
        parts.append(replace(b, center=(x * factor, y, z), size=dims, finish=color))
    if kind == "sink":
        for i in range(3):
            parts.append(
                _box(
                    f"drain_slot_{i}",
                    ((i - 1) * 0.012, 0.066, 0.69455),
                    (0.004, 0.027, 0.0003),
                    INK,
                    decor=True,
                )
            )
        for i, side in enumerate((-1, 1)):
            parts.append(
                _box(
                    f"panel_{i}",
                    (side * 0.142, -0.285, 0.36),
                    (0.275, 0.009, 0.48),
                    "fronts",
                    decor=True,
                )
            )
            parts.append(
                _box(
                    f"handle_{i}",
                    (side * 0.032, -0.295, 0.51),
                    (0.013, 0.011, 0.129),
                    "hardware",
                    decor=True,
                )
            )
    if kind == "range":
        # Relocate knob axes with their shafts, keeping the round grips circular.
        def widen(j):
            dx = (j.pivot[0] if j.pivot else j.handle[0]) * (factor - 1)
            return replace(
                j,
                handle=(j.handle[0] + dx, *j.handle[1:]),
                pivot=(j.pivot[0] + dx, *j.pivot[1:]) if j.pivot else None,
            )

        return replace(asset, parts=parts, joints=tuple(map(widen, asset.joints)))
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


HEIGHT = 2.64
TRIM = Finish((250, 248, 239), 0.35)
WALL = Finish((230, 227, 216), 0.84)


def _shell(width, depth, entry, windows, galley, run_width):
    parts = [_box("subfloor", (width / 2, -depth / 2, -0.03), (width, depth, 0.036), INK)]
    n = round(depth / 0.18)
    for i in range(n):
        # Stagger end joints as well as the long edges.
        a = 0
        for j in range(int(width / 1.85) + 2):
            b = min(width, (0.65 + (i * 7 % 11) * 0.115) + j * 1.85)
            if b - a > 0.003:
                parts.append(
                    _box(
                        f"board_{i}_{j}",
                        ((a + b) / 2, -(i + 0.5) * depth / n, -0.006),
                        (b - a - 0.001, depth / n - 0.001, 0.012),
                        "floor",
                    )
                )
            a = b
            if b == width:
                break

    def wall(side, span, holes):
        def section(name, low_edge, r, base, top):
            if r <= low_edge or top <= base:
                return
            mid = (low_edge + r) / 2
            z = (base + top) / 2
            parts.append(
                _box(
                    name,
                    (-0.05, -mid, z) if side else (mid, 0.05, z),
                    (0.10, r - low_edge, top - base) if side else (r - low_edge, 0.10, top - base),
                    WALL,
                )
            )

        cursor = 0
        for j, (a, b, low, high) in enumerate(sorted(holes)):
            prefix = f"wall_{int(side)}_{j}"
            section(prefix, cursor, a, 0, HEIGHT)
            section(prefix + "_sill", a, b, 0, low)
            section(prefix + "_lintel", a, b, high, HEIGHT)
            cursor = b
        section(f"wall_{int(side)}_end", cursor, span, 0, HEIGHT)

    back = [(entry - 0.54, entry + 0.54, 0, 2.14)]
    side = []
    for p in windows:
        c = -p.center[1] if p.yaw else p.center[0]
        (side if p.yaw else back).append(
            (c - 0.52, c + 0.52, p.center[2] + 0.02, p.center[2] + 0.89)
        )
    wall(False, width, back)
    wall(True, depth, side)
    parts.extend(
        [
            _box("left_casing", (entry - 0.55, -0.014, 1.07), (0.075, 0.028, 2.14), TRIM),
            _box("right_casing", (entry + 0.55, -0.014, 1.07), (0.075, 0.028, 2.14), TRIM),
            _box("casing_head", (entry, -0.014, 2.18), (1.175, 0.028, 0.08), TRIM),
            _box("threshold", (entry, 0.055, -0.006), (1.08, 0.11, 0.012), "floor"),
            _box("crown", (width / 2, -0.035, HEIGHT - 0.06), (width, 0.07, 0.12), TRIM),
            _box(
                "return_crown",
                (0.035, -(depth + 0.07) / 2, HEIGHT - 0.06),
                (0.07, depth - 0.07, 0.12),
                TRIM,
            ),
            _box("return_end", (-0.05, -depth, HEIGHT / 2), (0.1, 0.025, HEIGHT), TRIM),
            _box("right_return", (width + 0.05, -0.45, HEIGHT / 2), (0.1, 0.9, HEIGHT), WALL),
            _box("switch_plate", (entry - 0.63, -0.006, 1.18), (0.07, 0.012, 0.115), TRIM),
            _box("rocker", (entry - 0.63, -0.015, 1.18), (0.035, 0.006, 0.055), IVORY),
        ]
    )
    if galley:
        parts.append(
            _box("half_wall", (run_width / 2, -depth - 0.05, 0.51), (run_width, 0.10, 1.02), WALL)
        )
    # Butt joints on the structural faces avoid pinholes at room corners.
    return Asset(
        "kitchen_shell",
        [
            replace(p, bevel=0)
            if p.name.startswith("wall_")
            or p.name in {"subfloor", "half_wall", "right_return", "threshold"}
            else p
            for p in parts
        ],
    )


def _enclosure(width, depth, entry, galley, run_width):
    """Complete the two viewing sides and continue the entry into a small hall.

    Keep this assembly separate so a human can orbit a cutaway while robot
    cameras and physics still use the full room. Local +Y leads into the hall.
    """
    parts = []

    def panel(name, center, size, finish=WALL):
        parts.append(Part(name, center, size, finish))

    # Close the expansion joint between the top of the subfloor and
    # the walls. The floorboards stop just short of the room perimeter.
    for side, x in enumerate((-0.05, width + 0.05)):
        panel(f"edge_x_{side}", (x, -depth / 2, -0.006), (0.10, depth, 0.012))
    panel("edge_south", (width / 2, -depth - 0.05, -0.006), (width, 0.10, 0.012))
    for side, (a, b) in enumerate(((0, entry - 0.54), (entry + 0.54, width))):
        panel(f"edge_north_{side}", ((a + b) / 2, 0.05, -0.006), (b - a, 0.10, 0.012))

    # Match the short right return and the half-height galley partition.
    panel("east", (width + 0.05, -(depth + 0.9) / 2, HEIGHT / 2), (0.10, depth - 0.9, HEIGHT))
    start = run_width if galley else 0
    if galley:
        panel(
            "above_run",
            (start / 2, -depth - 0.05, (HEIGHT + 1.02) / 2),
            (start, 0.10, HEIGHT - 1.02),
        )
    panel("south", ((width + start) / 2, -depth - 0.05, HEIGHT / 2), (width - start, 0.10, HEIGHT))
    # A fixed, divided-light sash above the return. The glass is opaque sky
    # glazing, like the sink window, so depth and RGB terminate on one surface.
    x = entry if galley else run_width / 2
    half = 0.50 if galley else 0.87
    y = -depth
    panel(
        "south_glazing",
        (x, y + 0.008, 1.74),
        (2 * half, 0.016, 1.04),
        Finish((177, 211, 225), 0.16, 0.15),
    )
    for i, offset in enumerate((-half - 0.02, -half / 3, half / 3, half + 0.02)):
        panel(f"sash_{i}", (x + offset, y + 0.031, 1.74), (0.044, 0.030, 1.04), TRIM)
    for i, z in enumerate((1.19, 2.29)):
        panel(f"window_trim_{i}", (x, y + 0.023, z), (2 * half + 0.12, 0.046, 0.06), TRIM)
    panel("window_rail", (x, y + 0.060, 1.77), (2 * half + 0.08, 0.028, 0.036), TRIM)
    panel("window_sill", (x, y + 0.052, 1.145), (2 * half + 0.18, 0.104, 0.03), TRIM)
    panel(
        "east_crown",
        (width - 0.021, -(depth + 0.07) / 2, HEIGHT - 0.055),
        (0.042, depth - 0.07, 0.11),
        TRIM,
    )
    panel(
        "south_crown",
        ((width + 0.028) / 2, y + 0.025, HEIGHT - 0.055),
        (width - 0.112, 0.050, 0.11),
        TRIM,
    )
    if not galley:
        panel("south_base", (width / 2, y + 0.009, 0.054), (width, 0.018, 0.108), TRIM)
    # The existing threshold ends at y=0.11. Leave a clear 1.08 m passage.
    for side in (-1, 1):
        panel(f"jamb_floor_{side + 1}", (entry + side * 0.595, 0.105, -0.006), (0.11, 0.01, 0.012))
    panel("hall_floor", (entry, 0.86, -0.012), (1.30, 1.50, 0.024), _SLOTS["floor"])
    panel("hall_ceiling", (entry, 0.855, HEIGHT + 0.045), (1.30, 1.51, 0.09), TRIM)
    panel("hall_end", (entry, 1.66, HEIGHT / 2), (1.50, 0.10, HEIGHT))
    for i, side in enumerate((-1, 1)):
        panel(f"hall_wall_{i}", (entry + side * 0.70, 0.855, HEIGHT / 2), (0.10, 1.51, HEIGHT))
        panel(f"hall_skirt_{i}", (entry + side * 0.64, 0.86, 0.055), (0.02, 1.50, 0.11), TRIM)
    panel("hall_skirt", (entry, 1.60, 0.055), (1.26, 0.02, 0.11), TRIM)
    panel("hall_frame", (entry, 1.591, 1.48), (0.72, 0.038, 0.88), INK)
    panel("hall_mat", (entry, 1.568, 1.48), (0.68, 0.008, 0.84), TRIM)
    for i, rgb in enumerate(((65, 113, 114), (207, 153, 96), (143, 175, 186))):
        panel(f"hall_print_{i}", (entry, 1.562, 1.26 + 0.22 * i), (0.52, 0.004, 0.22), Finish(rgb))
    return Asset("kitchen_enclosure", parts)


def kitchen_light(places):
    """Warm overhead key, cool window fill and bounced light for enclosed kitchens."""
    import robographics as rg

    ceiling = next((p for p in places if p.name == "ceiling"), None)
    if ceiling is None:
        return None
    slab = next(p for p in ceiling.asset.parts if p.name == "plaster")
    x, y, z = (ceiling.root @ [*slab.center, 1])[:3]
    radius = max(slab.half[:2]) + 0.20
    # Start the directional shadow volume just below the recessed lights.
    # This keeps the roof visible to the cameras without shading the whole room.
    return rg.Light(
        direction=(0, 0, 1),
        target=(x, y, z - slab.half[2] - 0.035 - 2 * radius),
        radius=radius,
        intensity=2.65,
        color=(1.0, 0.94, 0.85),
        sky=(0.64, 0.72, 0.82),
        ground=(0.25, 0.21, 0.17),
        fill=(0.16, 0.17, 0.19),
        softness=2.0,
    )


def _ceiling(width, depth, lamps):
    parts = [_box("plaster", (width / 2, -depth / 2, HEIGHT + 0.045), (width, depth, 0.09), TRIM)]
    for i in range(round(width / 1.5)):
        for j in range(2):
            x = (i + 0.5) * width / round(width / 1.5)
            y = -depth * (0.23 + j * 0.51)
            if any((x - a) ** 2 + (y - b) ** 2 < 0.18**2 for a, b, _ in lamps):
                continue
            parts.append(Part(f"downlight_{i}_{j}", (x, y, HEIGHT - 0.006), (0.074, 0.012), IVORY))
    parts[0] = replace(parts[0], bevel=0)
    return Asset("ceiling", parts)


def _pendant():
    return Asset(
        "pendant",
        [
            Part("ceiling_plate", (0, 0, HEIGHT - 0.014), (0.06, 0.028), INK),
            Part("cable", (0, 0, 2.31), (0.004, 2 * (HEIGHT - 0.028 - 2.31)), INK),
            Part("socket", (0, 0, 1.974), (0.033, 0.068), _SLOTS["hardware"]),
            Part.revolved(
                "shade",
                [
                    (0.03, 1.94),
                    (0.025, 1.94),
                    (0.14, 1.775),
                    (0.148, 1.775),
                    (0.148, 1.785),
                    (0.03, 1.94),
                ],
                INK,
            ),
            Part("bulb", (0, 0, 1.81), (0.051,), IVORY),
        ],
    )


def _furnish(add, annex, start, width, depth):
    x = start + width / 2
    if annex in ("dining", "nook"):
        y = -depth / 2
        add(_window(), x, 0, 1.02)
        add(_pendant(), x, y)
        if annex == "dining":
            add("dining_table", x, y)
            seats = (-0.44, 0.44)
            top = 0.766
        else:
            from .catalog import table

            add(table(width=1.10, depth=0.76), x, y)
            seats = (0,)
            top = 0.76
        for dx in seats:
            for sign in (-1, 1):
                add("spindle_chair", x + dx, y + sign * 0.76, 0, 0 if sign == 1 else 2)
                add("plate", x + dx, y + sign * 0.22, top)
                # Mirror the place setting so each diner has the fork on the left.
                add("tea_cup", x + dx - sign * 0.242, y + sign * 0.18, top)
                add(
                    "dinner_fork",
                    x + dx + sign * 0.146,
                    y + sign * 0.212,
                    top,
                    0 if sign < 0 else 2,
                )
                add(
                    "butter_spreader",
                    x + dx - sign * 0.146,
                    y + sign * 0.212,
                    top,
                    0 if sign < 0 else 2,
                )
        add("herb_pot", x, y, top)
        add("maple_syrup", x - 0.30, y, top)
        add("jam_jar", x + 0.30, y, top)
        return
    # A recessed open larder, or a floor-to-ceiling cabinet with display shelves.
    span = width - 0.20
    parts = [_box("back", (0, -0.012, 1.095), (span, 0.024, 2.19), "uppers")]
    for i, sign in enumerate((-1, 1)):
        parts.append(
            _box(
                f"end_{i}",
                (sign * (span / 2 - 0.012), -0.225, 1.095),
                (0.024, 0.402, 2.19),
                "fronts",
            )
        )
    if annex == "pantry":
        parts.append(_box("partition", (span / 2 + 0.04, -0.79, 1.23), (0.08, 1.58, 2.46), WALL))
    for i, level in enumerate((0.11, 0.51, 0.91, 1.31, 1.71, 2.19)):
        parts.append(
            _box(f"shelf_{i}", (0, -0.225, level - 0.015), (span - 0.048, 0.402, 0.03), "uppers")
        )
        if i < 5:
            contents = (
                ("pbr_enameled_dutch_oven",),
                ("bowl", "plate"),
                ("sugar_jar", "tea_tin", "cocoa_tin"),
                ("jam_jar", "can", "spice_jar"),
                ("herb_pot", "tea_cup"),
            )[i]
            for j, key in enumerate(contents):
                add(key, x + (j - (len(contents) - 1) / 2) * 0.26, -0.25, level)
    add(Asset("larder", parts), x, 0)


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
            Part(
                "screw",
                (0, -0.021, 1.108),
                (0.003, 0.002, 0.003),
                STEEL,
                collision=False,
                round_axis="y",
            ),
            *(
                _box(f"ground_{i}", (0, -0.021, z), (0.006, 0.002, 0.006), INK, decor=True)
                for i, z in enumerate((1.074, 1.119))
            ),
            *(
                _box(f"slot_{i}_{j}", (x, -0.021, z), (0.004, 0.002, 0.013), INK, decor=True)
                for i, x in enumerate((-0.008, 0.008))
                for j, z in enumerate((1.09, 1.135))
            ),
        ],
    )


# Two rows of provisions above the daily dishes. The shelf heights are
# measured from the upper case base (the wall installation omits the toe kick).
_UPPER_STOCK = {
    "coffee": (
        ("tea_cup", "espresso_cup"),
        ("coffee_beaker", "juice_cup", "latte_cup"),
        ("biscuits", "nut_butter"),
    ),
    "prep": (
        ("ramekin", "sauce_dish"),
        ("spice_jar", "cinnamon_jar", "tomato_paste"),
        ("baking_mix", "cornstarch"),
    ),
    "drawers": (
        ("water_goblet", "cold_brew_glass"),
        ("spice_jar", "hot_sauce", "cinnamon_jar"),
        ("crackers", "soup_tin"),
    ),
    "store": (
        ("saucer", "tea_cup"),
        ("juice_cup", "espresso_cup", "coffee_beaker"),
        ("sugar_box", "cocoa_tin"),
    ),
}


def _stock_upper(put, kind):
    for items, z in zip(_UPPER_STOCK[kind], (0.096, 0.341, 0.577), strict=True):
        for i, item in enumerate(items):
            put(
                item,
                (i - (len(items) - 1) / 2) * (0.19 if len(items) == 2 else 0.123),
                -0.241,
                UPPER - 0.076 + z,
            )


def _counter_tools(put, device):
    # The appliance sits at the rear with its controls facing the aisle.
    if device == "espresso_machine":
        put("espresso_tamper", -0.12, -0.506, TOP)
        put("espresso_cup", 0.018, -0.517, TOP)
    elif device == "stand_mixer":
        put("pbr_measuring_spoons", -0.104, -0.469, TOP)
        put("cocoa_tin", 0.081, -0.483, TOP)
    elif device == "rice_cooker":
        put("rice_bowl", -0.078, -0.487, TOP)
        put("sauce_dish", 0.109, -0.48, TOP)
    elif device == "electric_kettle":
        put("tea_sachet", -0.118, -0.467, TOP)
        put("stoneware_diner_mug", 0.041, -0.49, TOP)
    elif device == "waffle_iron":
        put("maple_syrup", -0.118, -0.468, TOP)
        put("butter_waffle", 0.054, -0.466, TOP)
    else:
        put("toast_tongs", -0.065, -0.467, TOP, 1)
        put("nut_butter", 0.127, -0.469, TOP)


@lru_cache(maxsize=_LAYOUTS)
def _layout(template, index):
    # Runs start on the back line of the cases. Rotation keeps all placements
    # in the local frame of their supporting surface, including stored objects.
    places = []
    counts = {}

    def add(asset, x, y, z=0, turn=0):
        if isinstance(asset, str):
            asset = article(asset)
        k = asset.name
        counts[k] = counts.get(k, 0) + 1
        label = k if counts[k] == 1 else f"{k}_{counts[k]}"
        places.append(Place(label, asset, (x, y, z), turn * pi / 2))

    spec = PLANS[template]
    equipment = (0, 1, 2, 1, 2)[index]
    w = (18, 21, 24, 24, 27)[index] * INCH
    aisle = (60, 69, 78, 81, 84)[index] * INCH
    fridge = ("refrigerator_top_freezer", "refrigerator_panel_ready", "refrigerator_french_door")[
        equipment
    ]
    sizes = {
        "fridge": (0.75, 0.75, 0.96)[equipment],
        "coffee": 24 * INCH,
        "range": 30 * INCH,
        "washer": 0.60,
        "sink": 30 * INCH,
        "prep": (24, 27, 30, 30, 30)[index] * INCH,
        "drawers": w,
        "store": w,
        "serve": 24 * INCH,
    }
    gap = 0.019

    def length(keys):
        return sum(sizes[k] for k in keys) + gap * (len(keys) - 1)

    def stations(schedule):
        return [STATIONS[key] for key in schedule]

    back = stations(spec.back)
    wing = stations(spec.left)
    right_run = stations(spec.right)
    opposite = stations(spec.opposite)
    island = stations(spec.island)
    start = CORNER if wing else 0
    width = start + length(back) + (CORNER if right_run else 0)
    if opposite:
        width = max(width, length(opposite))
    depth = DEPTH + aisle + (DEPTH if opposite else 2.14 if island else 1.25)
    if wing:
        depth = max(depth, CORNER + max(length(wing), length(right_run)) + 1.35)
    if spec.peninsula:
        depth = CORNER + length(wing) + 2.20
    entry = width + 0.68
    extra = {"dining": 2.6, "nook": 2.0, "shelves": 1.25, "pantry": 1.85, "": 0}[spec.annex]
    extent = width + 1.36 + extra
    # The shell is installed after the runs so window openings follow sinks.
    add(_splash(width), 0, 0)
    if wing:
        add(_splash(CORNER + length(wing) - 0.01), 0, -CORNER - length(wing), 0, 1)

    def run(keys, x, y, turn=0, *, wall=True, seating=False):
        dx, dy = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn]
        # A pair starts at the first actual door, not the first station.
        # Windows, appliances and drawer banks interrupt the run differently
        # at each height. Pair leaves from left to right as seen from the aisle.
        uppers = [
            wall
            and kind in ("coffee", "prep", "drawers", "store")
            and "sink" not in keys[max(0, i - 1) : i + 2]
            for i, kind in enumerate(keys)
        ]
        lowers = [kind in ("coffee", "prep", "serve", "store") for kind in keys]

        def handing(mask):
            result = {}
            for n, door in enumerate(mask):
                if not door or n in result:
                    continue
                if n + 1 < len(mask) and mask[n + 1]:
                    result[n], result[n + 1] = "left", "right"
                else:
                    # Single pulls face the usable counter, away from a tall end.
                    result[n] = "left" if n == 0 or keys[n - 1] == "fridge" else "right"
            return result

        upper_hinges, lower_hinges = handing(uppers), handing(lowers)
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
                bottom = "base" if equipment == 0 else "floor_partition"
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
                        # Keep the front row reachable. Put reserve bottles and
                        # produce behind it, clear of the door racks.
                        ("pbr_cucumber", bottom, -112, 114),
                        ("pbr_bell_pepper", bottom, 106, 90),
                        ("avocado", bottom, 224, 115),
                        ("pbr_carrot", 0, -165, 100),
                        ("red_onion", 0, 38, 90),
                        ("pickle_jar", 0, 205, 90),
                        ("apple_juice", 1, -212, 90),
                        ("chocolate_milk", 1, -87, 115),
                        ("iced_coffee", 1, 80, 100),
                        ("ketchup", 2, -204, 118),
                        ("soy_sauce", 2, -86, 92),
                        ("hot_sauce", 2, 5, 94),
                        ("butter_stick", 2, 142, 92),
                        *(
                            (
                                ("pbr_broccoli", 3, -145, -80),
                                ("salad_tomato", 3, 42, -106),
                                ("lime", 3, 154, -90),
                            )
                            if equipment == 0
                            else ()
                        ),
                    ),
                ):
                    unit = key
                    if key.startswith("refrigerator_"):
                        # Put the pull on the landing-counter side and swing
                        # the leaf toward the outer end of this run.
                        fridge_asset = refrigerators.build(key, right_hinge=i == len(keys) - 1)
                        parts = []
                        for part in fridge_asset.parts:
                            if "_rack_" in part.name:
                                part = replace(part, collision=True, mass=0.092)
                            if key == "refrigerator_panel_ready":
                                if part.finish.rgb == refrigerators.OAK.rgb:
                                    part = replace(part, finish=_SLOTS["fronts"])
                                elif part.finish == refrigerators.BRASS:
                                    part = replace(part, finish=_SLOTS["hardware"])
                            parts.append(part)
                        unit = replace(fridge_asset, parts=parts)
                    put(unit, u / 1000, v / 1000 - (0.36, 0.334, 0.362)[equipment], z / 1000)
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
                hinge = lower_hinges.get(i, "left")
                case = _case(span, kind, hinge)
                put(case)
                if kind != "drawers":
                    shelf = next(b for b in case.parts if b.name == "shelf_0")
                    level = shelf.center[2] + shelf.half[2]
                    if kind == "coffee":
                        put("coffee_tin", -0.172, -0.172, level)
                        put("tea_box", 0.003, -0.16, level)
                        put("honey_jar", 0.167, -0.157, level)
                        put("tea_tin", -0.12, -0.41, level)
                        put("sugar_jar", 0.10, -0.41, level)
                        put("pbr_enameled_dutch_oven", z=0.096)
                    elif kind == "prep":
                        # The wok is longer than the cabinet's clear width.
                        # Centre the diagonal footprint, including the helper.
                        put("pbr_steel_wok", 0.037, -DEPTH / 2 + 0.043, 0.096, yaw=0.5)
                        put("pasta_box", -0.175, -0.129, level)
                        put("pasta_sauce", -0.042, -0.146, level)
                        put("corn_tin", 0.084, -0.148, level)
                        put("beans_tin", 0.20, -0.146, level)
                        put("plate", -0.126, -0.37, level)
                        put("bowl", 0.118, -0.37, level)
                    else:
                        put("pbr_cast_iron_skillet", z=0.096, yaw=1)
                        put("soup_bowl", -0.09, -0.38, level)
                        put("ramekin", 0.094, -0.38, level)
                        put("rice_box", -0.082, -0.128, level)
                        put("tuna_tin", 0.096, -0.128, level)
            if kind == "range":
                put(_hood(), v=-0.013, z=TOP + 0.78)
                bottom = TOP + 0.78 + 0.68
                put(
                    Asset(
                        "hood_duct",
                        [
                            _box(
                                "duct",
                                (0, 0, (HEIGHT + bottom) / 2),
                                (0.29, 0.23, HEIGHT - bottom),
                                "appliances",
                            )
                        ],
                    ),
                    v=-0.19,
                )
                offset = 0.145 * sizes["range"] / 0.60
                pan = "pbr_cast_iron_skillet" if equipment == 0 else "pbr_frying_pan"
                put(pan, PANS[pan].offset / 1000 - offset, -DEPTH + 0.157, TOP + 0.0004)
                put("pbr_hemlagad_saucepan", offset - 0.10575, -DEPTH + 0.443, TOP + 0.0004, 2)
            if wall and kind == "sink":
                put(_window(), v=0, z=1.41)
            if uppers[i]:
                put(
                    _case(span, "upper", upper_hinges[i]),
                    v=-0.012 - 7.5 * INCH,
                    z=UPPER - 0.076,
                )
                # A top valance and a task light under the lower shelf.
                put(
                    Asset(
                        "cabinet_trim",
                        [
                            _box(
                                "crown",
                                (0, -0.204, UPPER + 0.777),
                                (span, 0.408, 0.03),
                                "uppers",
                            ),
                            _box(
                                "light_strip",
                                (0, -0.30, UPPER - 0.005),
                                (span - 0.09, 0.038, 0.01),
                                IVORY,
                            ),
                            *(
                                _box(
                                    f"diffuser_{i + 2}",
                                    (i * (span - 0.12) / 4, -0.30, UPPER - 0.011),
                                    (0.042, 0.024, 0.002),
                                    Finish((255, 240, 199)),
                                    decor=True,
                                )
                                for i in range(-2, 3)
                            ),
                        ],
                    ),
                    v=0,
                )
                _stock_upper(put, kind)
            if wall and kind in ("coffee", "prep", "drawers", "store"):
                put(_outlet(), u=span * 0.31, v=0)
            if kind == "coffee":
                put("coffee_grinder", -0.157, -0.135, TOP)
                put("espresso_beans", 0.04, -0.135, TOP)
                put("cortado_mug", 0.13, _COFFEE_MUG_Y, TOP, 2)
            elif kind == "prep":
                put("cutting_board", -0.057, -0.32, TOP)
                put("tomato", -0.12, -0.119, TOP)
                put("lemon", 0.018, -0.108, TOP)
                tool = ("pbr_swivel_peeler", "pbr_garlic_press", "pbr_balloon_whisk")[equipment]
                put(tool, 0.185, -0.35, TOP)
                put("garlic", -0.223, -0.119, TOP)
                put("shallot", 0.105, -0.109, TOP)
                put("lemon_zester", -0.062, -0.522, TOP, 1)
            elif kind == "washer":
                put("pbr_yamazaki_paper_towel_dispenser_steel_wood", -0.119, -0.121, TOP)
                put("dish_soap", 0.223, -0.137, TOP)
                put("sponge", 0.108, -0.123, TOP)
                put("pbr_stamling_dish_rack", 0, -0.309, TOP)
                put("kitchen_towel", -0.141, -0.49, TOP)
                put("dishcloth", 0.069, -0.497, TOP)
                put("cork_coaster", 0.221, -0.49, TOP)
            elif kind == "drawers":
                if seating:
                    put("bowl", v=-0.26, z=TOP)
                    put("apple", 0.145, -0.15, TOP)
                    put("dinner_fork", -0.148, -0.265, TOP)
                    put("cold_brew_glass", -0.135, -0.088, TOP)
                    put("napkin", 0, 0.18, TOP)
                elif not wall:
                    put("tea_cloth", v=-0.34, z=TOP)
                    put("toast_tongs", -0.15, -0.303, TOP)
                    put("vinegar", 0.114, -0.119, TOP)
                    put("intressant_mill", 0.114, -0.223, TOP)
                elif not counts.get(spec.appliance):
                    # Reserve the first wall drawer bank for the household appliance.
                    put(spec.appliance, -0.043, -0.243, TOP)
                    # Leave room for the espresso tank on the opposite side
                    # even when the household changes the installed appliance.
                    side = 0.187 if span < 0.50 else 0.168
                    put("olive_oil", side, -0.117, TOP)
                    put("salt_jar", side, -0.235, TOP)
                    _counter_tools(put, spec.appliance)
                    for j in (0, 1):
                        places[-2 + j] = replace(places[-2 + j], name=f"station_tool_{j}")
                else:
                    put("heat_trivet", -0.067, -0.334, TOP)
                    put("intressant_mill", -0.086, -0.099, TOP)
                    put("vinegar", 0.034, -0.103, TOP)
                    put("slotted_spatula", 0.137, -0.312, TOP)
            elif kind == "serve":
                put("pbr_moka_pot", -0.11, -0.213, TOP)
                put("espresso_cup", 0.08, -0.32, TOP)
                put("espresso_cup", 0.19, -0.32, TOP)
            elif kind == "store":
                put("herb_pot", -0.115, -0.142, TOP)
                put("box_grater", 0.084, -0.131, TOP)
                put("kitchen_timer", -0.112, -0.32, TOP)
                put("pbr_kitchen_shears", 0.06, -0.342, TOP)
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
            # Stools sit on the run’s local +Y side and face back toward its edge (−Y).
            for pos in (0.325, cursor - 0.325):
                add(
                    "counter_stool",
                    x + dx * pos - dy * 0.64,
                    y + dy * pos + dx * 0.64,
                    0,
                    turn,
                )

    run(back, start, 0)
    if wing:
        for right in range(1 + int(bool(right_run))):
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
        run(wing, 0, -CORNER - length(wing), 1)
        if right_run:
            run(right_run, width, -CORNER, 3, wall=False)
    if opposite:
        run(opposite, length(opposite), -depth, 2, wall=False)
    if island:
        keys = island
        end = width - 0.2 if wing else (width + length(keys)) / 2
        front = DEPTH + aisle
        if spec.peninsula:
            end = length(keys) + CORNER
            front = CORNER + length(wing) + 0.14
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
        for x in (end - 0.42, end - length(keys) + 0.42):
            add(_pendant(), x, -front - 0.58)
    if spec.annex:
        _furnish(add, spec.annex, width + 1.36, extra, depth)
    windows = [p for p in places if p.asset.name == "sink_window"]
    add(_shell(extent, depth, entry, windows, bool(opposite), width), 0, 0)
    places.insert(0, places.pop())
    add(_enclosure(extent, depth, entry, bool(opposite), width), 0, 0)
    add(_ceiling(extent, depth, [p.center for p in places if p.asset.name == "pendant"]), 0, 0)
    park = (width / 2, -depth + 0.6) if right_run else (entry, -DEPTH - aisle / 2)
    return tuple(places), aisle, park


@lru_cache(maxsize=1)
def _grasp_offset():
    from .robots import load_robot

    model = load_robot("mobile_panda")
    q = {**model.poses["grasp"], "torso": 0.188 + TOP - 0.90}
    return model.interaction_points(q)["left_contact"]


def mug_route(places):
    """Planar waypoints for the parked Panda, with the last approach facing +Y.

    Turn in place between axis-aligned segments. The final pose aligns the
    gripper with the mug using the Panda grasp pose and a 202.4 mm torso lift.
    """
    robot = next((p for p in places if p.name == "mobile_panda"), None)
    if robot is None:
        raise ValueError("The mug route requires robot='mobile_panda'")
    mug = next(p for p in places if p.name == "cortado_mug")
    if mug.asset.name != "cortado_mug":
        raise ValueError("The preset approach requires the original cortado_mug")
    # At yaw pi the robot's local X and Y are both negated.
    goal = mug.interaction_points()["left_side"] + _grasp_offset()
    x, y, _ = robot.center
    return ((x, y), (x, -1.48), (float(goal[0]), -1.48), (float(goal[0]), float(goal[1])))


@lru_cache(maxsize=_LAYOUTS)
def slots(template, index):
    """Keep the device and both tools together across substitutions."""
    base, _, _ = _layout(template, index)
    spec = PLANS[template]
    device = next(p for p in base if p.name == spec.appliance)
    station = {device.name: [], "station_tool_0": [], "station_tool_1": []}
    for key in dict.fromkeys([spec.appliance, *(plan.appliance for plan in PLANS.values())]):
        installed = replace(device, asset=article(key))
        if key == "espresso_machine":
            # A fully extended tank reaches 252 mm left of the machine.
            # Keep the whole tank on the drawer counter with a 4 mm margin.
            half = next(p.asset.bounds[1, 0] for p in base if p.asset.name == "drawers")
            dx = max(0, 0.043 + 0.252 + 0.004 - half)
            if dx:
                installed = replace(installed, center=(device.root @ [dx, 0, 0, 1])[:3])
        station[device.name].append(installed)
        tools = []

        def tool(item, u, v, z, yaw=0, tools=tools):
            point = (device.root @ [u + 0.043, v + 0.243, 0, 1])[:3]
            tools.append(
                Place(
                    f"station_tool_{len(tools)}",
                    article(item),
                    point,
                    (device.yaw + yaw * pi / 2) % (2 * pi),
                )
            )

        _counter_tools(tool, key)
        for item in tools:
            station[item.name].append(item)
    return tuple(
        Slot(tuple(station[s.choices[0].name])) if s.choices[0].name in station else s
        for s in inventory(base)
    )


def contents(template, index, household, density, swaps=None):
    level = DENSITIES.index(density)
    if not swaps:
        return tuple(s.pick(household) for s in slots(template, index) if s.minimum <= level)
    pending = dict(swaps)
    result = []
    for slot in slots(template, index):
        if slot.minimum > level:
            continue
        place = slot.pick(household)
        if place.name in pending:
            key = pending.pop(place.name)
            # Use the complete authored placement. A different utensil may need
            # to turn round, and a jar can sit slightly farther along the shelf.
            choice = next((p for p in slot.options(key) if p.asset.name == key), None)
            if not slot.swappable or choice is None:
                raise ValueError(f"{key!r} is not an independent choice for {place.name!r}")
            place = choice
        result.append(place)
    if pending:
        raise ValueError(f"Unknown or empty kitchen placement {next(iter(pending))!r}")
    return tuple(result)


def _stock_choice(place, placement):
    if place.name == "cortado_mug":
        place = _position_mug(place, placement)
    info = item_info(place.asset)
    if choices := slot_choices(place.asset):
        info["specimen_keys"] = [choice.key for choice in choices]
    return {**info, "origin_m": list(map(float, place.center)), "yaw_rad": float(place.yaw)}


def kitchen_options(seed=0, **options):
    """List compatible stock models and fresh specimens at each occupied placement.

    Choices describe full catalog models. Specimens are the varieties that fit
    the installed model. Each stock alternative lists its fitting specimen_keys
    when available. Each model has its own origin and yaw in the closed
    kitchen, including the adjustment for a longer handle or different grip.
    """
    recipe = kitchen_recipe(seed, **options)
    template, index = recipe["template"], SIZES.index(recipe["size"])
    positions = slots(template, index)
    stock = contents(template, index, recipe["household"], recipe["density"], recipe.get("swaps"))
    placed = _arrange(stock, recipe["stock"], recipe["placement"])
    loose = {s.choices[0].name: s for s in positions if s.swappable}
    # Tomatoes can sit on the board or directly on the counter. Check the
    # actual position after placement, even for a fixed type of food.
    fruit = {p.name: choices for p in placed if (choices := slot_choices(p.asset))}
    surfaces = supports(positions, (p for p in placed if p.name in fruit and p.name not in loose))
    result = {}
    for p in placed:
        slot = loose.get(p.name)
        if not slot and p.name not in fruit:
            continue
        result[p.name] = {
            "installed": p.asset.name,
            "object_type": object_type(p.asset.name),
            "specimen": recipe.get("produce", {}).get(p.name),
            "support": list(surfaces[p.name]),
            "carrier": list(slot.carrier) if slot and slot.carrier else None,
            "origin_m": list(map(float, p.center)),
            "yaw_rad": float(p.yaw),
            "choices": [_stock_choice(q, recipe["placement"]) for q in slot.options(p.asset.name)]
            if slot
            else [],
            "specimens": [s.metadata() for s in fruit.get(p.name, ())],
        }
    return result


def specimen_slots(recipe, key):
    """Return eligible placements for one specimen, in order of least change.

    Each result names the actual support, required catalog model and any
    moving carrier. A model change is only possible at an independent slot.
    """
    spec = specimen_info(key)
    matches = []
    for name, item in kitchen_options(**recipe).items():
        model = item["installed"]
        if not any(row["key"] == key for row in item["specimens"]):
            # Prefer a generic ingredient. A named cultivar may be narrower.
            choices = {
                row["model"] for row in item["choices"] if key in row.get("specimen_keys", ())
            }
            model = next((alias for alias in spec.aliases if alias in choices), None)
            if model is None:
                continue
        matches.append(
            {
                "slot": name,
                "model": model,
                "installed": item["installed"],
                "specimen": item["specimen"],
                "support": item["support"],
                "carrier": item["carrier"],
            }
        )
    return tuple(
        sorted(matches, key=lambda m: (m["specimen"] != key, m["installed"] != m["model"]))
    )


def swap_specimen(recipe, key, *, slot=None):
    """Return a resolved kitchen recipe with a single whole ingredient replaced.

    With no slot, keep a match that is already present, then prefer an existing
    ingredient over changing the stock model. Ties follow the kitchen inventory.
    """
    original = kitchen_recipe(**recipe)
    choices = specimen_slots(original, key)
    match = next((s for s in choices if slot is None or s["slot"] == slot), None)
    if match is None:
        where = "in this kitchen" if slot is None else f"at {slot!r}"
        raise ValueError(f"{key!r} does not fit {where}")
    name = match["slot"]
    if match["model"] != match["installed"]:
        original.setdefault("swaps", {})[name] = match["model"]
    original.setdefault("produce", {})[name] = key
    return kitchen_recipe(**original)


def _variant_choices(item, fits):
    """Use the installed object and the slot's qualified order, never its name."""
    if choices := item["specimens"]:
        key = "key"
    else:
        kind = item["object_type"]
        choices = [row for row in item["choices"] if kind and row["object_type"] == kind]
        if len(choices) < 2:
            return ()
        key = "model"
    return tuple(
        row[key]
        for row in choices
        if fits(
            row["size_mm"],
            row.get("grip_width_mm"),
            row["mass_g"],
            row["interactions"],
            row[key],
            specimen=key == "key",
        )
    )


def kitchen_variants(
    recipe,
    *,
    max_size_mm=None,
    grasp_mm=None,
    max_mass_g=None,
    interaction=None,
    clear_pad_path=False,
):
    """List compatible keys per placement for the current kitchen, including pins.

    Whole foods use specimen keys. Other objects use catalog IDs for the
    installed type, where a same-type substitution exists. Apply optional
    local size, grip, pad path, mass and action limits *after* checking the fit in
    the room. Omit placements with no match. A single key can remain.
    """
    fits = fit_test(max_size_mm, grasp_mm, max_mass_g, interaction, clear_pad_path)
    return {
        name: keys
        for name, item in kitchen_options(**recipe).items()
        if (keys := _variant_choices(item, fits))
    }


def sample_variants(
    recipe,
    *,
    seed,
    slots=None,
    max_size_mm=None,
    grasp_mm=None,
    max_mass_g=None,
    interaction=None,
    clear_pad_path=False,
):
    """Vary objects without changing their meaning or the layout seed.

    By default leave pinned and unmatched placements alone. Name placements
    to resample even if pinned, raising if any requested placement has no
    match. The limits apply to the choices, not to the entire room. They
    screen dimensions, grips, isolated pad paths, mass and action tags without certifying motion.
    """
    if type(seed) is not int or seed < 0:
        raise ValueError("Expected a non-negative variant seed")
    fits = fit_test(max_size_mm, grasp_mm, max_mass_g, interaction, clear_pad_path)
    result = kitchen_recipe(**recipe)
    items = kitchen_options(**result)
    if slots is None:
        locked = set(result.get("produce", ())) | set(result.get("swaps", ()))
        names = [k for k in items if k not in locked]
    else:
        names = [slots] if isinstance(slots, str) else list(slots)
    for name in names:
        if name not in items:
            raise ValueError(f"Unknown or empty placement {name!r}")
        item = items[name]
        choices = _variant_choices(item, fits)
        if choices:
            field = "produce" if item["specimens"] else "swaps"
            result.setdefault(field, {})[name] = _pick(choices, seed, name)
        elif slots is not None:
            raise ValueError(f"No compatible variant fits {name!r}")
    return kitchen_recipe(**result)


def sample_scans(recipe, *, count=4):
    """Add up to count different photographed products without disturbing pins.

    Resolve choices into normal swaps so the saved kitchen needs no sampler
    state. Prefer the dining table. The paired Studio implementation uses
    identical unsigned arithmetic and placement names.
    """
    if type(count) is not int or count < 0:
        raise ValueError("Expected a non-negative scan count")
    result = kitchen_recipe(**recipe)
    if not count:
        return result
    pins = dict(result.get("swaps", {}))
    used = set(pins.values())

    def order(name):
        value = result["seed"]
        for char in name:
            value = (31 * value + ord(char)) & 0xFFFFFFFF
        return (value * 2654435761) & 0xFFFFFFFF

    candidates = []
    for slot, item in kitchen_options(**result).items():
        if slot in pins or slot in result.get("produce", {}):
            continue
        for option in item["choices"]:
            if "scan" in option:
                model = option["model"]
                candidates.append(
                    ("table" not in item["support"][0], order(slot + "/" + model), slot, model)
                )
    for _, _, slot, model in sorted(candidates):
        if model in used or slot in pins:
            continue
        pins[slot] = model
        used.add(model)
        count -= 1
        if not count:
            break
    return kitchen_recipe(**{**result, "swaps": pins})
