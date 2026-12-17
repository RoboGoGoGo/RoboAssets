"""Kitchen fixtures. Actuation covers mechanical motion only."""

from math import pi

from .catalog import BRASS, INK, IVORY, STEEL, STONE, TEAL
from .model import Asset, Finish, Joint, Part

_GLASS = Finish((24, 32, 40), 0.13, 0.32)
_LINER = Finish((98, 110, 118), 0.32, 0.58, "brushed")
_INDICATOR = Finish((88, 224, 211), 0.28)


def _trim(name, center, size, material, link="fixed", bevel=0.001):
    return Part(name, center, size, material, link, collision=False, bevel=bevel)


def _display(x, y, z):
    parts = [_trim("display", (x, y, z), (0.086, 0.006, 0.038), _GLASS)]
    for i in range(4):
        parts.append(
            _trim(
                f"indicator_{i}",
                (x + 0.016 * (i - 1.5), y - 0.003, z),
                (0.009, 0.003, 0.006),
                _INDICATOR if i < 3 else _LINER,
            )
        )
    return parts


def microwave(*, finish=IVORY):
    """Countertop microwave with a left hinge, cavity floor and keypad."""
    parts = [
        Part("floor", (0, 0.014, 0.027), (0.52, 0.372, 0.054), finish, bevel=0.006),
        Part("top", (0, 0.014, 0.298), (0.52, 0.372, 0.034), finish, bevel=0.006),
        Part("back", (-0.046, 0.189, 0.1675), (0.386, 0.022, 0.227), IVORY),
        Part("left", (-0.249, 0.014, 0.1675), (0.022, 0.372, 0.227), finish),
        Part("controls", (0.203, 0.001, 0.1675), (0.114, 0.398, 0.227), finish, bevel=0.004),
        _trim("keypad", (0.203, -0.198, 0.156), (0.096, 0.006, 0.154), _GLASS),
        *_display(0.203, -0.198, 0.256),
    ]
    for i in range(12):
        parts.append(
            _trim(
                f"key_{i}",
                (0.203 + (i % 3 - 1) * 0.027, -0.202, 0.204 - (i // 3) * 0.032),
                (0.019, 0.004, 0.018),
                STEEL if i != 11 else TEAL,
            )
        )
    handle = (0.105, -0.239, 0.1675)
    pivot = (-0.256, -0.2, 0.1675)
    door = Joint("door", (0, 0, -1), 1.61, handle, pivot, damping=0.54, resistance=0.075)
    parts.extend(
        [
            Part(
                "panel",
                (-0.057, -0.186, 0.1675),
                (0.4, 0.024, 0.262),
                finish,
                "door",
                1.1,
                bevel=0.005,
            ),
            _trim("window", (-0.082, -0.199, 0.1675), (0.31, 0.006, 0.218), _GLASS, "door"),
            _trim("screen", (-0.082, -0.202, 0.1675), (0.258, 0.003, 0.168), INK, "door"),
            Part("pull", handle, (0.016, 0.018, 0.205), STEEL, "door", 0.095, bevel=0.006),
        ]
    )
    for i, z in enumerate((0.091, 0.244)):
        parts.append(_trim(f"mount_{i}", (0.105, -0.216, z), (0.016, 0.042, 0.015), STEEL, "door"))
    for i in range(7):
        parts.append(
            _trim(f"vent_{i}", (0.261, 0.052 + i * 0.016, 0.21), (0.003, 0.007, 0.078), INK)
        )
    return Asset("microwave", parts, [door])


def _base(finish):
    parts = [
        Part("plinth", (0, 0.022, 0.05), (0.56, 0.53, 0.10), INK, bevel=0.004),
        Part("floor", (0, 0.025, 0.129), (0.6, 0.55, 0.058), _LINER),
        Part("back", (0, 0.285, 0.472), (0.55, 0.03, 0.628), _LINER),
        Part("fascia", (0, 0, 0.826), (0.6, 0.6, 0.08), finish, bevel=0.004),
        *_display(0, -0.301, 0.825),
    ]
    for side, sign in (("left", -1), ("right", 1)):
        parts.append(
            Part(side, (sign * 0.2875, 0.025, 0.472), (0.025, 0.55, 0.628), finish, bevel=0.002)
        )
    return parts


def _drop_door(parts, finish):
    handle = (0, -0.36, 0.718)
    door = Joint("door", (1, 0, 0), pi / 2, handle, (0, -0.278, 0.128), damping=6, resistance=0.45)
    parts.extend(
        [
            Part(
                "panel", (0, -0.278, 0.452), (0.592, 0.042, 0.648), finish, "door", 4.2, bevel=0.005
            ),
            Part("pull", handle, (0.505, 0.025, 0.024), STEEL, "door", 0.27, bevel=0.009),
            _trim("inner", (0, -0.256, 0.45), (0.531, 0.006, 0.564), _LINER, "door"),
        ]
    )
    for side, sign in (("left", -1), ("right", 1)):
        parts.append(
            _trim(
                "mount_" + side,
                (sign * 0.219, -0.325, 0.718),
                (0.025, 0.06, 0.022),
                STEEL,
                "door",
                0.003,
            )
        )
    return door


def oven(*, finish=STEEL):
    """Freestanding range with two trays, a drop-down door and four cooking zones."""
    parts = _base(finish)
    door = _drop_door(parts, finish)
    parts.extend(
        [
            Part("cooktop", (0, 0, 0.8832), (0.6, 0.6, 0.0344), _GLASS, bevel=0.004, visible=False),
            _trim("surface", (0, 0, 0.883), (0.6, 0.6, 0.034), _GLASS, bevel=0.004),
            _trim("window", (0, -0.30, 0.42), (0.537, 0.009, 0.446), _GLASS, "door", 0.003),
            _trim("screen", (0, -0.305, 0.42), (0.45, 0.004, 0.36), INK, "door"),
            _trim("lining", (0, -0.252, 0.42), (0.46, 0.004, 0.40), _GLASS, "door"),
        ]
    )
    for i in range(4):
        x, y = (0.145 if i % 2 else -0.145), (0.143 if i > 1 else -0.143)
        radius = 0.087 if i in (1, 2) else 0.114
        parts.extend(
            [
                _trim(f"ring_{i}", (x, y, 0.9001), (radius, 0.0002), STEEL, bevel=0),
                _trim(f"zone_{i}", (x, y, 0.9003), (radius - 0.003, 0.0002), INK, bevel=0),
                _trim(
                    f"dial_{i}",
                    (0.144 * (i - 1.5), -0.311, 0.825),
                    (0.048, 0.028, 0.05),
                    _GLASS,
                    bevel=0.01,
                ),
                _trim(
                    f"mark_{i}", (0.144 * (i - 1.5), -0.325, 0.836), (0.005, 0.003, 0.013), IVORY
                ),
            ]
        )
    for i, z in enumerate((0.32, 0.54)):
        parts.append(Part(f"tray_{i}", (0, 0.01, z), (0.522, 0.46, 0.014), _GLASS, bevel=0.003))
        for j, sign in enumerate((-1, 1)):
            parts.append(
                _trim(f"rail_{i}_{j}", (sign * 0.264, 0.01, z - 0.013), (0.022, 0.46, 0.014), STEEL)
            )
    return Asset("oven", parts, [door])


def dishwasher(*, finish=STEEL):
    """Drop-down door with detergent dispenser, two fixed dish baskets and a worktop."""
    parts = _base(finish)
    door = _drop_door(parts, finish)
    parts.extend(
        [
            Part("top", (0, 0, 0.883), (0.6, 0.6, 0.034), STONE, bevel=0.004),
            _trim("dispenser", (-0.12, -0.244, 0.61), (0.162, 0.022, 0.112), IVORY, "door", 0.006),
            _trim("catch", (-0.062, -0.231, 0.61), (0.026, 0.008, 0.05), TEAL, "door"),
        ]
    )
    for i, z in enumerate((0.235, 0.535)):
        parts.append(Part(f"basket_{i}", (0, 0.007, z), (0.534, 0.468, 0.014), _LINER, bevel=0.003))
        for j, sign in enumerate((-1, 1)):
            parts.extend(
                [
                    Part(
                        f"side_{i}_{j}",
                        (sign * 0.262, 0.007, z + 0.054),
                        (0.01, 0.468, 0.094),
                        STEEL,
                    ),
                    Part(
                        f"end_{i}_{j}",
                        (0, 0.007 + sign * 0.229, z + 0.054),
                        (0.514, 0.01, 0.094),
                        STEEL,
                        visible=False,
                    ),
                    _trim(
                        f"rim_{i}_{j}",
                        (0, 0.007 + sign * 0.229, z + 0.097),
                        (0.514, 0.01, 0.01),
                        IVORY,
                    ),
                ]
            )
            for k in range(13):
                parts.append(
                    _trim(
                        f"wire_{i}_{j}_{k}",
                        (0.042 * (k - 6), 0.007 + sign * 0.229, z + 0.048),
                        (0.003, 0.092),
                        IVORY,
                    )
                )
    return Asset("dishwasher", parts, [door])


def sink(*, finish=TEAL):
    """Utility sink with an open steel basin and a faucet that swivels over it."""
    parts = [
        Part("base", (0, 0, 0.336), (0.636, 0.566, 0.672), finish, bevel=0.006),
        Part("basin", (0, -0.04, 0.6832), (0.52, 0.35, 0.0224), STEEL, visible=False),
        _trim("liner", (0, -0.04, 0.683), (0.52, 0.35, 0.022), STEEL),
        _trim("drain", (0, 0.066, 0.6942), (0.032, 0.0004), INK, bevel=0),
        Part("deck", (0, 0.2175, 0.786), (0.66, 0.165, 0.228), STEEL, bevel=0.003),
        Part("front", (0, -0.2575, 0.786), (0.66, 0.085, 0.228), STEEL, bevel=0.003),
        Part("mount", (0, 0.205, 0.916), (0.037, 0.032), STEEL, bevel=0.003),
    ]
    for i, sign in enumerate((-1, 1)):
        parts.extend(
            [
                Part(
                    f"rim_{i}",
                    (sign * 0.295, -0.04, 0.786),
                    (0.07, 0.35, 0.228),
                    STEEL,
                    bevel=0.003,
                ),
                _trim(f"trim_{i}", (sign * 0.274, -0.285, 0.36), (0.036, 0.009, 0.564), finish),
                _trim(f"rail_{i}", (0, -0.285, 0.36 + sign * 0.262), (0.512, 0.009, 0.04), finish),
                _trim(f"tap_{i}", (sign * 0.115, 0.205, 0.928), (0.024, 0.056), STEEL),
                _trim(
                    f"button_{i}",
                    (sign * 0.115, 0.205, 0.956),
                    (0.014, 0.004),
                    BRASS if i else TEAL,
                ),
            ]
        )
    handle = (0, 0.037, 1.17)
    spout = Joint(
        "spout", (0, 0, 1), 1.05, handle, (0, 0.205, 0.932), damping=0.13, resistance=0.02
    )
    parts.extend(
        [
            Part("stem", (0, 0.205, 1.045), (0.018, 0.226), STEEL, "spout", 0.32, bevel=0.003),
            Part(
                "neck", (0, 0.096, 1.17), (0.036, 0.254, 0.032), STEEL, "spout", 0.27, bevel=0.009
            ),
            Part("nozzle", (0, -0.011, 1.13), (0.021, 0.048), STEEL, "spout", 0.08, bevel=0.002),
            _trim("aerator", (0, -0.011, 1.105), (0.018, 0.005), INK, "spout"),
        ]
    )
    return Asset("sink", parts, [spout])
