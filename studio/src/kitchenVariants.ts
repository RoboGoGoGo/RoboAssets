import type { Recipe } from "./kitchen.ts";
import { padPath } from "./padPaths.ts";
import {
  kitchenItems,
  sameTypeOptions,
  type ItemSlot,
} from "./kitchenItems.ts";
import { pick, produce, type ProduceSlot } from "./produce.ts";

// Saved rooms and camera metadata contain resolved choices only. The URL
// additionally remembers which of those choices the editor should keep.
export type KitchenEdit = Recipe & {
  editor?: { kept: string[]; seed?: number };
};

export function savedRecipe({ editor: _, ...recipe }: KitchenEdit): Recipe {
  return recipe;
}

export const maxVariantSeed = 0xffffffff;
export function validSeed(seed: number) {
  return Number.isInteger(seed) && seed >= 0 && seed <= maxVariantSeed;
}

export function readEdit(recipe: Recipe, params: URLSearchParams): KitchenEdit {
  const names = Object.keys({ ...recipe.swaps, ...recipe.produce });
  const kept = params.get("keep")?.split(",");
  const seed = Number(params.get("variants") ?? NaN);
  return {
    ...recipe,
    editor: {
      kept: kept ? names.filter((name) => kept.includes(name)) : names,
      seed: validSeed(seed) ? seed : undefined,
    },
  };
}

export function resolvedEdit(
  edit: KitchenEdit,
  swaps: Record<string, string>,
  fruit: Record<string, string>,
): KitchenEdit {
  // A new layout can omit a placement, or an old URL can request a model
  // that no longer fits. Don't lock the household's fallback by accident.
  const kept = edit.editor?.kept.filter(
    (name) =>
      Object.hasOwn(swaps, name) ||
      (Object.hasOwn(fruit, name) && fruit[name] === edit.produce?.[name]),
  );
  return {
    ...edit,
    swaps: Object.keys(swaps).length ? swaps : undefined,
    produce: fruit,
    editor: { ...edit.editor, kept: kept ?? [] },
  };
}

export function editParams(recipe: KitchenEdit): Record<string, string> {
  const { editor, swaps, produce } = recipe;
  if (!swaps && !produce) return {};
  return {
    keep: editor?.kept.join(",") ?? "",
    ...(editor?.seed !== undefined ? { variants: String(editor.seed) } : {}),
  };
}

export function keepItem(
  recipe: KitchenEdit,
  name: string,
  keep: boolean,
): KitchenEdit {
  const kept = new Set(recipe.editor?.kept);
  if (keep) kept.add(name);
  else kept.delete(name);
  return { ...recipe, editor: { ...recipe.editor, kept: [...kept] } };
}

// Picking a specific replacement in the inventory also pins its type.
// Dropping that pin restores the household choice for this placement.
export function replaceStock(
  recipe: KitchenEdit,
  changes: Record<string, string | undefined>,
): KitchenEdit {
  const swaps = { ...recipe.swaps };
  const fruit = { ...recipe.produce };
  const kept = new Set(recipe.editor?.kept);
  for (const [name, model] of Object.entries(changes)) {
    if (model) {
      swaps[name] = model;
      kept.add(name);
    } else {
      delete swaps[name];
      delete fruit[name];
      kept.delete(name);
    }
  }
  return {
    ...recipe,
    swaps,
    produce: fruit,
    editor: { ...recipe.editor, kept: [...kept] },
  };
}

// A sampled mug should not silently pin a mug to the next household.
export function restock(recipe: KitchenEdit): KitchenEdit {
  const kept = new Set(recipe.editor?.kept);
  const retained = (values: Record<string, string> = {}) =>
    Object.fromEntries(
      Object.entries(values).filter(([name]) => kept.has(name)),
    );
  return {
    ...recipe,
    swaps: retained(recipe.swaps),
    produce: retained(recipe.produce),
  };
}

export type VariantSlot = {
  name: string;
  type: string;
  current: string;
  options: string[];
  fruit?: ProduceSlot;
  item?: ItemSlot;
};

// Follow the installed type. The placement called "apple" may hold a pear.
// A whole food uses a specimen within the installed model's own envelope.
export function variantSlots(items: ItemSlot[], fruit: ProduceSlot[]) {
  const byName = new Map(items.map((item) => [item.name, item]));
  const rows: VariantSlot[] = fruit.map((slot) => {
    const item = byName.get(slot.name);
    byName.delete(slot.name);
    return {
      name: slot.name,
      type: slot.choice.food,
      current: slot.choice.key,
      options: slot.options,
      fruit: slot,
      item,
    };
  });
  for (const item of byName.values()) {
    const options = sameTypeOptions(item);
    if (options.length > 1)
      rows.push({
        name: item.name,
        type: kitchenItems[item.installed].object_type!,
        current: item.installed,
        options,
        item,
      });
  }
  return rows;
}

