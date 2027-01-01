"""Kitchen placements for the existing Google Scanned Objects.

These are independent choices, kept outside the household cycle. Only explicit
swaps require a scan pack. Keep the original coordinates and rigid box contacts.
"""

from dataclasses import replace
from math import pi

# Where a scan faces away from the aisle, turn its label forward or its handle right.
_TURN = {
    "scan_threshold_porcelain_coffee_mug_all_over_bead_white": pi,
    "scan_don_franciscos_gourmet_coffee_medium_decaf_100_colombian_12_oz_340_g": pi / 2,
    "scan_nestle_nesquik_chocolate_powder_flavored_milk_additive_109_oz_canister": pi / 2,
}
_BY_POSITION = {
    "coffee_beaker": (
        "scan_ace_coffee_mug_kristen_16_oz_cup",
        "scan_room_essentials_mug_white_yellow",
        "scan_threshold_porcelain_coffee_mug_all_over_bead_white",
    ),
    "latte_cup": (
        "scan_cole_hardware_mug_classic_blue",
        "scan_room_essentials_mug_white_yellow",
        "scan_threshold_porcelain_coffee_mug_all_over_bead_white",
    ),
    "water_goblet": (
        "scan_ace_coffee_mug_kristen_16_oz_cup",
        "scan_cole_hardware_mug_classic_blue",
        "scan_room_essentials_mug_white_yellow",
    ),
    "table_cup": (
        "scan_ace_coffee_mug_kristen_16_oz_cup",
        "scan_cole_hardware_mug_classic_blue",
        "scan_room_essentials_mug_white_yellow",
        "scan_threshold_porcelain_coffee_mug_all_over_bead_white",
    ),
    "table_plate": (
        "scan_room_essentials_salad_plate_turquoise",
        "scan_threshold_salad_plate_square_rim_porcelain",
    ),
    "table_jam": ("scan_cole_hardware_butter_dish_square_red",),
    "plate": (
        "scan_room_essentials_salad_plate_turquoise",
        "scan_threshold_salad_plate_square_rim_porcelain",
        "scan_threshold_bead_cereal_bowl_white",
        "scan_now_designs_bowl_akita_black",
        "scan_room_essentials_bowl_turquiose",
        "scan_threshold_porcelain_serving_bowl_coupe_white",
    ),
    "ramekin": (
        "scan_45oz_ramekin_asst_deep_colors",
        "scan_bia_porcelain_ramekin_with_glazed_rim_35_45_oz_cup",
        "scan_cole_hardware_bowl_scirocco_yellowblue",
        "scan_now_designs_bowl_akita_black",
        "scan_room_essentials_bowl_turquiose",
        "scan_threshold_bead_cereal_bowl_white",
        "scan_utana_5_porcelain_ramekin_large",
    ),
    "sauce_dish": (
        "scan_45oz_ramekin_asst_deep_colors",
        "scan_bia_porcelain_ramekin_with_glazed_rim_35_45_oz_cup",
        "scan_cole_hardware_bowl_scirocco_yellowblue",
    ),
    "coffee_tin": (
        "scan_don_franciscos_gourmet_coffee_medium_decaf_100_colombian_12_oz_340_g",
        "scan_nescafe_16count_dolce_gusto_cappuccino_capsules",
        "scan_nescafe_nescafe_tc_stks_decaf_6_ct",
        "scan_nescafe_tasters_choice_instant_coffee_decaf_house_blend_light_7_oz",
    ),
    "cocoa_tin": (
        "scan_nestle_nesquik_chocolate_powder_flavored_milk_additive_109_oz_canister",
        "scan_swiss_miss_hot_cocoa_kcups_milk_chocolate_12_count",
    ),
    "tea_box": (
        "scan_the_coffee_bean_tea_leaf_kcup_packs_jasmine_green_tea_16_count",
        "scan_nescafe_16count_dolce_gusto_cappuccino_capsules",
        "scan_nescafe_memento_latte_caramel_8_08_oz_23_g_packets_64_oz_184_g",
        "scan_nescafe_momento_mocha_specialty_coffee_mix_8_ct",
        "scan_nescafe_nescafe_tc_stks_decaf_6_ct",
        "scan_swiss_miss_hot_cocoa_kcups_milk_chocolate_12_count",
    ),
    "crackers": (
        "scan_nestl_crunch_girl_scouts_cookie_flavors_caramel_coconut_78_oz_box",
        "scan_black_forest_fruit_snacks_juicy_filled_centers_10_pouches_9_oz_total",
        "scan_nestle_raisinets_milk_chocolate_35_oz_992_g",
    ),
    "baking_mix": ("scan_nestle_carnation_cinnamon_coffeecake_kit_1913oz",),
    "cornstarch": (
        "scan_nescafe_nescafe_tc_stks_decaf_6_ct",
        "scan_nestle_raisinets_milk_chocolate_35_oz_992_g",
    ),
    "pasta_box": (
        "scan_nestl_crunch_girl_scouts_cookie_flavors_caramel_coconut_78_oz_box",
        "scan_nestle_carnation_cinnamon_coffeecake_kit_1913oz",
    ),
    "rice_box": (
        "scan_nestl_crunch_girl_scouts_cookie_flavors_caramel_coconut_78_oz_box",
        "scan_black_forest_fruit_snacks_juicy_filled_centers_10_pouches_9_oz_total",
        "scan_nestle_carnation_cinnamon_coffeecake_kit_1913oz",
        "scan_vans_cereal_honey_nut_crunch_11_oz_box",
    ),
    "pbr_cast_iron_skillet": (
        "scan_chef_style_round_cake_pan_9_inch_pan",
        "scan_threshold_bistro_ceramic_dinner_plate_ruby_ring",
        "scan_threshold_dinner_plate_square_rim_white_porcelain",
        "scan_threshold_porcelain_serving_bowl_coupe_white",
    ),
    "pbr_steel_wok": (
        "scan_chef_style_round_cake_pan_9_inch_pan",
        "scan_threshold_bistro_ceramic_dinner_plate_ruby_ring",
        "scan_threshold_dinner_plate_square_rim_white_porcelain",
    ),
}


