import { strFromU8, strToU8, unzlibSync } from "fflate";
import records from "../../src/roboassets/data/surface-grasps.json" with { type: "json" };
import type { Asset } from "./assets.ts";
import type { Vec3 } from "./catalog.ts";

type Model = NonNullable<Asset["model"]>;
const pairs = records as unknown as Record<string, [string, Vec3, Vec3]>;

export function hasSurfaceGrasp(name: string) {
  return Object.hasOwn(pairs, name);
}

export function surfaceModel(model: Model): Model {
  if (model.specimen || !hasSurfaceGrasp(model.name)) return model;
  const [part, left, right] = pairs[model.name];
  return {
    ...model,
    sites: [
      ...(model.sites ?? []).filter(
        (s) => s.name !== "grasp_left" && s.name !== "grasp_right",
      ),
      { name: "grasp_left", part, actions: ["grasp"], offset: left },
      { name: "grasp_right", part, actions: ["grasp"], offset: right },
    ],
  };
}

// Use the same inline JSON interchange as Studio's edited downloads.
export function surfaceGGG(native: Uint8Array) {
  const inline = JSON.parse(strFromU8(unzlibSync(native.subarray(6))));
  inline.asset = surfaceModel(inline.asset);
  if (inline.schema < "roboassets/5") inline.schema = "roboassets/5";
  return strToU8(JSON.stringify({ schema: "ggg/1", inline }));
}
