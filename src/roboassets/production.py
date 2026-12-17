"""Floor equipment with 800 mm transfer decks and independent linear axes."""

from . import construction as c
from .construction import Block as B
from .construction import Motion, feet, rim, rod, row
from .displays import Display


def _line():
    designs = {}
    add = c.register(designs, "factory", "transfer_line")
    for name, w in (
        ("roller_infeed", 1200),
        ("belt_conveyor", 1500),
        ("rail_conveyor", 1100),
        ("weigh_conveyor", 850),
        ("vision_conveyor", 1000),
        ("reject_conveyor", 940),
        ("pallet_shuttle", 1400),
        ("tunnel_conveyor", 1600),
        ("index_conveyor", 1250),
        ("carton_sealer", 1050),
        ("ball_transfer", 900),
        ("pack_out", 1200),
    ):
        parts = [
            *feet(c.iron, w - 150, 590, 685, 60),
            *row(2, 530, B(c.steel, w - 270, 40, 48, z=155), "y"),
            B(c.teal, w, 640, 65, z=685),
        ]
        if name == "roller_infeed":
            parts.extend(row(16, 75, rod(c.steel, "y", 580, 50, z=750)))
            parts.extend(row(2, 610, B(c.iron, w, 30, 65, z=750), "y"))
            parts.append(B(c.yellow, 210, 68, 72, y=-354, z=690, name="top"))
        elif name == "rail_conveyor":
            parts.extend(row(2, 340, B(c.rubber, w, 90, 50, z=750), "y"))
            parts.extend(row(2, 520, B(c.steel, w, 64, 94, z=750), "y"))
        elif name == "ball_transfer":
            for x in range(-360, 361, 90):
                parts.extend(row(6, 90, rod(c.steel, "z", 50, 52, x=x, z=750), "y"))
            parts.append(B(c.yellow, 320, 62, 40, y=-289, z=750, name="top"))
        elif name == "pallet_shuttle":
            parts.extend(row(2, 360, B(c.steel, w, 54, 24, z=750), "y"))
            parts.append(
                Motion(
                    "shuttle",
                    (1, 0, 0),
                    740,
                    3200,
                    (
                        B(c.orange, 110, 45, 40, -370, -295, 779),
                        B(c.iron, 560, 545, 26, -370, 0, 774),
                        *rim(c.orange, 550, 535, 18, 16, x=-370, z=800),
                    ),
                    0.8,
                )
            )
        else:
            surface = {"weigh_conveyor": c.steel, "pack_out": c.wood}.get(name, c.rubber)
            parts.append(
                B(
                    surface,
                    w,
                    540,
                    50,
                    z=750,
                    name="bed"
                    if name
                    in ("vision_conveyor", "carton_sealer", "tunnel_conveyor", "index_conveyor")
                    else "top",
                )
            )
            if name == "weigh_conveyor":
                parts.extend(
                    [
                        B(c.iron, 44, 42, 410, y=293, z=750),
                        B(c.steel, 270, 65, 166, y=290, z=1160),
                        B(c.glass, 208, 8, 100, y=253.5, z=1198),
                    ]
                )
            if name in ("vision_conveyor", "carton_sealer", "tunnel_conveyor"):
                length = {"vision_conveyor": 90, "carton_sealer": 180, "tunnel_conveyor": 1230}[
                    name
                ]
                parts.extend(row(2, 594, B(c.teal, length, 44, 690, z=750), "y"))
                parts.append(B(c.teal, length, 640, 82, z=1440, name="top"))
                if name == "vision_conveyor":
                    parts.extend(
                        [
                            B(c.iron, 145, 180, 116, z=1324),
                            rod(c.glass, "z", 58, 74, z=1266),
                            *row(2, 350, B(c.white, 80, 160, 38, z=1402), "y"),
                        ]
                    )
                elif name == "carton_sealer":
                    parts.extend(
                        [
                            B(c.steel, 112, 90, 294, z=1146),
                            B(c.orange, 675, 110, 72, z=1074),
                            *row(2, 510, rod(c.iron, "y", 98, 102, z=972)),
                            rod(c.yellow, "y", 64, 230, x=210, z=1146),
                        ]
                    )
                else:
                    parts.extend(row(8, 129, B(c.iron, 66, 12, 255, y=-325, z=987)))
            if name == "reject_conveyor":
                parts.extend(
                    [
                        B(c.iron, 380, 44, 275, y=296, z=750),
                        B(c.steel, 110, 320, 105, y=478, z=878),
                        Motion(
                            "pusher",
                            (0, -1, 0),
                            410,
                            1400,
                            (
                                B(c.orange, 345, 24, 152, y=257, z=834),
                                B(c.iron, 64, 44, 60, y=247, z=986),
                            ),
                            0.25,
                        ),
                    ]
                )
            if name == "index_conveyor":
                parts.extend(
                    [
                        *row(2, 590, B(c.steel, w, 45, 60, z=750), "y"),
                        *row(6, 208, B(c.orange, 18, 520, 26, z=800)),
                        B(c.iron, 80, 70, 62, x=400, y=-355, z=685, name="top"),
                    ]
                )
            if name == "pack_out":
                parts.extend(
                    [
                        B(c.iron, w, 44, 435, y=295, z=750),
                        *row(3, 350, B(c.teal, 270, 130, 98, y=208, z=995)),
                    ]
                )
        add(name, 0, "transfer inspect", *parts)
    return designs


