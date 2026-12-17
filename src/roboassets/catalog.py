"""Original parametric stock. Origins are at floor or support level, fronts face -Y."""

from .finishes import BRASS, CITRUS, INK, IVORY, OAK, RAIL, RED, STEEL, STONE, TEAL
from .household import GOODS, household
from .model import Asset, Finish, Joint, Part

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
    "storage",
    "table",
    "rack",
    "organizer",
    "ITEM_KINDS",
]

ITEM_KINDS = ("can", "carton", "bottle", "cup", "fruit", "jar", "plate", *GOODS)


def storage(*, width=0.60, depth=0.58, height=0.90, drawers=0, finish=TEAL, appliance=False):
    """A framed hinged cabinet, drawer bank or refrigerator shell."""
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
    if appliance and drawers:
        raise ValueError("Refrigerator uses a hinged door")
    y = -d / 2
    parts = [
        Part("plinth", (0, 0.016, 0.038), (w - 0.05, d - 0.065, 0.076), INK, bevel=0.003),
        Part("base", (0, 0.018, 0.086), (w, d - 0.036, 0.02), OAK),
        Part("back", (0, d / 2 - 0.009, h / 2 + 0.034), (w - 0.036, 0.018, h - 0.124), IVORY),
        Part("cap", (0, 0, h - 0.016), (w, d, 0.032), finish if appliance else STONE, bevel=0.004),
    ]
    for side, s in (("left", -1), ("right", 1)):
        parts.append(
            Part(
                side,
                (s * (w / 2 - 0.009), 0.018, h / 2 + 0.032),
                (0.018, d - 0.036, h - 0.128),
                finish,
                bevel=0.002,
            )
        )
    joints = []
    pitch = (h - 0.134) / max(drawers, 1)
    for i in range(max(drawers, 1)):
        link = f"drawer_{i}" if drawers else "door"
        z = 0.098 + pitch * (i + 0.5)
        height = pitch - 0.006

        def add(name, center, size, mat, mass=0.0, bevel=0.002, *, _link=link):
            parts.append(
                Part(
                    f"{_link}_{name}",
                    center,
                    size,
                    mat,
                    _link,
                    mass,
                    bevel=bevel,
                    collision=mass > 0,
                )
            )

        add(
            "panel",
            (0, y + 0.019, z),
            (w - 0.008, 0.022, height),
            finish,
            max(0.45, w * height * 10),
            0.003,
        )
        if not appliance:
            for s, end in ((-1, "a"), (1, "b")):
                add(
                    "stile_" + end,
                    (s * (w / 2 - 0.029), y + 0.006, z),
                    (0.05, 0.008, height),
                    finish,
                )
                add(
                    "rail_" + end,
                    (0, y + 0.006, z + s * (height / 2 - 0.019)),
                    (w - 0.108, 0.008, 0.038),
                    RAIL if finish == OAK else finish,
                )
        if drawers:
            handle = (0, y - 0.042, z + 0.016)
            joints.append(Joint(link, (0, -1, 0), d * 0.72, handle, damping=12.0, resistance=1.2))
            add("pull", handle, (0.175, 0.018, 0.018), BRASS, 0.085, 0.006)
            for s, end in ((-1, "a"), (1, "b")):
                add("mount_" + end, (s * 0.068, y - 0.014, z + 0.016), (0.012, 0.042, 0.012), BRASS)
                add(
                    "side_" + end,
                    (s * (w / 2 - 0.041), 0, z),
                    (0.014, d - 0.076, height - 0.042),
                    OAK,
                    0.27,
                )
                add("guide_" + end, (s * (w / 2 - 0.027), 0, z), (0.01, d - 0.12, 0.027), STEEL)
            add("bottom", (0, 0, z - height / 2 + 0.019), (w - 0.096, d - 0.076, 0.014), OAK, 0.42)
            add("rear", (0, d / 2 - 0.046, z), (w - 0.096, 0.016, height - 0.042), OAK, 0.24)
        else:
            x = w / 2 - 0.064
            handle = (x, y - 0.044, z)
            joints.append(
                Joint(
                    link,
                    (0, 0, -1),
                    1.48,
                    handle,
                    (-w / 2 + 0.004, y + 0.019, z),
                    damping=1.35,
                    resistance=0.12,
                )
            )
            length = min(height * 0.58, 0.48 if appliance else 0.21)
            add("pull", handle, (0.02, 0.02, length), STEEL if appliance else BRASS, 0.13, 0.007)
            for s, end in ((-1, "a"), (1, "b")):
                add(
                    "mount_" + end,
                    (x, y - 0.014, z + s * (length / 2 - 0.02)),
                    (0.015, 0.042, 0.015),
                    STEEL if appliance else BRASS,
                )
                add(
                    "hinge_" + end,
                    (-w / 2 + 0.009, y, z + s * height * 0.34),
                    (0.008, 0.055),
                    STEEL,
                )
            shelves = 4 if appliance else 1
            for j in range(shelves):
                parts.append(
                    Part(
                        f"shelf_{j}",
                        (0, 0.022, 0.096 + (j + 1) * (h - 0.13) / (shelves + 1)),
                        (w - 0.04, d - 0.09, 0.018),
                        IVORY if appliance else RAIL,
                        bevel=0.002,
                    )
                )
            if appliance:
                add("display", (-w * 0.15, y + 0.005, z + 0.18), (0.15, 0.008, 0.08), INK)
                for j in range(4):
                    add(
                        f"light_{j}",
                        (-w * 0.15 - 0.045 + 0.03 * j, y, z + 0.18),
                        (0.014, 0.003, 0.014),
                        IVORY if j < 3 else TEAL,
                        bevel=0.001,
                    )
    return Asset(
        "refrigerator" if appliance else "drawers" if drawers else "cabinet", parts, joints
    )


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


def item(kind="can", *, finish=TEAL):
    """Small free bodies with one deliberately simple collision envelope each."""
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
