"""Kitchen fixtures. Actuation covers mechanical motion only."""

from math import pi

from .catalog import BRASS, INK, IVORY, RED, STEEL, STONE, TEAL
from .model import Asset, Finish, Joint, Marking, Part, Site, Spring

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


def _old_microwave(*, finish=IVORY):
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


def _old_oven(*, finish=STEEL):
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


def _old_dishwasher(*, finish=STEEL):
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


def _old_sink(*, finish=TEAL):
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


# Preserve the installed footprints, front clearances and hinge/handle frames.
# See docs/reviews/appliances.md for the photographed construction references.
_KEY = Finish((38, 49, 60), 0.35)
_SEAL = Finish((22, 26, 30), 0.73)
_ENAMEL = Finish((226, 231, 232), 0.27, 0.08)
_WIRE = Finish((151, 157, 162), 0.31, 0.18)
_ROLLER = Finish((72, 80, 85), 0.44)
MICROWAVE_KEYS = ("1", "2", "3", "4", "5", "6", "7", "8", "9", "C", "0", "GO", "+30", "STOP")
WASH_KEYS = ("Quick", "Normal", "Heavy", "Start", "Stop")


def _controls(parts, joints, sites, keys, centers, at, size):
    marks = [
        Marking(
            "display", "display", "00:00" if keys == MICROWAVE_KEYS else "Normal", style="display"
        )
    ]
    for i, (legend, (x, z)) in enumerate(zip(keys, centers, strict=True)):
        name = f"key_{i}"
        link = "press_" + name
        point = (x, at, z)
        width = 0.038 if keys == MICROWAVE_KEYS and i >= 12 else size[0]
        finish = TEAL if legend in {"GO", "Start"} else RED if legend in {"STOP", "Stop"} else _KEY
        parts.append(Part(name, point, (width, 0.004, size[1]), finish, link, 0.006, bevel=0.0017))
        joints.append(
            Joint(
                link,
                (0, 1, 0),
                0.0018,
                point,
                damping=0.4,
                resistance=0.012,
                spring=Spring(520, -0.00015, 1.6),
            )
        )
        sites.append(Site(name, name, ("press",), (0, -1, 0)))
        marks.append(Marking(name, name, legend, size=(0.81, 0.70), style="key"))
    return marks


