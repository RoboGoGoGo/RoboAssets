"""Kitchen storage, compatible substitutions and independent inventory controls."""

from collections import defaultdict
from dataclasses import dataclass, replace
from functools import lru_cache
from math import pi
from zlib import crc32

from .collection.pans import PANS
from .collection.serving_tongs import TILLAMPAD
from .collection.tool_contact import GRIP_POSITIVE_Y, TOOLS
from .grip import _variant_contacts
from .kitchen_scans import mug_yaw, scan_choices
from .library import load
from .model_info import item_info as item_info
from .object_types import model_alternatives, models_for
from .scene import Place

DENSITIES = ("sparse", "tidy", "everyday", "busy", "cluttered")
HOUSEHOLDS = 256

# Each list fits a specific footprint, shelf clearance and neighbouring contents.
# The original article stays first for the gallery and for household zero.
_ALTERNATIVES = {
    "apple": "pear plum peach avocado satsuma kiwi fig juicing_orange apricot granny_smith conference_pear hass_avocado",
    "avocado": "pbr_sweet_corn beetroot salad_tomato plum pear peach persimmon",
    "pbr_bell_pepper": "pbr_mango pomegranate white_grapefruit eggplant kohlrabi",
    "pbr_carrot": "pbr_ginger pbr_sweet_potato pbr_potato pbr_banana",
    "pbr_cucumber": "pbr_banana pbr_sweet_potato pbr_carrot",
    "pbr_broccoli": "pbr_cauliflower cantaloupe pbr_coconut butternut_squash",
    "red_onion": "pbr_mango pbr_bell_pepper eggplant pbr_potato",
    "garlic": "chestnut_mushroom radish fig shallot",
    "shallot": "radish apricot passion_fruit chestnut_mushroom",
    "lime": "passion_fruit kiwi apricot plum",
    "kefir": "oat_milk soy_milk almond_drink chocolate_milk cream_carton",
    "orange_juice": "pineapple_juice berry_juice apple_juice tomato_juice",
    "juice_bottle": "juice_pouch pineapple_juice",
    "apple_juice": "cranberry_carton_60mm lemonade_carton_60mm vegetable_stock_60mm peach_nectar_60mm",
    "chocolate_milk": "buttermilk_60mm rice_milk_60mm coconut_milk_60mm almond_milk_60mm",
    "cheddar_block": "pbr_cheese_wedge pbr_butter_stick",
    "tofu_pack": "pbr_beef_steak pbr_cheese_wedge",
    "soy_sauce": "teriyaki_sauce_50mm salad_dressing_50mm mustard_squeeze_bottle",
    "ketchup": "barbecue_squeeze_bottle mayonnaise_squeeze_bottle sriracha_squeeze_bottle ketchup_squeeze_bottle",
    "pickle_jar": "green_olives_jar pickled_onions_jar relish_jar_76mm salsa_jar_76mm mustard_jar_76mm pesto_jar_76mm",
    "jam_jar": "strawberry_jam_jar marmalade_jar_76mm honey_jar hazelnut_spread_jar",
    "spice_jar": "pepper_jar curry_paste_jar pbr_guldfisk_spice_jar pbr_aftonhaj_shaker pbr_citronhaj_spice_jar pbr_ikea_365_ihardig_pepper_mill",
    "salt_jar": "pepper_jar pbr_citronhaj_spice_mill pbr_plats_steel_shaker pbr_citronhaj_spice_bottle",
    "honey_jar": "peanut_butter_jar honey_squeeze_bottle caramel_squeeze_bottle chocolate_squeeze_bottle",
    "nut_butter": "peanut_butter_jar hazelnut_spread_jar instant_coffee_jar jam_jar",
    "corn_tin": "green_peas_tin pineapple_tin olives_tin evaporated_milk_tin peach_tin_76mm",
    "beans_tin": "black_beans_tin chili_tin_76mm chickpea_tin_76mm coconut_tin_76mm",
    "soup_tin": "chicken_soup_tin tomato_soup_tin lentil_soup_tin green_peas_tin",
    "tuna_tin": "salmon_tin_76mm sardine_tin_76mm fruit_tin_76mm",
    "coffee_tin": "pbr_blomning_coffee_tin pbr_aftonhaj_swing_tin coffee_can instant_coffee_jar",
    "tea_tin": "matcha_tin_76mm coffee_jar_76mm pbr_eklatera_black_jar",
    "sugar_jar": "brown_sugar pbr_citronhaj_sugar_pourer sugar_box",
    "tea_box": "breakfast_tea herbal_tea_85mm coffee_pods_85mm",
    "crackers": "macaroni_box sugar_box cocoa_box baking_soda_box salt_box",
    "baking_mix": "cake_flour baking_soda cornstarch instant_yeast",
    "cornstarch": "gelatin_box jelly_box pudding_mix_box baking_soda_box",
    "pasta_box": "noodle_box_85mm soup_mix_85mm lasagna_box",
    "rice_box": "granola_box_85mm rice_cereal_85mm corn_flakes_85mm wafer_box_85mm bread_mix_85mm",
    "olive_oil": "chili_oil_50mm sesame_oil_50mm vinegar pbr_citronhaj_oil_pourer",
    "vinegar": "salad_dressing_50mm sesame_oil_50mm soy_sauce",
    "water_goblet": "picardie_highball cold_brew_glass soda_cup smoothie_cup",
    "coffee_beaker": "picardie_675 picardie_1038 picardie_gray picardie_438 picardie_3",
    "latte_cup": "cup juice_cup camp_cup espresso_cup",
    "ramekin": "daggaster_bowl matcha_chawan latte_bowl rice_bowl pbr_havsgadda_ribbed_bowl",
    "sauce_dish": "sample_cup porcelain_demitasse espresso_cup",
    "plate": "side_plate saucer",
    "dish_soap": "hand_wash foam_soap dishwashing_liquid_bottle",
}

