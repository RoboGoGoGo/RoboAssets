import productGroups from "../data/product-groups.json" with { type: "json" };
import geometryGroups from "../data/geometry-groups.json" with { type: "json" };
import { defaultWidth } from "../../browser/designs.ts";
import type { Item, Model, Route } from "./catalog.ts";
import { holds } from "./catalog.ts";

export const reasons = {
  review: "Geometry & product",
  grasp: "Grasp points",
  preview: "Similar previews",
  furnished: "Furniture with props",
  grid: "10 × 10 templates",
  modular: "Modular combinations",
  photo: "Product photos",
} satisfies Record<keyof typeof holds, string>;

export const guidance = {
  review:
    "Check the silhouette, dimensions and controls against the product or the closest design. Document real differences or fix the shared geometry.",
  grasp:
    "Move the flagged contact points onto the visible surface. Check finger clearance and test a grasp.",
  preview:
    "Compare both models from several angles. Document distinct details or combine duplicate variants.",
  furnished:
    "Separate the props from the furniture before restoring it. Keep flowers, screens, sewing machines and audio gear independently placeable.",
  grid: "Inspect the family together. Group interchangeable options under one configurable design and keep the existing IDs for saved projects.",
  modular:
    "Check which parts are interchangeable. Group compatible assemblies as configurations of the same design.",
  photo: "Compare the shape, colors and controls with the supplier photos.",
} satisfies Record<keyof typeof holds, string>;

export function isArchive(route: Route) {
  return (
    (!route.section || route.section === "models") &&
    !!route.reuse &&
    (route.reuse === "archive" || Object.hasOwn(holds, route.reuse))
  );
}
export function archiveCounts(items: Item[]) {
  const counts: Record<string, number> = { archive: items.length };
  for (const item of items) {
    const status = item.kind === "model" && item.quality?.status;
    if (status && status !== "active")
      counts[status] = (counts[status] ?? 0) + 1;
  }
  return counts;
}

// Group filtered results in the library. IDs, Saved, product
// records and status counts must still resolve every original preset.
const byVariant = new Map<string, string[]>();
for (const ids of [
  ...Object.values(geometryGroups),
  ...Object.values(productGroups),
])
  for (const id of ids) byVariant.set(id, ids);

export function archiveVariants(item: Item, widths: Map<string, Model[]>) {
  if (item.kind !== "model") return;
  const line = widths.get(item.name);
  return byVariant.get(line ? defaultWidth(line).name : item.name);
}

export function groupArchive(results: Item[], widths: Map<string, Model[]>) {
  const cards: Item[] = [];
  const counts = new Map<string, number>();
  const first = new Map<string[], string>();
  for (const item of results) {
    const variants = archiveVariants(item, widths);
    if (variants) {
      const representative = first.get(variants);
      if (representative) {
        counts.set(representative, (counts.get(representative) ?? 1) + 1);
        continue;
      }
      first.set(variants, item.name);
    }
    cards.push(item);
  }
  return { cards, counts };
}
