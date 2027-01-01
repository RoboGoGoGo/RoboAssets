import { stockInfo } from "./modelInfo.ts";
import { objectDetails } from "./objectTypes.ts";
import {
  kitchenLabel,
  type Library,
  type Plan,
  type Recipe,
} from "./kitchen.ts";

export const kitchenItems = stockInfo;

export function stockTitle(id: string) {
  const { scan, example } = kitchenItems[id];
  if (scan) return scan.name + " · Scan";
  const details = objectDetails(id);
  if (details) return details.name;
  // A product number alone gives little guidance in a list of similar tools.
  // Keep the brand, line and tool name. The reference still has the full SKU.
  if (id.startsWith("ikea_") && example)
    return example.name.split(" · ")[0].split(", ").slice(0, 2).join(" ");
  if (example && /^(IKEA|OXO) /.test(example.name)) return example.name;
  return kitchenLabel(id.replace(/^pbr_/, ""));
}

export type ItemSlot = {
  name: string;
  installed: string;
  original: string;
  options: string[];
  carrier?: [string, string];
  support?: [string, string];
};

// The supporting surface follows the floor plan. The same jar may move
// between a pantry and an upper cupboard when the layout is shuffled.
export function locationName({ name, support }: ItemSlot) {
  if (!support) return name;
  const [owner, part] = support;
  if (owner === "oven" && part === "zone_0") return "Front left burner";
  if (part === "cap" || part === "top")
    return owner.includes("table") ? "Dining table" : "Counter";
  const ordinal = Number(part.split("_").at(-1)) + 1;
  if (owner === "dishwasher")
    return part === "basket_0"
      ? "Lower dishwasher rack"
      : "Upper dishwasher rack";
  if (owner.startsWith("drawers")) {
    const drawer = ["Bottom", "Middle", "Top"][Number(part.split("_")[1])];
    return (
      drawer +
      " drawer" +
      (owner.match(/_([0-9]+)$/)?.[1] ? " · " + owner.split("_").at(-1) : "")
    );
  }
  if (owner.startsWith("refrigerator")) {
    if (part.startsWith("door")) {
      const side = part.startsWith("door_right")
        ? "right "
        : owner.includes("french_door")
          ? "left "
          : "";
      return "Fridge " + side + "door · rack " + ordinal;
    }
    if (part.startsWith("drawer")) return "Freezer drawer";
    if (part === "ceiling_partition") return "Freezer";
    return part.startsWith("shelf")
      ? "Fridge · shelf " + ordinal
      : "Fridge · bottom";
  }
  const kind = owner.startsWith("larder")
    ? "Pantry"
    : owner.startsWith("wall_")
      ? "Upper cabinet"
      : "Base cabinet";
  const unit = owner.match(/_(\d+)$/)?.[1] ?? "1";
  return (
    kind + " " + unit + (part === "base" ? " · bottom" : " · shelf " + ordinal)
  );
}

export function behindDoors(item: ItemSlot) {
  if (!item.support || item.carrier) return false;
  const [owner, part] = item.support;
  return (
    owner.startsWith("refrigerator") ||
    owner.startsWith("larder") ||
    (owner.includes("cabinet") && part !== "cap")
  );
}

// The inventory already has the authored offset and yaw of every option.
// Match by the stable model name. Numeric mesh IDs are local to each release.
export function stockRoom(
  lib: Library,
  layout: Plan,
  requested: Record<string, string> = {},
) {
  const items: ItemSlot[] = [];
  const swaps: Record<string, string> = {};
  const inventory = new Map(layout.inventory.map((s) => [s.base.name, s]));
  const rows = layout.rows.map((row) => {
    const slot = inventory.get(row.name);
    if (
      !slot?.options ||
      slot.options.length < 2 ||
      row.name.startsWith("station_tool_")
    )
      return row;
    // Old pins name the exact model they displayed. Include that placement
    // for replay without sampling it in other households.
    const saved = slot.savedOnly?.find(
      (p) => lib.models[p.model].name === requested[row.name],
    );
    const choices = saved ? [...slot.options, saved] : slot.options;
    const options = choices.map((p) => lib.models[p.model].name);
    if (!options.every((key) => Object.hasOwn(kitchenItems, key))) return row;
    const original = lib.models[row.model].name;
    if (!options.includes(original)) return row;
    const ix = Object.hasOwn(requested, row.name)
      ? options.indexOf(requested[row.name])
      : -1;
    const installed = ix < 0 ? original : options[ix];
    if (ix >= 0) swaps[row.name] = installed;
    items.push({
      name: row.name,
      original,
      installed,
      options,
      carrier: slot.carrier,
      support: slot.support,
    });
    const chosen = ix < 0 ? row : choices[ix];
    // This counter position has five lateral offsets. Each replacement
    // supplies its own setback and handle direction at the selected X.
    if (ix >= 0 && row.name === "cortado_mug") {
      const [, y, z] = chosen.center;
      return {
        ...chosen,
        center: [row.center[0], y, z] as typeof row.center,
        swappable: true,
      };
    }
    return { ...chosen, swappable: true };
  });
  return { plan: { ...layout, rows }, items, swaps };
}

export function swapParams(swaps: Record<string, string> = {}) {
  return Object.fromEntries(
    Object.entries(swaps).map(([k, v]) => ["swap." + k, v]),
  );
}

// Match roboassets.sample_scans. Explicit choices survive subsequent shuffles.
export function sampleScans(items: ItemSlot[], recipe: Recipe, count = 4) {
  const used = new Set(Object.values(recipe.swaps ?? {}));
  const choices: {
    storage: number;
    key: number;
    slot: string;
    model: string;
  }[] = [];
  for (const { name, support, options } of items) {
    if (recipe.swaps?.[name] || recipe.produce?.[name]) continue;
    for (const model of options) {
      if (!kitchenItems[model].scan) continue;
      let key = recipe.seed;
      for (const c of name + "/" + model)
        key = (Math.imul(31, key) + c.charCodeAt(0)) >>> 0;
      choices.push({
        storage: Number(!support?.[0].includes("table")),
        key: Math.imul(key, 2654435761) >>> 0,
        slot: name,
        model,
      });
    }
  }
  const added: Record<string, string> = {};
  for (const { slot, model } of choices.sort(
    (a, b) =>
      a.storage - b.storage ||
      a.key - b.key ||
      (a.slot < b.slot
        ? -1
        : a.slot > b.slot
          ? 1
          : a.model < b.model
            ? -1
            : a.model > b.model
              ? 1
              : 0),
  )) {
    if (count <= 0) break;
    if (used.has(model) || added[slot]) continue;
    added[slot] = model;
    used.add(model);
    count--;
  }
  return added;
}

// Other items may fit the same space but change the meaning of an instruction.
export function sameTypeOptions(item: ItemSlot) {
  const type = kitchenItems[item.installed].object_type;
  return type
    ? item.options.filter((id) => kitchenItems[id].object_type === type)
    : [];
}
