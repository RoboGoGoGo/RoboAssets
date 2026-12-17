"""Dimensioned containers, carriers and service trays. Clearances and sizes in mm."""

from . import construction as c
from .construction import Block, rim, row
from .displays import Display


def _bins(family, environment, products):
    group = Display(family, environment)
    for name, stock, w, d, h, t, grams, columns, rows, trim in products:
        # Walls stop at the underside of the lip. Dividers leave a clear landing
        # area in each cell. Members of a crossing partition meet face to face.
        inner_w, inner_d = w - 2 * t, d - 2 * t
        cw, cd = (inner_w - (columns - 1) * t) / columns, (inner_d - (rows - 1) * t) / rows
        members = [Block(stock, w, d, t, name="floor"), *rim(stock, w, d, h - 2 * t, t, z=t)]
        for i in range(columns - 1):
            members.append(
                Block(stock, t, inner_d, h - 2 * t, -w / 2 + (i + 1) * (cw + t) + t / 2, z=t)
            )
        for i in range(columns):
            x = (i - (columns - 1) / 2) * (cw + t)
            members.extend(row(rows - 1, cd + t, Block(stock, cw, t, h - 2 * t, x=x, z=t), "y"))
        if trim == "ears":
            members.extend(rim(stock, w, d, t, t, z=h - t))
            members.extend(row(2, w + 4 * t, Block(c.wood, 4 * t, d * 0.43, 2 * t, z=h - 2 * t)))
        elif trim == "rails":
            members.extend(rim(stock, w, d, t, t, z=h - t))
            members.extend(row(2, w - 3 * t, Block(c.steel, 2 * t, d * 0.85, 2 * t, z=-2 * t)))
        elif trim == "carry":
            members.extend(rim(stock, w, d, t, t, z=h - t))
            members.extend(row(2, w - t, Block(stock, t, 4 * t, 55, z=h)))
            members.append(Block(c.rubber, w, 4 * t, 3 * t, z=h + 55))
        elif trim == "lip":
            members.extend(rim(c.white, w + 2 * t, d + 2 * t, t, 2 * t, z=h - t))
        elif trim == "label":
            members.extend(rim(stock, w + 2 * t, d + 2 * t, t, 2 * t, z=h - t))
            members.append(Block(c.white, w * 0.5, 2, h * 0.34, y=-d / 2 - 1, z=h * 0.3))
        else:
            raise ValueError(trim)
        group.product(
            name,
            grams,
            *members,
            grip=-1 if trim in ("carry", "ears") else 1,
            target=("store", 0, (-(columns - 1) * (cw + t) / w, -(rows - 1) * (cd + t) / d, 1)),
        )
    return group.arrange()


def _totes():
    return _bins(
        "order_picking",
        "warehouse",
        [
            ("order_tote", c.blue, 600, 400, 300, 7, 2560, 1, 1, "label"),
            ("small_parts_hopper", c.orange, 233, 152, 125, 5, 410, 1, 1, "lip"),
            ("replenishment_bin", c.teal, 420, 275, 135, 6, 1280, 2, 1, "rails"),
            ("six_bottle_carrier", c.red, 332, 224, 148, 5, 860, 3, 2, "carry"),
            ("service_caddy", c.blue, 390, 235, 160, 5, 735, 2, 1, "carry"),
            ("picking_carton", c.yellow, 390, 280, 168, 5, 830, 3, 2, "label"),
            ("inspection_tote", c.green, 515, 315, 110, 6, 1100, 4, 2, "lip"),
            ("return_crate", c.iron, 550, 365, 235, 7, 4200, 1, 1, "rails"),
            ("transit_divider", c.mint, 460, 350, 88, 4, 682, 5, 4, "label"),
            ("dispatch_basket", c.purple, 366, 255, 190, 5, 720, 1, 1, "carry"),
        ],
    )


