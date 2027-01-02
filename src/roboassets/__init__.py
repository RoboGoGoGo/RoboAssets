"""Metric assets for simulation and rendering."""

from . import assembler, elements, ggg, robots
from .access import service_route
from .appliances import dishwasher, microwave, oven, sink
from .assembly import assemble
from .calibration import calibrate, calibrate_joint, verify_calibration
from .catalog import ITEM_KINDS, item, organizer, rack, sideboard, storage, table
from .closures import CLOSURES, ScrewCap
from .cooking import cooking_setup, gas_range, pans_on_hob, split_lid
from .coupled import LiquidScene, ParticleSpacing, deformable
from .devices import Device
from .dynamics import Drive, Spring, bind_dynamics, simulation_asset
from .environments import (
    ENVIRONMENTS,
    environment_info,
    place_environment,
    place_truck,
    robot_setups,
)
from .espresso import EspressoScene
from .exchange import Report, export, import_asset, import_mesh
from .faucet import FaucetScene
from .fresh import Specimen, alternatives, pick_specimen, specimen_info
from .ggg import save_layout
from .grip import GripFrame, GripTrial, ParallelGrip, surface_grasp
from .kitchen_design import (
    Kitchen,
    kitchen,
    kitchen_options,
    kitchen_recipe,
    kitchen_variants,
    sample_scans,
    sample_variants,
    specimen_slots,
    swap_specimen,
)
from .kits import dock
from .library import (
    COLLECTIONS,
    Entry,
    Product,
    catalog_review,
    catalog_status,
    list_object_types,
    load,
    product,
    product_variants,
    search,
)
from .materials import Material, Reading, apply_material, fit_slip
from .model import Asset, Finish, Joint, Marking, Part, Radial, Site
from .model_info import load_variant, model_info, pick_variant, variants_for
from .object_types import model_alternatives, models_for, object_type
from .observations import Observation, ObservationLibrary, build_collection
from .quality import Quality, configurations, quality
from .reference import REFERENCES, reference, references
from .residential import Residential, residential
from .room_poses import room_poses
from .scene import Place, Visuals, make_world
from .selection import pad_opening_mm
from .sets import DISPLAYS, SETS, place_set
from .sink_scene import SinkScene, open_saucepan
from .variants import Template, create, customize, design_for, designs, sample
from .vehicles import ROAD_IDS, Vehicle
from .workspace import chair, chest, desk, lamp, laptop, monitor

__all__ = [
    "assembler",
    "robots",
    "SETS",
    "ENVIRONMENTS",
    "place_environment",
    "Kitchen",
    "kitchen",
    "gas_range",
    "cooking_setup",
    "pans_on_hob",
    "split_lid",
    "kitchen_options",
    "kitchen_recipe",
    "kitchen_variants",
    "sample_scans",
    "sample_variants",
    "specimen_slots",
    "swap_specimen",
    "Residential",
    "residential",
    "environment_info",
    "robot_setups",
    "service_route",
    "room_poses",
    "place_truck",
    "ROAD_IDS",
    "Vehicle",
    "DISPLAYS",
    "place_set",
    "CLOSURES",
    "ScrewCap",
    "ParallelGrip",
    "surface_grasp",
    "GripTrial",
    "GripFrame",
    "calibrate",
    "calibrate_joint",
    "verify_calibration",
    "Report",
    "export",
    "ggg",
    "save_layout",
    "Observation",
    "ObservationLibrary",
    "build_collection",
    "import_asset",
    "import_mesh",
    "ITEM_KINDS",
    "COLLECTIONS",
    "product_variants",
    "model_info",
    "pad_opening_mm",
    "variants_for",
    "pick_variant",
    "load_variant",
    "model_alternatives",
    "models_for",
    "list_object_types",
    "object_type",
    "Template",
    "create",
    "customize",
    "designs",
    "design_for",
    "dock",
    "sample",
    "REFERENCES",
    "reference",
    "references",
    "Asset",
    "Device",
    "Drive",
    "Spring",
    "bind_dynamics",
    "simulation_asset",
    "Entry",
    "Product",
    "Quality",
    "quality",
    "configurations",
    "product",
    "Finish",
    "Joint",
    "Marking",
    "Site",
    "LiquidScene",
    "ParticleSpacing",
    "EspressoScene",
    "FaucetScene",
    "SinkScene",
    "open_saucepan",
    "deformable",
    "Material",
    "Reading",
    "apply_material",
    "fit_slip",
    "Part",
    "Place",
    "Radial",
    "Visuals",
    "assemble",
    "chair",
    "chest",
    "desk",
    "dishwasher",
    "elements",
    "item",
    "lamp",
    "laptop",
    "load",
    "Specimen",
    "alternatives",
    "pick_specimen",
    "specimen_info",
    "make_world",
    "microwave",
    "monitor",
    "organizer",
    "oven",
    "rack",
    "search",
    "catalog_review",
    "catalog_status",
    "sideboard",
    "sink",
    "storage",
    "table",
]