def _machines():
    designs = {}
    add = c.register(designs, "machine_shop", "machine_tools")
    for name, w, d in (
        ("cnc_mill", 1550, 1080),
        ("edm_station", 1220, 960),
        ("surface_grinder", 1320, 850),
        ("pillar_drill", 670, 770),
        ("cnc_router", 1980, 1290),
        ("gantry_inspector", 1250, 910),
        ("fiber_marker", 840, 650),
        ("broach_station", 895, 860),
        ("pcb_router", 960, 740),
        ("gantry_dispenser", 1470, 990),
    ):
        gantry = name in ("cnc_router", "gantry_inspector", "pcb_router", "gantry_dispenser")
        parts = [
            B(c.iron, w - 100, d - 90, 130),
            B(c.teal, w, d, 480, z=130),
            B(c.steel, w, d, 105, z=610),
            *row(5, 36, B(c.iron, w * 0.31, 12, 12, x=-w * 0.22, y=-d / 2 - 6, z=375), "z"),
            B(c.iron, 235, 36, 186, w * 0.26, -d / 2 - 18, 317),
            B(c.glass, 175, 9, 90, w * 0.26, -d / 2 - 40.5, 393),
            *row(3, 62, rod(c.orange, "y", 21, 31, w * 0.26, -d / 2 - 46.5, 335)),
        ]
        span = w - 325
        depth = d - 370
        if gantry:
            parts.extend(
                [
                    *row(2, w - 125, B(c.iron, 108, 225, 720, z=715)),
                    B(c.teal, w, 220, 180, z=1435),
                    B(c.steel, span, depth, 90, z=715),
                ]
            )
            for x in (-span * 0.36, 0, span * 0.36):
                parts.append(B(c.iron, 25, depth, 8, x=x, z=805))
            x = -span * 0.32
            moving = [B(c.orange, 98, 58, 66, x, -129, 1220), B(c.iron, 188, 200, 328, x, 0, 1107)]
            if name == "gantry_inspector":
                moving.extend(
                    [rod(c.steel, "z", 153, 48, x=x, z=954), rod(c.red, "z", 69, 17, x=x, z=885)]
                )
            elif name == "gantry_dispenser":
                moving.extend(
                    [
                        *row(2, 95, rod(c.white, "z", 175, 78, x=x, z=932)),
                        *row(2, 95, rod(c.brass, "z", 70, 22, x=x, z=862)),
                    ]
                )
            elif name == "pcb_router":
                moving.extend(row(3, 59, rod(c.steel, "z", 143, 49, x=x, z=964)))
                moving.extend(row(3, 59, rod(c.iron, "z", 54, 12, x=x, z=910)))
            else:
                moving.extend(
                    [rod(c.steel, "z", 161, 139, x=x, z=946), rod(c.iron, "z", 87, 42, x=x, z=859)]
                )
            parts.append(Motion("carriage", (1, 0, 0), span * 0.64, 3300, tuple(moving), 0.65))
        else:
            parts.extend(
                [
                    B(c.iron, 320, 200, 775, y=d / 2 - 100, z=715),
                    B(c.teal, 354, d / 2 + 154, 210, y=d / 4 - 77, z=1490),
                ]
            )
            if name == "surface_grinder":
                parts.extend([B(c.steel, 138, 240, 218, z=1272), rod(c.iron, "x", 218, 295, z=977)])
            elif name == "fiber_marker":
                parts.extend([B(c.iron, 208, 185, 203, z=1287), rod(c.glass, "z", 68, 140, z=1219)])
            else:
                count = {"broach_station": 4, "edm_station": 2}.get(name, 1)
                parts.extend(
                    row(count, 78, rod(c.steel, "z", 268, 65 if count > 1 else 142, z=1222))
                )
                parts.extend(
                    row(count, 78, rod(c.brass if count == 2 else c.iron, "z", 186, 27, z=1036))
                )
                if name == "cnc_mill":
                    parts.extend(row(2, w - 60, B(c.teal, 60, d, 1040, z=715)))
                    parts.extend(
                        row(2, w / 2 + 117, B(c.teal, w / 2 - 237, 65, 1040, y=d / 2 - 32.5, z=715))
                    )
            y = -115
            moving = [
                rod(c.iron, "y", 65, 90, y=y - depth / 2 - 32.5, z=745),
                B(c.steel, span, depth, 111, y=y, z=715),
                *row(5, span / 5, B(c.iron, span / 5 - 12, depth, 25, y=y, z=826)),
            ]
            if name == "edm_station":
                moving.extend(rim(c.steel, span, depth, 128, 24, y=y, z=851))
            parts.append(Motion("feed", (0, 1, 0), 45, 3900, tuple(moving), 0.65))
        add(name, 0, "position slide", *parts)
    return designs