def _service():
    return _bins(
        "meal_service",
        "restaurant",
        [
            ("cafeteria_tray", c.mint, 430, 320, 23, 4, 402, 1, 1, "lip"),
            ("tea_service_tray", c.wood, 465, 282, 46, 8, 792, 1, 1, "ears"),
            ("sauce_flight", c.porcelain, 244, 88, 45, 5, 381, 3, 1, "lip"),
            ("snack_platter", c.wood, 325, 210, 39, 6, 562, 3, 2, "ears"),
            ("cutlery_bus_bin", c.iron, 480, 325, 131, 5, 1400, 4, 1, "rails"),
            ("buffet_half_pan", c.steel, 325, 265, 100, 3, 950, 1, 1, "lip"),
            ("tasting_flight", c.wood, 442, 121, 28, 8, 501, 4, 1, "ears"),
            ("table_condiment_basket", c.wood, 220, 158, 98, 7, 415, 2, 2, "carry"),
            ("pastry_display_tray", c.teal, 515, 341, 48, 5, 750, 2, 1, "label"),
            ("sushi_boat_tray", c.iron, 381, 166, 41, 5, 580, 2, 1, "rails"),
        ],
    )


def _nursery():
    return _bins(
        "plant_propagation",
        "greenhouse",
        [
            ("seedling_flat", c.rubber, 528, 266, 60, 3, 380, 8, 4, "lip"),
            ("herb_trough", c.wood, 510, 160, 155, 9, 1300, 3, 1, "rails"),
            ("seed_sorter", c.yellow, 280, 190, 40, 3, 190, 4, 3, "label"),
            ("plug_tray", c.green, 300, 225, 84, 3, 238, 4, 3, "lip"),
            ("propagation_bed", c.teal, 605, 301, 122, 4, 530, 1, 1, "rails"),
            ("pruning_caddy", c.green, 330, 205, 166, 5, 615, 3, 1, "carry"),
            ("bulb_crate", c.wood, 478, 328, 182, 10, 1540, 2, 2, "ears"),
            ("soil_mixing_tub", c.rubber, 562, 380, 201, 6, 1400, 1, 1, "ears"),
            ("cutting_tray", c.mint, 450, 220, 81, 4, 381, 5, 2, "label"),
            ("pot_transport_tray", c.green, 344, 344, 112, 4, 468, 3, 3, "carry"),
        ],
    )


def _cases():
    group = Display("field_cases", "field_service")
    # Shallow fitted cases have a rigid split line, corner protectors and a clear grip opening.
    for name, w, d, h, m, s, catches, ribs, strap in [
        ("survey_case", 425, 325, 190, 3350, c.yellow, 2, 4, False),
        ("first_aid_case", 310, 213, 112, 1480, c.white, 2, 0, False),
        ("projector_case", 415, 303, 154, 2310, c.iron, 3, 0, True),
        ("portable_oscilloscope_case", 482, 377, 211, 4640, c.blue, 3, 5, False),
        ("musician_flight_case", 610, 420, 250, 6840, c.iron, 4, 0, False),
        ("sewing_machine_case", 470, 248, 341, 3780, c.mint, 2, 3, True),
        ("archival_slide_case", 230, 188, 78, 595, c.teal, 1, 0, True),
        ("precision_gauge_case", 277, 110, 71, 680, c.wood, 2, 2, False),
        ("field_recorder_case", 362, 256, 168, 2590, c.orange, 2, 4, True),
        ("instrument_briefcase", 428, 301, 94, 1700, c.leather, 2, 0, True),
    ]:
        seam = round(h * 0.64)
        parts = [
            Block(s, w, d, seam),
            Block(c.steel, w + 3, d + 3, 5, z=seam),
            Block(s, w, d, h - seam - 5, z=seam + 5, name="lid"),
        ]
        parts.extend(
            row(catches, w / (catches + 0.3), Block(c.steel, 24, 9, 32, y=-d / 2 - 6, z=seam - 14))
        )
        parts.extend(row(2, 96, Block(c.iron, 14, 42, 14, y=-d / 2 - 21, z=seam / 2 - 7)))
        parts.append(Block(c.rubber, 110, 18, 18, y=-d / 2 - 51, z=seam / 2 - 9, name="handle"))
        parts.extend(row(ribs, w / (ribs + 1), Block(s, 11, d * 0.74, 6, z=h)))
        if strap:
            parts.extend(row(2, w * 0.81, Block(c.leather, 15, d, 4, z=h)))
        else:
            parts.extend(c.feet(c.rubber, w, d, 5, 23, z=h))
        if name == "first_aid_case":
            parts.extend(
                [Block(c.green, 58, 18, 2, z=h), *row(2, 38, Block(c.green, 18, 20, 2, z=h), "y")]
            )
        group.product(name, m, *parts, grip=3 + catches + 2, target=("place", 2, (0, 0, 1)))
    return group.arrange()


