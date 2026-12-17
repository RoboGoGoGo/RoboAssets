"""Named stock in millimetres and grams. Dimensions and masses are illustrative.

Round goods use a diameter and height. Rectangular goods use width, depth and
height. The final number controls a family-specific feature, never the ID.
"""

from dataclasses import dataclass

from .finishes import CITRUS, INK, IVORY, OAK, RED, STEEL, TEAL
from .model import Finish

BLUE = Finish((48, 94, 154), 0.38)
LEAF = Finish((89, 133, 62), 0.57)
PLUM = Finish((109, 51, 87), 0.44)
CLAY = Finish((185, 83, 47), 0.69)
GOLD = Finish((237, 184, 53), 0.44)
MINT = Finish((140, 191, 165), 0.43)
PINK = Finish((216, 141, 137), 0.56)
KRAFT = Finish((183, 140, 92), 0.79)


@dataclass(frozen=True)
class Recipe:
    family: str
    size: tuple
    grams: int
    material: Finish
    feature: int


RECIPES: dict[str, Recipe] = {}


def _group(family, *rows):
    for name, *dimensions, grams, material, feature in rows:
        if name in RECIPES:
            raise ValueError(f"Duplicate stock ID: {name}")
        RECIPES[name] = Recipe(family, tuple(dimensions), grams, material, feature)


# Width of the shoulder as a percentage of diameter.
_group(
    "produce",
    ("apple", 82, 84, 192, RED, 98),
    ("pear", 78, 119, 183, LEAF, 53),
    ("lemon", 65, 91, 114, GOLD, 80),
    ("lime", 54, 67, 77, LEAF, 87),
    ("plum", 59, 66, 82, PLUM, 89),
    ("peach", 76, 77, 155, PINK, 94),
    ("tomato", 79, 70, 164, RED, 92),
    ("eggplant", 81, 184, 303, PLUM, 61),
    ("persimmon", 84, 68, 175, CITRUS, 97),
    ("avocado", 76, 109, 193, TEAL, 68),
)

# Neck diameter.
_group(
    "bottles",
    ("olive_oil", 78, 301, 920, LEAF, 28),
    ("vinegar", 66, 247, 630, CLAY, 23),
    ("soy_sauce", 58, 186, 328, PLUM, 25),
    ("mineral_water", 83, 284, 1050, BLUE, 29),
    ("juice_bottle", 92, 235, 962, CITRUS, 46),
    ("ketchup", 71, 221, 530, RED, 42),
    ("maple_syrup", 89, 190, 675, CLAY, 35),
    ("milk_bottle", 86, 256, 1100, IVORY, 48),
    ("hot_sauce", 44, 174, 190, RED, 19),
    ("travel_flask", 73, 212, 320, STEEL, 49),
)

# Number of ribs around the can.
_group(
    "tins",
    ("soup_tin", 76, 111, 452, RED, 3),
    ("corn_tin", 74, 88, 357, GOLD, 4),
    ("tuna_tin", 86, 41, 197, BLUE, 1),
    ("beans_tin", 72, 114, 454, CLAY, 2),
    ("tomato_paste", 53, 80, 183, RED, 1),
    ("tea_tin", 94, 145, 290, TEAL, 0),
    ("coffee_tin", 128, 155, 613, PLUM, 2),
    ("biscuit_tin", 191, 68, 660, BLUE, 0),
    ("cocoa_tin", 92, 117, 321, CLAY, 1),
    ("pet_food_tin", 69, 61, 205, LEAF, 3),
)

# Width of screw lid as percentage of body.
_group(
    "jars",
    ("honey_jar", 84, 114, 563, GOLD, 79),
    ("jam_jar", 77, 98, 422, RED, 91),
    ("pickle_jar", 94, 168, 811, LEAF, 84),
    ("pasta_sauce", 82, 157, 672, CLAY, 77),
    ("nut_butter", 91, 129, 563, KRAFT, 97),
    ("salt_jar", 65, 112, 251, IVORY, 76),
    ("spice_jar", 46, 103, 126, CITRUS, 88),
    ("flour_jar", 132, 204, 1210, IVORY, 93),
    ("rice_jar", 143, 249, 1880, KRAFT, 83),
    ("sugar_jar", 112, 163, 844, MINT, 95),
)

# Front label width in percent.
_group(
    "pantry_boxes",
    ("cereal", 185, 65, 283, 499, GOLD, 81),
    ("oats", 148, 78, 220, 565, KRAFT, 68),
    ("crackers", 109, 55, 187, 252, RED, 89),
    ("tea_box", 142, 71, 86, 164, LEAF, 59),
    ("pasta_box", 86, 45, 272, 534, BLUE, 74),
    ("biscuits", 177, 53, 118, 309, CLAY, 63),
    ("rice_box", 111, 74, 195, 793, TEAL, 83),
    ("baking_mix", 138, 52, 179, 474, PINK, 71),
    ("cocoa_box", 104, 58, 138, 311, PLUM, 93),
    ("cornstarch", 96, 62, 151, 425, IVORY, 67),
)

