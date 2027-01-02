import { defaultWidth } from "../../browser/designs.ts";
import {
  hasFit,
  label,
  normalize,
  type Route,
  type Catalog,
  type Item,
  type Model,
} from "./catalog.ts";
import { modelType } from "./objectTypes.ts";
import { modelVariants } from "./modelGroups.ts";

export type TypeChoice = {
  key: string;
  name: string;
  count: number;
  example: Model;
};

// Group search results, rather than every width in the catalog. This keeps
// counts consistent with category, source, active scope and physical limits.
export function typeChoices(
  items: readonly Item[],
  groupedWidths?: Catalog["widths"],
) {
  const types = new Map<string, TypeChoice>();
  const seen = new Map<string[], Set<string>>();
  for (const item of items) {
    if (item.kind !== "model") continue;
    const key = modelType(item);
    if (!key) continue;
    // A grouped card can cover more than one object type. Count it once
    // within each type, just as if the user applied that filter first.
    const group = groupedWidths && modelVariants(item, groupedWidths);
    if (group) {
      const counted = seen.get(group) ?? new Set<string>();
      if (counted.has(key)) continue;
      counted.add(key);
      seen.set(group, counted);
    }
    const row = types.get(key);
    if (row) row.count++;
    else types.set(key, { key, name: label(key), example: item, count: 1 });
  }
  return [...types.values()].sort((a, b) => a.name.localeCompare(b.name, "en"));
}

export function matchTypes(choices: TypeChoice[], text: string) {
  const query = normalize(text);
  if (!query) return choices;
  const terms = query.split(" ");
  // Prefer whole words in any order. “lamp table” should never match “portable lamp”.
  const exact: TypeChoice[] = [],
    start: TypeChoice[] = [],
    words: TypeChoice[] = [],
    rest: TypeChoice[] = [];
  for (const choice of choices) {
    const key = normalize(choice.key);
    if (key === query) exact.push(choice);
    else if (key.startsWith(query)) start.push(choice);
    else {
      const parts = key.split(" ");
      if (terms.every((t) => parts.includes(t))) words.push(choice);
      else if (terms.every((t) => parts.some((p) => p.startsWith(t))))
        rest.push(choice);
    }
  }
  return [...exact, ...words, ...start, ...rest];
}

// Width presets stay in the width control. Preserve the exact selected preview
// when visiting a non-default size via a shared link or physical search.
export function typeModels(
  catalog: Catalog,
  type: string,
  current: Model,
  filters: Route = {},
) {
  if (hasFit(filters)) {
    // One actual matching width per design, just as on the filtered cards.
    const { result } = catalog.search({ ...filters, object: type }, new Set());
    return result.filter((m): m is Model => m.kind === "model");
  }
  const designs: Model[] = [];
  const selected = catalog.widths.get(current.name);
  for (const id of catalog.objectModels(type)) {
    const item = catalog.byName.get(id);
    if (item?.kind !== "model") continue;
    if (item.meshVariants) {
      const preferred = item.meshVariants.includes(current.name)
        ? current.name
        : item.meshVariants[0];
      if (id !== preferred) continue;
    }
    const line = catalog.widths.get(id);
    if (!line || item === (line === selected ? current : defaultWidth(line)))
      designs.push(item);
  }
  return designs;
}
