"""Refrigerators with independent hinged leaves and pull-out freezer baskets.

Dimensions describe the outer case in metres. Negative Y faces the user.
The first leaf is always the main cold compartment's functional door.
"""

from dataclasses import dataclass, replace
from functools import lru_cache

from . import elements
from .model import Asset, Finish, Joint, Part, Site

STEEL = Finish((197, 201, 205), 0.255, 0.73, "brushed")
GRAPHITE = Finish((94, 99, 104), 0.27, 0.64, "brushed")
CHAMPAGNE = Finish((191, 169, 140), 0.36, 0.72, "brushed")
PEARL = Finish((240, 238, 228), 0.24, 0.08)
SAGE = Finish((127, 166, 151), 0.21, 0.12)
BLUE = Finish((43, 68, 90), 0.22, 0.17)
OAK = Finish((168, 124, 81), 0.46, 0, "oak")
NICKEL = Finish((199, 204, 206), 0.19, 0.88, "brushed")
BRASS = Finish((222, 180, 110), 0.26, 0.8, "brushed")
SEAL = Finish((35, 39, 44), 0.72)
TRIM = Finish((61, 67, 71), 0.38, 0.4)
BLACK = Finish((13, 20, 26), 0.14, 0.31)
LINER = Finish((229, 235, 238), 0.37)
GLASS = Finish((151, 184, 187), 0.17, 0.25)
ICE = Finish((163, 223, 254), 0.18)
LIGHT = Finish((246, 251, 255), 0.2)


@dataclass(frozen=True)
class Design:
    width: float
    depth: float
    height: float
    finish: Finish
    lower: float = 0
    upper: float = 0
    split: float = 0
    drawers: int = 0
    grille: float = 0
    dispenser: bool = False
    inset: bool = False
    right: bool = False


DESIGNS = {
    "refrigerator_column": Design(0.600, 0.580, 1.960, STEEL),
    "refrigerator_top_freezer": Design(0.705, 0.685, 1.955, PEARL, upper=0.366, right=True),
    "refrigerator_bottom_freezer": Design(
        0.708, 0.692, 1.890, GRAPHITE, lower=0.585, drawers=1, right=True
    ),
    "refrigerator_french_door": Design(
        0.912, 0.690, 1.810, STEEL, lower=0.566, split=0.5, drawers=1, dispenser=True
    ),
    "refrigerator_four_door": Design(
        0.905, 0.690, 1.865, CHAMPAGNE, lower=0.715, split=0.5, inset=True
    ),
    "refrigerator_side_by_side": Design(0.898, 0.682, 1.785, GRAPHITE, split=0.5, dispenser=True),
    "refrigerator_retro": Design(0.595, 0.635, 1.865, SAGE, upper=0.302, right=True),
    "refrigerator_panel_ready": Design(
        0.700, 0.602, 2.126, OAK, lower=0.623, drawers=1, grille=0.155
    ),
    "refrigerator_undercounter": Design(0.550, 0.548, 0.842, BLUE, grille=0, right=True),
    "refrigerator_multi_zone": Design(
        0.820, 0.685, 1.905, PEARL, lower=0.722, split=0.56, drawers=2, inset=True
    ),
}


