"""Structural presets. Width, depth and height in millimetres."""

from dataclasses import dataclass

from . import catalog, elements, workspace
from .assembly import assemble
from .finishes import INK, IVORY, OAK, RAIL, STEEL, TEAL
from .model import Asset, Finish, Part
from .presets import BLUE, CLAY, GOLD, LEAF, MINT, PLUM
from .scene import Place


@dataclass(frozen=True)
class Fixture:
    family: str
    motion: str
    size: tuple
    finish: Finish
    count: int


FIXTURES: dict[str, Fixture] = {}


def _group(family, motion, *rows):
    for key, w, d, h, finish, count in rows:
        if key in FIXTURES:
            raise ValueError(f"Duplicate fixture ID: {key}")
        FIXTURES[key] = Fixture(family, motion, (w, d, h), finish, count)


# Separate compartments with open tops.
_group(
    "sorting",
    "fixed",
    ("coin_tray", 252, 138, 48, INK, 3),
    ("mail_bin", 334, 274, 151, BLUE, 1),
    ("produce_bin", 560, 398, 207, LEAF, 2),
    ("cutlery_tray", 432, 361, 62, IVORY, 5),
    ("packing_bin", 646, 413, 298, GOLD, 1),
    ("brush_divider", 368, 165, 138, MINT, 4),
    ("parts_sorter", 823, 295, 92, CLAY, 8),
    ("spice_divider", 514, 162, 73, OAK, 6),
    ("bottle_carrier", 563, 231, 158, TEAL, 5),
    ("desk_bin", 271, 217, 102, PLUM, 2),
)

# Deck boards. These are stationary cargo supports.
_group(
    "pallets",
    "fixed",
    ("display_pallet", 600, 400, 116, OAK, 4),
    ("half_pallet", 800, 600, 128, RAIL, 5),
    ("export_pallet", 1140, 1140, 146, RAIL, 8),
    ("warehouse_pallet", 1200, 800, 144, OAK, 5),
    ("shipping_pallet", 1219, 1016, 151, RAIL, 7),
    ("bulk_pallet", 1400, 1200, 166, OAK, 9),
    ("drum_pallet", 1220, 1220, 173, BLUE, 8),
    ("machine_skid", 1650, 970, 189, INK, 6),
    ("carton_pallet", 1040, 760, 138, OAK, 6),
    ("platform_pallet", 1000, 1000, 156, TEAL, 7),
)

_group(
    "racks",
    "fixed",
    ("shoe_rack", 750, 325, 544, OAK, 3),
    ("spice_rack", 475, 242, 489, TEAL, 3),
    ("supply_rack", 920, 399, 1260, STEEL, 5),
    ("utility_rack", 1170, 530, 1715, INK, 5),
    ("towel_rack", 572, 354, 1020, IVORY, 4),
    ("retail_rack", 1330, 528, 1620, BLUE, 6),
    ("pantry_rack", 815, 421, 1920, LEAF, 7),
    ("server_shelf", 650, 745, 1230, INK, 6),
    ("stock_rack", 1780, 698, 2360, STEEL, 8),
    ("plant_stand", 915, 364, 660, MINT, 2),
)

# Columns of open cubbies. Rows follow available height.
_group(
    "cubbies",
    "fixed",
    ("entry_cubby", 816, 385, 472, OAK, 3),
    ("shoe_cubby", 987, 382, 738, INK, 4),
    ("reading_shelf", 865, 354, 1152, IVORY, 3),
    ("record_shelf", 750, 397, 831, RAIL, 2),
    ("mail_slots", 941, 364, 1090, TEAL, 4),
    ("linen_shelf", 1065, 469, 1590, MINT, 2),
    ("box_shelf", 1420, 430, 1490, RAIL, 4),
    ("toy_cubby", 1200, 363, 823, BLUE, 3),
    ("library_shelf", 1530, 355, 2034, OAK, 5),
    ("display_grid", 1900, 380, 1820, INK, 6),
)

