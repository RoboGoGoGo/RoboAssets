import { modelType, objectDetails, objectModels } from "./objectTypes.ts";
import propTitles from "../../src/roboassets/data/prop_titles.json" with { type: "json" };
import { modelInfo } from "./modelInfo.ts";
import { padPath } from "./padPaths.ts";
import { varieties, type Specimen } from "./produce.ts";
import { roomParts } from "./roomSetup.ts";
import { prototypeFor } from "./prototypes.ts";
import reviewedShapes from "../data/electronics-shapes.json" with { type: "json" };
import electronics from "../data/electronics-review.json" with { type: "json" };
import { operation } from "../../browser/devices.ts";
import {
  indexDesigns,
  matchingWidth,
  widthRequest,
} from "../../browser/designs.ts";

export const collections = {
  products: "Real Products",
  parametric: "Parametric Assets",
  simulation: "Simulation Components",
} as const;
export type Collection = keyof typeof collections;

export type Vec3 = [number, number, number];
interface Base {
  name: string;
  size: Vec3;
}
export const originLabels = {
  created: "Created by RoboAssets",
  adapted: "Adapted from others",
} as const;
export const sourceLabels = {
  roboassets: "RoboAssets",
  robocasa: "RoboCasa365",
  lightwheel: "Lightwheel AI",
  objaverse: "Objaverse",
  luma: "Luma AI (text-to-3D)",
  google: "Google Scanned Objects",
  polyhaven: "Poly Haven",
  ldraw: "LDraw",
  robogogogo: "RoboGoGoGo",
} as const;
export type Source = keyof typeof sourceLabels;

// A distributor and an upstream mesh library can both describe the same model.
// Product brands describe the subject, independently of who made the geometry.
export function modelSources(model: Model): Source[] {
  if (model.sources) return model.sources;
  if (model.supplement === "props") return ["objaverse"];
  if (model.supplement === "construction") return ["ldraw"];
  const origin = model.quality?.origin;
  if (origin?.kind === "created") return ["roboassets"];
  if (model.quality?.definition === "data/captures.json")
    return [model.name.startsWith("scan_") ? "google" : "polyhaven"];
  if (model.name === "rg_mobile_duo") return ["robogogogo"];
  return [];
}
export type ModelOrigin = {
  kind: keyof typeof originLabels;
  creator: string;
  license: string;
  source: string;
  note: string;
};
export function creatorLabel(origin: ModelOrigin, sources?: Source[]) {
  return sources?.includes("luma") ? sourceLabels.luma : origin.creator;
}
export function originLabel(origin: ModelOrigin, sources?: Source[]) {
  return origin.kind === "adapted"
    ? "Adapted from " + creatorLabel(origin, sources)
    : originLabels.created;
}
export interface Model extends Base {
  kind: "model";
  family: string;
  line?: string;
  supplement?: string;
  sources?: Source[];
  meshVariants?: string[];
  local?: boolean;
  category?: Category;
  digests?: Record<"glb" | "webp" | "ggg", string>;
  equipment?: { notes: string; active: boolean; finding: string };
  title?: string;
  pack?: string;
  handle?: string;
  quality?: {
    origin: ModelOrigin;
    grade: "Q0" | "Q1";
    added_batch: number;
    status: CatalogStatus;
    review?: keyof typeof holds;
    fit?: { side: number; mass: number | null; grip: number | null };
    kind: string;
    group: string;
    definition: string;
    collection: Collection;
    product_variants: string[];
    specification?: {
      capacity_ml: number;
      material: string;
      closure_mm: number;
      bore_mm: number;
      diameter_mm: number;
      height_mm: number;
    };
    mass: number | null;
    colliders: number;
    sites: number;
    annotation: string | null;
    references: { scope: string; name: string; source: string }[];
  };
  product?: { name: string; source: string } | null;
  motion: "free" | "fixed" | "articulated";
  environment: string | null;
  materials: string[];
  interactions: string[];
  codes: string[];
  mount?: { arm?: string; hand: string };
  components: string[];
  mechanisms: ("slide" | "hinge")[];
  behavior: string | null;
}
export interface Layout extends Base {
  kind: "environment" | "set";
  parts: string[];
  robots?: string[];
  robot?: string;
  description?: string;
  access?: {
    target: string;
    width: number;
    path: [number, number][];
    task: string;
  };
  footprints?: Record<string, [number, number, number, number]>;
}
export type Item = Model | Layout;
export type Pack = {
  id:
    | "browser"
    | "robots"
    | "visuals"
    | "retail"
    | "studio200"
    | "home200"
    | "throwing100"
    | "turnbins100"
    | "winders100"
    | "rotors100"
    | "winches100"
    | "tumblers100"
    | "polishers100"
    | "flywheels100"
    | "paddles100"
    | "pinwheels100"
    | "stamps100"
    | "presses100"
    | "punches100"
    | "crimps100"
    | "tampers100"
    | "fences100"
    | "sliders100"
    | "bookstops100"
    | "gauges100"
    | "cutters100"
    | "sewing100"
    | "musicians100"
    | "florists100"
    | "baristas100"
    | "citrus100"
    | "mills100"
    | "cutlery100"
    | "spices100"
    | "tasklamps100"
    | "amps100"
    | "stereos100"
    | "solder100"
    | "pillar100"
    | "barrows100"
    | "jacks100"
    | "easels100"
    | "lanterns100"
    | "rockets100"
    | "kennels100"
    | "swings100"
    | "hall100"
    | "media100"
    | "potting100"
    | "laundry100"
    | "bakers100"
    | "cookers100"
    | "scales100"
    | "toasters100"
    | "players100"
    | "terminals100"
    | "synths100"
    | "projectors100"
    | "vices100"
    | "grinders100"
    | "reels100"
    | "feeders100"
    | "grills100"
    | "drums100"
    | "boats100"
    | "planes100"
    | "desks100"
    | "washstands100"
    | "benches100"
    | "counters100"
    | "kettles100"
    | "blenders100"
    | "pans100"
    | "drippers100"
    | "fans100"
    | "radios100"
    | "meters100"
    | "optics100"
    | "drills100"
    | "watering100"
    | "carts100"
    | "cats100"
    | "stools100"
    | "tables100"
    | "trains100"
    | "trucks100"
    | "consoles100"
    | "towers100"
    | "pottery100"
    | "lights100"
    | "hifi100"
    | "mixers100"
    | "coffee100"
    | "seating100"
    | "instruments100"
    | "workshop100"
    | "appliances160"
    | "electronics160"
    | "groceries200"
    | "tools160"
    | "bath160"
    | "household160"
    | `ikea${string}`
    | `objects${number}`
    | "access200"
    | "motion200"
    | "objects200"
    | "spaces200"
    | "workbench"
    | `workbench${number}`
    | "refrigerators"
    | "quality"
    | "sizes"
    | "catalog"
    | "environments"
    | "everyday";
  cover?: string;
  count?: number;
  file: string;
  bytes: number;
  sha256: string;
};
type Mounts = Record<string, Record<string, string>>;
export interface Manifest {
  configurations?: Model[];
  mounts?: Mounts;
  version: string;
  downloads: Pack[];
  items: Item[];
}

