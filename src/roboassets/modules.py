"""Freestanding supports and single-joint assemblies in configurable widths."""

from dataclasses import dataclass

from .finishes import BRASS, CITRUS, INK, IVORY, OAK, RED, STEEL, TEAL
from .model import Asset, Finish, Joint, Part
from .presets import BLUE, GOLD, LEAF, MINT, PLUM


@dataclass(frozen=True)
class Module:
    family: str
    motion: str
    size: tuple
    finish: Finish
    count: int


MODULES: dict[str, Module] = {}


def _line(family, motion, widths, *rows):
    for product, d, h, finish, count in rows:
        for w in widths:
            name = f"{product}_{w}mm"
            if name in MODULES:
                raise ValueError(f"Duplicate module ID: {name}")
            MODULES[name] = Module(family, motion, (w, d, h), finish, count)


# Depth and height in mm. The last value is a count of structural details.
_line(
    "pedestals",
    "fixed",
    (300, 360, 420, 480, 540),
    ("gallery_plinth", 390, 920, IVORY, 3),
    ("plant_pedestal", 350, 660, OAK, 2),
    ("speaker_stand", 320, 720, INK, 4),
    ("sample_plinth", 410, 510, TEAL, 1),
    ("display_pier", 460, 1080, BLUE, 5),
)
_line(
    "platforms",
    "fixed",
    (480, 640, 800, 960, 1120),
    ("inspection_platform", 470, 146, STEEL, 3),
    ("scale_base", 520, 91, INK, 2),
    ("loading_platform", 670, 183, CITRUS, 4),
    ("staging_deck", 560, 224, OAK, 3),
    ("display_riser", 384, 128, IVORY, 2),
)
_line(
    "benches",
    "fixed",
    (740, 920, 1100, 1280, 1460),
    ("entry_bench", 380, 441, OAK, 1),
    ("changing_bench", 430, 475, BLUE, 2),
    ("piano_bench", 344, 503, INK, 1),
    ("hall_bench", 403, 460, TEAL, 2),
    ("window_bench", 530, 425, PLUM, 1),
)
_line(
    "tiered_stands",
    "fixed",
    (450, 570, 690, 810, 930),
    ("counter_stand", 380, 282, OAK, 2),
    ("sample_stand", 346, 419, STEEL, 3),
    ("product_stand", 475, 608, TEAL, 4),
    ("pastry_stand", 401, 348, IVORY, 3),
    ("market_stand", 565, 822, LEAF, 5),
)
_line(
    "sliding_panels",
    "articulated",
    (540, 660, 780, 900, 1020),
    ("media_console", 382, 475, INK, 1),
    ("display_console", 338, 643, IVORY, 2),
    ("shoe_console", 402, 699, TEAL, 3),
    ("record_console", 440, 793, OAK, 1),
    ("parts_console", 352, 556, BLUE, 3),
)
_line(
    "lift_lids",
    "articulated",
    (330, 420, 510, 600, 690),
    ("toy_chest", 342, 296, RED, 1),
    ("tool_chest", 296, 245, TEAL, 2),
    ("blanket_box", 449, 427, OAK, 3),
    ("linen_chest", 415, 386, MINT, 2),
    ("equipment_trunk", 376, 322, INK, 4),
)
_line(
    "press_buttons",
    "articulated",
    (55, 70, 85, 100, 115),
    ("start_button", 58, 77, LEAF, 1),
    ("stop_button", 65, 82, RED, 2),
    ("call_button", 52, 68, BLUE, 3),
    ("reset_button", 74, 91, GOLD, 4),
    ("confirm_button", 60, 87, TEAL, 2),
)
_line(
    "pull_trays",
    "articulated",
    (360, 440, 520, 600, 680),
    ("keyboard_slide", 280, 118, INK, 1),
    ("parts_slide", 372, 176, BLUE, 3),
    ("printer_slide", 418, 162, IVORY, 2),
    ("sample_slide", 349, 142, TEAL, 4),
    ("pantry_slide", 461, 226, OAK, 3),
)


