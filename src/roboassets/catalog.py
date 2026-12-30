"""Original parametric stock. Origins are at floor or support level, fronts face -Y."""

from . import captures, collection, elements, softgoods
from .assembly import assemble
from .consumer import VESSELS
from .drinkware import DRINKWARE
from .finishes import BRASS, CITRUS, INK, IVORY, MAPLE, OAK, RAIL, RED, STEEL, STONE, TEAL
from .household import GOODS, household
from .inventory import DESIGNS
from .kitchen_knives import KNIVES
from .kits import KITS
from .machined import TURNINGS
from .model import Asset, Finish, Part
from .objects import build_item
from .produce import PRODUCE
from .scene import Place
from .series import RECIPES
from .textured_goods import GOODS as TEXTURED

__all__ = [
    "BRASS",
    "CITRUS",
    "INK",
    "IVORY",
    "OAK",
    "RAIL",
    "RED",
    "STEEL",
    "STONE",
    "TEAL",
    "Finish",
    "item",
    "sideboard",
    "storage",
    "table",
    "rack",
    "organizer",
    "ITEM_KINDS",
]

ITEM_KINDS = (
    "can",
    "carton",
    "bottle",
    "cup",
    "fruit",
    "jar",
    "plate",
    *GOODS,
    *DRINKWARE,
    *VESSELS,
    *TURNINGS,
    *RECIPES,
    *PRODUCE,
    *TEXTURED,
    *KNIVES,
    *collection.DESIGNS,
    *captures.MODELS,
    *(k for k, d in DESIGNS.items() if d.grams),
    *(k for k, d in KITS.items() if d.motion == "free"),
    *softgoods.SOFT,
)


def storage(
    *,
    width=0.60,
    depth=0.58,
    height=0.90,
    drawers=0,
    finish=TEAL,
    appliance=False,
    shelves=None,
    hinge="left",
    pull_height=None,
):
    """Storage with hinge side seen from the front and pull centre above the floor."""
    if drawers and (hinge != "left" or pull_height is not None):
        raise ValueError("Door hardware requires a hinged front")
    w, d, h = width, depth, height
    if not (
        0.35 <= w <= 1.25
        and 0.32 <= d <= 1
        and 0.4 <= h <= 2.4
        and type(drawers) is int
        and 0 <= drawers <= 8
        and (h - 0.14) / max(drawers, 1) >= 0.118
    ):
        raise ValueError("Invalid case dimensions or drawer count")
    if drawers and shelves not in (None, 0):
        raise ValueError("Drawer banks need clear shelf space")
    if appliance and drawers:
        raise ValueError("Refrigerator uses a hinged door")
    frame = elements.cabinet_frame(
        width=w,
        depth=d,
        height=h,
        finish=finish,
        appliance=appliance,
        shelves=shelves if shelves is not None else (0 if drawers else 4 if appliance else 1),
    )
    components = [frame]
    pitch = (h - 0.134) / max(drawers, 1)
    if drawers:
        drawer = elements.drawer(width=w, depth=d, height=pitch - 0.006, finish=finish)
        for i in range(drawers):
            components.append(Place(f"drawer_{i}", drawer, (0, 0, 0.101 + pitch * i)))
    else:
        door = elements.door(
            width=w,
            height=pitch - 0.006,
            finish=finish,
            appliance=appliance,
            side=hinge,
            pull_height=None if pull_height is None else pull_height - 0.101,
        )
        components.append(Place("door", door, (0, -d / 2, 0.101)))
    return assemble(
        "refrigerator" if appliance else "drawers" if drawers else "cabinet", components
    )


def sideboard(*, width=1.08, depth=0.58, height=0.90, finish=TEAL):
    """Two independently hinged fronts over a full-width drawer."""
    components = elements.sideboard_parts(width=width, depth=depth, height=height, finish=finish)
    return assemble("sideboard", components)


def table(*, width=1.35, depth=0.72, height=0.76):
    if min(width, depth, height) < 0.32:
        raise ValueError("Table dimensions too small")
    parts = [Part("top", (0, 0, height - 0.022), (width, depth, 0.044), RAIL, bevel=0.006)]
    for i in range(4):
        x = (1 if i % 2 else -1) * (width / 2 - 0.065)
        y = (1 if i > 1 else -1) * (depth / 2 - 0.065)
        parts.append(
            Part(
                f"leg_{i}",
                (x, y, (height - 0.044) / 2),
                (0.064, 0.064, height - 0.044),
                INK,
                bevel=0.005,
            )
        )
        parts.append(
            Part(
                f"trim_{i}",
                (x, y, 0.037),
                (0.066, 0.066, 0.045),
                BRASS,
                bevel=0.004,
                collision=False,
            )
        )
    return Asset("table", parts)


