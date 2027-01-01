import { inScope, type Catalog, type Model } from "./catalog.ts";
import { objectModels } from "./objectTypes.ts";

// Offer the type filter only when it contains another selectable model.
// A comparison that already includes the whole group can still add other tools.
export function comparisonGroup(
  catalog: Catalog,
  selected: Model[],
  type?: string,
  scope?: string,
) {
  if (
    type &&
    objectModels(type).some((id) => {
      const item = catalog.byName.get(id);
      return (
        item?.kind === "model" &&
        !selected.includes(item) &&
        inScope(item, scope)
      );
    })
  )
    return type;
}

export type Plane = "front" | "side" | "top";
export function selectedModels(catalog: Catalog, names: string) {
  const selected: Model[] = [];
  for (const id of new Set(names.split(","))) {
    const model = catalog.byName.get(id);
    if (model?.kind === "model") selected.push(model);
    if (selected.length === 4) break;
  }
  return selected;
}

export function projection(model: Model, plane: Plane) {
  const [width, depth, height] = model.size;
  return {
    width: plane === "side" ? depth : width,
    height: plane === "top" ? depth : height,
  };
}

export function drawing(
  models: Model[],
  plane: Plane,
  width: number,
  height: number,
) {
  const outlines = models.map((model) => projection(model, plane));
  const column = width / models.length;
  const baseline = 44;
  const pixelsPerMM = Math.min(
    (column * 0.8) / Math.max(...outlines.map((o) => o.width)),
    ((height - baseline) * 0.83) / Math.max(...outlines.map((o) => o.height)),
  );
  const step = 32 / pixelsPerMM;
  const power = 10 ** Math.floor(Math.log10(step));
  const tick =
    power *
    (step / power < 1.6
      ? 1
      : step / power < 3.5
        ? 2
        : step / power < 7.5
          ? 5
          : 10);
  return {
    plane,
    width,
    height,
    baseline,
    column,
    pixelsPerMM,
    tick,
    outlines,
  };
}
export type Drawing = ReturnType<typeof drawing>;
