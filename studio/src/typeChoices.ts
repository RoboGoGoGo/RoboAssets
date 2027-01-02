import { defaultWidth } from "../../browser/designs.ts";
import {
  label,
  normalize,
  type Catalog,
  type Item,
  type Model,
} from "./catalog.ts";
import { objectModels, objectType } from "./objectTypes.ts";

export type TypeChoice = {
  key: string;
  name: string;
  count: number;
  example: Model;
};

// Group search results, rather than every width in the catalog. This keeps
// counts consistent with category, source, active scope and physical limits.
export function typeChoices(items: readonly Item[]) {
  const types = new Map<string, TypeChoice>();
  for (const item of items) {
    if (item.kind !== "model") continue;
    const key = objectType(item.name);
    if (!key) continue;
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
export function typeModels(catalog: Catalog, type: string, current: Model) {
  const designs: Model[] = [];
  const selected = catalog.widths.get(current.name);
  for (const id of objectModels(type)) {
    const item = catalog.byName.get(id);
    if (item?.kind !== "model") continue;
    const line = catalog.widths.get(id);
    if (!line || item === (line === selected ? current : defaultWidth(line)))
      designs.push(item);
  }
  return designs;
}