# Keep commercial products grouped by use and package clearance. The explicit
# names pin the selection order even when the catalog grows.
_ALTERNATIVES["iced_coffee"] = """
    pbr_jones_soda_pop_jones_orange_cream_prebiotic_soda_12
    pbr_jones_soda_pop_jones_strawberry_passionfruit_prebiot
    pbr_jones_soda_pop_jones_mixed_berry_kiwi_prebiotic_soda
    pbr_jones_soda_pop_jones_pineapple_ginger_prebiotic_soda
    pbr_olipop_caramel_apple
    pbr_olipop_pomegranate_sparkle
    pbr_olipop_orange_cream
    pbr_olipop_crisp_apple
    pbr_olipop_classic_grape
    pbr_olipop_strawberry_vanilla
    pbr_olipop_vintage_cola
    pbr_olipop_ginger_ale
    pbr_olipop_cream_soda
    pbr_olipop_classic_root_beer
    pbr_olipop_citrus_rush
    pbr_olipop_lemon_lime
    pbr_olipop_cherry_cola
    pbr_olipop_raspberry_sherbet
"""
_ALTERNATIVES["hot_sauce"] = """
    pbr_cholula_mild_guajillo_hot_sauce_5_0_fl_oz
    pbr_frank_s_redhot_original_cayenne_pepper_hot_sauce_5_0
    pbr_old_bay_hot_sauce_5_0_oz
"""
_ALTERNATIVES["pasta_sauce"] = """
    pbr_cholula_cochinita_pibil_cooking_sauce
    pbr_cholula_mild_salsa_12_0_oz
    pbr_momofuku_sweet_sour_sauce
    pbr_momofuku_momoyaki_sauce
    pbr_momofuku_chili_crunch_sauce
    pbr_momofuku_miso_ginger_sauce
    pbr_momofuku_sweet_spicy_sauce
"""
_ALTERNATIVES["cinnamon_jar"] = """
    pbr_lawry_s_hot_seasoned_salt_3_5_oz
    pbr_mccormick_culinary_black_peppercorn_grinder_1_24_oz
    pbr_mccormick_culinary_sea_salt_grinder_2_12_oz
    pbr_mccormick_gourmet_fleur_de_sel_salt_2_5_oz
    pbr_mccormick_culinary_ground_ancho_chile_pepper_16_0_oz
    pbr_mccormick_culinary_ground_cayenne_pepper_14_0_oz
    pbr_lawry_s_salt_free_17_seasoning_20_0_oz
    pbr_lawry_s_seasoned_pepper_10_3_oz
    pbr_lawry_s_salt_free_garlic_herb_seasoning_20_0_oz
"""
_ALTERNATIVES["cocoa_tin"] = """
    pbr_burlap_barrel_pumpkin_spice_sugar
    pbr_burlap_barrel_cinnamon_vanilla_spiced_honey
    pbr_burlap_barrel_cinnamon_cardamom_ginger_spiced_sprink
    pbr_mccormick_culinary_pure_anise_extract_16_0_fl_oz
    pbr_mccormick_culinary_pure_orange_extract_16_0_fl_oz
    pbr_mccormick_culinary_imitation_coconut_extract_16_0_fl
    pbr_mccormick_culinary_imitation_banana_extract_16_0_fl
    pbr_mccormick_culinary_pure_vanilla_extract_16_0_fl_oz
    pbr_mccormick_culinary_imitation_vanilla_flavor_16_0_fl
    pbr_burlap_barrel_cinnamon_extract
"""
_CHOCOLATE = """
    pbr_raaka_maple_date_oat
    pbr_raaka_double_chocolate_chip
    pbr_raaka_apple_chai
    pbr_raaka_raspberry_waffle_crunch
    pbr_raaka_strawberry_cream
    pbr_raaka_bananas_foster
    pbr_raaka_bourbon_cask_aged
""".split()