def build_module(name):
    spec = MODULES[name]
    w, d, h = (mm / 1000 for mm in spec.size)
    color, n = spec.finish, spec.count
    parts = []
    joints = []

    def add(key, center, size, mat=color, link="fixed", mass=0, *, trim=False):
        parts.append(
            Part(
                key,
                center,
                size,
                mat,
                link,
                mass,
                collision=not trim,
                bevel=min(0.003, min(size) * 0.12),
            )
        )

    t = 0.018
    if spec.family == "pedestals":
        add("top", (0, 0, h - t), (w, d, 2 * t))
        add("foot", (0, 0, t), (w, d, 2 * t), INK)
        add("column", (0, 0, h / 2), (0.69 * w, 0.69 * d, h - 4 * t))
        for i in range(n):
            z = h * (0.22 + 0.56 * (i + 0.5) / n)
            add(f"band_{i}", (0, 0, z), (0.706 * w, 0.706 * d, 0.012), BRASS, trim=True)
    elif spec.family == "platforms":
        add("top", (0, 0, h - 0.012), (w, d, 0.024))
        for i in range(n):
            x = w * ((i + 0.5) / n - 0.5)
            add(f"runner_{i}", (x, 0, (h - 0.024) / 2), (0.084, d - 0.044, h - 0.024), INK)
            add(
                f"cap_{i}", (x, -d / 2 + 0.017, h * 0.41), (0.074, 0.01, h * 0.46), STEEL, trim=True
            )
    elif spec.family == "benches":
        add("top", (0, 0, h - 0.033), (w, d, 0.066))
        add("apron", (0, 0, h - 0.088), (w - 0.042, d - 0.042, 0.044), OAK)
        for i, sign in enumerate((-1, 1)):
            add(
                f"support_{i}",
                (sign * (w / 2 - 0.082), 0, (h - 0.11) / 2),
                (0.061, d - 0.076, h - 0.11),
                INK,
            )
        for i in range(n):
            add(f"lower_{i}", (0, 0, 0.096 + 0.127 * i), (w - 0.225, d - 0.101, 0.023), OAK)
    elif spec.family == "tiered_stands":
        # Closed steps, low in front. Every shelf is independently usable.
        for i in range(n):
            y = d * ((i + 0.5) / n - 0.5)
            high = h * (i + 1) / n
            add(f"riser_{i}", (0, y, (high - t) / 2), (w - 0.026, d / n - 0.012, high - t), INK)
            add("top" if i == n - 1 else f"step_{i}", (0, y, high - t / 2), (w, d / n, t))
    elif spec.family == "press_buttons":
        # Leave a recess for the entire stroke. The frame stays fixed as
        # the button face moves behind its resting plane.
        add("base", (0, 0.195 * d, h * 0.5), (w, 0.61 * d, h), INK)
        for i, sign in enumerate((-1, 1)):
            add(
                f"bezel_side_{i}",
                (sign * 0.405 * w, -0.185 * d, h * 0.5),
                (0.13 * w, 0.15 * d, 0.88 * h),
                STEEL,
            )
            add(
                f"bezel_bar_{i}",
                (0, -0.185 * d, (0.5 + sign * 0.38) * h),
                (0.68 * w, 0.15 * d, 0.12 * h),
                STEEL,
            )
        add(
            "plunger",
            (0, -0.38 * d, h * 0.5),
            (0.64 * w, 0.24 * d, 0.58 * h),
            color,
            "press",
            0.067,
        )
        for i in range(n):
            x = w * 0.46 * ((i + 0.5) / n - 0.5)
            add(
                f"mark_{i}",
                (x, -0.498 * d, 0.5 * h),
                (0.034 * w, 0.006 * d, 0.26 * h),
                IVORY,
                "press",
                trim=True,
            )
        joints.append(
            Joint("press", (0, 1, 0), 0.14 * d, (0, -0.5 * d, h * 0.5), damping=4, resistance=0.38)
        )
    elif spec.family == "lift_lids":
        add("base", (0, 0, t / 2), (w, d, t))
        for i, sign in enumerate((-1, 1)):
            add(f"side_{i}", (sign * (w - t) / 2, 0, h / 2), (t, d, h - 2 * t))
            add(f"panel_{i}", (0, sign * (d - t) / 2, h / 2), (w - 2 * t, t, h - 2 * t))
        for i in range(n):
            x = w * 0.78 * ((i + 0.5) / n - 0.5)
            add(f"hinge_{i}", (x, d / 2, h - t), (0.062, 0.012, 0.029), BRASS, trim=True)
        add("lid", (0, 0, h - t / 2), (w, d, t), color, "open", w * d * 7)
        for i, sign in enumerate((-1, 1)):
            add(
                f"post_{i}",
                (sign * 0.059, -d / 2 + 0.053, h + 0.014),
                (0.014, 0.014, 0.028),
                STEEL,
                "open",
                0.024,
            )
        handle = (0, -d / 2 + 0.053, h + 0.036)
        add("grip", handle, (0.132, 0.018, 0.016), INK, "open", 0.085)
        joints.append(Joint("open", (-1, 0, 0), 1.45, handle, (0, d / 2, h - t), damping=0.9))
    elif spec.family == "sliding_panels":
        add("base", (0, 0, t / 2), (w, d, t))
        add("top", (0, 0, h - t / 2), (w, d, t))
        add("back", (0, (d - t) / 2, h / 2), (w, t, h - 2 * t), INK)
        for i, sign in enumerate((-1, 1)):
            add(f"wall_{i}", (sign * (w - t) / 2, 0.021, h / 2), (t, d - 0.042 - 2 * t, h - 2 * t))
        for i in range(n):
            add(
                f"shelf_{i}",
                (0, 0.021, t + (h - 2 * t) * (i + 1) / (n + 1)),
                (w - 2 * t, d - 0.042 - 2 * t, t),
                OAK,
            )
        add("fixed_panel", (w / 4, -d / 2 + 0.034, h / 2), (w / 2, t, h - 2 * t))
        add(
            "slider",
            (-w / 4, -d / 2 + 0.01, h / 2),
            (w / 2, t, h - 2 * t - 0.006),
            color,
            "slide",
            w * h * 5,
        )
        handle = (-w / 2 + 0.045, -d / 2 - 0.014, h / 2)
        add("grip", handle, (0.022, 0.031, 0.135), BRASS, "slide", 0.09)
        joints.append(Joint("slide", (1, 0, 0), w / 2, handle, damping=4))
    elif spec.family == "pull_trays":
        add("top", (0, 0, h - t / 2), (w, d, t))
        for i, sign in enumerate((-1, 1)):
            add(f"rail_{i}", (sign * (w - t) / 2, 0, (h - t) / 2), (t, d, h - t), INK)
        add("tray", (0, 0, 0.031), (w - 0.044, d - 0.016, 0.02), color, "pull", w * d * 9)
        add(
            "front",
            (0, -d / 2 + 0.008, h * 0.38),
            (w - 0.044, 0.016, h * 0.54),
            color,
            "pull",
            0.23,
        )
        for i in range(n - 1):
            add(
                f"divider_{i}",
                ((w - 0.044) * ((i + 1) / n - 0.5), 0.006, 0.041 + h * 0.12),
                (0.009, d - 0.028, h * 0.24),
                STEEL,
                "pull",
                0.072,
            )
        handle = (0, -d / 2 - 0.019, h * 0.38)
        add("grip", handle, (0.128, 0.038, 0.023), STEEL, "pull", 0.085)
        joints.append(Joint("pull", (0, -1, 0), 0.78 * d, handle, damping=4))
    else:
        raise ValueError(f"Unknown module family: {spec.family}")
    return Asset(name, parts, joints)