const number = new Intl.NumberFormat("en-US", { maximumFractionDigits: 2 });
export function format(n: number) {
  return number.format(n);
}
export function dimensions(r: Item) {
  return r.size.map((v) => format(v)).join(" × ") + " mm";
}
export function label(id: string): string {
  if (id.startsWith("ldraw_")) return "LDraw " + label(id.slice(6));
  if (id === "rg_mobile_duo") return "RG Mobile Duo";
  if (id === "mobile_panda") return "Mobile Panda";
  if (/^tripod_[ab]$/.test(id)) return "Tripod " + id.at(-1)!.toUpperCase();
  return id
    .replaceAll("_", " ")
    .replace(/^./, (c) => c.toUpperCase())
    .replace(
      /\b(mcp|cmc|dip|pip|ip|rov|scara|cnc|pcb|rf|dj|edm|tv|led|usb|dc|ac|id)\b/gi,
      (term) => term.toUpperCase(),
    )
    .replace(/(\d+)mm\b/g, "$1 mm");
}
export const shapes: Record<string, { title: string; distinction: string }> =
  reviewedShapes;
// Keep original archive names and attribution intact. Some prop IDs contain
// an incorrect object name. Use the corrected label for browsing and search.
const correctedTitles: Record<string, string> = propTitles;
function correctedProp(item: Item) {
  return (
    item.kind === "model" &&
    item.supplement === "props" &&
    Object.hasOwn(correctedTitles, item.name)
  );
}
export function itemTitle(item: Item) {
  if (item.kind === "model" && correctedProp(item))
    return [correctedTitles[item.name], item.quality?.origin?.creator]
      .filter(Boolean)
      .join(" · ");
  const detail = item.kind === "model" && objectDetails(item.name);
  if (detail) return detail.name;
  if (item.kind === "model" && item.title) return item.title;
  if (item.kind === "model" && shapes[item.name]?.title)
    return shapes[item.name].title;
  if (
    item.kind === "model" &&
    item.quality?.definition === "data/captures.json"
  )
    return (
      item.product?.name ?? item.quality.references[0]?.name ?? label(item.name)
    );
  if (item.kind === "model" && item.family === "refrigerators") {
    const style = item.name.replace(/^refrigerator_/, "").replaceAll("_", "-");
    return label(style) + " refrigerator";
  }
  return item.kind === "model" && item.supplement && item.product
    ? item.product.name
    : label(item.name);
}
export function subtitle(item: Item) {
  if (
    item.kind === "model" &&
    item.quality?.definition === "data/captures.json"
  )
    return item.product ? "Rigid scan" : "Rigid prop";
  if (item.kind === "model" && item.handle) return item.handle;
  if (item.kind === "model" && item.product)
    return item.supplement ? label(item.name) : item.product.name;
  return item.kind === "model"
    ? label(item.family)
    : `${format(roomParts(item).length)} objects`;
}
export const motionLabels = {
  free: "Movable",
  fixed: "Fixed",
  articulated: "Articulated",
};
export const kindLabels = {
  model: "Model",
  set: "Set",
  environment: "Environment",
};

// Group families by their everyday use. Keep the source family IDs in the
// search index and the inspector, including for multi-purpose legacy families.
export const categories = {
  robots: "Robots",
  hands: "Robot hands",
  vehicles: "Vehicles",
  furniture: "Furniture",
  electronics: "Electronics",
  kitchen: "Kitchen & dining",
  groceries: "Food & retail",
  tools: "Tools",
  machinery: "Machinery",
  hardware: "Parts & hardware",
  storage: "Storage & freight",
  architecture: "Architecture",
  household: "Home & office",
  leisure: "Sports & play",
  care: "Health & science",
};
export type Category = keyof typeof categories;