def build(name, *, right_hinge=None):
    """Keep catalog handing unless a room specifies the outer hinge edge."""
    spec = DESIGNS[name]
    if right_hinge is not None and not spec.split:
        spec = replace(spec, right=right_hinge)
    w, d, h = spec.width, spec.depth, spec.height
    front = -d / 2
    column = name == "refrigerator_column"
    retro = name == "refrigerator_retro"
    oak = spec.finish == OAK
    metal = BRASS if oak or spec.finish == BLUE else NICKEL
    frame = elements.cabinet_frame(
        width=w,
        depth=d,
        height=h,
        appliance=True,
        finish=STEEL if oak else spec.finish,
        shelves=4 if column else 0,
    )
    parts = []
    joints = []
    sites = []

    def part(
        key,
        x,
        y,
        z,
        width,
        depth,
        height,
        finish,
        link="fixed",
        *,
        edge=0.001,
        axis=None,
        mass=0,
        fixed=False,
    ):
        parts.append(
            Part(
                key,
                (x, y, z),
                (width, depth, height),
                finish,
                link,
                mass,
                collision=fixed or mass > 0,
                bevel=min(edge, min(width, depth, height) * 0.45),
                round_axis=axis,
            )
        )

    # Cold white liner and removable shelf lips. The column keeps the exact
    # Home kitchen shelf planes, pull location, masses and hinge pivot.
    for p in frame.parts:
        finish = (
            LINER
            if p.name in ("base", "back")
            else GLASS
            if p.name.startswith("shelf")
            else p.finish
        )
        parts.append(replace(p, finish=finish))

    def shelf(key, x, width, z, *, divider=False):
        if not column:
            part(
                key,
                x,
                0.03,
                z,
                width - 0.006,
                d - 0.125,
                0.034 if divider else 0.014,
                LINER if divider else GLASS,
                fixed=True,
            )
        y = front + (0.067 if column else 0.0925)
        part(key + "_lip", x, y - 0.004, z, width - 0.005, 0.009, 0.021, LINER, edge=0.003)
        part(key + "_trim", x, y - 0.009, z + 0.002, width - 0.011, 0.0015, 0.003, NICKEL)
        sites.append(Site(key + "_surface", key, ("place",), (0, 0, 1)))

    bottom = 0.101
    top = h - 0.039 - spec.grille
    low = bottom + spec.lower
    high = top - spec.upper
    if column:
        for p in frame.parts:
            if p.name.startswith("shelf"):
                shelf(p.name, 0, w - 0.04, p.center[2])
        # Two inset produce bins below the first shelf. These are fixed inserts.
        for side, sign in (("left", -1), ("right", 1)):
            x = sign * 0.139
            part(
                side + "_bin_front",
                x,
                front + 0.093,
                0.245,
                0.267,
                0.014,
                0.249,
                GLASS,
                edge=0.006,
                fixed=True,
            )
            part(side + "_bin_rim", x, front + 0.086, 0.375, 0.268, 0.031, 0.022, LINER, edge=0.008)
            part(
                side + "_bin_pull", x, front + 0.069, 0.374, 0.155, 0.008, 0.014, NICKEL, edge=0.003
            )
            part(side + "_bin_floor", x, 0.023, 0.117, 0.267, 0.449, 0.014, LINER, fixed=True)
            part(
                side + "_bin_wall",
                sign * 0.007,
                0.023,
                0.246,
                0.009,
                0.449,
                0.252,
                LINER,
                fixed=True,
            )
        for i in range(5):
            part(f"height_track_{i}", 0, d / 2 - 0.021, 0.52 + i * 0.012, 0.23, 0.008, 0.004, TRIM)
    elif name == "refrigerator_side_by_side":
        seam = w * (spec.split - 0.5)
        part(
            "mullion",
            seam,
            0.018,
            (bottom + top) / 2,
            0.029,
            d - 0.089,
            top - bottom,
            LINER,
            fixed=True,
        )
        for prefix, left, right, count in (
            ("freezer", -w / 2 + 0.019, seam - 0.015, 6),
            ("shelf", seam + 0.015, w / 2 - 0.019, 4),
        ):
            for i in range(count):
                shelf(
                    f"{prefix}_{i}",
                    (left + right) / 2,
                    right - left,
                    bottom + (top - bottom) * (i + 1) / (count + 1),
                )
    else:
        if spec.lower:
            shelf("floor_partition", 0, w - 0.038, low, divider=True)
        if spec.upper:
            shelf("ceiling_partition", 0, w - 0.038, high, divider=True)
        n = max(1, int((high - low) / 0.32))
        for i in range(1, n + 1):
            shelf(f"shelf_{i - 1}", 0, w - 0.038, low + i * (high - low) / (n + 1))
        if spec.upper > 0.38:
            shelf("freezer_shelf", 0, w - 0.038, high + spec.upper * 0.48)
        if spec.lower and not spec.drawers:
            shelf("freezer_shelf", 0, w - 0.038, bottom + spec.lower * 0.5)
    for side, k in ((-1, "left"), (1, "right")):
        part(
            k + "_liner",
            side * (w / 2 - 0.019),
            0.029,
            h / 2 + 0.032,
            0.002,
            d - 0.12,
            h - 0.14,
            LINER,
        )
        part(
            k + "_lamp",
            side * (w / 2 - 0.022),
            front + 0.135,
            high - 0.118,
            0.004,
            0.035,
            0.132,
            LIGHT,
        )
        part(
            k + "_foot",
            side * (w / 2 - 0.056),
            front + 0.067,
            0.019,
            0.05,
            0.05,
            0.038,
            TRIM,
            axis="z",
        )
    # The shallow inner door racks nest between shelves. Their depth stays
    # inside the front clearance of the shortest shelf.
    part("air_tower", 0, d / 2 - 0.034, high - 0.129, w * 0.32, 0.03, 0.17, LINER, edge=0.012)
    for i in range(7):
        part(
            f"air_slot_{i}", 0, d / 2 - 0.05, high - 0.165 + 0.012 * i, w * 0.22, 0.002, 0.005, TRIM
        )

    def grille(prefix, z, height):
        part(prefix + "_backing", 0, front + 0.012, z, w - 0.023, 0.024, height, SEAL)
        for i in range(int(height / 0.012)):
            part(
                prefix + f"_slat_{i}",
                0,
                front - 0.001,
                z - height / 2 + 0.008 + i * 0.012,
                w - 0.035,
                0.012,
                0.005,
                TRIM if not oak else NICKEL,
            )

    grille("intake", 0.048, 0.056)
    if spec.grille:
        grille("vent", top + spec.grille / 2, spec.grille - 0.004)

    def display(link, x, y, z):
        def tile(key, dx, dz, width, height, finish):
            part(link + "_" + key, x + dx, y - 0.0008, z + dz, width, 0.001, height, finish, link)

        # Two seven-segment temperature readouts, 4 and -18.
        for i, (offset, segments) in enumerate(
            ((-0.051, "bcfg"), (0.013, "g"), (0.027, "bc"), (0.046, "abcdefg"))
        ):
            for j, seg in enumerate("abcdefg"):
                if seg in segments:
                    bar = seg in "adg"
                    tile(
                        f"digit_{i}_{seg}",
                        offset + [0, 0.006, 0.006, 0, -0.006, -0.006, 0][j],
                        0.009 + [0.022, 0.011, -0.011, -0.022, -0.011, 0.011, 0][j],
                        0.010 if bar else 0.002,
                        0.002 if bar else 0.019,
                        ICE,
                    )
        for i in range(3):
            tile(f"key_{i}", 0.048 * (i - 1), -0.026, 0.023, 0.002, LIGHT)
        tile("separator", -0.009, 0.008, 0.0008, 0.047, TRIM)

    def fascia(link, x, z, width, height, face):
        def trim(key, x, y, z, w, d, h, f, **kw):
            part(link + "_" + key, x, y, z, w, d, h, f, link, **kw)

        # The inner frame and door guards travel with the insulated door.
        for i, side in enumerate((-1, 1)):
            trim(
                "channel_" + str(i),
                x + side * (width / 2 - 0.031),
                face + 0.035,
                z,
                0.016,
                0.007,
                height - 0.074,
                LINER,
                edge=0.003,
            )
        # A narrow dark gasket follows the moving panel around all four edges.
        trim("liner", x, face + 0.024, z, width - 0.022, 0.004, height - 0.023, LINER)
        trim("seal", x, face + 0.027, z, width - 0.012, 0.002, height - 0.012, SEAL)
        trim("inside", x, face + 0.030, z, width - 0.035, 0.006, height - 0.042, LINER)
        if height > 0.52 and not link.startswith("drawer"):
            for i, dz in enumerate((-0.32, 0.29)):
                base = z + dz * height
                trim(f"rack_{i}", x, face + 0.041, base, width - 0.10, 0.018, 0.01, LINER)
                trim(
                    f"guard_cap_{i}",
                    x,
                    face + 0.05,
                    base + 0.056,
                    width - 0.096,
                    0.006,
                    0.006,
                    NICKEL,
                    edge=0.002,
                )
                for k, side in enumerate((-1, 1)):
                    trim(
                        f"guard_end_{i}_{k}",
                        x + side * (width / 2 - 0.05),
                        face + 0.041,
                        base + 0.028,
                        0.008,
                        0.022,
                        0.062,
                        LINER,
                        edge=0.003,
                    )
                trim(f"rail_{i}", x, face + 0.05, base + 0.028, width - 0.10, 0.004, 0.055, GLASS)
        if oak:
            for k, sign in enumerate((-1, 1)):
                trim(
                    "stile_" + str(k),
                    x + sign * (width / 2 - 0.037),
                    face - 0.004,
                    z,
                    0.071,
                    0.009,
                    height,
                    OAK,
                )
                trim(
                    "frame_rail_" + str(k),
                    x,
                    face - 0.004,
                    z + sign * (height / 2 - 0.037),
                    width - 0.142,
                    0.009,
                    0.071,
                    replace(OAK, pattern="oak_cross"),
                )
        if link == "door" and not (retro or oak or spec.inset):
            zc = z + min(0.36 if column else 0.18, height * 0.27)
            xc = x if width < 0.51 else x + (0.095 if spec.right else -0.095)
            if spec.dispenser:
                # Raised surround, recessed dark well, paddle and drip tray.
                zc = z + 0.146
                trim("cowl", xc, face - 0.009, z, 0.205, 0.020, 0.393, TRIM, edge=0.009)
                trim("control_back", xc, face - 0.034, zc, 0.2, 0.035, 0.094, SEAL, edge=0.008)
                trim("well", xc, face - 0.020, z - 0.041, 0.179, 0.004, 0.27, BLACK)
                for k, sign in enumerate((-1, 1)):
                    trim(
                        f"bezel_{k}", xc + sign * 0.094, face - 0.033, z, 0.012, 0.033, 0.364, SEAL
                    )
                trim("paddle", xc, face - 0.026, z - 0.05, 0.069, 0.012, 0.14, NICKEL, edge=0.005)
                trim("spout", xc, face - 0.044, z + 0.083, 0.021, 0.021, 0.036, TRIM, axis="z")
                trim("tray", xc, face - 0.037, z - 0.174, 0.186, 0.046, 0.012, SEAL)
                for i in range(9):
                    trim(
                        f"tray_bar_{i}",
                        xc + (i - 4) * 0.018,
                        face - 0.042,
                        z - 0.167,
                        0.006,
                        0.033,
                        0.002,
                        NICKEL,
                    )
            y = face - (0.056 if spec.dispenser else 0.006)
            trim("display_rim", xc, y + 0.004, zc, 0.188, 0.006, 0.095, TRIM, edge=0.002)
            trim("display", xc, y + 0.003, zc, 0.179, 0.006, 0.087, BLACK, edge=0.002)
            display(link, xc, y, zc)
        if column:
            for i, k in enumerate((-1, 1)):
                trim(
                    f"collar_{i}",
                    0.236,
                    face - 0.004,
                    z + k * 0.22,
                    0.027,
                    0.009,
                    0.027,
                    TRIM,
                    axis="y",
                )
                trim(
                    f"edge_{i}",
                    k * (width / 2 - 0.004),
                    face,
                    z,
                    0.004,
                    0.003,
                    height - 0.012,
                    NICKEL,
                )
            # A separate inset service fascia and trim follow the main hinge.
            trim("service", 0, face - 0.001, 0.267, width - 0.012, 0.003, 0.313, GRAPHITE)
            trim("service_reveal", 0, face - 0.002, 0.431, width - 0.009, 0.005, 0.013, SEAL)
            trim(
                "service_lip",
                0,
                face - 0.006,
                0.419,
                width - 0.016,
                0.014,
                0.011,
                NICKEL,
                edge=0.004,
            )
        if retro:
            trim("crest", x, face - 0.005, z + height * 0.24, 0.11, 0.01, 0.023, NICKEL, edge=0.004)
            trim("inlay", x, face - 0.011, z + height * 0.24, 0.084, 0.003, 0.01, SEAL)
        if spec.inset:
            trim(
                "reveal", x, face - 0.001, z - height / 2 + 0.023, width - 0.015, 0.004, 0.039, TRIM
            )
            trim(
                "lip", x, face - 0.004, z - height / 2 + 0.040, width - 0.012, 0.008, 0.006, NICKEL
            )

    def leaf(link, x, width, lo, hi, sign):
        height = hi - lo
        z = (hi + lo) / 2
        y = front + 0.019
        side = sign * (width / 2 - max(0.096 if spec.split else 0.060, width - 0.574))
        length = min(
            height * 0.55, 0.27 if retro else 0.685 if oak else 0.47 if spec.split else 0.52
        )
        # Place grips near waist height on tall fronts, toward the dividing
        # seam on short fresh-food doors. Keep both mounts on the panel.
        grip = z
        if link.startswith("door") and not column:
            grip = min(hi - length / 2 - 0.046, max(lo + length / 2 + 0.046, 1.085))
        handle = (x + side, front - (0.061 if oak else 0.050), grip)
        if column:
            from .catalog import storage

            original = storage(appliance=True, height=h, finish=STEEL)
            joints.extend(original.joints)
            for p in original.parts:
                if p.link != "door" or p.name.startswith(("door_light", "door_display")):
                    continue
                parts.append(
                    replace(
                        p,
                        finish=metal if p.name != "door_panel" else STEEL,
                        round_axis="z" if p.name == "door_pull" else p.round_axis,
                    )
                )
        else:
            joints.append(
                Joint(
                    link,
                    (0, 0, -sign),
                    1.48,
                    handle,
                    (x - sign * width / 2, y, z),
                    damping=1.35,
                    resistance=0.18,
                )
            )
            part(
                link + "_panel",
                x,
                y,
                z,
                width,
                0.022,
                height,
                spec.finish,
                link,
                mass=round(width * height * 13, 3),
                edge=0.009 if retro else 0.004,
            )
            part(
                link + "_pull",
                *handle,
                0.020,
                0.020,
                length,
                metal,
                link,
                mass=0.16,
                axis="z",
                edge=0.002,
            )
            for i, k in enumerate((-1, 1)):
                collar_z = grip + k * (length / 2 - 0.018)
                part(
                    f"{link}_socket_{i}",
                    handle[0],
                    front + 0.003,
                    collar_z,
                    0.027,
                    0.013,
                    0.027,
                    TRIM,
                    link,
                    axis="y",
                )
                part(
                    f"{link}_ferrule_{i}",
                    handle[0],
                    front - 0.004,
                    collar_z,
                    0.024,
                    0.006,
                    0.024,
                    metal,
                    link,
                    axis="y",
                )
                part(
                    f"{link}_cap_{i}",
                    handle[0],
                    handle[1],
                    grip + k * (length / 2),
                    0.018,
                    0.018,
                    0.003,
                    TRIM if not retro else metal,
                    link,
                    axis="z",
                )
                part(
                    link + f"_mount_{i}",
                    handle[0],
                    front - (0.023 if oak else 0.018),
                    grip + k * (length / 2 - 0.018),
                    0.017,
                    0.064 if oak else 0.053,
                    0.017,
                    metal,
                    link,
                    mass=0.04,
                    axis="y",
                )
        sites.append(Site(link + "_handle", link + "_pull", ("grasp", "pull", "close")))
        fascia(link, x, z, width, height, front + 0.008)

    def doors(prefix, lo, hi):
        if spec.split:
            seam = w * (spec.split - 0.5)
            leaf(prefix, (seam - w / 2) / 2, w * spec.split - 0.008, lo, hi, 1)
            leaf(prefix + "_right", (seam + w / 2) / 2, w * (1 - spec.split) - 0.008, lo, hi, -1)
        else:
            leaf(prefix, 0, w - 0.008, lo, hi, -1 if spec.right else 1)

    doors("door", low, high)
    if spec.upper:
        doors("freezer", high + 0.008, top)
    if spec.lower and not spec.drawers:
        doors("freezer", bottom, low - 0.008)
    for i in range(spec.drawers):
        link = f"drawer_{i}"
        height = spec.lower / spec.drawers - 0.008
        z = bottom + i * (height + 0.008) + height / 2
        handle = (0, front - 0.045, z + height * 0.23)
        joints.append(Joint(link, (0, -1, 0), d * 0.66, handle, damping=12, resistance=1.4))
        part(
            link + "_panel",
            0,
            front + 0.019,
            z,
            w - 0.008,
            0.022,
            height,
            spec.finish,
            link,
            mass=3,
            edge=0.005,
        )
        part(link + "_pull", *handle, w * 0.70, 0.022, 0.022, metal, link, mass=0.21, axis="x")
        for k, side in enumerate((-1, 1)):
            part(
                link + f"_post_{k}",
                side * w * 0.32,
                front - 0.015,
                handle[2],
                0.018,
                0.047,
                0.018,
                metal,
                link,
                mass=0.06,
                axis="y",
            )
            part(
                link + f"_wall_{k}",
                side * (w / 2 - 0.042),
                0.015,
                z,
                0.016,
                d - 0.129,
                height - 0.092,
                LINER,
                link,
                mass=0.36,
            )
            part(
                link + f"_runner_{k}",
                side * (w / 2 - 0.029),
                0.015,
                z - 0.04,
                0.01,
                d - 0.14,
                0.027,
                STEEL,
                link,
            )
        part(
            link + "_bottom",
            0,
            0.015,
            z - height / 2 + 0.04,
            w - 0.067,
            d - 0.129,
            0.012,
            LINER,
            link,
            mass=0.68,
        )
        part(
            link + "_back",
            0,
            d / 2 - 0.055,
            z,
            w - 0.10,
            0.012,
            height - 0.088,
            LINER,
            link,
            mass=0.35,
        )
        sites.append(Site(link + "_handle", link + "_pull", ("grasp", "pull", "close")))
        fascia(link, 0, z, w - 0.008, height, front + 0.008)
    return Asset(name, parts, joints, sites=sites)