export type Limits = {
  clearPadPath?: boolean;
  minGrip?: number;
  maxGrip?: number;
  maxMass?: number;
  size?: (number | undefined)[];
  interaction?: string;
};

export function validLimits({
  minGrip,
  maxGrip,
  maxMass,
  size,
  interaction,
}: Limits) {
  return (
    (interaction === undefined ||
      (typeof interaction === "string" && interaction.trim().length > 0)) &&
    [minGrip, maxGrip, maxMass, ...(size ?? [])].every(
      (n) => n === undefined || (Number.isFinite(n) && n >= 0),
    ) &&
    (minGrip ?? 0) <= (maxGrip ?? Infinity)
  );
}

export function availableActions(rows: VariantSlot[]) {
  const actions = new Set<string>();
  for (const slot of rows)
    for (const id of slot.options) {
      const info = slot.fruit ? produce[id] : kitchenItems[id];
      for (const action of info.interactions) actions.add(action);
    }
  return [...actions].sort();
}

// Match selection.fit_test in Python, including missing grip pairs on scans.
export function fittingKeys(slot: VariantSlot, limits: Limits) {
  const { minGrip, maxGrip, maxMass, size, interaction } = limits;
  return slot.options.filter((id) => {
    const info = slot.fruit ? produce[id] : kitchenItems[id];
    const span = info.grip_width_mm;
    return (
      (!limits.clearPadPath || typeof padPath(id, !!slot.fruit) === "number") &&
      (interaction === undefined || info.interactions.includes(interaction)) &&
      (size ?? []).every((n, i) => n === undefined || info.size_mm[i] <= n) &&
      ((minGrip === undefined && maxGrip === undefined) ||
        (span !== undefined &&
          span >= (minGrip ?? 0) &&
          span <= (maxGrip ?? Infinity))) &&
      (maxMass === undefined || (info.mass_g > 0 && info.mass_g <= maxMass))
    );
  });
}

export const scopes = {
  all: "All unpinned objects",
  produce: "Fresh produce only",
  other: "Other objects only",
  selected: "Selected object only",
};
export type Scope = keyof typeof scopes;
export const limitFields = [
  ["minGrip", "Min grip (mm)"],
  ["maxGrip", "Max grip (mm)"],
  ["maxMass", "Max mass (g)"],
  ["maxX", "Max X (mm)"],
  ["maxY", "Max Y (mm)"],
  ["maxZ", "Max Z (mm)"],
] as const;
export type VariantSettings = {
  slot: string;
  scope: Scope;
  values: Record<string, string>;
};

export function readSettings(params: URLSearchParams): VariantSettings {
  const scope = params.get("vary") ?? "";
  const slot = params.get("slot") ?? params.get("focus") ?? "tomato";
  const values: Record<string, string> = {};
  const interaction = params.get("interaction");
  if (interaction) values.interaction = interaction;
  if (params.get("padPath") === "1") values.padPath = "1";
  for (const [key] of limitFields) {
    const value = params.get(key);
    if (value && Number.isFinite(Number(value)))
      values[key] = String(Number(value));
  }
  return {
    slot: /^[a-z][a-z0-9_]*$/.test(slot) ? slot : "tomato",
    scope: Object.hasOwn(scopes, scope) ? (scope as Scope) : "all",
    values,
  };
}

export function settingsParams({
  slot,
  scope,
  values,
}: VariantSettings): Record<string, string> {
  return {
    slot,
    ...(scope === "all" ? {} : { vary: scope }),
    ...(values.interaction ? { interaction: values.interaction } : {}),
    ...(values.padPath === "1" ? { padPath: "1" } : {}),
    ...Object.fromEntries(
      limitFields
        .filter(([key]) => values[key])
        .map(([key]) => [key, values[key]]),
    ),
  };
}
export function eligibleSlots(
  slots: VariantSlot[],
  kept: string[],
  scope: Scope,
  name: string,
  limits: Limits,
) {
  if (!validLimits(limits)) return [];
  return slots.flatMap((slot) => {
    if (
      kept.includes(slot.name) ||
      (scope === "selected" && slot.name !== name) ||
      (scope === "produce" && !slot.fruit) ||
      (scope === "other" && slot.fruit)
    )
      return [];
    const options = fittingKeys(slot, limits);
    return options.length ? [{ ...slot, options }] : [];
  });
}

export function sampleVariants(
  recipe: KitchenEdit,
  slots: VariantSlot[],
  seed: number,
): KitchenEdit {
  if (!validSeed(seed)) throw RangeError("Invalid variant seed");
  const next = { ...recipe.swaps };
  const fruit = { ...recipe.produce };
  for (const slot of slots) {
    if (!slot.options.length) throw RangeError("No compatible variant");
    const target = slot.fruit ? fruit : next;
    target[slot.name] = pick(seed, slot.name, slot.options);
  }
  return {
    ...recipe,
    swaps: Object.keys(next).length ? next : undefined,
    produce: fruit,
    editor: { kept: recipe.editor?.kept ?? [], seed },
  };
}
