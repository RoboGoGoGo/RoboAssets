// Run from studio with node --experimental-strip-types scripts/camera-audit.mjs.
// Emit one measurement per view, including views that see nothing.
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { arrangePlan, decodeKitchen, recipeFor } from "../src/kitchen.ts";
import { buildRoom } from "../src/kitchenView.ts";
import { localModel } from "./local-models.mjs";
import { decodeTrials, workcell } from "../src/kitchenTasks.ts";
import { releaseObject } from "../src/lighting.ts";
import {
  observe,
  defaults,
  resolutions,
  reachFrames,
} from "../src/observation.ts";
import { sensorFrame } from "../src/sensorFrame.ts";
import { createAssembly } from "../src/assembly.ts";
import { decodeAsset } from "../src/assets.ts";

globalThis.self = globalThis;
globalThis.createImageBitmap = async () => ({
  width: 1,
  height: 1,
  close() {},
});
function measure(scene, observer, pose, target = "", cameras) {
  const snapshot = observer.snapshot(target);
  for (const camera of cameras ?? Object.keys(snapshot.lenses)) {
    const { metrics } = sensorFrame(snapshot, {
      ...defaults,
      width: resolutions.VLA,
      camera,
    });
    console.log(
      JSON.stringify({
        scene,
        pose,
        camera,
        target: snapshot.target,
        ...metrics,
      }),
    );
  }
}
async function rooms(name) {
  const lib = decodeKitchen(readFileSync("public/" + name + ".zip"));
  for (const plan of lib.plans) {
    const scene = name + "/" + plan.seed;
    const recipe = { ...recipeFor(lib, plan.seed), robot: "mobile_panda" };
    const room = await buildRoom(
      lib,
      arrangePlan(plan, recipe),
      recipe.finishes,
      localModel,
    );
    const observer = observe(room.root);
    for (const pose of room.reach ? reachFrames : ["Parked"]) {
      room.reach?.(pose);
      measure(scene, observer, pose);
    }
    room.reach?.("Parked");
    if (name === "kitchens") {
      const fridge = room.actions.find(
        (k) => k.startsWith("refrigerator_") && k.endsWith(" / door"),
      );
      const drawer = room.actions.find((k) => k.endsWith(" / drawer_2"));
      const fork = observer.targets.find((k) =>
        k.startsWith(drawer.split(" / ")[0] + "__drawer_2_bottom"),
      );
      for (const [joint, item] of [
        [fridge, "whole_milk"],
        [drawer, fork],
      ]) {
        if (!joint || !item || !observer.targets.includes(item))
          throw Error(scene + " missing storage target " + item);
        for (const amount of [0, 0.5, 1]) {
          room.pose(joint, amount);
          measure(scene, observer, joint + " " + amount, item, ["Station"]);
        }
      }
    }
    releaseObject(room.root);
  }
}
async function tasks() {
  const bundle = decodeTrials(readFileSync("public/kitchen-tasks.zip"));
  for (const [id, t] of Object.entries(bundle.trials)) {
    const cell = await workcell(bundle, t);
    const observer = observe(cell.group, t.item, true);
    for (const [index, frame] of t.frames.entries()) {
      cell.pose(index);
      measure("trial/" + id, observer, frame[0] + " " + frame[1]);
    }
    releaseObject(cell.group);
  }
}
async function fixed() {
  const catalog = JSON.parse(
    gunzipSync(readFileSync("public/catalog/index.gz")),
  );
  for (const item of catalog.items.filter((x) => x.kind === "environment")) {
    const packet = JSON.parse(
      readFileSync(
        "public/catalog/" + catalog.version + "/" + item.name + ".json",
      ),
    );
    const asset = decodeAsset(packet, { ...item, robot: "preset" });
    const { scene } = await new GLTFLoader().parseAsync(
      asset.glb.slice().buffer,
      "",
    );
    const assembly = createAssembly(asset, scene);
    const observer = observe(scene);
    const settings = {
      fractions: {},
      explode: 0,
      mode: "solid",
      selected: "",
      isolate: false,
    };
    for (const roomView of [
      "",
      ...(asset.roomViews ?? []).map((v) => v.title),
    ]) {
      assembly.apply({ ...settings, roomView });
      measure("fixed/" + item.name, observer, roomView || "Start");
    }
    assembly.dispose();
  }
}
const modes = {
  kitchens: () => rooms("kitchens"),
  homes: () => rooms("homes"),
  fixed,
  tasks,
};
const options = process.argv.slice(2);
for (const mode of options.length ? options : Object.keys(modes))
  await modes[mode]();
