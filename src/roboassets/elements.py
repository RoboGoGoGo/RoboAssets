"""Reusable furniture elements. Each generator produces an ordinary Asset."""

from .finishes import BRASS, INK, IVORY, OAK, RAIL, STEEL, STONE, TEAL
from .model import Asset, Joint, Part
from .scene import Place


def board(*, width=0.56, depth=0.48, thickness=0.018, finish=RAIL):
    """A horizontal board with its lower face at Z=0."""
    return Asset(
        "board",
        [Part("top", (0, 0, thickness / 2), (width, depth, thickness), finish, bevel=0.002)],
    )


def cabinet_frame(*, width=0.6, depth=0.58, height=0.9, finish=TEAL, appliance=False, shelves=0):
    """Open case with optional evenly spaced shelves, front facing negative Y."""
    w, d, h = width, depth, height
    if not (
        0.35 <= w <= 1.25
        and 0.32 <= d <= 1
        and 0.4 <= h <= 2.4
        and type(shelves) is int
        and 0 <= shelves <= 12
    ):
        raise ValueError("Invalid case dimensions or shelf count")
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

    return Asset("cabinet_frame", parts)


def door(*, width=0.6, height=0.76, finish=TEAL, side="left", appliance=False, pull_height=None):
    """Hinged front. Origin is the bottom center of the opening on its front plane."""
    if side not in ("left", "right"):
        raise ValueError("Choose left or right hinge")
    return _front(width, height, finish, None, appliance, side, pull_height)


def drawer(*, width=0.6, depth=0.58, height=0.18, finish=TEAL):
    """Sliding drawer. Origin is the bottom center of the opening at full case depth center."""
    if not 0.32 <= depth <= 1:
        raise ValueError("Invalid drawer depth")
    return _front(width, height, finish, depth, False, "left")


def _front(w, height, finish, d, appliance, side, pull_height=None):
    if not (0.35 <= w <= 1.25 and 0.108 <= height <= 2.4):
        raise ValueError("Invalid front dimensions")
    drawers = d is not None
    link = "slide" if drawers else "hinge"
    z = height / 2
    y = -d / 2 if drawers else 0
    parts = []
    joints = []

    def add(name, center, size, mat, mass=0.0, bevel=0.002):
        parts.append(
            Part(
                name,
                center,
                size,
                mat,
                link,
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
        sign = 1 if side == "left" else -1
        x = sign * (w / 2 - 0.064)
        length = min(height * 0.58, 0.48 if appliance else 0.21)
        pull_z = z if pull_height is None else pull_height
        if not length / 2 <= pull_z <= height - length / 2:
            raise ValueError("Pull must fit within the door")
        handle = (x, y - 0.044, pull_z)
        joints.append(
            Joint(
                link,
                (0, 0, -sign),
                1.48,
                handle,
                (sign * (-w / 2 + 0.004), y + 0.019, z),
                damping=1.35,
                resistance=0.12,
            )
        )
        add("pull", handle, (0.02, 0.02, length), STEEL if appliance else BRASS, 0.13, 0.007)
        for s, end in ((-1, "a"), (1, "b")):
            add(
                "mount_" + end,
                (x, y - 0.014, pull_z + s * (length / 2 - 0.02)),
                (0.015, 0.042, 0.015),
                STEEL if appliance else BRASS,
            )
            add(
                "hinge_" + end,
                (sign * (-w / 2 + 0.009), y, z + s * height * 0.34),
                (0.008, 0.055),
                STEEL,
            )
        if appliance:
            add("display", (-sign * w * 0.15, y + 0.005, z + 0.18), (0.15, 0.008, 0.08), INK)
            for j in range(4):
                add(
                    f"light_{j}",
                    (-sign * w * 0.15 - 0.045 + 0.03 * j, y, z + 0.18),
                    (0.014, 0.003, 0.014),
                    IVORY if j < 3 else TEAL,
                    bevel=0.001,
                )

    return Asset("drawer" if drawers else "door", parts, joints)


def sideboard_parts(*, width=1.08, depth=0.58, height=0.90, finish=TEAL):
    """An editable list of local components for the sideboard."""
    if not (0.70 <= width <= 1.25 and 0.70 <= height <= 1.38):
        raise ValueError("Invalid sideboard dimensions")
    frame = cabinet_frame(width=width, depth=depth, height=height, finish=finish)
    box = drawer(width=width, depth=depth, height=0.19, finish=finish)
    shelf = board(width=width - 0.04, depth=depth - 0.09)
    components = [
        frame,
        Place("drawer", box, (0, 0, 0.101)),
        Place("shelf", shelf, (0, 0.022, 0.296)),
    ]
    for side, sign in (("left", -1), ("right", 1)):
        front = door(width=width / 2, height=height - 0.34, finish=finish, side=side)
        components.append(Place(side + "_door", front, (sign * width / 4, -depth / 2, 0.299)))
    return components
