"""Original dimensioned recipes for movable objects and interactive fixtures."""

from functools import lru_cache
from importlib import import_module

from . import craft, daily, habitat, ikea, living, operate, originals
from .access200 import ACCESS200
from .home200 import HOME200, MASS
from .motion200 import MOTION200
from .objects200 import MASS as OBJECT_MASS
from .objects200 import OBJECTS200
from .parts import Model
from .spaces200 import MASS as SPACE_MASS
from .spaces200 import SPACES200

# Family, environment, source module, designs in publication order.
GROUPS = (
    (
        "kitchen_essentials",
        "kitchen",
        "kitchen",
        """
        kitchen_shears swivel_peeler garlic_press
        balloon_whisk soup_ladle silicone_spatula serving_tongs measuring_spoons
        cast_iron_skillet steel_wok enameled_dutch_oven frying_pan pressure_cooker
        electric_kettle french_press moka_pot ceramic_teapot milk_pitcher
        colander citrus_juicer chopping_block measuring_jug ceramic_mug
    """.split(),
    ),
    (
        "market_food",
        "kitchen",
        "food",
        """
        banana pineapple mango coconut dragon_fruit
        broccoli cauliflower carrot bell_pepper cucumber
        sweet_corn potato sweet_potato pumpkin ginger
        croissant baguette bagel pretzel cinnamon_roll
        cheese_wedge butter_stick beef_steak whole_chicken whole_fish
    """.split(),
    ),
    (
        "workshop_tools",
        "workshop",
        "tools",
        """
        adjustable_wrench ratchet_wrench torque_wrench combination_wrench pipe_cutter
        needle_nose_pliers locking_pliers wire_stripper diagonal_cutters crimping_tool
        ball_peen_hammer rubber_mallet hand_saw hacksaw utility_knife
        cordless_drill impact_driver angle_grinder orbital_sander jigsaw
        soldering_iron hot_glue_gun caulking_gun staple_gun digital_multimeter
    """.split(),
    ),
    (
        "mechanical_hardware",
        "assembly",
        "hardware",
        """
        hex_bolt socket_screw wing_nut locknut spring_washer
        ball_bearing tapered_bearing flange_bearing shaft_collar flexible_coupling
        spur_gear bevel_gear worm_gear timing_pulley chain_sprocket
        compression_spring extension_spring torsion_spring retaining_ring cotter_pin
        door_hinge swivel_caster ball_valve pipe_elbow quick_connect
    """.split(),
    ),
    (
        "interior_furniture",
        "home",
        "furniture",
        """
        mesh_office_chair folding_chair rocking_chair bar_stool upholstered_chair
        glass_coffee_table round_dining_table standing_desk folding_table marble_side_table
        leather_sofa fabric_loveseat recliner beanbag_chair chaise_longue
        bookshelf filing_cabinet wardrobe drawer_chest shoe_cabinet
        bunk_bed upholstered_bed vanity_table kitchen_trolley coat_rack
    """.split(),
    ),
    (
        "home_accessories",
        "home",
        "home",
        """
        steam_iron hair_dryer electric_shaver electric_toothbrush hairbrush
        spray_cleaner detergent_jug toilet_brush dustpan floor_mop
        laundry_basket clothes_hanger folded_towel toilet_paper tissue_box
        wall_clock alarm_clock picture_frame tabletop_mirror scented_candle
        backpack baseball_cap running_shoe umbrella sunglasses
    """.split(),
    ),
    (
        "sports_outdoors",
        "recreation",
        "sport",
        """
        basketball soccer_ball baseball tennis_ball rugby_ball
        tennis_racket badminton_racket baseball_bat golf_club hockey_stick
        kettlebell medicine_ball foam_roller yoga_block ab_roller
        bicycle_helmet boxing_glove swim_goggles roller_skate carabiner
        camping_mug hiking_boot trekking_pole binoculars gas_canister
    """.split(),
    ),
    (
        "office_devices",
        "office",
        "office",
        """
        laptop mechanical_keyboard ergonomic_mouse monitor webcam
        headphones wireless_earbuds bluetooth_speaker game_controller vr_headset
        dslr_camera camera_lens action_camera tripod camera_flash
        wireless_router external_drive usb_charger charging_pad smartwatch
        desk_fan laser_printer barcode_scanner label_maker desk_microphone
    """.split(),
    ),
)
STUDIO200 = {
    "pbr_" + key: (family, setting, module, key)
    for family, setting, module, keys in GROUPS
    for key in keys
}


