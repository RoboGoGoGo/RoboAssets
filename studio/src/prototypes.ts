import type { Model } from "./catalog.ts";

// Prototypes have Studio packets and direct links, but no released catalog ID yet.
export const quince: Model = {
  kind: "model",
  name: "quince_wire_cheese_cutter",
  title: "Quince wire cheese cutter",
  prototype:
    "Lift the bow, slide the fence to set the slice thickness and lower the wire into the slot. The base is fixed. Food cutting and wire flex are not simulated.",
  size: [230, 208.5, 44.925],
  family: "food_prep",
  environment: "kitchen",
  materials: ["wood", "steel", "brass", "rubber"],
  mechanisms: ["hinge", "slide"],
  interactions: ["lift", "slide", "press"],
  motion: "articulated",
  behavior: null,
  components: [],
  codes: [],
};

export function prototypeFor(id: string) {
  return id === quince.name ? quince : undefined;
}

export function sliceThickness(travel: number, scale = 1) {
  return (4 + 34 * travel) * scale;
}