const groups: Record<Category, string> = {
  robots:
    "marine_robots tracked_robots mobile_manipulators aerial_robots legged_robots humanoid_robots robot_arms service_robots cleaning_robots warehouse_robots delivery_robots",
  hands: "robot_hands",
  vehicles:
    "passenger_vehicles truck_chassis truck_bodies depot_vehicles public_transport automotive motor_coaches double_deckers street_trams freight_wagons tank_wagons rail_locomotives container_ships harbor_tugs deck_barges survey_rovers",
  furniture:
    "sewing_desks production_desks floral_counters entryway_benches screen_consoles writing_stations mirror_vanities utility_carts padded_stools occasional_tables storage_consoles storage_towers dining_chairs sorting_bins closet_inserts adjustable_and_storage_desks office_pedestals modular_wall_storage display_systems wardrobe_systems bedroom_drawers media_consoles bedside_and_entry display_and_office writing_desks case_furniture sleep_furniture terrace_furniture home_tables home_seating interior_furniture woven_seating seating open_shelving sofa_sections bedding racks cubbies tables drawer_banks cupboards lockers workbenches desks pedestals benches tiered_stands sliding_panels lift_lids pull_trays lounge sleeping bed_frames bedroom_storage fixtures console_tables nightstands record_consoles potting_benches work_islands display_counters shoe_benches instrument_carts packing_stations",
  electronics:
    "inspection_slides task_lamps instrument_amplifiers portable_stereos record_decks checkout_displays studio_keyboards projection_units air_circulators portable_receivers lab_instruments optical_scopes loudspeakers audio_processors photographic_cameras captured_electronics personal_electronics clocks_and_audio ceiling_fixtures room_lighting office_devices mobile_devices office_electronics batteries flashlights recording_equipment flight_equipment electronics lenses knobs cameras speakers radios scales keypads connections components optics audio home_media network_hardware bench_instruments studio_audio field_meters sound_systems portable_lighting controller_boards terminal_blocks powered_electronics usb_hubs power_strips midi_controllers graphics_tablets led_worklights memory_modules battery_chargers portable_projectors rack_switches desktop_calculators",
  kitchen:
    "tamping_stations coffee_counters citrus_presses coffee_mills knife_stands spice_organizers planetary_mixers countertop_cookers weighing_stations bread_toasters cafe_counters stovetop_kettles counter_blenders hob_cookware filter_stands espresso_machines captured_kitchen countertop_appliances pantry_and_utility fitted_cabinets major_appliances bake_and_prep food_keepers dining_service cooking_tools kitchen_stations cafe_vessels cook_and_serve refrigerators kitchen_essentials cookware bakeware table_glassware prep_utensils coffee_equipment dishes drinkware mixing_bowls ramekins flasks boards baking_trays cutlery food_prep serving food_storage meal_service buffet_pans buffet_service countertop_machines kitchen_line appliances cook_heads baking_heads garnish_heads tea_cups tumblers dessert_stems dipping_dishes storage_crocks carafes mortars sauce_pans griddle_plates box_graters straining_baskets carving_forks pasta_cutters pastry_stamps ice_molds pepper_mills",
  groceries:
    "captured_pantry packaged_groceries market_food fresh_produce breakfast_cereals boxed_foods canned_foods snack_tubes produce bottles tins jars pantry_boxes cartons checkout shopping_equipment dry_groceries chilled_groceries beverage_packs bakery_counter deli_counter counter_packages store_bays retail_counters soft_food chocolate_slabs egg_cartons produce_punnets sushi_trays bakery_loaves",
  tools:
    "parts_carousels cord_reels tumbling_drums buffing_arbors flywheel_stands binding_presses hole_punches pleating_presses sliding_clamps height_gauges paper_trimmers soldering_stations drill_presses wheelbarrows lifting_jacks screw_vises bench_grinders tool_stations power_drivers craft_tools captured_tools bench_tools workshop_tools repair_tools screwdrivers measuring_tapes gardening_tools toolroom_equipment greenhouse_equipment mallets brushes scrapers chisels rules levels bar_clamps floats pliers squeegees hand_tools layout_tools groundskeeping cleaning cordless_tools cleaning_heads artists_tools garden_heads wash_heads care_heads decorating_heads masonry_heads service_heads board_heads fabric_heads craft_heads workshop_heads field_heads packing_heads appliance_heads pipe_wrenches hand_planes wood_rasps socket_rails feeler_gauges tap_handles putty_knives notched_trowels pin_vises sanding_blocks garden_forks",
  machinery:
    "turning_equipment grasp_equipment terrain_equipment marine_equipment plant_equipment cell_equipment electric_motors platforms press_buttons workholding presses switches flow_controls lifting rotary_stages routing controls positioning_stages transfer_line machine_tools bench_vises linear_shuttles ticket_presses lift_stages indexing_dials hand_capstans swing_diverters",
  hardware:
    "hooks_and_pulls mechanical_hardware workshop_supplies padlocks adhesive_tapes turned_parts robot_docks robot_accessories automation_parts filters castors alignment mounting fixture_plates fixture_studs fixture_hardware drive_shafts square_drive_hubs insertion latching locks dowel_arrays dowel_sockets keyway_plugs keyway_beds slotted_shims roller_guides heat_sinks cable_combs slide_bolts",
  storage:
    "display_shelves home_organization lidded_bins stock_handling dock_equipment cases shipping drums crates toolboxes baskets load_handling order_picking field_cases freight_platforms roll_stock travel_luggage service_carts line_handling sorting pallets bottle_carriers pallet_collars transit_trays hinged_cases",
  architecture:
    "rooftop_equipment transit_stops room_floors masonry_units site_barriers sanitary streetscape access windows wall_sections window_bays swing_doors sliding_doors raised_walkways barrier_arms",
  household:
    "book_clamps garden_kennels garden_stations laundry_stations garden_reels garden_birdhouses patio_grills garden_watering_cans climbing_trees studio_pottery reading_lights captured_footwear captured_accessories captured_office captured_decor captured_garden captured_housewares bathroom_products household_goods washroom_storage vanities_and_mirrors cleaning_equipment candle_lighting washroom_fittings plant_and_flower home_accessories decorative_pottery indoor_planters office_filing desktop_accessories hair_care skin_care dental_care deodorants room_decor household dispensers ceramics linens stationery spools candles planters grooming garment_care desk_supplies entryway oral_care writing_supplies laundry_day pet_supplies plant_propagation tabletop_displays cosmetics stationery_shop workplace clothing flower_vases catchalls cachepots soap_dishes bath_caddies ring_binders clipboards file_sorters desktop_punches tape_dispensers stamp_pads drafting_templates page_flags pencil_cups seed_trays plant_labels watering_cans bird_feeders",
  leisure:
    "pottery_wheels yarn_swifts orbital_sculptures paddle_drums pinwheel_stands block_printers artists_easels camp_lanterns wooden_rockets garden_swings floor_percussion wooden_boats wooden_airplanes toy_locomotives toy_lorries captured_toys captured_media captured_recreation toys_and_games sports_outdoors fitness_accessories sports_gear games_and_music stage_equipment balls instruments toys camping equipment table_games wooden_railway model_trucks model_road model_trailers free_weights counting_frames xylophones thumb_pianos jingle_sticks toy_castles brick_plates stacking_pyramids domino_tiles skateboards table_paddles hand_grippers",
  care: "captured_personal_care ward_equipment lab_bottles beakers patient_care lab_supplies patient_monitors accessibility pill_sorters ointment_tubes pump_bottles pocket_combs shaving_brushes roller_massagers reflex_hammers specimen_racks",
};
const familyCategory = new Map<string, Category>();
for (const key of Object.keys(groups) as Category[]) {
  for (const family of groups[key].split(" ")) familyCategory.set(family, key);
}
const overrides: Record<string, Category> = {
  folding_field_table: "furniture",
  oven: "kitchen",
  microwave: "kitchen",
  refrigerator: "kitchen",
  dishwasher: "kitchen",
  sink: "kitchen",
  monitor: "electronics",
  laptop: "electronics",
  lamp: "electronics",
  keyboard: "electronics",
  mouse: "electronics",
};
export function category(model: Model): Category {
  if (model.category) return model.category;
  const f = model.family;
  if (model.supplement === "props") {
    const group = f.slice("props_".length);
    if (["tables", "shelving", "seating"].includes(group)) return "furniture";
    if (
      [
        "kitchen_wood",
        "tableware",
        "glassware",
        "cookware",
        "utensils",
      ].includes(group)
    )
      return "kitchen";
    if (["groceries", "bakery", "packaging"].includes(group))
      return "groceries";
    if (["playthings", "animal_figures", "music", "sports"].includes(group))
      return "leisure";
    if (group === "hand_tools") return "tools";
    if (group === "storage") return "storage";
    return "household";
  }
  if (model.supplement === "construction") return "hardware";
  if (f.endsWith("_fleet")) return "vehicles";
  if (f.endsWith("_cases")) return "storage";
  if (/(?:_adapters|_mounts|_slides)$/.test(f)) return "hardware";
  return overrides[model.name] ?? familyCategory.get(f) ?? "household";
}

