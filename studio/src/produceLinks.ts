import examples from "../data/produce-kitchens.json" with { type: "json" };
import {
  freshSlots,
  specimenModel,
  type ProduceSlot,
  type Specimen,
} from "./produce.ts";

type Origin = {
  query: string;
  slot: string;
  models: string[];
};

// Keep only an internal recipe query. Never treat a link supplied by the user
// as a navigation target. The designer revalidates every model and pin.
export function compareLink(
  query: string,
  { name, source, choice }: ProduceSlot,
  options: string[] = [],
) {
  const models = [
    source,
    ...options.filter((k) => k !== source && Object.hasOwn(freshSlots, k)),
  ];
  return (
    "/kitchens/produce/?" +
    new URLSearchParams({
      specimen: choice.key,
      room: query,
      slot: name,
      models: models.join(","),
    })
  );
}

export function originRoom(params: URLSearchParams): Origin | null {
  const query = params.get("room");
  const slot = params.get("slot");
  const models = params.get("models")?.split(",") ?? [];
  if (
    !query ||
    !slot ||
    !/^[a-z][a-z0-9_]*$/.test(slot) ||
    !models.length ||
    !models.every((model) => Object.hasOwn(freshSlots, model))
  )
    return null;
  return { query, slot, models };
}

function focus(
  params: URLSearchParams,
  slot: string,
  key: string,
  swap?: string,
) {
  if (swap) params.set("swap." + slot, swap);
  params.set("pick." + slot, key);
  // Keep an explicit choice from the comparison page on the next shuffle.
  if (params.has("keep")) {
    const kept = new Set(params.get("keep")!.split(",").filter(Boolean));
    kept.add(slot);
    params.set("keep", [...kept].join(","));
  }
  if (params.has("slot")) params.set("slot", slot);
  params.set("focus", slot);
  return "/kitchens/?" + params;
}

export function kitchenLink(item: Specimen, from: Origin | null) {
  if (from) {
    const model = from.models.find((m) => freshSlots[m].includes(item.key));
    if (model) {
      const swap = model === from.models[0] ? undefined : model;
      return {
        href: focus(new URLSearchParams(from.query), from.slot, item.key, swap),
        current: true,
      };
    }
  }
  // The example uses the generic ingredient. An oversized fruit can be
  // inspected or downloaded even if it cannot be placed in a kitchen.
  const model = specimenModel(item);
  if (!freshSlots[model]?.includes(item.key)) return null;
  const example = examples[item.food as keyof typeof examples];
  if (!example) return null;
  const { seed, stock, density, slot, swap } = example;
  return {
    href: focus(
      new URLSearchParams({ seed: String(seed), stock, density }),
      slot,
      item.key,
      swap ? model : undefined,
    ),
    current: false,
  };
}