def finish_mesh(mesh, part):
    """Project tiled, metre-scaled appliance finishes onto case and door panels."""
    import numpy as np
    import trimesh as tm

    f = part.finish
    # Project each triangle separately so grain on the edge returns doesn't stretch.
    triangles = mesh.faces.ravel()
    vertices = mesh.vertices[triangles]
    normals = mesh.vertex_normals[triangles]
    axes = np.repeat(np.argmax(abs(mesh.face_normals), axis=1), 3)
    xyz = vertices + part.center
    uv = np.column_stack(
        (np.where(axes == 0, xyz[:, 1], xyz[:, 0]), np.where(axes == 2, xyz[:, 1], xyz[:, 2]))
    )
    if f.pattern == "oak_cross":
        uv = uv[:, ::-1]
    surface = tm.Trimesh(
        vertices, np.arange(len(vertices)).reshape(-1, 3), vertex_normals=normals, process=False
    )
    return surface, _material(f), uv / ((0.62, 0.19) if f.pattern == "brushed" else (0.52, 0.79))


@lru_cache(maxsize=16)
def _material(f):
    import numpy as np
    import trimesh as tm
    from PIL import Image

    rng = np.random.default_rng(1853)
    size = 256
    y, x = np.mgrid[:size, :size] * (2 * np.pi / size)

    def noise(w, h):
        samples = Image.fromarray(rng.normal(size=(h, w)).astype("f"))
        return np.asarray(samples.resize((size, size), Image.Resampling.BICUBIC))

    if f.pattern in ("oak", "oak_cross"):
        warp = 2 * np.sin(y) + 0.6 * np.cos(3 * y + x) + 0.22 * noise(9, 5)
        rings = np.sin(17 * x + warp + 3 * np.cos(3 * x + y))
        grain = 0.44 * rings + 0.42 * noise(115, 6) + 0.34 * noise(28, 4) + 0.25 * noise(256, 17)
        contrast, relief = 0.135, 5
    elif f.pattern == "brushed":
        grain = 0.67 * noise(5, 256) + 0.25 * noise(16, 85) + 0.12 * noise(128, 256)
        contrast, relief = 0.021, 1.2
    else:
        grain = noise(170, 170)
        contrast, relief = 0.009, 1
    base = (1 + contrast * grain[:, :, None]) * f.rgb
    rough = 255 * f.roughness * (1 + contrast * 2.2 * grain)
    packed = np.stack([np.full_like(x, 255), rough, np.full_like(x, 255 * f.metal)], axis=-1)
    dy, dx = np.gradient(grain)
    normal = np.stack([128 - relief * dx, 128 + relief * dy, np.full_like(x, 255)], axis=-1)

    def image(data):
        return Image.fromarray(data.clip(0, 255).astype("uint8"))

    return tm.visual.material.PBRMaterial(
        baseColorTexture=image(base),
        metallicRoughnessTexture=image(packed),
        normalTexture=image(normal),
        roughnessFactor=1.0,
        metallicFactor=1.0,
    )