def item(kind="can", *, finish=None):
    """Small free bodies with one deliberately simple collision envelope each."""
    if kind in captures.MODELS:
        return captures.asset(kind, finish)
    if kind in collection.DESIGNS:
        return collection.recipe(kind).asset(kind, finish)
    if kind in KNIVES:
        return KNIVES[kind].build(kind, finish)
    if kind in TEXTURED:
        return TEXTURED[kind].build(kind, finish)
    if kind in PRODUCE:
        return PRODUCE[kind].build(kind, finish)
    if kind in VESSELS:
        from dataclasses import replace

        from .stock.vessels import build

        _, _, spec, stock = VESSELS[kind]
        return build(kind, spec, replace(stock, finish=finish) if finish else stock)
    if kind in TURNINGS:
        return TURNINGS[kind].build(kind, finish)
    if kind in DRINKWARE:
        return DRINKWARE[kind].build(kind, finish)
    if kind in softgoods.SOFT:
        return softgoods.build(kind, finish)
    if kind in KITS and KITS[kind].motion == "free":
        return KITS[kind].build(kind, finish)
    if kind in DESIGNS and DESIGNS[kind].grams:
        return DESIGNS[kind].build(kind, finish)
    if kind in RECIPES:
        return build_item(kind, finish)
    if finish is None:
        finish = MAPLE if kind == "cutting_board" else TEAL
    if kind in GOODS:
        return household(kind, finish)
    if kind == "fruit":
        return Asset(
            kind, [Part("orange", (0, 0, 0.041), (0.041,), CITRUS, "body", 0.16, friction=0.68)]
        )
    if kind == "carton":
        return Asset(
            kind,
            [
                Part(
                    "pack", (0, 0, 0.085), (0.075, 0.064, 0.17), finish, "body", 0.45, bevel=0.003
                ),
                Part("band", (0, 0, 0.1), (0.076, 0.065, 0.055), IVORY, "body", collision=False),
            ],
        )
    sizes = {
        "jar": (0.047, 0.136, 0.38),
        "cup": (0.042, 0.108, 0.19),
        "can": (0.034, 0.122, 0.34),
        "bottle": (0.037, 0.241, 0.55),
        "plate": (0.106, 0.018, 0.29),
    }
    if kind not in sizes:
        raise ValueError("Unknown item")
    r, h, mass = sizes[kind]
    parts = [Part("envelope", (0, 0, h / 2), (r, h), INK, "body", mass, visible=False)]

    def band(name, z, radius, length, material):
        parts.append(
            Part(
                name,
                (0, 0, z),
                (radius, length),
                material,
                "body",
                bevel=min(0.002, length * 0.2),
                collision=False,
            )
        )

    if kind == "jar":
        band("ceramic", 0.059, r, 0.114, finish)
        band("foot", 0.002, 0.041, 0.004, IVORY)
        band("shoulder", 0.116, 0.044, 0.008, finish)
        band("seal", 0.121, 0.041, 0.004, INK)
        band("lid", 0.129, 0.046, 0.014, RAIL)
        for i, z in enumerate((0.016, 0.092, 0.098)):
            band(f"stripe_{i}", z, r + 0.0003, 0.003, IVORY)
    elif kind == "bottle":
        band("base", h * 0.4, r, h * 0.8, finish)
        band("neck", h * 0.88, r * 0.52, h * 0.16, finish)
        band("cap", h * 0.96, r * 0.57, h * 0.08, STEEL)
        band("wrap", h * 0.4, r + 0.0003, h * 0.34, IVORY)
    elif kind == "plate":
        band("foot", 0.003, 0.071, 0.006, IVORY)
        band("dish", 0.01, r, 0.012, IVORY)
        band("well", 0.017, 0.088, 0.002, finish)
    else:
        band("shell", h / 2, r - 0.001, h - 0.004, finish)
        for name, z in (("base", 0.002), ("rim", h - 0.003)):
            band(name, z, r, 0.004, STEEL if kind == "can" else IVORY)
        if kind == "cup":
            band("interior", h - 0.001, r - 0.004, 0.002, INK)
        else:
            band("label", h * 0.53, r - 0.0006, h * 0.28, IVORY)
            band("seal", h - 0.001, r * 0.29, 0.002, INK)
    return Asset(kind, parts)


