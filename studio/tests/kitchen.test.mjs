import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { Box3, Vector3 } from "three";
import { decodeKitchen, recipeFor, readKitchen } from "../src/kitchen.ts";
import { buildRoom } from "../src/kitchenView.ts";
import { releaseObject, stageObject } from "../src/lighting.ts";

const lib = decodeKitchen(readFileSync("public/kitchens.zip"));
test("kitchen seeds reproduce the Python recipe and surface overrides", () => {
  assert.equal(lib.plans.length, 24);
  assert.equal(lib.count, 276480);
  const recipe = recipeFor(lib, 18279);
  assert.deepEqual(recipe, {
    seed: 18279,
    template: "peninsula",
    size: "standard",
    finishes: {
      fronts: "clay",
      uppers: "linen",
      counter: "granite",
      floor: "slate",
      tile: "sea_glass",
      hardware: "nickel",
      appliances: "graphite",
    },
  });
  assert.deepEqual(
    readKitchen(
      lib,
      new URLSearchParams("seed=18279&fronts=navy&hardware=invalid"),
    ),
    { ...recipe, finishes: { ...recipe.finishes, fronts: "navy" } },
  );
  assert.throws(() => recipeFor(lib, lib.count), RangeError);
});

test("all kitchen models load, take finishes, open and reset in Three.js", async () => {
  const self = globalThis.self,
    bitmap = globalThis.createImageBitmap;
  // Node has no image decoder. Only the mesh and transform path runs here.
  globalThis.self = globalThis;
  globalThis.createImageBitmap = async () => ({
    width: 1,
    height: 1,
    close() {},
  });
  try {
    for (const [i, p] of lib.plans.entries()) {
      const recipe = recipeFor(lib, i);
      const room = await buildRoom(lib, p, recipe.finishes);
      assert.equal(room.root.children.length, p.rows.length);
      const bounds = new Box3().setFromObject(room.root, true);
      assert(bounds.max.y > 2.4);
      for (const row of p.rows) {
        const model = lib.models[row.model];
        for (const [part, role] of Object.entries(model.slots)) {
          const mesh = room.root.getObjectByName(row.name + "." + part);
          assert(mesh?.isMesh, part);
          assert.equal(
            mesh.material.roughness,
            lib.finishes[role][recipe.finishes[role]].roughness,
          );
        }
      }
      const { group } = stageObject(room.root, room.patterns);
      const pull = room.root.getObjectByName("cabinet.door_pull");
      const rest = pull.getWorldPosition(new Vector3());
      room.pose("cabinet / door", 1);
      assert(pull.getWorldPosition(new Vector3()).distanceTo(rest) > 0.1);
      room.pose("cabinet / door", 0);
      assert(pull.getWorldPosition(new Vector3()).distanceTo(rest) < 1e-7);
      releaseObject(group);
    }
  } finally {
    globalThis.self = self;
    globalThis.createImageBitmap = bitmap;
  }
});