# Gable height.
_group(
    "cartons",
    ("whole_milk", 72, 72, 222, 1060, BLUE, 32),
    ("oat_milk", 76, 71, 238, 1090, KRAFT, 31),
    ("cream_carton", 68, 68, 130, 295, IVORY, 24),
    ("orange_juice", 88, 88, 257, 1520, CITRUS, 35),
    ("apple_juice", 69, 67, 179, 552, LEAF, 27),
    ("soy_milk", 73, 69, 204, 812, TEAL, 29),
    ("tomato_juice", 65, 65, 155, 407, RED, 25),
    ("lemonade", 92, 91, 270, 1820, GOLD, 36),
    ("chocolate_milk", 58, 56, 141, 284, CLAY, 21),
    ("berry_juice", 62, 60, 144, 316, PLUM, 23),
)

# Length of pump head.
_group(
    "dispensers",
    ("hand_wash", 78, 184, 483, TEAL, 42),
    ("dish_soap", 86, 239, 792, LEAF, 55),
    ("shampoo", 72, 224, 574, BLUE, 43),
    ("conditioner", 74, 219, 559, IVORY, 45),
    ("body_lotion", 83, 217, 669, MINT, 52),
    ("face_cleanser", 57, 168, 251, PINK, 34),
    ("body_wash", 92, 248, 903, CITRUS, 56),
    ("foam_soap", 81, 177, 401, IVORY, 48),
    ("hand_cream", 63, 152, 265, PLUM, 37),
    ("syrup_pump", 97, 304, 1210, CLAY, 60),
)

# Diameter at the foot in percent.
_group(
    "dishes",
    ("rice_bowl", 122, 65, 244, IVORY, 44),
    ("soup_bowl", 177, 77, 410, TEAL, 54),
    ("salad_bowl", 242, 106, 705, OAK, 56),
    ("ramekin", 94, 52, 167, RED, 81),
    ("sauce_dish", 86, 25, 85, BLUE, 57),
    ("serving_bowl", 278, 118, 931, IVORY, 43),
    ("side_plate", 163, 21, 192, MINT, 72),
    ("dinner_plate", 264, 28, 552, TEAL, 71),
    ("pasta_plate", 233, 47, 539, IVORY, 59),
    ("saucer", 138, 19, 161, PLUM, 47),
)

_group(
    "drinkware",
    ("espresso_cup", 61, 58, 99, IVORY, 70),
    ("tea_cup", 88, 72, 146, TEAL, 62),
    ("juice_cup", 73, 107, 129, CITRUS, 80),
    ("coffee_beaker", 89, 121, 246, INK, 79),
    ("latte_cup", 99, 108, 292, RED, 52),
    ("water_goblet", 82, 149, 221, BLUE, 64),
    ("camp_cup", 90, 85, 94, STEEL, 91),
    ("soda_cup", 98, 165, 121, MINT, 65),
    ("smoothie_cup", 104, 178, 153, PINK, 59),
    ("sample_cup", 52, 61, 31, IVORY, 71),
)

# Mouth diameter in percent.
_group(
    "ceramics",
    ("bud_vase", 64, 148, 231, MINT, 28),
    ("urn_vase", 128, 215, 851, BLUE, 48),
    ("floor_vase", 208, 432, 3100, CLAY, 39),
    ("reed_vase", 76, 271, 531, IVORY, 42),
    ("bulb_vase", 127, 133, 508, PINK, 29),
    ("ginger_vase", 155, 201, 989, TEAL, 55),
    ("brush_pot", 92, 153, 420, INK, 84),
    ("pencil_pot", 82, 108, 271, GOLD, 89),
    ("herb_pot", 132, 118, 515, CLAY, 97),
    ("orchid_pot", 157, 164, 735, IVORY, 92),
)


# Number of folded layers.
_group(
    "linens",
    ("washcloth", 142, 132, 29, 87, MINT, 3),
    ("hand_towel", 236, 158, 48, 208, IVORY, 4),
    ("bath_towel", 334, 266, 92, 610, BLUE, 5),
    ("kitchen_towel", 192, 136, 28, 119, RED, 4),
    ("napkin", 164, 160, 18, 67, TEAL, 3),
    ("pillowcase", 251, 178, 34, 203, PINK, 4),
    ("blanket", 389, 296, 140, 1560, PLUM, 5),
    ("tea_cloth", 177, 112, 19, 77, KRAFT, 3),
    ("dishcloth", 151, 94, 23, 65, GOLD, 3),
    ("bath_mat", 301, 224, 69, 562, LEAF, 2),
)

