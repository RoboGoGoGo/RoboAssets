export type Vec3 = [number, number, number];
interface Base {
  name: string;
  size: Vec3;
}
export interface Model extends Base {
  kind: "model";
  family: string;
  motion: "free" | "fixed" | "articulated";
  environment: string | null;
  materials: string[];
  interactions: string[];
  codes: string[];
  components: string[];
  mechanisms: ("slide" | "hinge")[];
  behavior: string | null;
}
export interface Layout extends Base {
  kind: "environment" | "set";
  parts: string[];
}
export type Item = Model | Layout;
export type Pack = {
  id: "browser" | "visuals" | "catalog" | "environments" | "everyday";
  file: string;
  bytes: number;
  sha256: string;
};
export interface Manifest {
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
export function label(id: string) {
  return id
    .replaceAll("_", " ")
    .replace(/^./, (c) => c.toUpperCase())
    .replace(/\b(cnc|pcb|rf|dj|edm|tv|led|usb|dc|ac|id)\b/gi, (term) =>
      term.toUpperCase(),
    )
    .replace(/(\d+)mm\b/g, "$1 mm");
}
export function subtitle(item: Item) {
  return item.kind === "model"
    ? label(item.family)
    : `${format(item.parts.length)} objects`;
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
  vehicles:
    "passenger_vehicles truck_chassis truck_bodies depot_vehicles public_transport automotive",
  furniture:
    "seating open_shelving sofa_sections bedding racks cubbies tables drawer_banks cupboards lockers workbenches desks pedestals benches tiered_stands sliding_panels lift_lids pull_trays lounge sleeping bed_frames bedroom_storage fixtures",
  electronics:
    "electronics lenses knobs cameras speakers radios scales keypads connections components optics audio home_media network_hardware bench_instruments studio_audio field_meters sound_systems portable_lighting controller_boards terminal_blocks powered_electronics",
  kitchen:
    "dishes drinkware mixing_bowls ramekins flasks boards baking_trays cutlery food_prep serving food_storage meal_service buffet_pans buffet_service countertop_machines kitchen_line appliances cook_heads baking_heads garnish_heads",
  groceries:
    "produce bottles tins jars pantry_boxes cartons checkout shopping_equipment dry_groceries chilled_groceries beverage_packs bakery_counter deli_counter counter_packages store_bays retail_counters soft_food",
  tools:
    "mallets brushes scrapers chisels rules levels bar_clamps floats pliers squeegees hand_tools layout_tools groundskeeping cleaning cordless_tools cleaning_heads artists_tools garden_heads wash_heads care_heads decorating_heads masonry_heads service_heads board_heads fabric_heads craft_heads workshop_heads field_heads packing_heads appliance_heads",
  machinery:
    "electric_motors platforms press_buttons workholding presses switches flow_controls lifting rotary_stages routing controls positioning_stages transfer_line machine_tools",
  hardware:
    "filters castors alignment mounting fixture_plates fixture_studs fixture_hardware drive_shafts square_drive_hubs insertion latching locks",
  storage:
    "cases shipping drums crates toolboxes baskets load_handling order_picking field_cases freight_platforms roll_stock travel_luggage service_carts line_handling sorting pallets",
  architecture:
    "masonry_units site_barriers sanitary streetscape access windows wall_sections window_bays swing_doors sliding_doors",
  household:
    "household dispensers ceramics linens stationery spools candles planters grooming garment_care desk_supplies entryway oral_care writing_supplies laundry_day pet_supplies plant_propagation tabletop_displays cosmetics stationery_shop workplace clothing",
  leisure:
    "balls instruments toys camping equipment table_games wooden_railway model_trucks model_road model_trailers free_weights",
  care: "beakers patient_care lab_supplies patient_monitors accessibility",
};
const familyCategory = new Map<string, Category>();
for (const key of Object.keys(groups) as Category[]) {
  for (const family of groups[key].split(" ")) familyCategory.set(family, key);
}
const overrides: Record<string, Category> = {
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
  const f = model.family;
  if (f.endsWith("_fleet")) return "vehicles";
  if (f.endsWith("_cases")) return "storage";
  if (/(?:_adapters|_mounts|_slides)$/.test(f)) return "hardware";
  return overrides[model.name] ?? familyCategory.get(f) ?? "household";
}

export const featured = [
  "warehouse_forklift",
  "espresso_machine",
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
  "entry_bench_740mm",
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
  "neighborhood_market",
  "studio_apartment",
  "freight_terminal",
  "machine_shop",
  "guest_suite",
  "bus_interchange",
  "restaurant_kitchen",
  "market_checkout",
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
    .trim()
    .replace(/[_\s-]+/g, " ")
    .replace(/(\d+)\s+mm\b/g, "$1mm");
}
export const sorts = {
  featured: "Featured",
  name: "Name A–Z",
  small: "Narrowest first",
  large: "Widest first",
};
export type Sort = keyof typeof sorts;
export type Section =
  "models" | "environments" | "sets" | "downloads" | "saved";
export const modelFilters = [
  "family",
  "motion",
  "mechanism",
  "material",
  "action",
  "environment",
  "feature",
  "min",
  "max",
] as const;
export type Filter = (typeof modelFilters)[number];
export type Filters = Partial<Record<Filter, string>>;
export type Route = Filters & {
  section?: Section;
  id?: string;
  instance?: string;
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
  const plane = p.get("plane");
  if (plane === "side" || plane === "top") route.plane = plane;
  for (const key of [
    "compare",
    "q",
    "category",
    "id",
    "instance",
    "from",
    ...modelFilters,
  ] as const) {
    const val = p.get(key);
    if (val) route[key] = val;
  }
  if (route.category && !Object.hasOwn(categories, route.category))
    delete route.category;
  for (const key of ["min", "max"] as const) {
    const value = Number(route[key]);
    if (!Number.isFinite(value) || value < 0) delete route[key];
  }
  const page = Number(p.get("page"));
  if (Number.isSafeInteger(page) && page > 1) route.page = page;
  const sort = p.get("sort") as Sort;
  if (Object.hasOwn(sorts, sort) && sort !== "featured") route.sort = sort;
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
    p.set(k, String(v));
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
export function supportsPreset(r: Model) {
  return r.components.length > 0 || /_\d+mm$/.test(r.name);
}
export const features = {
  configurable: "Configurable",
  modular: "Modular",
  sized: "Multiple sizes",
  barcode: "Barcode",
  powered: "Powered",
};
function matches(item: Model, r: Route) {
  if (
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
  switch (r.feature) {
    case "modular":
      return item.components.length > 0;
    case "configurable":
      return supportsPreset(item);
    case "sized":
      return /_\d+mm$/.test(item.name);
    case "barcode":
      return item.codes.length > 0;
    case "powered":
      return item.behavior === "powered";
    default:
      return true;
  }
}
function terms(item: Item) {
  const tags =
    item.kind === "model"
      ? [
          categories[category(item)],
          item.family,
          item.motion,
          motionLabels[item.motion],
          item.environment,
          item.behavior,
          ...item.components,
          ...item.codes,
          ...item.materials,
          ...item.interactions,
          ...item.mechanisms,
          item.family.endsWith("_fleet") ? "truck" : "",
          item.codes.length ? "barcode" : "",
          item.components.length ? "modular" : "",
          supportsPreset(item) ? "configurable" : "",
        ]
      : item.parts;
  return normalize([item.name, ...tags].join(" "));
}
function options(models: Model[], get: (m: Model) => string | string[]) {
  return Array.from(new Set(models.flatMap(get).filter(Boolean))).sort();
}
const collator = new Intl.Collator("en", { numeric: true });
export function createCatalog(manifest: Manifest) {
  const byName = new Map(manifest.items.map((item) => [item.name, item]));
  const models = manifest.items.filter((m): m is Model => m.kind === "model");
  const families = options(models, (m) => m.family);
  const counts = new Map<string, number>();
  const priority = new Map(
    featured.map((name, i) => [name, i - featured.length]),
  );
  const ranked = manifest.items
    .map((item) => {
      const family = item.kind === "model" ? item.family : item.kind;
      const n = counts.get(family) ?? 0;
      counts.set(family, n + 1);
      return { item, text: terms(item), rank: priority.get(item.name) ?? n };
    })
    .sort((a, b) => a.rank - b.rank);
  // Interleave unfeatured sizes and families so a single assembly grid
  // doesn't crowd out every other tool on the first page.
  const filters = {
    family: families,
    material: options(models, (m) => m.materials),
    action: options(models, (m) => m.interactions),
    environment: options(models, (m) => m.environment ?? ""),
  };
  function search(route: Route, saved: ReadonlySet<string>) {
    const { section = "models", q = "", sort = "featured" } = route;
    const query = normalize(q);
    const words = query.split(" ").filter(Boolean);
    const result: Item[] = [];
    const counts: Partial<Record<Category, number>> = {};
    let total = 0;
    for (const { item, text } of ranked) {
      if (
        section === "saved"
          ? !saved.has(item.name)
          : section !== sectionFor(item)
      )
        continue;
      if (words.length && !words.every((term) => text.includes(term))) continue;
      if (item.kind === "model" && section === "models") {
        if (!matches(item, route)) continue;
        const key = category(item);
        counts[key] = (counts[key] ?? 0) + 1;
        total++;
        if (route.category && route.category !== key) continue;
      }
      result.push(item);
    }
    if (sort === "name")
      result.sort((a, b) => collator.compare(a.name, b.name));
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
        if (id.endsWith(" " + query)) return 1;
        if (id.includes(query)) return 2;
        if (words.every((w) => id.includes(w))) return 3;
        return 4;
      };
      const scores = new Map(result.map((item) => [item, score(item)]));
      result.sort((a, b) => scores.get(a)! - scores.get(b)!);
    }
    return { result, counts, total };
  }
  return {
    ...manifest,
    byName,
    models,
    filters,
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
export function variants(item: Model, models: Model[]) {
  const groups: { name: string; choices: { name: string; title: string }[] }[] =
    [];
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
  const base = item.name.match(/^(.*)_\d+mm$/)?.[1];
  if (base) {
    const sizes = models.filter(
      (m) =>
        m.family === item.family && m.name.match(/^(.*)_\d+mm$/)?.[1] === base,
    );
    if (sizes.length > 1)
      groups.push({
        name: "Nominal width",
        choices: sizes.map((m) => ({
          name: m.name,
          title: label(m.name.split("_").at(-1)!),
        })),
      });
  }
  return groups;
}