export const featured = [
  "rg_mobile_duo",
  "mobile_panda",
  "humanoid_robot",
  "six_axis_robot",
  "seven_axis_cobot",
  "robot_dog",
  "dexterous_right_hand",
  "ldraw_6169",
  "ldraw_31622",
  "ldraw_6378",
  "ldraw_40554",
  "ldraw_6199",
  "ldraw_6572",
  "ldraw_58088",
  "ldraw_4733",
  "ldraw_11299",
  "ldraw_37695",
  "jack_hand_plane_67mm",
  "tomato_punnet_148mm",
  "scara_pick_robot",
  "inspection_drone",
  "cartesian_gantry_robot",
  "palletizing_robot",
  "desktop_teaching_arm",
  "lens_hardcase_286mm",
  "warehouse_forklift",
  "bimanual_assembly_robot",
  "assembly_vise_212mm",
  "heritage_tram_55mm",
  "delta_picker_robot",
  "shelf_picker_robot",
  "wheeled_humanoid",
  "inspection_crawler",
  "inspection_rov",
  "survey_hexapod",
  "panda_arm",
  "cylindrical_robot",
  "polar_loading_robot",
  "tomato_harvester",
  "accounting_calculator_107mm",
  "espresso_machine",
  "channel_selector_dial_147mm",
  "sencha_cup_82mm",
  "alto_kalimba_121mm",
  "shipping_bench_1220mm",
  "spindle_chair",
  "cabover_drop_side",
  "cnc_mill",
  "corn_flakes",
  "turntable_player",
  "cordless_drill",
  "sectional_sofa",
  "parallel_gripper",
  "steam_engine",
  "city_bus",
  "stand_mixer",
  "twin_way_idler",
  "toy_robot",
  "refrigerator",
  "digital_oscilloscope",
  "entry_bench_1100mm",
  "toy_airplane",
  "cutlery_sled_fold",
  "desk_lantern",
  "claw_hammer",
  "chess_king",
  "freezer_bay",
  "bunk_bed",
  "compact_camera_110mm",
  "toy_train",
  "hand_truck",
  "electric_kettle",
  "city_hatchback",
  "pocket_radio",
  "dining_armchair",
  "studio_apartment",
  "drive_assembly",
  "music_studio",
  "turning_cell",
  "robot_cafe",
  "espresso_bar",
  "tomato_greenhouse",
  "gripper_lab",
  "rooftop_inspection",
  "parts_stockroom",
  "clinic_ward",
  "rov_launch_bay",
  "pump_room",
  "neighborhood_market",
  "delivery_warehouse",
  "studio_lounge",
  "market_checkout",
  "hotel_robot_lobby",
  "inspection_line",
  "vacuum_apartment",
  "hybrid_meeting_room",
  "freight_terminal",
  "machine_shop",
  "guest_suite",
  "bus_interchange",
  "restaurant_kitchen",
  "fixture_station",
  "passenger_vehicles",
  "cordless_tools",
  "wooden_railway",
  "dry_groceries",
  "seating",
  "countertop_machines",
  "cabover_fleet",
  "studio_audio",
  "electric_motors",
];

