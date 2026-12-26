"""Build dimensioned stock on demand, including grasp and task sites."""

from dataclasses import replace
from functools import lru_cache

from ..construction import Block, Design, Motion, Stock
from ..model import Finish, Marking, Site
from ..presets import Recipe
from ..series import MODULES, RECIPES
from . import (
    audio,
    bakeware,
    bench,
    books,
    care,
    carry,
    cases,
    castles,
    electronics,
    furniture,
    handheld,
    handling,
    keypads,
    kitchen,
    linens,
    market,
    mechanisms,
    office,
    paperboard,
    parcels,
    play,
    toolboxes,
    tools,
    transit,
    vessels,
)

_BUILDERS = {
    fn.__name__: fn
    for fn in (
        care.soap_dishes,
        care.bath_caddies,
        care.pill_sorters,
        care.ointment_tubes,
        care.pump_bottles,
        care.pocket_combs,
        care.shaving_brushes,
        care.roller_massagers,
        care.reflex_hammers,
        care.specimen_racks,
        electronics.usb_hubs,
        electronics.power_strips,
        electronics.midi_controllers,
        electronics.graphics_tablets,
        electronics.led_worklights,
        electronics.memory_modules,
        electronics.battery_chargers,
        electronics.portable_projectors,
        electronics.rack_switches,
        electronics.desktop_calculators,
        furniture.console_tables,
        furniture.nightstands,
        furniture.record_consoles,
        furniture.potting_benches,
        furniture.work_islands,
        furniture.display_counters,
        furniture.shoe_benches,
        furniture.raised_walkways,
        furniture.instrument_carts,
        furniture.packing_stations,
        handling.dowel_arrays,
        handling.dowel_sockets,
        handling.keyway_plugs,
        handling.keyway_beds,
        handling.slotted_shims,
        handling.roller_guides,
        handling.heat_sinks,
        handling.cable_combs,
        handling.pallet_collars,
        handling.transit_trays,
        kitchen.sauce_pans,
        kitchen.griddle_plates,
        kitchen.box_graters,
        kitchen.straining_baskets,
        kitchen.carving_forks,
        kitchen.pasta_cutters,
        kitchen.pastry_stamps,
        kitchen.ice_molds,
        kitchen.bottle_carriers,
        kitchen.pepper_mills,
        market.chocolate_slabs,
        market.egg_cartons,
        market.produce_punnets,
        market.sushi_trays,
        market.bakery_loaves,
        market.seed_trays,
        market.garden_forks,
        market.plant_labels,
        market.watering_cans,
        market.bird_feeders,
        mechanisms.bench_vises,
        mechanisms.linear_shuttles,
        mechanisms.ticket_presses,
        mechanisms.slide_bolts,
        mechanisms.lift_stages,
        mechanisms.indexing_dials,
        mechanisms.hand_capstans,
        mechanisms.barrier_arms,
        mechanisms.swing_diverters,
        mechanisms.hinged_cases,
        office.ring_binders,
        office.clipboards,
        office.file_sorters,
        office.desktop_punches,
        office.tape_dispensers,
        office.stamp_pads,
        office.drafting_templates,
        office.counting_frames,
        office.page_flags,
        office.pencil_cups,
        play.xylophones,
        play.thumb_pianos,
        play.jingle_sticks,
        play.brick_plates,
        play.stacking_pyramids,
        play.domino_tiles,
        play.skateboards,
        play.table_paddles,
        play.hand_grippers,
        tools.pipe_wrenches,
        tools.hand_planes,
        tools.wood_rasps,
        tools.socket_rails,
        tools.feeler_gauges,
        tools.tap_handles,
        tools.putty_knives,
        tools.notched_trowels,
        tools.pin_vises,
        tools.sanding_blocks,
        transit.motor_coaches,
        transit.double_deckers,
        transit.street_trams,
        transit.freight_wagons,
        transit.tank_wagons,
        transit.rail_locomotives,
        transit.container_ships,
        transit.harbor_tugs,
        transit.deck_barges,
        transit.survey_rovers,
    )
}

