import { strFromU8, unzipSync } from "fflate";
type XYZ = [number, number, number];
export type Surface = {
  rgb: XYZ;
  roughness: number;
  metal: number;
  pattern: string;
};
export type Recipe = {
  swaps?: Record<string, string>;
  produce?: Record<string, string>;
  robot?: string;
  seed: number;
  stock: string;
  household: number;
  density: string;
  placement: number;
  template: string;
  size: string;
  finishes: Record<string, string>;
};
type Row = {
  name: string;
  model: string;
  center: XYZ;
  yaw: number;
  specimen?: string;
  swappable?: boolean;
};
export type Plan = {
  template: string;
  size: string;
  aisle: number;
  seed: number;
  stocks: Record<string, Record<string, string>>;
  positions: Record<string, XYZ>[];
  route: [number, number][];
  rows: Row[];
  robots: Record<string, Row>;
  densities: string[];
  inventory: {
    base: Row;
    minimum?: number;
    options?: Row[];
    savedOnly?: Row[];
    householdCount?: number;
    offset?: number;
    carrier?: [string, string];
    support?: [string, string];
  }[];
  wash: Record<string, Row[]>;
};
export type Joint = {
  burner?: { center: XYZ; radius: number };
  name: string;
  axis: XYZ;
  pivot: XYZ | null;
  travel: number;
  nodes: string[];
};
export type Library = {
  count: number;
  households: number;
  densities: string[];
  original: number;
  models: Record<
    string,
    {
      name: string;
      slots: Record<string, string>;
      controls: Joint[];
      catalog?: string;
      sha256?: string;
      burner_x_m?: number;
    }
  >;
  plans: Plan[];
  finishes: Record<string, Record<string, Surface>>;
  files: Record<string, Uint8Array>;
};
export function decodeKitchen(data: Uint8Array): Library {
  const files = unzipSync(data);
  const lib: Library = { ...JSON.parse(strFromU8(files["index.json"])), files };
  for (const plan of lib.plans) plan.densities = lib.densities;
  return lib;
}
export function recipeFor(lib: Library, seed: number): Recipe {
  if (!Number.isInteger(seed) || seed < 0 || seed >= lib.count)
    throw RangeError("Invalid kitchen seed");
  const palettes = lib.count / lib.plans.length;
  const start = seed < lib.original * palettes ? 0 : lib.original;
  const block = start ? lib.plans.length - start : lib.original;
  const local = seed - start * palettes;
  const i = start + (local % block);
  const cycle = Math.floor(local / block);
  const stocks = Object.keys(lib.plans[i].stocks);
  const stock = stocks[cycle % stocks.length];
  const placement =
    Math.floor(cycle / stocks.length) % lib.plans[i].positions.length;
  const { template, size } = lib.plans[i];
  let value = (cycle * 7919 + i * 3571) % palettes;
  const finishes: Record<string, string> = {};
  for (const [role, options] of Object.entries(lib.finishes)) {
    const names = Object.keys(options);
    finishes[role] = names[value % names.length];
    value = Math.floor(value / names.length);
  }
  const household = cycle % lib.households;
  const density =
    lib.densities[
      (Math.floor(cycle / stocks.length) + 2) % lib.densities.length
    ];
  return {
    seed,
    template,
    size,
    finishes,
    stock,
    placement,
    household,
    density,
  };
}
export function readKitchen(lib: Library, params: URLSearchParams) {
  const seed = Number(params.get("seed") ?? 20);
  const recipe = recipeFor(
    lib,
    Number.isInteger(seed) && seed >= 0 && seed < lib.count ? seed : 20,
  );
  const template = params.get("template"),
    size = params.get("size");
  if (lib.plans.some((p) => p.template === template && p.size === size)) {
    recipe.template = template!;
    recipe.size = size!;
  }
  const household = Number(params.get("household") ?? NaN);
  if (
    Number.isInteger(household) &&
    household >= 0 &&
    household < lib.households
  )
    recipe.household = household;
  const density = params.get("density");
  if (density && lib.densities.includes(density)) recipe.density = density;
  const stock = params.get("stock");
  const placement = Number(params.get("placement") ?? NaN);
  if (stock && Object.hasOwn(lib.plans[0].stocks, stock)) recipe.stock = stock;
  if (
    Number.isInteger(placement) &&
    placement >= 0 &&
    placement < lib.plans[0].positions.length
  )
    recipe.placement = placement;
  for (const role of Object.keys(lib.finishes)) {
    const choice = params.get(role);
    if (choice && Object.hasOwn(lib.finishes[role], choice))
      recipe.finishes[role] = choice;
  }
  const robot = params.get("robot");
  const plan = lib.plans.find(
    (p) => p.template === recipe.template && p.size === recipe.size,
  )!;
  if (robot && Object.hasOwn(plan.robots, robot)) recipe.robot = robot;
  for (const [prefix, field] of [
    ["pick.", "produce"],
    ["swap.", "swaps"],
  ] as const) {
    const pins = Object.fromEntries(
      [...params]
        .filter(([key]) => key.startsWith(prefix))
        .map(([key, value]) => [key.slice(prefix.length), value]),
    );
    if (Object.keys(pins).length) recipe[field] = pins;
  }
  return recipe;
}

const names: Record<string, string> = {
  fronts: "Base cabinets",
  uppers: "Wall cabinets",
  tile: "Backsplash",
  counter: "Countertop",
  hardware: "Pulls",
  appliances: "Range and dishwasher",
  one_wall: "One-wall",
  l_shape: "L-shaped",
  u_shape: "U-shaped",
  l_island: "L-shaped with island",
  wet_island: "Sink island",
};
export const kitchenLabel = (s: string) =>
  names[s] ?? s.replaceAll("_", " ").replace(/^./, (c) => c.toUpperCase());

// Carry only library controls through recipe edits and back to Environments.
export const galleryKeys = ["page", "q", "sort", "view"] as const;

export function arrangePlan(
  plan: Plan,
  { stock, placement, household, density, robot }: Recipe,
): Plan {
  const models = plan.stocks[stock];
  const centers = plan.positions[placement];
  const dx = centers.cortado_mug
    ? centers.cortado_mug[0] - plan.positions[0].cortado_mug[0]
    : 0;
  const level = plan.densities.indexOf(density);
  const rows: Row[] = [];
  for (const {
    base,
    minimum = 0,
    options,
    householdCount,
    offset = 0,
  } of plan.inventory) {
    if (minimum > level) continue;
    if (base.name === "sink") rows.push(...plan.wash[stock]);
    const row =
      options?.[
        household
          ? (household + offset) % (householdCount ?? options.length)
          : 0
      ] ?? base;
    rows.push({
      ...row,
      model: models[row.name] ?? row.model,
      center: centers[row.name] ?? row.center,
    });
  }
  if (robot) {
    if (!Object.hasOwn(plan.robots, robot))
      throw RangeError("Unknown room robot");
    rows.push(plan.robots[robot]);
  }
  return {
    ...plan,
    rows,
    route: plan.route.map(([x, y], i) => [i >= 2 ? x + dx : x, y]),
  };
}