export function normalize(text: string) {
  return text
    .toLowerCase()
    .normalize("NFKD")
    .replace(/[\u0300-\u036f'’]/g, "")
    .trim()
    .replace(/[_\s-]+/g, " ")
    .replace(/\b(\d+)\s+ml\b/g, "$1ml")
    .replace(/(\d+)\s+mm\b/g, "$1mm");
}
export function searchesImports(query: string) {
  return /\b(robocasa(?:365)?|luma|text to 3d)\b/.test(normalize(query));
}
export const sorts = {
  featured: "Featured",
  latest: "Latest",
  name: "Name A–Z",
  small: "Narrowest first",
  large: "Widest first",
};
export type Sort = keyof typeof sorts;
export type Section =
  "models" | "environments" | "sets" | "downloads" | "saved";
export const holds = {
  imported:
    "Adapted geometry with estimated box contacts. Joint travel and grasp points need physical review.",
  props:
    "Rigid visual prop with estimated dimensions, mass and material. Its box collider fills openings and gaps.",
  construction:
    "Rigid construction part with estimated mass and a box collider. Openings and sockets are filled in the physics model.",
  furnished: "Furniture includes separate objects or equipment",
  grid: "10 × 10 template combination",
  modular: "Modular combination",
  review: "Shared geometry, recipe or open product review",
  photo: "Product photo needs review",
  preview: "Similar model preview",
  grasp: "Grasp point over 1 mm from the visible surface",
} as const;
export type CatalogStatus = "active" | keyof typeof holds;
export const reasons = {
  imported: "Imported geometry",
  props: "Everyday props",
  construction: "Construction parts",
  review: "Geometry & product",
  grasp: "Grasp points",
  preview: "Similar previews",
  furnished: "Furniture with props",
  grid: "10 × 10 templates",
  modular: "Modular combinations",
  photo: "Product photos",
} satisfies Record<keyof typeof holds, string>;

export const reuseLabels = {
  all: "Active and extended models",
  extended: "Extended Models",
  exclude: "Hide template combinations",
  ...reasons,
} as const;

// Old bookmarks and saved project links use the original scope name.
export function normalizeScope(value: string) {
  return value === "archive" ? "extended" : value;
}

export function inScope(item: Model, scope?: string) {
  const status = item.quality?.status;
  if (scope === "all") return true;
  if (!status) return false;
  if (scope && normalizeScope(scope) === "extended") return status !== "active";
  if (scope === "exclude")
    return (
      status !== "grid" &&
      status !== "modular" &&
      item.quality?.review !== "grid" &&
      (status !== "furnished" || item.name === "tv_stand")
    );
  return status === (scope || "active");
}
export const modelFilters = [
  "reuse",
  "origin",
  "source",
  "object",
  "family",
  "motion",
  "mechanism",
  "material",
  "action",
  "environment",
  "feature",
  "min",
  "max",
  "side",
  "grip",
  "mass",
] as const;
export type Filter = (typeof modelFilters)[number];
export type Filters = Partial<Record<Filter, string>>;
export type Route = Filters & {
  section?: Section;
  collection?: Collection;
  id?: string;
  variant?: string;
  lab?: string;
  equipment?: "reviewed" | "previews" | "combined";
  discipline?: string;
  instance?: string;
  robot?: string;
  from?: string;
  compare?: string;
  plane?: "side" | "top";
  q?: string;
  category?: string;
  sort?: Sort;
  view?: "list";
  page?: number;
};
export const pageSize = 24;
export function readRoute(query: string): Route {
  const p = new URLSearchParams(query);
  const route: Route = {};
  const sec = p.get("section") as Section;
  if (["environments", "sets", "saved", "downloads"].includes(sec))
    route.section = sec;
  const collection = p.get("collection") as Collection;
  if (!route.section && Object.hasOwn(collections, collection))
    route.collection = collection;
  const plane = p.get("plane");
  if (plane === "side" || plane === "top") route.plane = plane;
  for (const key of [
    "compare",
    "q",
    "category",
    "id",
    "instance",
    "robot",
    "from",
    ...modelFilters,
  ] as const) {
    const val = p.get(key);
    if (val) route[key] = val;
  }
  if (route.reuse) route.reuse = normalizeScope(route.reuse);
  const variant = p.get("variant");
  if (route.id && variant && !route.compare && varieties(route.id).length)
    route.variant = variant;
  if (route.reuse && !Object.hasOwn(reuseLabels, route.reuse))
    delete route.reuse;
  const fixture = route.id ? prototypeFor(route.id) : undefined;
  const equipment = p.get("equipment");
  const gallery =
    !route.id &&
    !p.has("lab") &&
    (equipment === "all" ||
      equipment === "reviewed" ||
      equipment === "previews" ||
      equipment === "combined") &&
    (!route.reuse || route.reuse === "extended" || route.reuse === "all");
  if (!route.section && !route.compare && (fixture || gallery)) {
    // Older equipment=all links used the catalog scope for the review stage.
    const combined = equipment === "combined" || route.reuse === "all";
    const preview = fixture
      ? !fixture.equipment!.active
      : equipment === "previews" ||
        (equipment === "all" && route.reuse === "extended");
    return {
      reuse: "extended",
      equipment: combined ? "combined" : preview ? "previews" : "reviewed",
      ...(route.q && { q: route.q }),
      ...(route.id && { id: route.id }),
    };
  }
  const lab = p.get("lab");
  if (
    lab &&
    (!route.reuse || route.reuse === "extended") &&
    !route.section &&
    !route.id &&
    !route.compare
  ) {
    const discipline = p.get("discipline");
    return {
      reuse: "extended",
      lab,
      ...(route.q && { q: route.q }),
      ...(discipline && { discipline }),
    };
  }
  if (route.origin && !Object.hasOwn(originLabels, route.origin))
    delete route.origin;
  if (route.source && !Object.hasOwn(sourceLabels, route.source))
    delete route.source;
  if (route.category && !Object.hasOwn(categories, route.category))
    delete route.category;
  for (const key of ["min", "max", "side", "grip", "mass"] as const) {
    const value = Number(route[key]);
    if (!Number.isFinite(value) || value < 0) delete route[key];
  }
  const page = Number(p.get("page"));
  if (Number.isSafeInteger(page) && page > 1) route.page = page;
  const sort = p.get("sort") as Sort;
  if (sort === "latest" || (!sort && p.get("added") === "latest")) {
    if (!route.section) route.sort = "latest";
  } else if (Object.hasOwn(sorts, sort) && sort !== "featured")
    route.sort = sort;
  if (p.get("view") === "list") route.view = "list";
  return route;
}
export function href(route: Route) {
  const p = new URLSearchParams();
  for (const [k, v] of Object.entries(route)) {
    if (
      !v ||
      (k === "section" && v === "models") ||
      (k === "page" && v === 1) ||
      (k === "sort" && v === "featured")
    )
      continue;
    p.set(k, k === "reuse" ? normalizeScope(String(v)) : String(v));
  }
  return p.size ? "/?" + p : "/";
}
export function sectionFor(item: Item): Section {
  return item.kind === "model"
    ? "models"
    : item.kind === "set"
      ? "sets"
      : "environments";
}

export function hasFit(filters: Filters) {
  return Boolean(
    filters.grip ||
    filters.mass ||
    filters.side ||
    filters.feature === "pad_path",
  );
}

const covers = new Set(["vine", "gala", "bartlett", "persian", "ruby_plum"]);
function varietyTerms(s: Specimen) {
  return normalize([s.key, s.label, s.shape, s.color].join(" "));
}

// Cards and the opening view should show the same variety. Preserve exact
// catalog IDs when inspecting a placed, saved, size-filtered or product model.
export function modelVariety(id: string, route: Route) {
  const choices = varieties(id);
  if (!choices.length || route.variant === "base") return;
  if (route.variant) return choices.find((s) => s.key === route.variant);
  if (
    route.from ||
    route.section === "saved" ||
    route.min ||
    route.max ||
    hasFit(route) ||
    route.collection === "products" ||
    route.sort === "small" ||
    route.sort === "large"
  )
    return;
  const query = normalize(route.q ?? "")
    .split(" ")
    .filter((w) => w && !normalize(id).includes(w));
  if (query.length) {
    const match =
      choices.find((s) => query.join(" ") === normalize(s.key)) ??
      choices.find((s) =>
        query.every((word) => varietyTerms(s).includes(word)),
      );
    if (match) return match;
  }
  return choices.find((s) => covers.has(s.key)) ?? choices[0];
}
export function supportsPreset(r: Model) {
  return !!r.mount || r.components.length > 0 || !!r.line;
}
export const visualReviews: Record<string, string> = electronics.designs;
export const visualIssues: Record<string, string> = electronics.issues;
const closeUpReview = new Set(["texture", "detail", "reference", "globe"]);
export const features = {
  configurable: "Configurable",
  modular: "Modular",
  sized: "Adjustable width",
  pad_path: "Clear pad approach (85 mm)",
  barcode: "Barcode",
  powered: "Powered",
  operate: "Device controls",
  electronics_review: "Electronics shortlist",
  distinct_electronics: "Shape-reviewed electronics",
};
function matches(item: Model, r: Route) {
  if (!inScope(item, r.reuse || (r.source ? "all" : undefined))) return false;
  if (
    (r.collection && item.quality?.collection !== r.collection) ||
    (r.source && !modelSources(item).some((source) => source === r.source)) ||
    (r.origin && item.quality?.origin?.kind !== r.origin) ||
    (r.object && modelType(item) !== r.object) ||
    (r.family && item.family !== r.family) ||
    (r.motion && item.motion !== r.motion) ||
    (r.environment && item.environment !== r.environment)
  )
    return false;
  if (
    (r.mechanism && !item.mechanisms.some((m) => m === r.mechanism)) ||
    (r.material && !item.materials.includes(r.material)) ||
    (r.action && !item.interactions.includes(r.action))
  )
    return false;
  if (
    (r.min && item.size[0] < Number(r.min)) ||
    (r.max && item.size[0] > Number(r.max))
  )
    return false;
  if (hasFit(r)) {
    const fit = item.quality?.fit;
    if (
      !fit ||
      (r.side && fit.side > Number(r.side)) ||
      (r.grip && (fit.grip == null || fit.grip > Number(r.grip))) ||
      (r.mass && (fit.mass == null || fit.mass > Number(r.mass)))
    )
      return false;
  }
  switch (r.feature) {
    case "modular":
      return item.components.length > 0;
    case "configurable":
      return supportsPreset(item);
    case "sized":
      return !!item.line;
    case "pad_path":
      return typeof padPath(item.name) === "number";
    case "barcode":
      return item.codes.length > 0;
    case "distinct_electronics":
      return Object.hasOwn(shapes, item.name);
    case "electronics_review":
      return closeUpReview.has(visualReviews[item.name]) && !!operation(item);
    case "operate":
      return !!operation(item);
    case "powered":
      return item.behavior === "powered";
    default:
      return true;
  }
}
// Index the same aliases for standalone robots and their furnished rooms.
const wheeled = "wheeled mobile robot on wheels differential drive";
const familyAliases: Record<string, string> = {
  robot_hands: "robohand robohands robotic hands wrist tools end effectors",
  robot_arms: "roboarms robotarms robotic arms manipulators",
  mobile_manipulators:
    "roboarms robotarms robotic arms wheeled mobile robot on wheels",
  service_robots: wheeled,
  warehouse_robots: wheeled,
  delivery_robots: wheeled,
  cleaning_robots: wheeled,
  marine_robots:
    "submersible underwater robot drone remotely operated vehicle sampling claw thrusters",
  tracked_robots: "tracked inspection robot tank tread rover flippers",
  humanoid_robots: "humanoid bot anthropomorphic",
  aerial_robots: "quadcopter quadrotor uav",
};
const modelAliases: Record<string, string> = {
  humanoid_robot: "biped bipedal",
  wheeled_humanoid:
    "wheeled mobile robot on wheels bimanual pianist piano player",
  stage_piano: "instrument keyboard keys synthesizer",
  keyboard_cross_stand: "piano stand",
  studio_rack: "recording audio gear rack",
  condenser_microphone: "microphone pop filter vocal recording studio",
  dexterous_left_hand:
    "anthropomorphic left handed five finger gripper opposable thumb",
  dexterous_right_hand:
    "anthropomorphic right handed five finger gripper opposable thumb",
  precision_tweezers:
    "precision micro fine tweezer gripper pincer small component picker chip",
  roller_feed_gripper:
    "servo pinch rollers material feed in hand manipulation spindle cylinder",
  internal_bore_gripper:
    "expanding arbor mandrel internal diameter id gripper hole four jaw chuck",
  adaptive_fin_gripper: "soft finger compliant fin ray produce fruit grasp",
  vacuum_array_gripper:
    "suction cups vacuum spreader bellows pick and place lifting pallet",
  servo_parallel_gripper:
    "two finger gripper independent jaws flat offset block",
  three_finger_gripper: "radial jaw three finger round tripod cylinder",
  polar_loading_robot:
    "spherical polar rrp lathe tending loader arm with expanding bore gripper",
  limit_plug_gauge: "go no go size test bore measure",
  independent_lathe_chuck: "four jaw metal lathe chuck",
  cylindrical_robot:
    "cylindrical rpp rotary column parallel gripper end tooling",
  mobile_panda:
    "franka emika single arm 7 axis 7dof parallel gripper differential drive lift",
  panda_arm: "franka emika 7 axis 7dof collaborative cobot parallel gripper",
  tomato_harvester: "agricultural robot greenhouse fruit picking",
  seven_axis_cobot: "collaborative 7 axis 7dof three finger gripper",
  six_axis_robot: "industrial 6 axis 6dof parallel gripper",
  palletizing_robot: "palletiser palletizer cylindrical vacuum cups lifting",
  desktop_teaching_arm: "tabletop micro educational servo gripper 5 axis",
  bimanual_assembly_robot:
    "dual twin two arms bimanual inspection bench electronics",
  delta_picker_robot: "parallel robot delta picker pick and place",
  rg_mobile_duo: "dual arms bimanual folding torso swerve drive",
  shelf_picker_robot: "telescoping arm manipulation pick and place reach mast",
  robot_dog: "quadruped robodog robot dog",
  survey_hexapod: "six legged robot walker tripod gait terrain spider",
};
export function isRoadVehicle(item: Item) {
  return (
    item.kind === "model" &&
    (["passenger_vehicles", "public_transport", "truck_chassis"].includes(
      item.family,
    ) ||
      item.family.endsWith("_fleet"))
  );
}

function materialTags(item: Model) {
  const definition = item.quality?.definition;
  if (definition?.startsWith("collection/living_"))
    return "textured pbr living 2000";
  if (definition?.startsWith("collection/habitat_"))
    return "textured pbr habitat 2000";
  if (definition?.startsWith("collection/craft_"))
    return "textured pbr craft 2000";
  if (definition === "collection/operate.py")
    return "textured pbr operate 2000 working tools";
  if (definition === "collection/originals.py")
    return "textured pbr originals 1000";
  if (definition === "data/captures.json")
    return item.product
      ? "object library google scanned objects"
      : "object library poly haven";
  if (definition === "data/daily.json") return "textured pbr daily 1000";
  if (definition === "textured_goods.py") return "textured pbr";
  if (item.supplement?.startsWith("ikea"))
    return "textured pbr ikea assortment";
  if (item.supplement === "access200") return "textured pbr access 200";
  if (item.supplement === "motion200") return "textured pbr motion 200";
  if (item.supplement === "objects200") return "textured pbr objects 200";
  if (item.supplement === "spaces200") return "textured pbr spaces 200";
  if (item.supplement === "home200") return "textured pbr home 200";
  // The two Studio 200 knives also belong to the retail supplement.
  if (definition === "kitchen_knives.py" || item.supplement === "studio200")
    return "textured pbr studio200";
  if (definition?.startsWith("collection/")) return "textured pbr";
  return "";
}

function terms(item: Item) {
  const tags =
    item.kind === "model"
      ? [
          categories[category(item)],
          item.supplement,
          ...(item.sources ?? []).map((id) => sourceLabels[id]),
          item.pack?.split("-")[0],
          correctedProp(item) ? itemTitle(item) : item.title,
          item.handle,
          item.family === "refrigerators"
            ? "fridge refrigerator cold storage textured pbr"
            : "",
          // A repaired product keeps its original release group when its
          // geometry moves out of the shared consumer template.
          item.supplement === "retail expansion" &&
          item.quality?.added_batch === 19
            ? "everyday products consumer218"
            : "",
          materialTags(item),
          item.product?.name,
          item.family,
          modelType(item),
          objectDetails(item.name)?.name,
          modelInfo[item.name]?.shape,
          modelInfo[item.name]?.brand,
          modelInfo[item.name]?.label,
          item.motion,
          motionLabels[item.motion],
          item.environment,
          item.behavior,
          ...item.components,
          ...item.codes,
          ...item.materials,
          ...item.interactions,
          ...item.mechanisms,
          familyAliases[item.family],
          modelAliases[item.name],
          item.family.endsWith("_fleet") ? "truck" : "",
          isRoadVehicle(item) ? "drivable" : "",
          item.codes.length ? "barcode" : "",
          item.components.length ? "modular" : "",
          supportsPreset(item) ? "configurable" : "",
        ]
      : [...item.parts, item.description, item.access?.task];
  const id = correctedProp(item) ? item.name.split("_").at(-1) : item.name;
  return normalize([id, shapes[item.name]?.title, ...tags].join(" "));
}
function options(models: Model[], get: (m: Model) => string | string[]) {
  return Array.from(new Set(models.flatMap(get).filter(Boolean))).sort();
}
const collator = new Intl.Collator("en", { numeric: true });
export function createCatalog(manifest: Manifest) {
  const configurations = manifest.configurations ?? [];
  const all = [...manifest.items, ...configurations];
  const byName = new Map(all.map((item) => [item.name, item]));
  const models = manifest.items.filter((m): m is Model => m.kind === "model");
  for (const model of models) {
    const details = objectDetails(model.name);
    if (details)
      model.materials = [
        ...new Set([...model.materials, ...details.materials]),
      ];
  }
  const { designs, widths } = indexDesigns(models);
  // Preserve each source ID, but collapse exact mesh matches in browsing.
  const variants = new Map<string, string[]>();
  for (const item of models) {
    if (item.supplement !== "imported" || !item.quality) continue;
    const key = item.quality.group;
    const ids = variants.get(key) ?? [];
    ids.push(item.name);
    variants.set(key, ids);
  }
  for (const ids of variants.values()) {
    if (ids.length < 2) continue;
    for (const name of ids) (byName.get(name) as Model).meshVariants = ids;
  }

  const counts = new Map<string, number>();
  const priority = new Map(
    featured.map((name, i) => [name, i - featured.length]),
  );
  const text = new Map(
    all.map((item) => {
      const robots = item.kind === "environment" ? (item.robots ?? []) : [];
      const robotTerms = robots.map((id) => {
        const robot = byName.get(id);
        return robot?.kind === "model" ? terms(robot) : "";
      });
      return [item, [terms(item), ...robotTerms].join(" ")] as const;
    }),
  );
  // Interleave families by design. Five widths should take one position.
  const ranked = [
    ...designs,
    ...manifest.items.filter((i) => i.kind !== "model"),
  ]
    .map((item) => {
      const family = item.kind === "model" ? item.family : item.kind;
      const n = counts.get(family) ?? 0;
      counts.set(family, n + 1);
      return { item, rank: priority.get(item.name) ?? n };
    })
    .sort((a, b) => a.rank - b.rank)
    .map(({ item }) => item);
  // A size line has one semantic type. Index its default once and apply the
  // physical filters to its actual widths after narrowing the candidate list.
  const byType = new Map<string, Model[]>();
  const withImports = new Map<string, string[]>();
  for (const item of ranked) {
    if (item.kind !== "model") continue;
    const type = modelType(item);
    if (!type) continue;
    if (item.local) {
      const ids = withImports.get(type) ?? [...objectModels(type)];
      ids.push(item.name);
      withImports.set(type, ids);
    }
    const entries = byType.get(type);
    if (entries) entries.push(item);
    else byType.set(type, [item]);
  }
  function filterOptions(scope?: string) {
    const visible = models.filter((m) => inScope(m, scope));
    return {
      object: options(visible, (m) => modelType(m) ?? ""),
      family: options(visible, (m) => m.family),
      material: options(visible, (m) => m.materials),
      action: options(visible, (m) => m.interactions),
      environment: options(visible, (m) => m.environment ?? ""),
    };
  }
  const filters = filterOptions();
  const sources = Object.keys(sourceLabels).filter((key) =>
    models.some((model) => modelSources(model).some((id) => id === key)),
  ) as Source[];
  function search(
    route: Route,
    saved: ReadonlySet<string>,
    exclude?: ReadonlySet<string>,
  ) {
    const { section = "models", q = "", sort = "featured" } = route;
    const query = normalize(q);
    // Keep generation methods together so "textured" cannot match "text-to-3D".
    const words: string[] = query.match(/\b(?:text|image) to 3d\b|\S+/g) ?? [];
    const result: Item[] = [];
    const products = route.collection === "products";
    // A collapsed card can represent two types (e.g. a mallet and a
    // hammer). Make both discoverable without duplicating library cards.
    const represented = new Map<string, Set<string | undefined>>();
    const hiddenTypes: Model[] = [];
    function alreadyShown(group: string, item: Model) {
      const type = modelType(item);
      const seen = represented.get(group);
      if (!seen) {
        represented.set(group, new Set([type]));
        return false;
      }
      if (
        !seen.has(type) &&
        (!route.category || category(item) === route.category) &&
        (!armShortcut || item.family === "robot_arms")
      ) {
        seen.add(type);
        hiddenTypes.push(item);
      }
      return true;
    }
    const counts: Partial<Record<Category, number>> = {};
    let total = 0;
    let armCount = 0;
    const armShortcut =
      route.family === "robot_arms" &&
      (!route.category || route.category === "robots");
    const sharedFilters = { ...route };
    if (armShortcut) delete sharedFilters.family;
    if (!route.reuse && searchesImports(query)) sharedFilters.reuse = "all";
    // Keep brand comparisons out of ordinary product searches.
    const related = words.includes("related");
    const found = (item: Item) => {
      if (exclude?.has(item.name)) return false;
      const evidence = item.kind === "model" ? item.quality : undefined;
      if (related && !(evidence?.grade === "Q0" && evidence.references.length))
        return false;
      const matchesTerm = (term: string) => {
        // The polar arm code also occurs inside the PURRPINGLA product name.
        if (term === "rrp" || /^\d+ml$/.test(term))
          return text.get(item)!.split(" ").includes(term);
        if (term === "related") return true;
        if (term === "unsourced") return evidence?.references.length === 0;
        if (term === "q0" || term === "q1")
          return evidence?.grade.toLowerCase() === term;
        return (
          text.get(item)!.includes(term) ||
          (related &&
            evidence?.references.some((ref) =>
              normalize(ref.name).includes(term),
            ))
        );
      };
      if (correctedProp(item) && query === normalize(item.name)) return true;
      if (words.every(matchesTerm)) return true;
      // All variant-specific words must describe a single specimen.
      return (
        item.kind === "model" &&
        !hasFit(sharedFilters) &&
        varieties(item.name).some((s) =>
          words.every(
            (word) => matchesTerm(word) || varietyTerms(s).includes(word),
          ),
        )
      );
    };
    const accepts = (model: Model) =>
      found(model) && matches(model, sharedFilters);
    // Saved is a collection of explicit IDs. Two saved widths must remain
    // independently selectable and downloadable.
    const candidates =
      section === "saved"
        ? all
        : section === "models" && route.object
          ? (byType.get(route.object) ?? [])
          : ranked;
    for (const primary of candidates) {
      if (section === "saved") {
        if (saved.has(primary.name) && found(primary)) result.push(primary);
        continue;
      }
      if (section !== sectionFor(primary)) continue;
      if (primary.kind !== "model") {
        if (found(primary)) result.push(primary);
        continue;
      }
      const line = widths.get(primary.name);
      const request = !products && !exclude && widthRequest(line, query);
      const item = request
        ? !hasFit(sharedFilters) && matches(request.preview, sharedFilters)
          ? request.preview
          : undefined
        : line
          ? matchingWidth(line, accepts, sort)
          : accepts(primary)
            ? primary
            : undefined;
      if (!item) continue;
      // Filter first. A package-specific search or category must be able to
      // select any representation even when another one ranks ahead of it.
      if (products && !exclude) {
        const variants = item.quality!.product_variants;
        const canonical = variants[0];
        if (
          variants.length > 1 &&
          variants.some((id) => normalize(id) === query) &&
          normalize(item.name) !== query
        )
          continue;
        if (alreadyShown(canonical, item)) continue;
      }
      if (
        !route.reuse &&
        item.family === "mallets" &&
        alreadyShown(":mallets", item)
      )
        continue;
      if (item.family === "robot_arms") armCount++;
      const key = category(item);
      counts[key] = (counts[key] ?? 0) + 1;
      total++;
      if (armShortcut && item.family !== "robot_arms") continue;
      if (route.origin && !Object.hasOwn(originLabels, route.origin))
        delete route.origin;
      if (route.category && route.category !== key) continue;
      result.push(item);
    }
    if (sort === "latest") {
      const batch = (item: Item) =>
        item.kind === "model" ? (item.quality?.added_batch ?? 0) : 0;
      result.sort((a, b) => batch(b) - batch(a));
    } else if (sort === "name")
      result.sort((a, b) =>
        collator.compare(
          products && a.kind === "model" ? a.product!.name : itemTitle(a),
          products && b.kind === "model" ? b.product!.name : itemTitle(b),
        ),
      );
    else if (sort === "large" || sort === "small")
      result.sort(
        (a, b) => (a.size[0] - b.size[0]) * (sort === "small" ? 1 : -1),
      );
    else if (query) {
      const score = (item: Item) => {
        const id = normalize(item.name);
        if (
          id === query ||
          (item.kind === "model" && item.codes.includes(query.toUpperCase()))
        )
          return 0;
        if (
          item.kind === "model" &&
          item.line &&
          normalize(item.line) === query
        )
          return 1;
        if (
          item.kind === "model" &&
          /^(?:(?:robo|robot|robotic) ?)?arms?$/.test(query)
        ) {
          if (item.family === "robot_arms") return 1;
          if (item.name === "rg_mobile_duo") return 2;
        }
        if (
          item.kind === "model" &&
          item.family === "robot_hands" &&
          /^(?:(?:robo|robot|robotic) ?)?hands?$/.test(query)
        )
          return 1;
        if (id.endsWith(" " + query)) return 1;
        if (id.includes(query)) return 2;
        if (words.every((w) => id.includes(w))) return 3;
        return 4;
      };
      const scores = new Map(result.map((item) => [item, score(item)]));
      result.sort((a, b) => scores.get(a)! - scores.get(b)!);
    }
    return {
      result,
      counts,
      total,
      armCount,
      typeItems: hiddenTypes.length ? [...result, ...hiddenTypes] : result,
    };
  }
  return {
    ...manifest,
    configurations,
    byName,
    objectModels: (type: string) => withImports.get(type) ?? objectModels(type),
    models,
    designs,
    widths,
    filters,
    sources,
    filterOptions,
    search,
    base: `/catalog/${manifest.version}/`,
  };
}
export type Catalog = ReturnType<typeof createCatalog>;

const slots: Record<string, string[]> = {
  fleet: ["Chassis", "Truck body"],
  heads: ["Tool head", "Handle"],
  mounts: ["Profile", "Mount"],
  slides: ["Guide", "Carriage"],
  adapters: ["Input", "Output"],
  cases: ["Case", "Base", "Opening"],
};
export function variants(item: Model, models: Model[], mounts: Mounts = {}) {
  const groups: { name: string; choices: { name: string; title: string }[] }[] =
    [];
  if (item.mount) {
    const { arm, hand } = item.mount;
    groups.push({
      name: "Mount on arm",
      choices: [
        { name: hand, title: "Standalone hand" },
        ...Object.entries(mounts).flatMap(([key, tools]) =>
          tools[hand] ? [{ name: tools[hand], title: label(key) }] : [],
        ),
      ],
    });
    if (arm)
      groups.push({
        name: "Wrist tool",
        choices: Object.entries(mounts[arm]).map(([id, name]) => ({
          name,
          title: label(id),
        })),
      });
    return groups;
  }
  const parts = item.components;
  const labels = slots[item.family.split("_").at(-1) ?? ""];
  parts.forEach((_, i) => {
    const compatible = models.filter(
      (m) =>
        m.components.length === parts.length &&
        parts.every((p, k) => i === k || m.components[k] === p),
    );
    if (compatible.length > 1)
      groups.push({
        name: labels?.[i] ?? `Component ${i + 1}`,
        choices: compatible.map((m) => ({
          name: m.name,
          title: label(m.components[i]),
        })),
      });
  });
  if (item.line) {
    if (item.family === "mallets") {
      groups.push({
        name: "Head",
        choices: models
          .filter((m) => m.family === item.family && m.size[0] === item.size[0])
          .map((m) => ({ name: m.name, title: label(m.line!) })),
      });
    }
    const sizes = models
      .filter((m) => m.family === item.family && m.line === item.line)
      .sort((a, b) => a.size[0] - b.size[0]);
    if (sizes.length > 1)
      groups.push({
        name: item.family === "mallets" ? "Tool length" : "Nominal width",
        choices: sizes.map((m) => ({
          name: m.name,
          title: `${format(m.size[0])} mm`,
        })),
      });
  }
  return groups;
}