# Number of lower decks.
_group(
    "tables",
    "fixed",
    ("coffee_table", 1090, 542, 428, OAK, 1),
    ("bedside_table", 497, 399, 563, IVORY, 1),
    ("dining_table", 1680, 893, 766, RAIL, 0),
    ("breakfast_table", 906, 755, 737, OAK, 0),
    ("island_table", 1560, 847, 902, STEEL, 2),
    ("entry_table", 1170, 396, 814, TEAL, 1),
    ("work_table", 1890, 828, 923, RAIL, 1),
    ("end_table", 568, 556, 582, INK, 0),
    ("project_table", 1420, 705, 694, BLUE, 0),
    ("prep_table", 1240, 677, 911, IVORY, 2),
)

_group(
    "drawer_banks",
    "articulated",
    ("bedside_drawers", 435, 387, 521, OAK, 2),
    ("dresser", 1032, 482, 907, IVORY, 4),
    ("filing_unit", 482, 628, 720, STEEL, 3),
    ("tool_drawers", 781, 503, 976, BLUE, 6),
    ("parts_drawers", 575, 465, 1194, INK, 8),
    ("map_drawers", 1192, 854, 890, RAIL, 5),
    ("cash_drawer", 415, 422, 407, INK, 1),
    ("desk_pedestal", 390, 551, 623, TEAL, 3),
    ("linen_drawers", 878, 519, 1262, MINT, 5),
    ("pantry_drawers", 531, 540, 1443, LEAF, 7),
)

# Positive shelf counts have a left hinge, negative counts have a right hinge.
_group(
    "cupboards",
    "articulated",
    ("tea_cabinet", 414, 347, 724, OAK, 2),
    ("spice_cabinet", 461, 322, 665, TEAL, -3),
    ("bath_cabinet", 566, 377, 904, IVORY, -2),
    ("shoe_cabinet", 654, 400, 1160, INK, 4),
    ("hall_cabinet", 552, 533, 1850, RAIL, 1),
    ("supply_cabinet", 619, 498, 1575, STEEL, -4),
    ("glassware_cabinet", 681, 419, 1705, TEAL, 5),
    ("linen_cabinet", 596, 542, 2074, MINT, -6),
    ("tall_pantry", 484, 585, 2217, LEAF, 7),
    ("plate_cabinet", 691, 456, 963, CLAY, -3),
)

# Number of independently hinged doors per column.
_group(
    "lockers",
    "articulated",
    ("single_locker", 405, 500, 1820, BLUE, 1),
    ("split_locker", 426, 480, 1780, STEEL, 2),
    ("parcel_locker", 482, 575, 2090, TEAL, 4),
    ("shoe_locker", 391, 460, 1510, INK, 5),
    ("mail_locker", 356, 410, 1400, IVORY, 6),
    ("staff_locker", 475, 511, 1930, LEAF, 2),
    ("gym_locker", 379, 465, 1620, CLAY, 3),
    ("service_locker", 534, 572, 2210, INK, 5),
    ("equipment_locker", 664, 672, 1880, BLUE, 3),
    ("return_locker", 576, 600, 2030, GOLD, 4),
)

# Number of divided bins on a raised rear shelf.
_group(
    "workbenches",
    "articulated",
    ("electronics_bench", 1420, 785, 904, INK, 4),
    ("repair_bench", 1670, 805, 919, RAIL, 6),
    ("sorting_bench", 1820, 837, 853, BLUE, 8),
    ("inspection_bench", 1270, 742, 970, IVORY, 3),
    ("craft_bench", 1170, 728, 763, OAK, 5),
    ("packing_bench", 2010, 907, 936, RAIL, 2),
    ("studio_bench", 1510, 786, 767, TEAL, 4),
    ("print_bench", 1310, 824, 821, STEEL, 3),
    ("assembly_bench", 1970, 866, 985, INK, 7),
    ("dispatch_bench", 1544, 791, 947, GOLD, 5),
)