def rack(*, width=0.96, depth=0.42, height=1.44, levels=4, finish=INK):
    """Freestanding shelving with recessed decks, uprights and rear retaining rails."""
    w, d, h = width, depth, height
    if not (
        0.4 <= w <= 2
        and 0.24 <= d <= 0.9
        and 0.45 <= h <= 2.6
        and type(levels) is int
        and 2 <= levels <= 8
        and (h - 0.15) / (levels - 1) >= 0.16
    ):
        raise ValueError("Invalid rack dimensions or level count")
    parts = []
    for i in range(4):
        x = (w / 2 - 0.022) * (1 if i % 2 else -1)
        y = (d / 2 - 0.022) * (1 if i > 1 else -1)
        parts.extend(
            [
                Part(f"post_{i}", (x, y, h / 2), (0.034, 0.034, h), finish, bevel=0.003),
                Part(
                    f"foot_{i}",
                    (x, y, 0.015),
                    (0.044, 0.044, 0.03),
                    INK,
                    bevel=0.004,
                    collision=False,
                ),
                Part(
                    f"cap_{i}",
                    (x, y, h - 0.005),
                    (0.037, 0.037, 0.010),
                    STEEL,
                    bevel=0.002,
                    collision=False,
                ),
            ]
        )
    for i in range(levels):
        z = 0.085 + i * (h - 0.15) / (levels - 1)
        parts.extend(
            [
                Part(
                    f"shelf_{i}", (0, 0, z - 0.013), (w - 0.08, d - 0.016, 0.026), RAIL, bevel=0.002
                ),
                Part(
                    f"guard_{i}",
                    (0, d / 2 - 0.016, z + 0.021),
                    (w - 0.08, 0.016, 0.042),
                    finish,
                    bevel=0.002,
                ),
                Part(
                    f"beam_{i}",
                    (0, -d / 2 + 0.022, z - 0.042),
                    (w - 0.078, 0.034, 0.032),
                    finish,
                    bevel=0.002,
                ),
            ]
        )
        for side, s in (("l", -1), ("r", 1)):
            x = s * (w / 2 - 0.022)
            parts.extend(
                [
                    Part(
                        f"brace_{i}_{side}",
                        (x, 0, z - 0.042),
                        (0.032, d - 0.078, 0.032),
                        finish,
                        bevel=0.002,
                        collision=False,
                    ),
                    Part(
                        f"clip_{i}_{side}",
                        (x, -d / 2 + 0.005, z - 0.029),
                        (0.036, 0.008, 0.058),
                        finish,
                        bevel=0.002,
                        collision=False,
                    ),
                    Part(
                        f"pin_{i}_{side}",
                        (x, -d / 2 + 0.001, z - 0.029),
                        (0.006,),
                        BRASS,
                        collision=False,
                    ),
                ]
            )
    return Asset("rack", parts)


def organizer(*, width=0.48, depth=0.30, height=0.095, cells=3, finish=TEAL):
    """Fixed open tray with physical walls and equally spaced dividers along X."""
    w, d, h = width, depth, height
    t = 0.009
    if not (
        0.16 <= w <= 1.2
        and 0.12 <= d <= 0.7
        and 0.045 <= h <= 0.32
        and type(cells) is int
        and 1 <= cells <= 8
        and (w - t) / cells - t >= 0.07
    ):
        raise ValueError("Invalid organizer dimensions or cell count")
    parts = []
    for i in range(cells + 1):
        x = (i - cells / 2) * (w - t) / cells
        parts.append(Part(f"wall_{i}", (x, 0, h / 2), (t, d - 2 * t, h), finish, bevel=0.002))
    for side, s in (("front", -1), ("back", 1)):
        y = s * (d - t) / 2
        parts.append(Part(side, (0, y, h / 2), (w, t, h), finish, bevel=0.002))
        parts.append(
            Part(
                f"{side}_rim",
                (0, y, h - 0.004),
                (w, 0.012, 0.008),
                finish,
                bevel=0.003,
                collision=False,
            )
        )
    for i in range(cells):
        x = (i - (cells - 1) / 2) * (w - t) / cells
        parts.extend(
            [
                Part(f"cell_{i}", (x, 0, t / 2), ((w - t) / cells - t, d - 2 * t, t), finish),
                Part(
                    f"frame_{i}",
                    (x, -d / 2, 0.49 * h),
                    (0.064, 0.005, 0.025),
                    BRASS,
                    bevel=0.002,
                    collision=False,
                ),
                Part(
                    f"label_{i}",
                    (x, -d / 2 - 0.0025, 0.49 * h),
                    (0.055, 0.001, 0.016),
                    IVORY,
                    collision=False,
                ),
            ]
        )
    return Asset("organizer", parts)
