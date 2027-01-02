import records from "../data/equipment.json" with { type: "json" };
import type { Model, Route } from "./catalog.ts";

const equipment = records.map((record): Model => {
  const [width, depth, height] = record.size;
  return {
    ...record,
    kind: "model",
    family: "food_prep",
    environment: "kitchen",
    motion: "articulated",
    size: [width, depth, height],
    mechanisms: record.mechanisms.map((key) => {
      if (key === "hinge" || key === "slide") return key;
      throw Error("Unknown equipment joint");
    }),
    behavior: null,
    components: [],
    codes: [],
  };
});
const byId = new Map(equipment.map((item) => [item.name, item]));
export const quince = byId.get("quince_wire_cheese_cutter")!;
export function prototypeFor(id: string) {
  return byId.get(id);
}
export function searchEquipment(
  query = "",
  scope: Route["equipment"] = "combined",
) {
  const words = query.toLowerCase().split(/[ _]+/).filter(Boolean);
  return equipment.filter((item) => {
    if (
      scope !== "combined" &&
      (scope === "reviewed") !== item.equipment!.active
    )
      return false;
    const text = [
      item.name.replaceAll("_", " "),
      item.environment,
      ...item.materials,
      ...item.mechanisms,
      ...item.interactions,
    ].join(" ");
    return words.every((word) => text.includes(word));
  });
}
export function sliceThickness(travel: number, scale = 1) {
  return (4 + 34 * travel) * scale;
}