# Number of cover rules.
_group(
    "stationery",
    ("pocket_diary", 92, 143, 18, 162, RED, 2),
    ("field_journal", 119, 178, 21, 253, LEAF, 3),
    ("sketchbook", 208, 286, 23, 653, KRAFT, 1),
    ("school_notebook", 151, 210, 12, 184, BLUE, 5),
    ("address_book", 131, 166, 26, 290, INK, 4),
    ("desk_planner", 234, 175, 27, 478, TEAL, 7),
    ("recipe_book", 202, 245, 38, 842, CLAY, 3),
    ("atlas", 265, 330, 42, 1740, BLUE, 2),
    ("photo_album", 244, 244, 46, 1040, PLUM, 1),
    ("memo_pad", 83, 118, 16, 95, GOLD, 6),
)

# Number of button columns below the display.
_group(
    "electronics",
    ("calculator", 83, 147, 18, 109, INK, 5),
    ("label_maker", 112, 202, 41, 318, BLUE, 6),
    ("desk_phone", 152, 204, 46, 553, IVORY, 3),
    ("card_terminal", 82, 174, 56, 371, TEAL, 4),
    ("audio_player", 54, 98, 15, 84, STEEL, 2),
    ("kitchen_timer", 78, 81, 26, 113, RED, 3),
    ("parcel_scanner", 71, 154, 34, 252, INK, 3),
    ("digital_meter", 94, 181, 37, 361, GOLD, 4),
    ("radio_handset", 63, 132, 38, 224, CLAY, 2),
    ("pocket_game", 89, 139, 22, 189, MINT, 2),
)

# Width of lid clamps.
_group(
    "cases",
    ("pencil_case", 203, 79, 42, 157, PLUM, 24),
    ("camera_case", 189, 152, 112, 456, INK, 50),
    ("glasses_case", 161, 69, 49, 108, CLAY, 29),
    ("travel_case", 269, 175, 94, 549, LEAF, 66),
    ("hardware_case", 281, 193, 69, 731, RED, 57),
    ("craft_box", 250, 195, 139, 621, PINK, 69),
    ("snack_box", 129, 94, 63, 155, TEAL, 41),
    ("cable_case", 144, 122, 56, 229, BLUE, 35),
    ("tea_chest", 226, 149, 99, 688, OAK, 55),
    ("storage_tote", 393, 284, 206, 1160, MINT, 91),
)

# Number of visible coils.
_group(
    "spools",
    ("cotton_thread", 38, 56, 34, RED, 7),
    ("sewing_thread", 33, 48, 29, BLUE, 9),
    ("twine_reel", 93, 124, 298, KRAFT, 14),
    ("ribbon_reel", 104, 38, 82, PINK, 3),
    ("copper_wire", 81, 89, 546, CLAY, 13),
    ("cable_reel", 162, 131, 1320, INK, 12),
    ("filament_reel", 201, 68, 1220, TEAL, 9),
    ("cord_reel", 134, 117, 690, IVORY, 10),
    ("yarn_spool", 71, 105, 123, PLUM, 11),
    ("elastic_reel", 84, 58, 155, LEAF, 5),
)

# Height of the candle's holder as a percentage of the wax height.
_group(
    "candles",
    ("tea_light", 38, 19, 19, IVORY, 92),
    ("votive", 49, 60, 82, MINT, 35),
    ("pillar_candle", 78, 143, 606, IVORY, 12),
    ("jar_candle", 87, 103, 445, PLUM, 97),
    ("table_candle", 57, 132, 266, RED, 18),
    ("travel_candle", 66, 48, 125, CLAY, 89),
    ("garden_candle", 123, 107, 880, GOLD, 86),
    ("taper_candle", 27, 203, 103, IVORY, 17),
    ("wide_candle", 110, 62, 440, TEAL, 22),
    ("spa_candle", 72, 88, 254, PINK, 75),
)

# Width of binding tape.
_group(
    "shipping",
    ("shoe_box", 318, 195, 117, 920, KRAFT, 49),
    ("mailer", 312, 231, 27, 388, IVORY, 35),
    ("sample_box", 122, 98, 76, 312, TEAL, 25),
    ("small_parcel", 156, 119, 92, 592, KRAFT, 44),
    ("medium_parcel", 283, 206, 163, 1420, KRAFT, 58),
    ("large_parcel", 416, 312, 261, 3500, KRAFT, 73),
    ("parts_box", 198, 142, 89, 880, BLUE, 47),
    ("gift_box", 184, 184, 142, 455, RED, 32),
    ("return_box", 224, 147, 62, 539, IVORY, 46),
    ("book_mailer", 261, 184, 49, 712, KRAFT, 42),
)

# Ball diameter and a decorative equatorial stripe width. Zero leaves a plain ball.
_group(
    "balls",
    ("table_tennis_ball", 40, 3, IVORY, 0),
    ("tennis_ball", 67, 58, LEAF, 3),
    ("squash_ball", 41, 24, INK, 0),
    ("racquetball", 57, 40, BLUE, 2),
    ("golf_ball", 43, 46, IVORY, 0),
    ("billiard_ball", 58, 168, RED, 18),
    ("foam_ball", 94, 78, CITRUS, 6),
    ("rubber_ball", 81, 146, TEAL, 8),
    ("practice_ball", 115, 230, GOLD, 10),
    ("play_ball", 182, 327, PLUM, 16),
)
