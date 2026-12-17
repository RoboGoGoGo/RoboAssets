"""Dimensioned product lines. Reference measurements are simulation estimates.

A row is a product, optional depth, height, grams, finish and one detail
parameter. Dimensions and mass describe the middle width (diameter for
round objects). Each ID encodes the actual width in mm. Depth and height
grow less than width so each line spans several aspect ratios.
"""

from .finishes import BRASS, CITRUS, INK, IVORY, OAK, RED, STEEL, TEAL
from .presets import BLUE, CLAY, GOLD, KRAFT, LEAF, MINT, PINK, PLUM, Recipe
from .presets import RECIPES as _BASE

RECIPES = dict(_BASE)

OPEN = {"mixing_bowls", "ramekins", "planters", "beakers"}


def _series(family, widths, *rows):
    for product, *dims, grams, finish, detail in rows:
        for width in widths:
            scale = width / widths[len(widths) // 2]
            size = (width, *(round(mm * (0.55 + 0.45 * scale)) for mm in dims))
            # Preserve the estimated bulk density across the size run.
            volume = scale ** (3 - len(dims))
            for new, old in zip(size[1:], dims, strict=True):
                volume *= new / old
            name = f"{product}_{width}mm"
            if name in RECIPES:
                raise ValueError(f"Duplicate product ID: {name}")
            RECIPES[name] = Recipe(family, size, max(1, round(grams * volume)), finish, detail)


# Foot radius as a percentage of rim radius. Open profiles have a matching radial model.
_series(
    "mixing_bowls",
    (160, 190, 220, 250, 280),
    ("salad_bowl", 92, 480, LEAF, 47),
    ("batter_bowl", 115, 710, IVORY, 52),
    ("bread_bowl", 104, 440, OAK, 54),
    ("pudding_bowl", 89, 720, BLUE, 58),
    ("kneading_bowl", 132, 380, STEEL, 45),
    ("fruit_bowl", 81, 510, CITRUS, 42),
    ("noodle_bowl", 101, 630, TEAL, 38),
    ("grain_bowl", 78, 450, CLAY, 56),
    ("whisking_bowl", 121, 310, STEEL, 40),
    ("serving_bowl", 73, 510, PLUM, 60),
)
_series(
    "ramekins",
    (65, 75, 85, 95, 105),
    ("souffle_dish", 54, 138, IVORY, 87),
    ("custard_cup", 48, 113, GOLD, 72),
    ("butter_crock", 62, 154, RED, 92),
    ("olive_dish", 36, 95, LEAF, 76),
    ("dipping_cup", 33, 81, MINT, 69),
    ("salt_cellar", 56, 118, OAK, 84),
    ("tapas_dish", 31, 87, CLAY, 89),
    ("brulee_dish", 26, 92, PINK, 91),
    ("dessert_pot", 58, 165, BLUE, 81),
    ("snack_cup", 64, 98, TEAL, 75),
)
_series(
    "planters",
    (95, 120, 145, 170, 195),
    ("herb_pot", 126, 560, CLAY, 68),
    ("cactus_pot", 89, 389, MINT, 76),
    ("orchid_pot", 151, 245, IVORY, 62),
    ("nursery_pot", 137, 112, INK, 73),
    ("cachepot", 154, 715, TEAL, 92),
    ("fern_pot", 119, 384, LEAF, 84),
    ("bulb_bowl", 78, 418, KRAFT, 57),
    ("bonsai_pot", 61, 560, PLUM, 77),
    ("seedling_pot", 104, 127, GOLD, 71),
    ("succulent_pot", 87, 430, PINK, 85),
)
_series(
    "beakers",
    (48, 58, 68, 78, 88),
    ("measuring_beaker", 102, 81, MINT, 94),
    ("sample_cup", 81, 38, IVORY, 84),
    ("weighing_cup", 52, 58, STEEL, 86),
    ("mixing_beaker", 118, 92, BLUE, 89),
    ("tall_beaker", 147, 132, TEAL, 95),
    ("dosing_cup", 66, 44, CITRUS, 74),
    ("transfer_cup", 94, 62, RED, 79),
    ("paint_cup", 89, 83, STEEL, 72),
    ("reagent_cup", 121, 88, IVORY, 92),
    ("graduated_cup", 134, 117, PLUM, 83),
)

# Number of reinforcing ribs, fins, grip rings, flutes or graduations.
_series(
    "drums",
    (200, 250, 300, 350, 400),
    ("oil_drum", 450, 4800, STEEL, 2),
    ("utility_drum", 410, 1860, BLUE, 3),
    ("grain_drum", 485, 2990, KRAFT, 4),
    ("storage_barrel", 510, 3500, TEAL, 5),
    ("water_barrel", 566, 2630, MINT, 6),
    ("chemical_drum", 472, 3200, GOLD, 2),
    ("rain_barrel", 603, 2900, LEAF, 4),
    ("wash_barrel", 347, 2440, IVORY, 3),
    ("shipping_drum", 523, 4160, RED, 5),
    ("supply_barrel", 383, 2420, INK, 6),
)
_series(
    "filters",
    (60, 75, 90, 105, 120),
    ("air_filter", 132, 143, GOLD, 8),
    ("oil_filter", 99, 288, RED, 5),
    ("carbon_filter", 157, 477, INK, 10),
    ("dust_filter", 114, 126, MINT, 12),
    ("water_filter", 185, 378, BLUE, 4),
    ("intake_filter", 79, 135, CITRUS, 6),
    ("fuel_filter", 107, 259, STEEL, 7),
    ("exhaust_filter", 144, 354, TEAL, 9),
    ("pump_strainer", 89, 177, PLUM, 3),
    ("cartridge_filter", 217, 353, IVORY, 11),
)
_series(
    "lenses",
    (52, 58, 64, 70, 76),
    ("portrait_lens", 78, 316, INK, 4),
    ("macro_lens", 109, 381, STEEL, 7),
    ("telephoto_lens", 163, 560, IVORY, 10),
    ("wide_angle_lens", 64, 263, TEAL, 3),
    ("prime_lens", 57, 246, INK, 6),
    ("zoom_lens", 116, 410, INK, 9),
    ("pancake_lens", 32, 118, STEEL, 2),
    ("projector_lens", 127, 453, INK, 5),
    ("inspection_lens", 96, 341, BLUE, 8),
    ("fisheye_lens", 73, 287, RED, 3),
)
_series(
    "knobs",
    (24, 30, 36, 42, 48),
    ("volume_knob", 21, 18, INK, 3),
    ("tuning_knob", 24, 21, STEEL, 6),
    ("range_knob", 19, 15, BLUE, 8),
    ("timer_knob", 26, 25, IVORY, 10),
    ("selector_knob", 25, 24, TEAL, 5),
    ("mixer_knob", 31, 23, RED, 4),
    ("heater_knob", 23, 22, INK, 7),
    ("dimmer_knob", 17, 14, MINT, 9),
    ("instrument_knob", 28, 27, BRASS, 11),
    ("speed_knob", 22, 19, CITRUS, 12),
)
_series(
    "castors",
    (45, 60, 75, 90, 105),
    ("cart_wheel", 27, 142, INK, 3),
    ("skate_wheel", 33, 109, CITRUS, 4),
    ("drive_wheel", 41, 180, TEAL, 6),
    ("idler_wheel", 23, 101, BLUE, 5),
    ("guide_wheel", 18, 78, RED, 2),
    ("trolley_wheel", 30, 121, LEAF, 4),
    ("luggage_wheel", 25, 90, PLUM, 3),
    ("roller_wheel", 46, 197, GOLD, 7),
    ("dolly_wheel", 39, 148, INK, 5),
    ("conveyor_wheel", 36, 162, MINT, 6),
)
_series(
    "flasks",
    (56, 66, 76, 86, 96),
    ("tea_flask", 223, 295, TEAL, 2),
    ("camp_flask", 246, 345, LEAF, 3),
    ("thermal_carafe", 235, 390, STEEL, 4),
    ("sports_flask", 257, 184, BLUE, 6),
    ("hiking_flask", 215, 248, CITRUS, 5),
    ("food_flask", 164, 338, RED, 3),
    ("soup_flask", 178, 371, GOLD, 2),
    ("commuter_flask", 192, 262, PLUM, 4),
    ("coffee_flask", 203, 326, INK, 5),
    ("vacuum_flask", 272, 436, IVORY, 7),
)

# Tools lie flat. Width is end-to-end length. Detail sets grip or head dimensions in percent.
_series(
    "mallets",
    (200, 240, 280, 320, 360),
    ("rubber_mallet", 98, 55, 449, INK, 19),
    ("carving_mallet", 104, 63, 396, OAK, 24),
    ("dead_blow_mallet", 114, 49, 646, GOLD, 18),
    ("soft_face_hammer", 88, 38, 331, BLUE, 15),
    ("joiners_mallet", 117, 71, 510, OAK, 27),
    ("brass_hammer", 82, 31, 482, BRASS, 13),
    ("panel_hammer", 96, 32, 345, RED, 12),
    ("hide_mallet", 108, 59, 484, KRAFT, 22),
    ("bench_mallet", 93, 42, 392, TEAL, 17),
    ("paving_mallet", 123, 72, 880, INK, 25),
)
_series(
    "brushes",
    (150, 175, 200, 225, 250),
    ("paint_brush", 47, 19, 86, OAK, 36),
    ("pastry_brush", 35, 15, 48, RED, 25),
    ("dust_brush", 66, 27, 104, BLUE, 40),
    ("glue_brush", 26, 12, 51, TEAL, 24),
    ("sash_brush", 39, 17, 78, LEAF, 32),
    ("varnish_brush", 57, 21, 105, KRAFT, 37),
    ("basting_brush", 42, 16, 68, CITRUS, 29),
    ("wall_brush", 84, 24, 132, IVORY, 38),
    ("craft_brush", 20, 11, 34, PINK, 26),
    ("wash_brush", 72, 23, 121, PLUM, 34),
)
_series(
    "scrapers",
    (135, 160, 185, 210, 235),
    ("putty_knife", 51, 17, 102, TEAL, 51),
    ("joint_knife", 104, 21, 162, BLUE, 44),
    ("paint_scraper", 66, 19, 133, RED, 47),
    ("bench_scraper", 121, 25, 194, OAK, 56),
    ("griddle_scraper", 92, 22, 188, INK, 43),
    ("filler_knife", 37, 16, 89, CITRUS, 55),
    ("wax_scraper", 73, 14, 68, IVORY, 39),
    ("label_scraper", 45, 23, 123, PLUM, 36),
    ("dough_scraper", 115, 24, 140, MINT, 48),
    ("gasket_scraper", 31, 19, 115, GOLD, 59),
)
_series(
    "chisels",
    (165, 190, 215, 240, 265),
    ("paring_chisel", 26, 23, 154, OAK, 32),
    ("mortise_chisel", 33, 30, 260, RED, 45),
    ("bench_chisel", 28, 25, 197, BLUE, 57),
    ("butt_chisel", 35, 29, 248, LEAF, 76),
    ("timber_chisel", 43, 36, 355, OAK, 87),
    ("detail_chisel", 20, 18, 84, TEAL, 22),
    ("floor_chisel", 46, 32, 339, CITRUS, 93),
    ("firmer_chisel", 30, 26, 216, PLUM, 64),
    ("carving_chisel", 25, 20, 132, MINT, 38),
    ("cold_chisel", 29, 27, 275, INK, 51),
)
_series(
    "rules",
    (150, 200, 250, 300, 350),
    ("drafting_rule", 28, 4, 31, MINT, 10),
    ("machinist_rule", 24, 3, 83, STEEL, 20),
    ("sewing_rule", 42, 5, 56, PINK, 15),
    ("school_rule", 31, 5, 39, GOLD, 12),
    ("layout_rule", 36, 6, 61, OAK, 18),
    ("measuring_stick", 33, 8, 76, KRAFT, 16),
    ("metal_rule", 29, 4, 94, STEEL, 24),
    ("craft_rule", 45, 5, 63, BLUE, 14),
    ("pattern_rule", 51, 7, 84, IVORY, 25),
    ("cutting_rule", 39, 9, 136, INK, 22),
)
_series(
    "levels",
    (180, 250, 320, 390, 460),
    ("torpedo_level", 46, 22, 218, CITRUS, 2),
    ("beam_level", 54, 27, 303, RED, 3),
    ("box_level", 64, 32, 363, BLUE, 4),
    ("post_level", 71, 29, 356, LEAF, 3),
    ("pocket_level", 38, 18, 139, TEAL, 1),
    ("mason_level", 67, 33, 432, GOLD, 4),
    ("pipe_level", 49, 23, 236, INK, 2),
    ("frame_level", 56, 26, 301, STEEL, 3),
    ("shelf_level", 43, 20, 179, MINT, 2),
    ("utility_level", 52, 25, 295, OAK, 3),
)
_series(
    "bar_clamps",
    (160, 220, 280, 340, 400),
    ("joinery_clamp", 95, 29, 428, RED, 32),
    ("edge_clamp", 61, 21, 266, TEAL, 49),
    ("panel_clamp", 108, 33, 548, BLUE, 56),
    ("quick_clamp", 83, 31, 390, GOLD, 62),
    ("assembly_clamp", 99, 26, 475, INK, 37),
    ("corner_clamp", 75, 30, 366, LEAF, 47),
    ("hobby_clamp", 52, 18, 175, MINT, 54),
    ("bench_clamp", 118, 34, 646, CITRUS, 39),
    ("light_bar_clamp", 64, 20, 277, IVORY, 58),
    ("cabinet_clamp", 104, 37, 573, PLUM, 51),
)
_series(
    "floats",
    (185, 220, 255, 290, 325),
    ("plaster_float", 111, 86, 471, OAK, 46),
    ("grout_float", 99, 77, 389, BLUE, 54),
    ("sanding_float", 82, 63, 264, RED, 61),
    ("rubber_float", 107, 75, 387, INK, 53),
    ("tile_float", 120, 84, 487, GOLD, 51),
    ("sponge_float", 139, 88, 317, LEAF, 58),
    ("concrete_float", 125, 92, 621, STEEL, 49),
    ("finishing_float", 98, 81, 397, TEAL, 57),
    ("masonry_float", 115, 93, 539, CITRUS, 43),
    ("polishing_float", 89, 66, 285, MINT, 63),
)
_series(
    "pliers",
    (120, 145, 170, 195, 220),
    ("long_nose_pliers", 48, 16, 141, RED, 31),
    ("combination_pliers", 56, 22, 215, GOLD, 20),
    ("gripping_pliers", 61, 21, 241, BLUE, 25),
    ("crimping_pliers", 63, 24, 268, INK, 17),
    ("flat_nose_pliers", 51, 18, 174, TEAL, 23),
    ("chain_nose_pliers", 45, 15, 128, PLUM, 28),
    ("jewelers_pliers", 39, 12, 96, MINT, 33),
    ("groove_pliers", 67, 23, 251, CITRUS, 24),
    ("linesman_pliers", 58, 25, 291, LEAF, 19),
    ("precision_pliers", 43, 14, 118, PINK, 35),
)
_series(
    "squeegees",
    (155, 195, 235, 275, 315),
    ("window_squeegee", 189, 26, 184, BLUE, 18),
    ("shower_squeegee", 168, 23, 132, MINT, 14),
    ("counter_squeegee", 132, 20, 102, TEAL, 23),
    ("glass_wiper", 185, 24, 158, STEEL, 16),
    ("screen_squeegee", 113, 31, 171, GOLD, 29),
    ("tile_wiper", 163, 27, 137, IVORY, 19),
    ("car_squeegee", 201, 28, 206, INK, 17),
    ("print_squeegee", 102, 30, 194, RED, 31),
    ("bench_wiper", 137, 24, 126, CITRUS, 25),
    ("sink_wiper", 121, 21, 103, LEAF, 22),
)

# Surface features, latch locations, slots, keys and panel controls.
_series(
    "boards",
    (190, 240, 290, 340, 390),
    ("cutting_board", 194, 22, 733, OAK, 4),
    ("cheese_board", 172, 19, 556, KRAFT, 5),
    ("bread_board", 189, 25, 806, OAK, 8),
    ("slicing_board", 209, 13, 586, MINT, 3),
    ("serving_board", 161, 18, 466, OAK, 6),
    ("pastry_board", 222, 15, 552, IVORY, 4),
    ("carving_board", 205, 31, 990, KRAFT, 7),
    ("prep_board", 188, 16, 489, LEAF, 3),
    ("sushi_board", 142, 24, 511, OAK, 5),
    ("bar_board", 168, 14, 413, TEAL, 6),
)
_series(
    "baking_trays",
    (210, 260, 310, 360, 410),
    ("roasting_tray", 219, 59, 652, INK, 3),
    ("sheet_pan", 226, 25, 407, STEEL, 2),
    ("drip_tray", 190, 33, 398, TEAL, 7),
    ("grill_pan", 201, 42, 862, INK, 9),
    ("cookie_tray", 235, 19, 363, BLUE, 1),
    ("lasagna_pan", 211, 67, 1104, IVORY, 2),
    ("bread_pan", 121, 83, 427, STEEL, 4),
    ("brownie_pan", 244, 46, 730, RED, 3),
    ("oven_tray", 223, 38, 546, PLUM, 5),
    ("cake_pan", 188, 63, 486, GOLD, 2),
)
_series(
    "crates",
    (240, 310, 380, 450, 520),
    ("apple_crate", 274, 181, 1290, OAK, 3),
    ("wine_crate", 238, 214, 1685, KRAFT, 5),
    ("farm_crate", 288, 165, 1275, LEAF, 4),
    ("harvest_crate", 312, 208, 1499, OAK, 5),
    ("produce_crate", 279, 146, 988, BLUE, 3),
    ("milk_crate", 332, 299, 1849, RED, 6),
    ("soda_crate", 253, 248, 1695, CITRUS, 4),
    ("orchard_crate", 282, 191, 1341, KRAFT, 4),
    ("market_crate", 236, 134, 863, MINT, 2),
    ("fish_crate", 294, 152, 1132, TEAL, 3),
)
_series(
    "toolboxes",
    (240, 300, 360, 420, 480),
    ("mechanic_box", 185, 189, 1684, RED, 2),
    ("tackle_box", 211, 176, 913, BLUE, 3),
    ("art_supply_box", 196, 164, 852, PLUM, 2),
    ("sewing_box", 182, 198, 1201, MINT, 1),
    ("repair_kit", 162, 139, 1049, GOLD, 2),
    ("field_case", 236, 227, 2320, INK, 3),
    ("instrument_case", 225, 152, 1542, STEEL, 2),
    ("first_aid_box", 153, 218, 1375, IVORY, 1),
    ("electrical_box", 191, 199, 1632, CITRUS, 3),
    ("site_toolbox", 208, 213, 2188, TEAL, 2),
)
_series(
    "baskets",
    (180, 230, 280, 330, 380),
    ("picnic_basket", 196, 174, 451, KRAFT, 6),
    ("laundry_basket", 209, 220, 383, MINT, 9),
    ("shopping_basket", 193, 178, 435, RED, 10),
    ("bread_basket", 182, 107, 247, OAK, 7),
    ("fruit_basket", 201, 122, 292, LEAF, 8),
    ("desk_basket", 178, 90, 186, TEAL, 5),
    ("toy_basket", 219, 183, 469, GOLD, 6),
    ("bath_basket", 172, 136, 296, BLUE, 9),
    ("sewing_basket", 188, 151, 333, PINK, 7),
    ("market_basket", 215, 206, 454, PLUM, 8),
)
_series(
    "cameras",
    (80, 95, 110, 125, 140),
    ("compact_camera", 58, 41, 204, STEEL, 42),
    ("film_camera", 72, 65, 482, INK, 50),
    ("action_camera", 54, 36, 168, GOLD, 53),
    ("inspection_camera", 69, 58, 330, CITRUS, 38),
    ("field_camera", 82, 78, 559, LEAF, 54),
    ("rangefinder", 66, 53, 395, KRAFT, 44),
    ("instant_camera", 91, 79, 423, MINT, 49),
    ("studio_camera", 79, 88, 697, INK, 59),
    ("travel_camera", 64, 49, 262, BLUE, 47),
    ("survey_camera", 76, 74, 594, TEAL, 55),
)
_series(
    "speakers",
    (80, 100, 120, 140, 160),
    ("bookshelf_speaker", 136, 204, 1592, OAK, 2),
    ("desk_speaker", 91, 143, 558, INK, 1),
    ("monitor_speaker", 162, 227, 2230, STEEL, 2),
    ("portable_speaker", 84, 114, 394, TEAL, 1),
    ("outdoor_speaker", 103, 178, 832, LEAF, 2),
    ("tower_speaker", 152, 406, 3092, INK, 3),
    ("satellite_speaker", 97, 138, 716, IVORY, 1),
    ("stage_speaker", 175, 274, 2696, BLUE, 2),
    ("column_speaker", 108, 355, 2193, KRAFT, 3),
    ("mini_subwoofer", 187, 191, 2005, RED, 1),
)
_series(
    "radios",
    (120, 150, 180, 210, 240),
    ("bedside_radio", 75, 86, 361, IVORY, 2),
    ("worksite_radio", 102, 134, 966, CITRUS, 4),
    ("weather_radio", 71, 126, 486, GOLD, 3),
    ("travel_radio", 52, 83, 274, TEAL, 2),
    ("kitchen_radio", 86, 102, 558, MINT, 3),
    ("clock_radio", 92, 67, 388, INK, 2),
    ("shortwave_radio", 59, 117, 462, BLUE, 4),
    ("table_radio", 111, 122, 917, OAK, 3),
    ("camp_radio", 89, 143, 821, LEAF, 4),
    ("portable_radio", 66, 98, 415, RED, 2),
)
_series(
    "scales",
    (105, 135, 165, 195, 225),
    ("coffee_scale", 174, 32, 413, INK, 2),
    ("postal_scale", 193, 58, 811, BLUE, 3),
    ("baking_scale", 186, 44, 691, STEEL, 2),
    ("food_scale", 159, 39, 448, MINT, 2),
    ("counting_scale", 209, 72, 1110, TEAL, 5),
    ("portion_scale", 187, 54, 844, IVORY, 3),
    ("lab_scale", 221, 69, 1011, STEEL, 4),
    ("jewelry_scale", 142, 29, 329, PLUM, 3),
    ("shipping_scale", 198, 65, 914, GOLD, 4),
    ("brew_scale", 168, 37, 502, RED, 2),
)
_series(
    "keypads",
    (72, 90, 108, 126, 144),
    ("cash_keypad", 147, 31, 237, INK, 4),
    ("door_keypad", 136, 24, 197, STEEL, 3),
    ("numeric_pad", 133, 21, 142, IVORY, 4),
    ("macro_pad", 104, 28, 177, TEAL, 5),
    ("access_pad", 127, 29, 201, BLUE, 3),
    ("control_pad", 155, 39, 318, GOLD, 5),
    ("alarm_keypad", 166, 28, 221, RED, 3),
    ("pin_pad", 172, 34, 237, INK, 4),
    ("editing_pad", 121, 33, 213, PLUM, 5),
    ("machine_keypad", 184, 45, 459, CITRUS, 4),
)

# Extra products for the original stock builders. Details use the same units as presets.py.
_series(
    "bottles",
    (50, 60, 70, 80, 90),
    ("sesame_oil", 222, 632, BRASS, 22),
    ("chili_oil", 191, 498, RED, 27),
    ("grape_juice", 236, 721, PLUM, 31),
    ("sparkling_water", 262, 811, BLUE, 25),
    ("salad_dressing", 186, 423, LEAF, 32),
    ("teriyaki_sauce", 201, 569, INK, 26),
    ("dish_soap", 218, 604, MINT, 30),
    ("shampoo_bottle", 184, 413, TEAL, 34),
    ("conditioner_bottle", 179, 402, IVORY, 36),
    ("vanilla_extract", 154, 358, KRAFT, 21),
)
_series(
    "jars",
    (62, 76, 90, 104, 118),
    ("relish_jar", 116, 569, LEAF, 81),
    ("marmalade_jar", 101, 499, CITRUS, 89),
    ("pesto_jar", 94, 408, TEAL, 87),
    ("salsa_jar", 134, 669, RED, 79),
    ("mustard_jar", 98, 478, GOLD, 83),
    ("coffee_jar", 168, 418, KRAFT, 85),
    ("lentil_jar", 181, 883, CLAY, 91),
    ("cookie_jar", 156, 551, BLUE, 93),
    ("bath_salt_jar", 127, 693, PLUM, 95),
    ("cream_jar", 67, 262, IVORY, 96),
)
_series(
    "tins",
    (64, 76, 88, 100, 112),
    ("peach_tin", 119, 583, GOLD, 4),
    ("chickpea_tin", 124, 601, KRAFT, 3),
    ("sardine_tin", 44, 163, STEEL, 1),
    ("salmon_tin", 69, 298, PINK, 2),
    ("chili_tin", 132, 656, RED, 5),
    ("coconut_tin", 127, 628, IVORY, 2),
    ("mint_tin", 32, 91, MINT, 0),
    ("fruit_tin", 153, 763, CITRUS, 4),
    ("matcha_tin", 96, 169, LEAF, 1),
    ("paint_tin", 107, 581, BLUE, 3),
)
_series(
    "dispensers",
    (60, 70, 80, 90, 100),
    ("hand_wash", 179, 434, MINT, 31),
    ("body_lotion", 204, 577, PINK, 34),
    ("soap_pump", 165, 382, TEAL, 28),
    ("gel_pump", 188, 478, BLUE, 33),
    ("foam_cleanser", 194, 413, IVORY, 36),
    ("syrup_pump", 242, 816, KRAFT, 37),
    ("sanitizer_pump", 219, 628, LEAF, 35),
    ("dish_liquid_pump", 198, 559, CITRUS, 27),
    ("face_wash", 159, 367, PLUM, 29),
    ("oil_pump_bottle", 231, 695, GOLD, 38),
)
_series(
    "pantry_boxes",
    (85, 105, 125, 145, 165),
    ("granola_box", 63, 218, 384, KRAFT, 76),
    ("rice_cereal", 71, 259, 429, GOLD, 82),
    ("noodle_box", 56, 191, 333, RED, 69),
    ("soup_mix", 48, 157, 194, TEAL, 79),
    ("wafer_box", 57, 208, 260, PINK, 88),
    ("bread_mix", 76, 199, 571, CLAY, 65),
    ("cake_mix", 62, 187, 456, IVORY, 71),
    ("herbal_tea", 79, 126, 153, LEAF, 83),
    ("corn_flakes", 65, 271, 403, CITRUS, 91),
    ("coffee_pods", 94, 148, 249, PLUM, 77),
)
_series(
    "cartons",
    (52, 60, 68, 76, 84),
    ("almond_milk", 69, 214, 912, KRAFT, 35),
    ("soy_milk", 68, 208, 888, IVORY, 36),
    ("rice_milk", 67, 188, 756, BLUE, 38),
    ("coconut_milk", 69, 181, 759, MINT, 32),
    ("chocolate_milk", 66, 175, 701, CLAY, 34),
    ("buttermilk", 68, 192, 820, TEAL, 33),
    ("peach_nectar", 71, 221, 968, GOLD, 39),
    ("lemonade_carton", 70, 197, 856, CITRUS, 31),
    ("cranberry_carton", 67, 224, 903, RED, 37),
    ("vegetable_stock", 69, 233, 992, LEAF, 40),
)
_series(
    "stationery",
    (100, 125, 150, 175, 200),
    ("field_journal", 219, 29, 471, LEAF, 3),
    ("sketchbook", 208, 23, 348, KRAFT, 1),
    ("lab_notebook", 224, 24, 416, BLUE, 4),
    ("travel_diary", 201, 31, 478, TEAL, 2),
    ("address_book", 195, 26, 387, PLUM, 3),
    ("planner", 211, 33, 534, PINK, 5),
    ("recipe_book", 231, 39, 647, RED, 2),
    ("ledger", 243, 37, 711, INK, 4),
    ("music_notebook", 216, 21, 379, IVORY, 6),
    ("sample_book", 184, 42, 591, GOLD, 1),
)
_series(
    "cases",
    (140, 180, 220, 260, 300),
    ("camera_case", 164, 96, 399, INK, 28),
    ("lens_case", 143, 132, 416, BLUE, 27),
    ("watch_case", 116, 77, 283, PLUM, 21),
    ("parts_case", 171, 52, 277, TEAL, 31),
    ("drill_bit_case", 124, 48, 357, RED, 29),
    ("microphone_case", 153, 89, 439, STEEL, 35),
    ("brush_case", 108, 51, 188, MINT, 18),
    ("cable_case", 174, 83, 339, LEAF, 33),
    ("meter_case", 148, 69, 295, GOLD, 25),
    ("sample_case", 186, 103, 453, CITRUS, 36),
)
_series(
    "spools",
    (45, 60, 75, 90, 105),
    ("copper_wire", 93, 684, BRASS, 11),
    ("braided_cord", 102, 221, LEAF, 7),
    ("nylon_line", 72, 168, IVORY, 12),
    ("solder_wire", 64, 522, STEEL, 9),
    ("garden_twine", 124, 264, KRAFT, 8),
    ("embroidery_thread", 83, 138, PLUM, 13),
    ("silk_thread", 77, 118, PINK, 10),
    ("silicone_tube", 114, 241, MINT, 6),
    ("elastic_cord", 98, 207, BLUE, 5),
    ("paracord", 136, 298, CITRUS, 9),
)
_series(
    "shipping",
    (160, 210, 260, 310, 360),
    ("book_mailer", 192, 53, 818, KRAFT, 43),
    ("padded_parcel", 182, 94, 468, IVORY, 48),
    ("parts_carton", 191, 148, 1294, BLUE, 52),
    ("return_box", 203, 133, 759, KRAFT, 37),
    ("shoe_carton", 162, 114, 812, TEAL, 49),
    ("sample_parcel", 155, 89, 557, MINT, 38),
    ("supply_carton", 214, 186, 1788, KRAFT, 57),
    ("gift_carton", 188, 129, 583, RED, 45),
    ("equipment_parcel", 211, 157, 1943, INK, 54),
    ("courier_box", 143, 108, 600, CITRUS, 41),
)