# Some families need a different assembly plan for each named product. Keep
# that choice independent of the number of keys, latches or other features.
_PLANS = {
    "cases": cases.cases,
    "shipping": parcels.shipping,
    "electronics": handheld.electronics,
    "linens": linens.linens,
    "stationery": books.stationery,
    "cartons": paperboard.cartons,
    "pantry_boxes": paperboard.pantry_boxes,
    "baskets": carry.baskets,
    "crates": carry.crates,
    "boards": bakeware.boards,
    "baking_trays": bakeware.baking_trays,
    "keypads": keypads.keypads,
    "speakers": audio.speakers,
    "toolboxes": toolboxes.toolboxes,
    "levels": bench.levels,
    "pliers": bench.pliers,
    "toy_castles": castles.toy_castles,
}

# Estimated coefficients for the primary stock. A supplied finish always
# overrides the catalog tint and surface treatment.
_FRICTION = {
    "wood": 0.54,
    "ceramic": 0.41,
    "steel": 0.39,
    "glass": 0.31,
    "textile": 0.69,
    "leather": 0.61,
    "rubber": 0.89,
    "paper": 0.53,
    "stone": 0.56,
    "clay": 0.62,
    "aluminum": 0.42,
}
_ROUGHNESS = {
    "glass": 0.13,
    "ceramic": 0.22,
    "clay": 0.73,
    "paper": 0.71,
    "rubber": 0.82,
    "food": 0.66,
    "textile": 0.89,
}


def build(name, spec, finish=None):
    if spec.family in RECIPES.vessels:
        return vessels.build(name, spec, _stock(spec, finish))
    return _design(spec, finish).build(name)


def _stock(spec, finish):
    loose = isinstance(spec, Recipe)
    facets = (RECIPES if loose else MODULES).facets[spec.family]
    material = facets["materials"][0]
    if finish is None:
        color = spec.material if loose else spec.finish
        if material in _ROUGHNESS:
            finish = Finish(color.rgb, _ROUGHNESS[material])
        elif material == "stone":
            finish = Finish(color.rgb, 0.61, pattern="stone")
        elif material in {"steel", "aluminum"} and color.pattern.startswith("oak"):
            finish = Finish(color.rgb, 0.34, 0.78, "brushed")
        else:
            finish = color
    return Stock(material, finish, _FRICTION.get(material, 0.5))


@lru_cache(maxsize=128)
def _design(spec, finish=None):
    loose = isinstance(spec, Recipe)
    facets = (RECIPES if loose else MODULES).facets[spec.family]
    detail = spec.feature if loose else spec.count
    stock = _stock(spec, finish)
    if spec.family in _PLANS:
        product = spec.product
        if (
            loose
            and not spec.adjustable
            and product in RECIPES.lines
            and RECIPES.lines[product].family == spec.family
        ):
            product += "@stock"
        assembly = tuple(_PLANS[spec.family](*spec.size, stock, detail, product))
    else:
        assembly = tuple(_BUILDERS[spec.family](*spec.size, stock, detail))
    blocks = tuple(b for b in assembly if isinstance(b, Block))
    # Only width varies for a fixture. Moving masses are specified at the
    # middle width and scale with the span of the moving assembly.
    drives = tuple(
        replace(d, grams=d.grams * spec.width_scale) for d in assembly if isinstance(d, Motion)
    )
    sites = tuple(s for s in assembly if isinstance(s, Site))
    markings = tuple(m for m in assembly if isinstance(m, Marking))
    if len(blocks) + len(drives) + len(sites) + len(markings) != len(assembly):
        raise TypeError(f"Unexpected component in {spec.family}")
    return Design(
        spec.family,
        facets["environment"],
        facets["interactions"],
        spec.grams if loose else 0,
        blocks,
        drives,
        facets.get("behavior"),
        sites,
        markings,
    )


def design_for_size(name):
    """Resolve surface detail for standalone products, stocked and intermediate widths."""
    if name.startswith("study_"):
        from .striking import study_design

        study = study_design(name)
        if study is not None:
            return study
    if name in RECIPES.base:
        spec = RECIPES.base[name]
        return _design(spec) if spec.family in _PLANS else None
    if not name.endswith("mm"):
        return None
    base, _, suffix = name[:-2].rpartition("_")
    line = RECIPES.lines.get(base) or MODULES.lines.get(base)
    if not line or not suffix.isdecimal():
        return None
    if line.family == "mallets":
        from .striking import study_design

        return study_design(name)
    if line.family not in _BUILDERS and line.family not in _PLANS:
        return None
    if len(suffix) > len(str(line.widths[-1])):
        return None
    width = int(suffix)
    return _design(line.at(width)) if line.widths[0] <= width <= line.widths[-1] else None