def _pallets():
    group = Display("freight_platforms", "logistics")
    for name, w, d, planks, runners, base, m, s in [
        ("stringer_export_pallet", 1200, 1000, 7, 3, 3, 24500, c.wood),
        ("two_deck_half_pallet", 800, 600, 5, 3, 2, 9800, c.wood),
        ("quarter_display_skid", 600, 400, 4, 2, 0, 4500, c.blue),
        ("steel_drum_pallet", 1140, 1140, 8, 4, 4, 31000, c.iron),
        ("appliance_skid", 760, 820, 6, 2, 0, 9600, c.wood),
        ("brick_pallet", 1020, 760, 10, 3, 0, 18400, c.wood),
        ("panel_transport_skid", 2010, 980, 9, 5, 2, 45600, c.wood),
        ("retail_dolly_deck", 720, 510, 4, 3, 3, 11400, c.red),
        ("barrel_skid", 1040, 650, 6, 4, 2, 17500, c.steel),
        ("airfreight_skid", 1460, 1120, 11, 4, 0, 27100, c.blue),
    ]:
        thickness = 22
        spacing = (w - 92) / (runners - 1)
        slat = (d - 18 * (planks - 1)) / planks
        blocks = [
            *row(runners, spacing, Block(s, 92, d, 85, z=thickness)),
            *row(planks, slat + 18, Block(s, w, slat, thickness, z=107), "y"),
        ]
        if base:
            blocks.extend(row(base, (d - 98) / (base - 1), Block(s, w, 98, thickness), "y"))
        blocks.append(Block(c.white, 68, 2, 36, x=-(w - 92) / 2, y=-d / 2 - 1, z=46, name="tag"))
        group.product(name, m, *blocks, grip=runners, target=("scan", -1, (0, -1, 0)))
    return group.arrange()


def _rolls():
    # Continuous stock wraps around a spool with a visible hub above the flanges.
    group = Display("roll_stock", "packing")
    for name, core, diameter, h, flange, grams, stock in [
        ("stretch_wrap_roll", 50, 114, 410, 0, 1560, c.white),
        ("kraft_paper_roll", 62, 138, 328, 0, 2260, c.wood),
        ("packing_tape", 76, 110, 49, 0, 142, c.yellow),
        ("thermal_receipt_roll", 17, 79, 80, 0, 236, c.white),
        ("label_stock_roll", 41, 118, 103, 2, 526, c.linen),
        ("steel_strapping_reel", 83, 246, 32, 14, 3660, c.steel),
        ("safety_tape_roll", 48, 122, 72, 0, 214, c.orange),
        ("hook_loop_reel", 26, 132, 31, 6, 180, c.rubber),
        ("solder_braid_reel", 20, 54, 12, 4, 35, c.brass),
        ("masking_film_roll", 35, 89, 275, 3, 388, c.mint),
    ]:
        f = 4 if flange else 0
        parts = [
            c.rod(stock, "z", h, diameter, z=f),
            Block(c.wood, core, core, 6, z=h + 2 * f, name="hub", round_axis="z"),
        ]
        if f:
            parts.extend(
                row(2, h + f, c.rod(c.iron, "z", f, diameter + 2 * flange, z=(h + f) / 2), "z")
            )
        else:
            parts.append(Block(stock, diameter * 0.24, 3, h, y=-diameter / 2 - 1.5))
        group.product(name, grams, *parts, target=("align", 1, (0, 0, 1)))
    return group.arrange()


GROUPS = (_totes(), _service(), _nursery(), _cases(), _pallets(), _rolls())