def _handling():
    g = Display("line_handling", "factory")
    for name, w, d, h, cols, rows in (
        ("line_tote", 460, 345, 225, 1, 1),
        ("return_bin", 385, 265, 165, 1, 1),
        ("bearing_tray", 350, 280, 48, 4, 3),
        ("shaft_tray", 390, 325, 83, 1, 5),
        ("relay_tray", 315, 264, 65, 6, 4),
        ("motor_tray", 425, 380, 120, 2, 2),
    ):
        parts = [
            B(c.teal, w, d, 8, name="floor"),
            *rim(c.teal, w, d, h - 8, 8, z=8),
            *rim(c.iron, w + 12, d + 12, 11, 14, z=h),
        ]
        if cols > 1:
            parts.extend(row(cols - 1, (w - 16) / cols, B(c.steel, 4, d - 16, h - 14, z=8)))
        if rows > 1:
            pitch = (w - 16) / cols
            for i in range(cols):
                parts.extend(
                    row(
                        rows - 1,
                        (d - 16) / rows,
                        B(c.steel, pitch - 4, 4, h - 14, x=pitch * (i - (cols - 1) / 2), z=8),
                        "y",
                    )
                )
        if name == "line_tote":
            parts.extend(row(2, w + 14, B(c.iron, 14, 142, 33, z=h - 42)))
        g.product(name, int(w * d * 0.008), *parts, grip=5, target=("store", 0, (0, 0, 1)))
    g.product(
        "transfer_pallet",
        4200,
        *row(3, 182, B(c.iron, 43, 362, 26)),
        B(c.steel, 455, 395, 28, z=26),
        *feet(c.brass, 410, 350, 43, 24, 54),
    )
    g.product(
        "inspection_coupon",
        510,
        B(c.steel, 165, 110, 24),
        *row(4, 36, rod(c.brass, "z", 14, 22, z=24)),
    )
    g.product(
        "sensor_reflector",
        250,
        B(c.iron, 118, 68, 8),
        B(c.steel, 86, 12, 126, z=8),
        B(c.red, 72, 7, 82, y=-9.5, z=34),
    )
    g.product(
        "line_stop_block",
        640,
        B(c.steel, 185, 132, 15),
        B(c.iron, 42, 132, 88, x=71.5, z=15),
        B(c.rubber, 15, 126, 70, x=43, z=26),
        *row(2, 85, rod(c.brass, "z", 12, 28, x=-60, z=15), "y"),
    )
    return g.arrange()


FIXTURES = {**_line(), **_machines()}
GROUPS = (_handling(),)