@lru_cache(maxsize=None)
def article(key):
    return _variant_contacts(load(key, fidelity="L1" if load(key).movable else "L0"))


@dataclass(frozen=True)
class Slot:
    choices: tuple[Place, ...]
    minimum: int = 0
    carrier: tuple[str, str] | None = None
    offset: int = 0
    # Restore these placements only when a previously saved recipe names them.
    saved_only: tuple[Place, ...] = ()
    # Extra variants and optional scans never change the saved household cycle.
    household_count: int | None = None

    def options(self, pinned=None):
        return self.choices + tuple(p for p in self.saved_only if p.asset.name == pinned)

    def pick(self, household):
        return self.choices[
            (household + self.offset if household else 0)
            % (self.household_count or len(self.choices))
        ]

    @property
    def swappable(self):
        """Only independent loose objects. A station and its two tools form one kit."""
        return (
            len(self.choices) > 1
            and not self.choices[0].name.startswith("station_tool_")
            and all(p.asset.movable and not p.asset.joints for p in self.choices)
        )


def supports(inventory, extra=()):
    """Map each loose item to the supporting part in the closed layout.

    A placement name identifies the slot across plans. Its support can change
    with the layout, e.g. a spice jar on a pantry or wall cupboard shelf.
    """
    tops = defaultdict(list)
    for slot in inventory:
        if len(slot.choices) != 1:
            continue
        owner = slot.choices[0]
        rotation = owner.root[:3, :3]
        for part in owner.asset.parts:
            x, y, z = rotation @ part.center + owner.center
            w, d, h = abs(rotation) @ part.half
            tops[round(z + h, 5)].append((x, y, w, d, owner.name, part))
    result = {}
    loose = [slot.choices[0] for slot in inventory if slot.swappable]
    for place in (*loose, *extra):
        x, y, z = place.center
        if place.asset.name in PANS:
            x, y, z = (place.root @ [-PANS[place.asset.name].offset / 1000, 0, 0, 1])[:3]
        matches = [
            (owner, part)
            for u, v, w, d, owner, part in tops[round(z, 5)]
            if abs(x - u) < w and abs(y - v) < d
        ]
        # Prefer the visible shelf. In the sink the physical basin sits
        # slightly above its decorative liner to keep the drain clear.
        visible = [(owner, part) for owner, part in matches if part.visible]
        matches = visible or matches
        if len(matches) != 1:
            raise ValueError(f"Cannot identify the supporting surface for {place.name!r}")
        owner, part = matches[0]
        result[place.name] = owner, part.name
    return result


