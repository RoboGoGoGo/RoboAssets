"""Furniture and desktop fixtures with accessible support surfaces."""

from .finishes import BRASS, INK, IVORY, OAK, RAIL, STEEL, TEAL
from .household import keycaps
from .model import Asset, Finish, Joint, Part

_SCREEN = Finish((26, 43, 58), 0.16, 0.2)
_FABRIC = Finish((100, 126, 123), 0.92)


def _detail(name, center, size, finish, link="fixed", bevel=0):
    return Part(name, center, size, finish, link, bevel=bevel, collision=False)


def desk(*, width=1.6, depth=0.76, height=0.75, finish=RAIL):
    """Trestle desk with a sliding keyboard tray and cable channel."""
    w, d, h = width, depth, height
    if not (1.0 <= w <= 2.4 and 0.55 <= d <= 1.1 and 0.62 <= h <= 1.25):
        raise ValueError("Invalid desk dimensions")
    parts = [
        Part("top", (0, 0, h - 0.018), (w, d, 0.036), finish, bevel=0.006),
        Part("channel", (0, d / 2 - 0.078, h - 0.076), (w - 0.23, 0.07, 0.08), INK, bevel=0.005),
    ]
    for i, s in enumerate((-1, 1)):
        x = s * (w / 2 - 0.089)
        parts.extend(
            [
                Part(f"foot_{i}", (x, 0, 0.019), (0.078, d - 0.092, 0.038), INK, bevel=0.009),
                Part(
                    f"post_{i}", (x, 0, (h + 0.002) / 2), (0.07, 0.106, h - 0.074), INK, bevel=0.006
                ),
                _detail(
                    f"sleeve_{i}",
                    (x, 0, h * 0.25 + 0.019),
                    (0.078, 0.114, h * 0.5 - 0.038),
                    STEEL,
                    bevel=0.004,
                ),
                _detail(
                    f"runner_{i}",
                    (s * 0.323, -d / 2 + 0.19, h - 0.084),
                    (0.014, 0.35, 0.096),
                    STEEL,
                ),
            ]
        )
    y = -d / 2 + 0.178
    handle = (0, y - 0.178, h - 0.112)
    parts.extend(
        [
            Part(
                "tray", (0, y, h - 0.123), (0.63, 0.336, 0.018), finish, "slide", 1.8, bevel=0.004
            ),
            Part("lip", handle, (0.626, 0.02, 0.04), INK, "slide", 0.28, bevel=0.005),
            Part("stop", (0, y + 0.16, h - 0.099), (0.624, 0.014, 0.03), INK, "slide", 0.10),
        ]
    )
    return Asset(
        "desk", parts, [Joint("slide", (0, -1, 0), 0.268, handle, damping=13, resistance=1.0)]
    )


def chair(*, finish=_FABRIC):
    """Stationary upholstered chair with a solid seat and back."""
    parts = [
        Part("seat", (0, 0, 0.445), (0.474, 0.446, 0.064), finish, bevel=0.026),
        Part("frame", (0, 0, 0.397), (0.44, 0.406, 0.032), RAIL, bevel=0.009),
        Part("back", (0, 0.221, 0.723), (0.464, 0.058, 0.289), finish, bevel=0.024),
    ]
    for i in range(4):
        x = 0.181 * (1 if i % 2 else -1)
        y = 0.165 * (1 if i > 1 else -1)
        parts.extend(
            [
                Part(f"leg_{i}", (x, y, 0.1905), (0.042, 0.042, 0.381), OAK, bevel=0.005),
                _detail(f"foot_{i}", (x, y, 0.016), (0.044, 0.044, 0.032), BRASS, bevel=0.005),
            ]
        )
        if i > 1:
            parts.append(
                Part(f"upright_{i}", (x, 0.239, 0.488), (0.038, 0.032, 0.182), OAK, bevel=0.004)
            )
            parts.append(Part(f"bracket_{i}", (x, 0.208, 0.398), (0.038, 0.09, 0.025), OAK))
    return Asset("chair", parts)


def laptop(*, finish=STEEL):
    """Anchored laptop with a hinged screen. The interaction point is on the front edge."""
    handle = (0, -0.108, 0.022)
    parts = [
        Part("base", (0, 0, 0.007), (0.334, 0.228, 0.014), finish, bevel=0.005),
        *keycaps(0.015, 0.034, 1, "fixed"),
        _detail("trackpad", (0, -0.062, 0.014), (0.121, 0.071, 0.001), _SCREEN),
        Part("panel", (0, 0, 0.022), (0.334, 0.226, 0.008), finish, "lid", 0.46, bevel=0.003),
        _detail("bezel", (0, 0, 0.0179), (0.329, 0.221, 0.001), INK, "lid"),
        _detail("screen", (0, 0.002, 0.0173), (0.312, 0.194, 0.001), _SCREEN, "lid"),
        _detail("camera", (0, -0.103, 0.017), (0.002, 0.001), STEEL, "lid"),
        _detail("badge", (0, 0, 0.026), (0.026, 0.026, 0.001), INK, "lid"),
    ]
    for i, x in enumerate((-0.123, 0.123)):
        parts.append(
            _detail(f"hinge_{i}", (x, 0.109, 0.015), (0.055, 0.011, 0.012), INK, bevel=0.003)
        )
    return Asset(
        "laptop",
        parts,
        [Joint("lid", (-1, 0, 0), 1.93, handle, (0, 0.111, 0.022), damping=0.26, resistance=0.14)],
    )


