import examples from "../data/model-kitchens.json" with { type: "json" };
import { specimenModel, type Specimen } from "./produce.ts";

// The designer installs full-size stock, including the placement's own pose.
// Edited assets and generic food proxies have no exact match in these examples.
export function modelKitchen(name: string) {
  if (!Object.hasOwn(examples, name)) return null;
  const { seed, slot, density } = examples[name as keyof typeof examples];
  return (
    "/kitchens/?" +
    new URLSearchParams({
      seed: String(seed),
      density,
      ["swap." + slot]: name,
      focus: slot,
    })
  );
}

export function modelLink(id: string, specimen?: Specimen) {
  return (
    "/?" +
    new URLSearchParams(
      specimen
        ? { id: specimenModel(specimen), variant: specimen.key }
        : { id },
    )
  );
}