# Earlier recipes may explicitly request a simple version of a pot or utensil.
# Retain its full transform for replay. New kitchens draw only from the first
# column, where the model fits its shelf including its handles and lid.
_STORAGE = {
    "pbr_steel_wok": (
        "pbr_vardagen_casserole pbr_klippfisk_saucepan pbr_stainless_stockpot "
        "pbr_middagsmat_steel_saucepan",
        "casserole saucepan steamer_pan",
    ),
    "pbr_enameled_dutch_oven": (
        "salad_bowl serving_bowl blanda_bamboo pbr_colander pbr_annons_lidded_pot",
        "steamer_basket",
    ),
    "pbr_cast_iron_skillet": (
        "pasta_plate dinner_plate pbr_vardagen_casserole pbr_ikea_365_saucepan "
        "pbr_klippfisk_frying_pan",
        "casserole",
    ),
    "slotted_spatula": (
        "pbr_silicone_spatula pbr_serving_tongs pbr_knorrhane_cooking_spoon "
        "pbr_knorrhane_spoon pbr_balloon_whisk",
        "pasta_server pie_server salad_paddle cheese_plane",
    ),
}


def _storage(p):
    """Locate articles on actual shelf tops, including moving drawer bottoms."""
    parts = {b.name: b for b in p.asset.parts}

    def on(key, x, y, items, minimum=0, yaw=0, saved_only="", variants=()):
        b = parts[key]
        point = (p.root @ [x, y, b.center[2] + b.half[2], 1])[:3]
        label = f"{p.name}__{key}__{round(x * 1000)}_{round(y * 1000)}".replace("-", "m")

        def placed(names):
            # The ladles and scoops point along +Y. Turn their grips towards
            # the drawer front like the spatulas and whisk in the same tray.
            return tuple(
                Place(label, article(k), point, p.yaw + yaw + (pi if k in GRIP_POSITIVE_Y else 0))
                for k in names.split()
            )

        parent = None if b.link == "fixed" else (p.name, b.link)
        regular = placed(items)
        extra = placed(" ".join(variants))
        return Slot(
            regular + extra,
            minimum,
            parent,
            crc32(label.encode()) % 1024,
            placed(saved_only),
            household_count=len(regular) if extra else None,
        )

    if p.asset.name == "drawers":
        yield on("drawer_2_bottom", -0.124, -0.08, "dinner_fork butter_spreader lemon_zester")
        yield on(
            "drawer_2_bottom",
            -0.050,
            -0.08,
            "butter_spreader dinner_fork toast_tongs",
            1,
            variants=(TILLAMPAD,),
        )
        yield on(
            "drawer_2_bottom",
            0.035,
            -0.08,
            "oxo_y_peeler rubbermaid_fg1962 mercer_m35112",
            2,
            variants=(*model_alternatives("oxo_y_peeler"), *models_for("tea_infuser")),
        )
        yield on(
            "drawer_2_bottom",
            0.125,
            -0.08,
            "cheese_plane pie_server salad_paddle",
            3,
            variants=model_alternatives("cheese_plane"),
        )
        yield on("drawer_2_bottom", 0, 0.158, "herb_stripper honey_dipper chocolate_packet", 4)
        yield on(
            "drawer_1_bottom",
            -0.086,
            0,
            "pbr_silicone_spatula pbr_serving_tongs pizza_wheel vollrath_52023 oxo_11281100 "
            "oxo_11280100 pbr_ikea_365_hjalte_soup_ladle",
            1,
            saved_only="slotted_spatula pasta_server",
            variants=(
                *model_alternatives("pbr_ikea_365_hjalte_soup_ladle"),
                TILLAMPAD,
                *model_alternatives("pizza_wheel"),
            ),
        )
        yield on(
            "drawer_1_bottom",
            0.082,
            -0.073,
            "pbr_kitchen_shears pbr_garlic_press pbr_swivel_peeler pbr_balloon_whisk",
            2,
            variants=(
                *model_alternatives("pbr_swivel_peeler"),
                *models_for("ice_cream_scoop"),
                *model_alternatives("pbr_balloon_whisk"),
                *models_for("dough_whisk"),
                *models_for("tea_infuser"),
                *model_alternatives("pbr_garlic_press"),
            ),
        )
        yield on(
            "drawer_1_bottom",
            0.074,
            0.154,
            "pastry_blender finch_wire_egg_slicer pbr_lattbakad_scraper",
            3,
        )
        yield on("drawer_0_bottom", 0, -0.10, "divided_bento lunchbox butter_dish", 1)
        yield on("drawer_0_bottom", 0, 0.128, "kitchen_towel napkin tea_cloth", 2)
    elif p.asset.name.startswith("refrigerator_"):
        floor = "ceiling_partition" if "ceiling_partition" in parts else "drawer_0_bottom"
        yield on(floor, -0.145, 0, "frozen_pizza pbr_whole_fish pbr_whole_chicken")
        yield on(floor, 0.145, -0.092, "ice_cream_tub sorbet_bars", 1)
        yield on(floor, 0.145, 0.117, "ice_cube_tray fresh_ravioli", 2)
        for name, b in parts.items():
            if name.startswith("door") and "_rack_" in name:
                # These 18 mm racks have room for slim wrapped chocolate bars.
                start = int(name[-1]) + int(b.link == "door_right") * 2
                items = _CHOCOLATE[start:] + _CHOCOLATE[:start]
                # Look into the door from the open side of the rack. The
                # wrapper front is on local -Y and the door liner is behind it.
                yield on(
                    name, b.center[0], b.center[1] - 0.0005, " ".join(items), int(name[-1]), yaw=pi
                )
                yield on(
                    name,
                    b.center[0] + 0.102,
                    b.center[1] - 0.0005,
                    " ".join(items[::-1]),
                    3 + int(name[-1]),
                    yaw=pi,
                )
    elif p.asset.name == "dishwasher":
        yield on("basket_0", -0.131, 0.104, "plate side_plate soup_bowl", 2)
        yield on("basket_0", 0.122, 0.104, "bowl soup_bowl rice_bowl", 3)
        yield on("basket_1", -0.110, 0.09, "tea_cup cup coffee_beaker", 1)
        yield on("basket_1", 0.106, 0.065, "espresso_cup juice_cup tumbler", 3)
        yield on("basket_1", 0.102, -0.109, "ramekin sauce_dish", 4)


