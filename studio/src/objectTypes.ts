// Same object meaning across different designs, products and catalog families.
// Never infer physical compatibility from a shared type.
import registry from "../../src/roboassets/data/object_types.json" with { type: "json" };
import catalog from "../../src/roboassets/data/catalog_types.json" with { type: "json" };
import imported from "../../src/roboassets/data/imported_types.json" with { type: "json" };
import supplements from "../../src/roboassets/data/supplement_types.json" with { type: "json" };

const groups: Record<string, string[]> = {
  ...registry.produce,
  ...registry.objects,
};
const candidates = new Set<string>();
function addGroups(index: Record<string, string[]>, searchOnly: boolean) {
  for (const [name, ids] of Object.entries(index)) {
    const existing = Object.hasOwn(groups, name);
    if (existing || searchOnly) for (const id of ids) candidates.add(id);
    groups[name] = existing ? groups[name].concat(ids) : ids;
  }
}
addGroups(catalog, false);
addGroups(imported, true);
addGroups(supplements, true);
export const catalogOnly = (id: string) => candidates.has(id);
const details: Record<string, { name: string; materials: string[] }> =
  registry.details;
const types = new Map<string, string>();
for (const [type, ids] of Object.entries(groups))
  for (const id of ids) types.set(id, type);

export const objectType = (id: string) => types.get(id);
export const objectDetails = (id: string) =>
  Object.hasOwn(details, id) ? details[id] : undefined;
export const objectModels = (type: string) =>
  Object.hasOwn(groups, type) ? groups[type] : [];

// A produce group links to whole specimens with separate keys and downloads.
export function inModelStrip(id: string, choices: readonly string[]) {
  const type = objectType(id);
  return (
    !!type &&
    Object.hasOwn(registry.objects, type) &&
    objectModels(type).length > 1 &&
    choices.every((name) => objectType(name) === type)
  );
}
