import inventory from "../data/produce.json" with { type: "json" };
import { digest } from "./checksum.ts";
import type { Library, Plan, Recipe } from "./kitchen.ts";

export type Loft = {
  axis: string;
  sides: number;
  rings_mm: number[][];
  branches_mm?: number[][][];
};
export type Specimen =
  (typeof inventory.items)[keyof typeof inventory.items] & { loft?: Loft };
export const produce: Record<string, Specimen> = inventory.items;
export const freshSlots: Record<string, string[]> = inventory.slots;

// The first catalog ID is the reusable model. A narrower cultivar can
// accept selected keys in a room without inheriting the entire model page.
export function specimenModel(choice: Specimen) {
  return choice.aliases[0];
}

// A model page includes the full family, even when a room has a smaller envelope.
const byFood = new Map<string, Specimen[]>();
for (const choice of Object.values(produce)) {
  const choices = byFood.get(choice.food) ?? [];
  choices.push(choice);
  byFood.set(choice.food, choices);
  byFood.set(specimenModel(choice), choices);
}
export function varieties(food: string): readonly Specimen[] {
  return byFood.get(food) ?? [];
}

export function varietyPreview(choice: Specimen, top = false) {
  const revision = choice.sha256.glb.slice(0, 12);
  return `/produce/${choice.key}${top ? "-top" : ""}.webp?v=${revision}`;
}

export function varietyTitle(choice: Specimen) {
  const noun = choice.food.split("_").at(-1)!;
  return choice.label.toLowerCase().includes(noun)
    ? choice.label
    : `${choice.label} ${noun}`;
}

export type ProduceSlot = {
  name: string;
  source: string;
  location?: string;
  options: string[];
  choice: Specimen;
};

export function produceUrl(key: string, format: "ggg" | "glb") {
  if (!Object.hasOwn(produce, key))
    throw RangeError("Unknown produce specimen");
  return `/produce/${key}.${format}?v=${produce[key].sha256[format].slice(0, 12)}`;
}

// Model pages and kitchen placements must agree on the exact specimen.
export async function specimenFile(
  key: string,
  format: "ggg" | "glb",
  signal?: AbortSignal,
) {
  const response = await fetch(produceUrl(key, format), { signal });
  if (!response.ok) throw Error(`Request failed (${response.status})`);
  const data = await response.arrayBuffer();
  if (
    globalThis.crypto?.subtle &&
    (await digest(new Uint8Array(data))) !== produce[key].sha256[format]
  )
    throw Error("Mismatched produce file");
  return data;
}

// Keep this cycle in sync with roboassets.selection.pick. Overrides are per placement,
// as the refrigerator, fruit bowl and board may all contain the same ingredient.
export function pick(seed: number, name: string, choices: string[]) {
  let offset = 0;
  for (const char of name) offset = (31 * offset + char.charCodeAt(0)) >>> 0;
  return choices[(seed + offset) % choices.length];
}

export function produceSlots(lib: Library, plan: Plan, recipe: Recipe) {
  const slots: ProduceSlot[] = [];
  for (const row of plan.rows) {
    const source = lib.models[row.model].name;
    if (!Object.hasOwn(freshSlots, source)) continue;
    const options = freshSlots[source];
    if (!options.length) continue;
    const pin = recipe.produce?.[row.name];
    const key =
      pin && options.includes(pin) ? pin : pick(recipe.seed, row.name, options);
    const name = row.name;
    // Fixed produce can sit on a cutting board or directly on the counter.
    // Read its height from the selected position in the authored plan.
    const base = plan.positions[0][name];
    const location = name.startsWith("wash_")
      ? "Sink"
      : name.startsWith("coffee_supply_")
        ? "Coffee counter"
        : base && row.center[2] > base[2]
          ? "Cutting board"
          : "Counter";
    slots.push({ name, source, options, choice: produce[key], location });
  }
  return slots;
}

export function pins(slots: ProduceSlot[]) {
  return Object.fromEntries(slots.map((s) => [s.name, s.choice.key]));
}

export function slotParams(overrides: Record<string, string>) {
  return Object.fromEntries(
    Object.entries(overrides).map(([name, key]) => ["pick." + name, key]),
  );
}