# Number of drawers in the pedestal.
_group(
    "desks",
    "articulated",
    ("writing_desk", 1515, 711, 750, OAK, 2),
    ("standing_desk", 1630, 805, 1101, TEAL, 4),
    ("study_desk", 1420, 677, 707, IVORY, 3),
    ("office_desk", 1685, 750, 763, RAIL, 3),
    ("reception_desk", 1920, 799, 921, INK, 5),
    ("drafting_desk", 1835, 913, 1080, OAK, 6),
    ("computer_desk", 1562, 858, 733, STEEL, 2),
    ("library_desk", 1720, 737, 751, LEAF, 3),
    ("sewing_desk", 1570, 705, 812, MINT, 4),
    ("design_desk", 2100, 974, 871, RAIL, 4),
)


def _pallet(w, d, h, finish, count):
    # Use one load-bearing surface over the boards to prevent seam contacts.
    t = 0.021
    parts = [Part("top", (0, 0, h - t / 2), (w, d, t), finish, visible=False)]
    for i in range(count):
        y = (i - (count - 1) / 2) * d / count
        parts.append(
            Part(
                f"deck_{i}",
                (0, y, h - t / 2),
                (w, d / count - 0.014, t),
                finish,
                collision=False,
                bevel=0.002,
            )
        )
    for i, x in enumerate((-0.411 * w, 0, 0.411 * w)):
        parts.append(Part(f"runner_{i}", (x, 0, t / 2), (w * 0.144, d, t), finish, bevel=0.002))
        for j, y in enumerate((-0.406 * d, 0, 0.406 * d)):
            parts.append(
                Part(
                    f"block_{i}_{j}",
                    (x, y, (h - t) / 2),
                    (w * 0.12, d * 0.134, h - 3 * t),
                    OAK,
                    bevel=0.003,
                )
            )
    for j, y in enumerate((-0.406 * d, 0, 0.406 * d)):
        parts.append(Part(f"rail_{j}", (0, y, h - t * 1.5), (w, 0.15 * d, t), finish, bevel=0.002))
    return Asset("pallet", parts)


def _cubbies(w, d, h, finish, count):
    rows = max(1, round(h / 0.375))
    t = 0.018
    pitch = (h - t) / rows
    parts = [Part("back", (0, d / 2 - t / 2, h / 2), (w, t, h), finish)]
    for i in range(rows + 1):
        parts.append(
            Part(f"shelf_{i}", (0, -t / 2, i * pitch + t / 2), (w, d - t, t), finish, bevel=0.002)
        )
    for i in range(count + 1):
        x = (i / count - 0.5) * (w - t)
        for j in range(rows):
            parts.append(
                Part(
                    f"divider_{i}_{j}",
                    (x, -t / 2, (j + 0.5) * pitch + t / 2),
                    (t, d - t, pitch - t),
                    finish,
                    bevel=0.002,
                )
            )
    return Asset("cubbies", parts)


def _table(w, d, h, finish, count):
    parts = [Part("top", (0, 0, h - 0.022), (w, d, 0.044), finish, bevel=0.006)]
    for i in range(4):
        x = (1 if i % 2 else -1) * (w / 2 - 0.059)
        y = (1 if i > 1 else -1) * (d / 2 - 0.059)
        parts.extend(
            [
                Part(
                    f"post_{i}",
                    (x, y, (h - 0.044) / 2),
                    (0.058, 0.058, h - 0.044),
                    INK,
                    bevel=0.005,
                ),
                Part(
                    f"foot_{i}",
                    (x, y, 0.024),
                    (0.062, 0.062, 0.048),
                    STEEL,
                    collision=False,
                    bevel=0.002,
                ),
            ]
        )
    for i in range(count):
        z = h * (0.215 + i * 0.369)
        parts.append(
            Part(f"lower_{i}", (0, 0, z), (w - 0.18, d - 0.052, 0.024), finish, bevel=0.003)
        )
        for j, sign in enumerate((-1, 1)):
            parts.append(
                Part(
                    f"brace_{i}_{j}",
                    (sign * (w / 2 - 0.098), 0, z - 0.024),
                    (0.038, d - 0.095, 0.024),
                    STEEL,
                    bevel=0.002,
                )
            )
    return Asset("table", parts)