DESIGNS = {**STUDIO200, **HOME200, **SPACES200, **OBJECTS200, **daily.DESIGNS}


ARTICULATED = {**MOTION200, **ACCESS200}
ikea.inventory(DESIGNS, ARTICULATED)
DESIGNS.update(originals.DESIGNS)
ARTICULATED.update(originals.FIXTURES)
DESIGNS.update(living.DESIGNS)
ARTICULATED.update(living.FIXTURES)
DESIGNS.update(habitat.DESIGNS)
ARTICULATED.update(habitat.FIXTURES)
DESIGNS.update(craft.DESIGNS)
ARTICULATED.update(craft.FIXTURES)
ARTICULATED.update(operate.FIXTURES)
VISUALS = DESIGNS.keys() | ARTICULATED.keys()


@lru_cache(maxsize=1000)
def recipe(name):
    from . import (
        cheese_planes,
        dough_whisk,
        infuser,
        koncis_press,
        ladles,
        oxo_press,
        pizza_wheels,
        scoops,
        whisks,
    )
    from .peelers import PEELERS
    from .tongs import TONGS

    if name in pizza_wheels.WHEELS:
        return pizza_wheels.recipe(name)
    if name == oxo_press.OXO:
        return oxo_press.recipe()
    if name == koncis_press.KONCIS:
        return koncis_press.recipe()
    if name in TONGS:
        return TONGS[name].recipe()
    if name in PEELERS:
        return PEELERS[name].recipe()
    if name == infuser.IDEALISK:
        return infuser.recipe()

    if name == dough_whisk.VARDAGEN:
        return dough_whisk.recipe()

    if name in whisks.WHISKS:
        return whisks.recipe(name)
    if name in cheese_planes.PLANES:
        return cheese_planes.recipe(name)

    if name in ladles.LADLES:
        return ladles.recipe(name)
    if name in scoops.SCOOPS:
        return scoops.recipe(name)
    if name in operate.FIXTURES:
        return operate.recipe(name)
    if name in craft.FIXTURES or name in craft.DESIGNS:
        return craft.recipe(name)
    if name in habitat.FIXTURES or name in habitat.DESIGNS:
        return habitat.recipe(name)
    if name in living.FIXTURES or name in living.DESIGNS:
        return living.recipe(name)
    if name in originals.FIXTURES or name in originals.PORTABLE:
        return originals.recipe(name)
    if name in daily.MODELS:
        return daily.recipe(name)
    if name in ikea.MODELS:
        variant = ikea.MODELS[name]
        if name in ARTICULATED:
            from .access import Access
            from .casework import Cabinet

            cls = Access if variant.basis in ACCESS200 else Cabinet
            return ikea.fixture(name, cls, ARTICULATED[name][2])
        if (
            variant.basis in whisks.WHISKS
            or variant.basis == dough_whisk.VARDAGEN
            or variant.basis in TONGS
        ):
            # These presets were fitted to the original envelopes.
            from .tool_contact import recorded

            return ikea.fit(variant, recorded(variant.basis))
        return ikea.fit(variant, recipe(variant.basis) if variant.basis in DESIGNS else None)
    if name in ACCESS200:
        from .access import Access

        return Access(ACCESS200[name][2])
    if name in MOTION200:
        from .casework import Cabinet

        return Cabinet(MOTION200[name][2])
    _, _, module, key = DESIGNS[name]
    model = Model()
    import_module(f".{module}", __name__).build(model, key)
    if name in HOME200:
        model.mass = MASS[key]
    if name in SPACES200:
        model.mass = SPACE_MASS[key]
    if name in OBJECTS200:
        model.mass = OBJECT_MASS[key]
    return model