# Free space at the authored origin in local axes. The type supplies candidates,
# the room supplies the clearance. No scaling or inferred grasp permissions.
_VARIANT_SPACE_MM = {"sponge": (112, 126, 36), "toast_tongs": (55, 204, 31)}


def _variants(places, place):
    # Existing scans have their own clearances and box contacts. The modeled
    # mugs use their detailed collisions and preferred grip sites.
    yaw = mug_yaw(places, place)
    if yaw is not None:
        for name in models_for("mug"):
            if name == place.asset.name or name.startswith("scan_"):
                continue
            asset = article(name)
            # Turned vessels have a -Y handle. The others have a +X handle.
            turn = pi / 2 if name in ("cortado_mug", "stoneware_diner_mug") else 0
            mug = replace(place, asset=asset, yaw=yaw + turn)
            if turn and place.name != "cortado_mug":
                # These vessels put the origin on the cup axis. Center the
                # complete footprint, including the handle, in the table space.
                x, y = asset.bounds.mean(axis=0)[:2]
                mug = replace(mug, center=(mug.root @ [-x, -y, 0, 1])[:3])
            yield mug
    # The prep slot holds a whisk directly. The shared utensil slot already
    # offers it in the household cycle, at the same origin and orientation.
    if place.asset.name in ("slotted_spatula", "pbr_balloon_whisk"):
        for name in (*model_alternatives("pbr_balloon_whisk"), *models_for("dough_whisk")):
            yield replace(place, asset=article(name))
    if place.asset.name == "slotted_spatula":
        yield replace(place, asset=article(TILLAMPAD))
    if place.asset.name == "pbr_swivel_peeler":
        for name in model_alternatives(place.asset.name):
            yield replace(place, asset=article(name))
    # These shelves already hold a wrapped stick and a small cream carton.
    # Keep alternate forms out of the deterministic household sequence.
    if place.asset.name == "cheddar_block":
        yield replace(place, asset=article("butter_stick"))
    if place.asset.name == "kefir":
        yield replace(place, asset=article("heavy_cream"))
    if place.asset.name == "butter_stick":
        yield replace(place, asset=article("pbr_butter_stick"))
    space = _VARIANT_SPACE_MM.get(place.asset.name)
    if space:
        for name in model_alternatives(place.asset.name):
            # A utensil can also be stocked directly in a drawer. Use the
            # same full contact geometry in both locations.
            asset = article(name) if name in TOOLS else _variant_contacts(load(name))
            lo, hi = asset.bounds * 1000
            if (
                asset.movable
                and not asset.joints
                and abs(lo[2]) < 1e-5
                and hi[2] <= space[2] + 1e-5
                and all(max(-lo[i], hi[i]) * 2 <= space[i] + 1e-5 for i in (0, 1))
            ):
                yield replace(place, asset=asset)