def _cabinet(w, d, h, finish, count, locker):
    levels = count if locker else 1
    shelves = count - 1 if locker else abs(count)
    parts = [elements.cabinet_frame(width=w, depth=d, height=h, finish=finish, shelves=shelves)]
    pitch = (h - 0.134) / levels
    for i in range(levels):
        side = "left" if count > 0 else "right"
        door = elements.door(width=w, height=pitch - 0.006, finish=finish, side=side)
        if locker:
            extras = []
            for k in range(3):
                extras.append(
                    Part(
                        f"slot_{k}",
                        (0, 0.007, pitch - 0.056 - 0.014 * k),
                        (w * 0.44, 0.004, 0.006),
                        INK,
                        "hinge",
                        collision=False,
                        bevel=0.001,
                    )
                )
            extras.append(
                Part(
                    "label",
                    (-w * 0.22, 0.007, pitch * 0.52),
                    (0.061, 0.004, 0.035),
                    IVORY,
                    "hinge",
                    collision=False,
                )
            )
            door = Asset("vented", door.parts + tuple(extras), door.joints)
        key = f"door_{i}" if locker else "door"
        parts.append(Place(key, door, (0, -d / 2, 0.101 + pitch * i)))
    return assemble("cabinet", parts)


def _bench(w, d, h, finish, count):
    base = workspace.desk(width=w, depth=d, height=h, finish=finish)
    parts = []
    for i, sign in enumerate((-1, 1)):
        parts.append(
            Part(
                f"upright_{i}",
                (sign * (w / 2 - 0.056), d / 2 - 0.043, 0.224),
                (0.044, 0.052, 0.448),
                INK,
                bevel=0.004,
            )
        )
    parts.append(
        Part("bridge", (0, d / 2 - 0.131, 0.465), (w - 0.04, 0.252, 0.034), RAIL, bevel=0.003)
    )
    bridge = Place("riser", Asset("bridge", parts), (0, 0, h))
    tray = bridge.on(
        "bridge",
        "sorter",
        catalog.organizer(
            width=min(w - 0.16, 1.14), depth=0.211, height=0.103, cells=count, finish=finish
        ),
    )
    return assemble("bench", [base, bridge, tray])


def build_fixture(name):
    spec = FIXTURES[name]
    w, d, h = (x / 1000 for x in spec.size)
    finish, n = spec.finish, spec.count
    family = spec.family
    if family == "sorting":
        return catalog.organizer(width=w, depth=d, height=h, finish=finish, cells=n)
    if family == "racks":
        return catalog.rack(width=w, depth=d, height=h, finish=finish, levels=n)
    if family == "drawer_banks":
        return catalog.storage(width=w, depth=d, height=h, finish=finish, drawers=n)
    if family in ("lockers", "cupboards"):
        return _cabinet(w, d, h, finish, n, family == "lockers")
    if family == "desks":
        table = _table(w, d, h, finish, 0)
        # The pedestal fits inside both right posts and clears the work surface.
        bank = catalog.storage(
            width=0.398, depth=d - 0.224, height=h - 0.052, drawers=n, finish=finish
        )
        return assemble("desk", [table, Place("pedestal", bank, (w / 2 - 0.31, -0.016, 0))])
    builder = {"pallets": _pallet, "tables": _table, "workbenches": _bench, "cubbies": _cubbies}
    return builder[family](w, d, h, finish, n)