def monitor(*, finish=INK):
    """Desktop display on a rotating stand."""
    parts = [
        Part("foot", (0, 0, 0.011), (0.262, 0.205, 0.022), finish, bevel=0.009),
        Part("bearing", (0, 0.045, 0.036), (0.044, 0.028), STEEL, bevel=0.003),
        Part("post", (0, 0.045, 0.169), (0.056, 0.044, 0.238), finish, "swivel", 0.38, bevel=0.006),
        Part("bracket", (0, 0.014, 0.249), (0.11, 0.025, 0.132), STEEL, "swivel", 0.21),
        Part(
            "panel", (0, -0.017, 0.295), (0.544, 0.042, 0.324), finish, "swivel", 2.42, bevel=0.006
        ),
        _detail("screen", (0, -0.038, 0.30), (0.519, 0.002, 0.293), _SCREEN, "swivel"),
        _detail("led", (0.233, -0.039, 0.144), (0.014, 0.003, 0.004), TEAL, "swivel"),
    ]
    return Asset(
        "monitor",
        parts,
        [
            Joint(
                "swivel",
                (0, 0, 1),
                0.79,
                (0.266, -0.02, 0.295),
                (0, 0.045, 0.05),
                damping=0.34,
                resistance=0.065,
            )
        ],
    )


def lamp(*, finish=TEAL):
    """Swing-arm reading lamp. The shade is a passive visual surface."""
    shade = Part.revolved(
        "shade",
        [
            (0, 0.324),
            (0.067, 0.324),
            (0.069, 0.329),
            (0.047, 0.398),
            (0.039, 0.409),
            (0.022, 0.414),
            (0, 0.414),
        ],
        finish,
        "arm",
        xy=(0, -0.18),
    )
    parts = [
        Part("base", (0, 0, 0.016), (0.093, 0.032), finish, bevel=0.007),
        Part("collar", (0, 0, 0.046), (0.023, 0.028), BRASS, bevel=0.003),
        Part("stem", (0, 0, 0.242), (0.009, 0.364), BRASS, "arm", 0.27, bevel=0.002),
        Part("bar", (0, -0.09, 0.431), (0.018, 0.208, 0.018), BRASS, "arm", 0.14, bevel=0.004),
        Part("socket", (0, -0.18, 0.418), (0.018, 0.03), INK, "arm", 0.04),
        Part("hood", (0, -0.18, 0.369), (0.069, 0.09), finish, "arm", 0.21, visible=False),
        shade,
        _detail("diffuser", (0, -0.18, 0.324), (0.062, 0.003), IVORY, "arm"),
        _detail("switch", (0, -0.052, 0.033), (0.012, 0.009), BRASS, bevel=0.002),
    ]
    return Asset(
        "lamp",
        parts,
        [
            Joint(
                "arm",
                (0, 0, 1),
                1.35,
                (0, -0.145, 0.431),
                (0, 0, 0.06),
                damping=0.11,
                resistance=0.016,
            )
        ],
    )


def chest(*, finish=TEAL):
    """Fixed hinged storage chest with a recessed floor and two front clasps."""
    handle = (0, -0.129, 0.151)
    parts = [
        Part("bottom", (0, 0, 0.009), (0.39, 0.26, 0.018), finish, bevel=0.003),
        Part("lid", (0, 0, 0.151), (0.39, 0.26, 0.026), finish, "lid", 0.64, bevel=0.005),
        _detail("lining", (0, 0, 0.138), (0.352, 0.218, 0.004), INK, "lid"),
        _detail("inset", (0, 0, 0.164), (0.344, 0.213, 0.004), RAIL, "lid", 0.001),
    ]
    for i, s in enumerate((-1, 1)):
        parts.extend(
            [
                Part(f"side_{i}", (0.187 * s, 0, 0.077), (0.016, 0.26, 0.118), finish),
                Part(f"wall_{i}", (0, 0.122 * s, 0.077), (0.358, 0.016, 0.118), finish),
                _detail(
                    f"clasp_{i}",
                    (0.123 * s, -0.131, 0.114),
                    (0.033, 0.007, 0.04),
                    BRASS,
                    bevel=0.002,
                ),
                _detail(
                    f"catch_{i}",
                    (0.123 * s, -0.132, 0.149),
                    (0.033, 0.006, 0.023),
                    BRASS,
                    "lid",
                    0.002,
                ),
                _detail(
                    f"hinge_{i}",
                    (0.127 * s, 0.131, 0.139),
                    (0.058, 0.014, 0.029),
                    BRASS,
                    bevel=0.004,
                ),
            ]
        )
    return Asset(
        "chest",
        parts,
        [Joint("lid", (-1, 0, 0), 1.69, handle, (0, 0.13, 0.151), damping=0.44, resistance=0.08)],
    )