def inventory(places):
    """Build one deterministic set of choices for both Studio and Python."""
    result = []
    places = tuple(places)
    for p in places:
        key = p.asset.name
        offset = crc32(p.name.encode()) % 1024
        if key in PANS and p.center[2] > 0.8:
            # Pin the base of the bowl to the burner. A handle changes the
            # assembly origin, so each alternative needs its own transform.
            pans = [p]
            for name, pan in PANS.items():
                if name != key:
                    dx = (pan.offset - PANS[key].offset) / 1000
                    center = (p.root @ [dx, 0, 0, 1])[:3]
                    pans.append(replace(p, asset=article(name), center=center))
            result.append(Slot(tuple(pans), offset=offset))
            continue
        options, previous = _STORAGE.get(key, (_ALTERNATIVES.get(key, ""), ""))
        # Keep complete dining place settings intact.
        if key == "plate" and p.center[2] > 0.7:
            options = ""
        level = 0
        if options or key in (
            "pbr_stamling_dish_rack",
            "pbr_yamazaki_paper_towel_dispenser_steel_wood",
            "biscuits",
            "dishcloth",
            "sponge",
            "sugar_box",
            "iced_coffee",
            "kitchen_timer",
            "toast_tongs",
            "napkin",
            "tea_cloth",
            "box_grater",
            "espresso_beans",
            "pbr_measuring_spoons",
            "cork_coaster",
        ):
            level = 1 + offset % 2
        if key in ("plate", "pbr_cast_iron_skillet", "dish_soap", "dinner_fork", "butter_spreader"):
            level = 0
        if key == "cork_coaster":
            level = 3

        # Small offsets break shelf alignment without moving an item off its support.
        def alternative(k, i, p=p):
            dx = (
                0
                if p.asset.name in ("pbr_cucumber", "pbr_steel_wok", "pbr_cast_iron_skillet")
                else (i % 3 - 1) * 0.003
            )
            center = (p.root @ [dx, 0, 0, 1])[:3]
            return replace(
                p,
                asset=article(k),
                center=center,
                yaw=p.yaw
                + (pi if k in ("pie_server", "cheese_plane", "pbr_knorrhane_spoon") else 0),
            )

        choices = tuple(alternative(k, i) for i, k in enumerate(options.split()))
        saved = tuple(alternative(k, i) for i, k in enumerate(previous.split()))
        if key == "slotted_spatula":
            # Only old recipes still use the tool that names this placement.
            saved = (p, *saved)
        else:
            choices = (p, *choices)
        extra = (*_variants(places, p), *scan_choices(places, p, load))
        if p.name == "cortado_mug":
            # The original approach leaves 46.6 mm to the front edge. The
            # replacement mugs extend as far as 62.8 mm in that direction.
            x, y, z = p.center
            extra = tuple(replace(q, center=(x, y + 0.025, z)) for q in extra)
        result.append(
            Slot(
                choices + extra,
                level,
                offset=offset,
                saved_only=saved,
                household_count=len(choices) if extra else None,
            )
        )
        if key in ("drawers", "dishwasher") or key.startswith("refrigerator_"):
            result.extend(_storage(p))
    return tuple(result)