def mug_yaw(places, place):
    """Use each diner's right side, even when the original tumbler has no handle."""
    if place.asset.name == "tea_cup" and 0.75 < place.center[2] < 0.78:
        spreader = min(
            (p for p in places if p.asset.name == "butter_spreader"),
            key=lambda p: sum((a - b) ** 2 for a, b in zip(place.center, p.center, strict=True)),
        )
        return spreader.yaw
    if place.asset.name in ("water_goblet", "latte_cup", "coffee_beaker"):
        return place.yaw
    if place.name == "cortado_mug":
        return 0.0  # The coffee counter faces the aisle along -Y.
    return None


def scan_choices(places, place, load):
    role = place.asset.name
    yaw = place.yaw
    if place.name == "cortado_mug":
        # The deep counter admits the same four scans as a table setting.
        role = "table_cup"
        yaw = mug_yaw(places, place)
    if 0.75 < place.center[2] < 0.78:
        if role == "tea_cup":
            role = "table_cup"
            yaw = mug_yaw(places, place)
        elif role == "plate":
            role = "table_plate"
        elif role == "jam_jar":
            role = "table_jam"
    if role in ("pbr_cast_iron_skillet", "pbr_steel_wok"):
        if place.center[2] > 0.8:
            return ()
        # The source pot's long handle faces across the cabinet.
        yaw -= pi / (2 if role == "pbr_cast_iron_skillet" else 4)
    return tuple(
        replace(place, asset=load(name), yaw=yaw + _TURN.get(name, 0))
        for name in _BY_POSITION.get(role, ())
    )