def microwave(*, finish=STEEL):
    """Stainless surround, screened door, ceramic cavity and rotating glass tray."""
    door = Joint(
        "door",
        (0, 0, -1),
        1.61,
        (0.105, -0.239, 0.1675),
        (-0.256, -0.2, 0.1675),
        damping=0.54,
        resistance=0.075,
    )
    # The support face still sits at 54 mm. Its round shell leaves the
    # underlying bearing and roller ring visible through the glass.
    tray = Joint(
        "turntable",
        (0, 0, 1),
        2 * pi,
        (-0.046, -0.016, 0.042),
        (-0.046, 0, 0.05),
        damping=0.07,
        resistance=0.006,
    )
    joints = [door, tray]
    parts = [
        Part("base", (0, 0.014, 0.021), (0.52, 0.372, 0.030), finish, bevel=0.004),
        Part("top", (0, 0.014, 0.298), (0.52, 0.372, 0.034), finish, bevel=0.005),
        Part("back", (-0.046, 0.189, 0.1585), (0.386, 0.022, 0.245), _ENAMEL, bevel=0.005),
        Part("left", (-0.249, 0.014, 0.1585), (0.022, 0.372, 0.245), finish),
        Part("controls", (0.203, 0.001, 0.1585), (0.114, 0.398, 0.245), finish, bevel=0.003),
        _trim("fascia", (0.203, -0.199, 0.157), (0.108, 0.004, 0.26), _GLASS),
        _trim("display", (0.203, -0.202, 0.253), (0.087, 0.004, 0.033), _GLASS),
        _trim("divider", (0.203, -0.2015, 0.228), (0.084, 0.001, 0.0008), STEEL, bevel=0),
        _trim("liner_left", (-0.237, 0.005, 0.158), (0.002, 0.34, 0.243), _ENAMEL, bevel=0),
        _trim("liner_right", (0.145, 0.005, 0.158), (0.002, 0.34, 0.243), _ENAMEL, bevel=0),
        _trim("liner_top", (-0.046, 0.005, 0.280), (0.38, 0.34, 0.002), _ENAMEL, bevel=0),
        _trim("liner_base", (-0.046, 0.005, 0.037), (0.38, 0.34, 0.002), _ENAMEL, bevel=0),
        _trim("lamp", (-0.045, 0.066, 0.278), (0.095, 0.044, 0.002), IVORY, bevel=0.0007),
        Part("bearing", (-0.046, 0, 0.042), (0.018, 0.008), _ROLLER, "turntable", 0.67),
        Part("floor", (0, 0.014, 0.050), (0.52, 0.372, 0.008), _ENAMEL, visible=False),
        Part(
            "glass_tray",
            (-0.046, 0, 0.050),
            (0.1575, 0.008),
            Finish((179, 207, 203), 0.13),
            "turntable",
            collision=False,
            bevel=0.002,
        ),
        Part.revolved(
            "tray_rim",
            [
                (0.156, 0.049),
                (0.1575, 0.051),
                (0.1575, 0.053),
                (0.155, 0.054),
                (0.153, 0.053),
                (0.153, 0.049),
                (0.156, 0.049),
            ],
            STEEL,
            "turntable",
            xy=(-0.046, 0),
        ),
        Part.revolved(
            "rollers",
            [(0.108, 0.039), (0.108, 0.045), (0.102, 0.045), (0.102, 0.039), (0.108, 0.039)],
            _ROLLER,
            xy=(-0.046, 0),
        ),
        _trim("tray_index", (0.092, 0, 0.0535), (0.007, 0.016, 0.0012), IVORY, "turntable", 0),
        # A continuous contact sheet backs a four-sided visual door frame.
        Part(
            "panel",
            (-0.057, -0.186, 0.1675),
            (0.4, 0.024, 0.262),
            finish,
            "door",
            1.1,
            visible=False,
        ),
        _trim("window", (-0.077, -0.193, 0.164), (0.308, 0.012, 0.194), _GLASS, "door", 0.005),
        _trim("screen", (-0.077, -0.200, 0.164), (0.296, 0.002, 0.181), INK, "door", 0.0007),
        Part("pull", door.handle, (0.021, 0.018, 0.205), finish, "door", 0.095, bevel=0.008),
        _trim("handle_grip", (0.105, -0.231, 0.1675), (0.018, 0.006, 0.181), _SEAL, "door", 0.002),
    ]
    for i, (x, z, w, h) in enumerate(
        [
            (-0.244, 0.164, 0.026, 0.194),
            (0.110, 0.164, 0.066, 0.194),
            (-0.057, 0.047, 0.4, 0.04),
            (-0.057, 0.281, 0.4, 0.04),
        ]
    ):
        parts.append(_trim(f"frame_{i}", (x, -0.187, z), (w, 0.026, h), finish, "door", 0.003))
    for i, (x, z, w, h) in enumerate(
        [
            (-0.236, 0.164, 0.010, 0.194),
            (0.104, 0.164, 0.054, 0.194),
            (-0.055, 0.058, 0.352, 0.018),
            (-0.055, 0.270, 0.352, 0.018),
        ]
    ):
        parts.append(_trim(f"border_{i}", (x, -0.201, z), (w, 0.003, h), _GLASS, "door"))
    for i, z in enumerate((0.077, 0.258)):
        parts.append(
            _trim(f"mount_{i}", (0.105, -0.216, z), (0.02, 0.031, 0.021), _SEAL, "door", 0.004)
        )
    # Compression seal on the back of the door and paired latch tongues.
    for i, (x, z, w, h) in enumerate(
        [
            (-0.244, 0.164, 0.009, 0.204),
            (0.086, 0.164, 0.009, 0.204),
            (-0.079, 0.062, 0.339, 0.009),
            (-0.079, 0.266, 0.339, 0.009),
        ]
    ):
        parts.append(_trim(f"seal_{i}", (x, -0.177, z), (w, 0.009, h), _SEAL, "door", 0.002))
    for i, z in enumerate((0.088, 0.24)):
        parts.append(
            _trim(f"latch_{i}", (0.122, -0.166, z), (0.009, 0.022, 0.014), _SEAL, "door", 0.002)
        )
    for i, (x, y) in enumerate([(0, 0.105), (-0.091, -0.0525), (0.091, -0.0525)]):
        parts.append(_trim(f"roller_{i}", (x - 0.046, y, 0.042), (0.006, 0.008), IVORY))
    for i, x in enumerate((-0.21, 0.21)):
        for k, y in enumerate((-0.136, 0.159)):
            parts.append(Part(f"foot_{i}_{k}", (x, y, 0.003), (0.017, 0.006), _SEAL, bevel=0.001))
    for i in range(14):
        parts.append(
            _trim(
                f"vent_{i}",
                (0.2595, 0.010 + i * 0.011, 0.208),
                (0.002, 0.005, 0.075),
                _SEAL,
                bevel=0.0006,
            )
        )
    for i in range(7):
        parts.append(
            _trim(
                f"exhaust_{i}",
                (-0.15, 0.175, 0.19 + i * 0.008),
                (0.074, 0.002, 0.003),
                _LINER,
                bevel=0.0007,
            )
        )
    sites = [
        Site("handle", "pull", ("grasp", "pull", "close")),
        Site("tray", "floor", ("place",), (0, 0, 1)),
    ]
    centers = [(0.203 + (i % 3 - 1) * 0.027, 0.204 - (i // 3) * 0.032) for i in range(12)]
    marks = _controls(
        parts,
        joints,
        sites,
        MICROWAVE_KEYS,
        [*centers, (0.181, 0.069), (0.225, 0.069)],
        -0.203,
        (0.023, 0.024),
    )
    return Asset("microwave", parts, joints, markings=marks, sites=sites)


def dishwasher(*, finish=STEEL):
    """Two independently sliding wire baskets on a stainless tub with a drop front."""
    parts = [p for p in _base(finish) if not p.name.startswith("indicator_")]
    door = _drop_door(parts, finish)
    joints = [door]
    sites = [Site("handle", "pull", ("grasp", "pull", "close"))]
    parts.extend(
        [
            Part("top", (0, 0, 0.883), (0.6, 0.6, 0.034), STONE, bevel=0.004),
            _trim("recess", (0, -0.301, 0.825), (0.556, 0.004, 0.055), _SEAL),
            _trim("gasket", (0, -0.250, 0.467), (0.548, 0.004, 0.620), _SEAL, "door"),
            _trim("tub_panel", (0, -0.247, 0.467), (0.53, 0.004, 0.599), STEEL, "door"),
            _trim(
                "dispenser", (-0.117, -0.239, 0.61), (0.162, 0.012, 0.101), _ROLLER, "door", 0.004
            ),
            _trim("detergent_lid", (-0.141, -0.232, 0.61), (0.102, 0.005, 0.091), IVORY, "door"),
            _trim("catch", (-0.076, -0.232, 0.61), (0.014, 0.005, 0.051), TEAL, "door"),
            _trim("sump", (0, 0, 0.161), (0.08, 0.006), _ROLLER),
            _trim("filter", (0, 0, 0.166), (0.052, 0.004), STEEL),
            _trim("manifold", (0, 0.254, 0.478), (0.048, 0.020, 0.55), _ROLLER, bevel=0.006),
        ]
    )
    for side in (-1, 1):
        parts.append(
            _trim(
                f"channel_{side + 1}",
                (side * 0.254, -0.243, 0.46),
                (0.014, 0.004, 0.548),
                _LINER,
                "door",
            )
        )
    # A low spray arm clears the basket and door. Its second half follows the same shaft.
    parts.append(
        Part(
            "sprayer", (0, 0, 0.19), (0.402, 0.033, 0.019), _ROLLER, "spray_arm", 0.22, bevel=0.009
        )
    )
    parts.append(_trim("rotor_hub", (0, 0, 0.183), (0.029, 0.030), _ROLLER, "spray_arm"))
    for k in range(8):
        side = (-1) ** k
        parts.append(
            _trim(
                f"jet_{k}",
                (side * (0.052 + 0.043 * (k // 2)), 0.006 * side, 0.2),
                (0.003, 0.002),
                INK,
                "spray_arm",
                0.0005,
            )
        )
    for i, z in enumerate((0.235, 0.535)):
        link = ("lower_rack", "upper_rack")[i]
        # Retain flat support proxies underneath thin wirework for stable contact.
        parts.append(Part(f"basket_{i}", (0, 0.007, z), (0.534, 0.468, 0.014), _WIRE, link, 0.85))
        for j, sign in enumerate((-1, 1)):
            front = 0.007 + sign * 0.229
            parts.extend(
                [
                    Part(
                        f"side_{i}_{j}",
                        (sign * 0.262, 0.007, z + 0.054),
                        (0.01, 0.468, 0.094),
                        _WIRE,
                        link,
                        0.12,
                    ),
                    Part(
                        f"end_{i}_{j}",
                        (0, front, z + 0.054),
                        (0.514, 0.01, 0.094),
                        _WIRE,
                        link,
                        0.12,
                        visible=False,
                    ),
                    Part(
                        f"rim_{i}_{j}",
                        (0, front, z + 0.097),
                        (0.524, 0.007, 0.007),
                        _WIRE,
                        link,
                        round_axis="x",
                        collision=False,
                    ),
                    Part(
                        f"brace_{i}_{j}",
                        (0, front, z + 0.048),
                        (0.524, 0.005, 0.005),
                        _WIRE,
                        link,
                        round_axis="x",
                        collision=False,
                    ),
                    _trim(
                        f"guide_{i}_{j}",
                        (sign * 0.272, 0.006, z + 0.030),
                        (0.005, 0.486, 0.034),
                        _LINER,
                    ),
                    _trim(
                        f"runner_{i}_{j}",
                        (sign * 0.268, 0.007, z + 0.032),
                        (0.003, 0.459, 0.013),
                        STEEL,
                        link,
                    ),
                ]
            )
            for k, y in enumerate((-0.143, 0.164)):
                for label, r, x, color in [
                    ("wheel", 0.015, 0.264, _ROLLER),
                    ("axle", 0.007, 0.260, STEEL),
                ]:
                    parts.append(
                        Part(
                            f"{label}_{i}_{j}_{k}",
                            (sign * x, y, z + 0.030),
                            (0.005, 2 * r, 2 * r),
                            color,
                            link,
                            round_axis="x",
                            collision=False,
                            bevel=0.001,
                        )
                    )
            for k in range(13):
                parts.append(
                    _trim(
                        f"wire_{i}_{j}_{k}",
                        (0.042 * (k - 6), front, z + 0.048),
                        (0.00225, 0.096),
                        _WIRE,
                        link,
                        0.0008,
                    )
                )
        parts.append(
            _trim(
                f"rack_handle_{i}",
                (0, -0.222, z + 0.088),
                (0.129, 0.012, 0.026),
                _ROLLER,
                link,
                0.005,
            )
        )
        parts.append(
            _trim(f"inlay_{i}", (0, -0.228, z + 0.088), (0.104, 0.002, 0.011), STEEL, link, 0.0006)
        )
        # Keep the central loading zone free. Rear cup prongs are shorter than the plate tines.
        if i == 0:
            parts.append(
                _trim(
                    "plate_dividers",
                    (-0.056, -0.140, z + 0.063),
                    (0.364, 0.132, 0.112),
                    _WIRE,
                    link,
                )
            )
            parts.append(
                _trim("cutlery", (0.189, -0.136, z + 0.073), (0.110, 0.147, 0.132), _ROLLER, link)
            )
        else:
            parts.append(
                _trim("cup_guides", (0, 0.214, z + 0.038), (0.486, 0.032, 0.062), _WIRE, link)
            )
        joints.append(
            Joint(
                link,
                (0, -1, 0),
                0.364 if i == 0 else 0.32,
                (0, -0.222, z + 0.088),
                damping=9,
                resistance=0.9,
            )
        )
        sites.append(Site(link, f"rack_handle_{i}", ("pull", "push"), (0, -1, 0)))
    joints.append(
        Joint(
            "spray_arm",
            (0, 0, 1),
            2 * pi,
            (0.174, 0, 0.19),
            (0, 0, 0.19),
            damping=0.035,
            resistance=0.002,
        )
    )
    marks = _controls(
        parts,
        joints,
        sites,
        WASH_KEYS,
        [(x, 0.825) for x in (-0.229, -0.158, -0.087, 0.132, 0.22)],
        -0.305,
        (0.064, 0.029),
    )
    return Asset("dishwasher", parts, joints, markings=marks, sites=sites)


def oven(*, finish=STEEL):
    """Four radiant zones, two independently sliding shelves and a timed oven."""
    from .cooking import BURNERS

    old = _old_oven(finish=finish)
    parts = [
        p for p in old.parts if not p.name.startswith(("dial_", "mark_", "tray_", "indicator_"))
    ]
    joints = list(old.joints)
    sites = [Site("door", "pull", ("pull", "push"))]
    for i, key in enumerate(("lower_rack", "upper_rack")):
        z = 0.32 + 0.22 * i
        name = f"tray_{i}"
        parts.append(Part(name, (0, 0.01, z), (0.522, 0.46, 0.014), STEEL, key, 0.85, bevel=0.003))
        joints.append(Joint(key, (0, -1, 0), 0.32, (-0.215, -0.209, z), damping=9, resistance=0.9))
        sites.extend(
            [
                Site(key, name, ("pull", "push"), (-0.215 / 0.261, -0.219 / 0.23, 0)),
                Site(name, name, ("place",), (0, 0, 1)),
            ]
        )
    # Separate the four hob knobs from the two smaller oven controls.
    for key, x in zip(
        (*BURNERS, "temperature", "timer"), (-0.235, -0.16, 0.16, 0.235, -0.085, 0.085), strict=True
    ):
        radius = 0.022 if key in BURNERS else 0.018
        center = (x, -0.319, 0.825)
        name = f"dial_{BURNERS[key][0]}" if key in BURNERS else key + "_knob"
        parts.extend(
            (
                Part(
                    name,
                    center,
                    (radius * 2, 0.028, radius * 2),
                    STEEL,
                    key,
                    0.055,
                    round_axis="y",
                    bevel=0.003,
                ),
                _trim(
                    key + "_index",
                    (x, -0.334, 0.825 + 0.55 * radius),
                    (0.003, 0.002, 0.7 * radius),
                    INK,
                    key,
                    0.0005,
                ),
                Part(
                    key + "_seat",
                    (x, -0.302, 0.825),
                    (2 * radius + 0.009, 0.004, 2 * radius + 0.009),
                    INK,
                    round_axis="y",
                    collision=False,
                    bevel=0.001,
                ),
            )
        )
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                1.5 * pi,
                (x, -0.33, 0.825 + 0.75 * radius),
                center,
                damping=0.003,
                resistance=0.015,
            )
        )
        sites.append(Site(key, name, ("turn",), (0, -1, 0.75)))
    for key, (i, _) in BURNERS.items():
        x, y, _ = next(p.center for p in parts if p.name == f"zone_{i}")
        sites.append(Site("pan_" + key, "cooktop", ("place",), (x / 0.3, y / 0.3, 1)))
    for sign in (-1, 1):
        for i in range(5):
            parts.append(
                _trim(
                    f"runner_{int(sign > 0)}_{i}",
                    (sign * 0.271, 0.015, 0.235 + 0.11 * i),
                    (0.007, 0.442, 0.01),
                    _LINER,
                    bevel=0.003,
                )
            )
    parts.append(_trim("vent", (0, -0.301, 0.766), (0.534, 0.006, 0.012), INK, "door"))
    return Asset("oven", parts, joints, sites=sites)


def sink(*, finish=TEAL):
    """Deck-mounted mixer with two quarter-turn levers on 203 mm centers."""
    old = _old_sink(finish=finish)
    parts = [p for p in old.parts if not p.name.startswith(("tap_", "button_"))]
    joints = list(old.joints)
    sites = [
        Site("spout", "neck", ("turn",)),
        Site("outlet", "aerator", ("fill",), (0, 0, -1)),
        Site("basin", "basin", ("place",), (0, 0, 1)),
    ]
    for i, side in enumerate((-1, 1)):
        key = "hot" if not i else "cold"
        x = side * 0.1015
        pivot = (x, 0.205, 0.982)
        grip = (x + side * 0.057, 0.205, 0.982)
        parts.extend(
            (
                Part(f"tap_{i}", (x, 0.205, 0.932), (0.024, 0.064), STEEL, bevel=0.003),
                Part(f"hub_{i}", pivot, (0.017, 0.036), STEEL, key, 0.065, bevel=0.004),
                Part(
                    f"lever_{i}",
                    (x + side * 0.042, 0.205, 0.982),
                    (0.056, 0.016, 0.014),
                    STEEL,
                    key,
                    0.048,
                    bevel=0.006,
                ),
                _trim(
                    f"temp_{i}",
                    (x, 0.205, 1.001),
                    (0.008, 0.002),
                    RED if not i else Finish((20, 87, 166), 0.22),
                    key,
                    0,
                ),
            )
        )
        joints.append(
            Joint(key, (0, 0, -side), pi / 2, grip, pivot, damping=0.012, resistance=0.025)
        )
        sites.append(Site(key, f"lever_{i}", ("turn",), (side * 0.015 / 0.028, 0, 0)))
    parts.append(_trim("strainer", (0, 0.066, 0.6947), (0.029, 0.0005), STEEL, bevel=0))
    return Asset("sink", parts, joints, sites=sites)
