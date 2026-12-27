import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { arrangePlan, decodeKitchen, recipeFor } from "../src/kitchen.ts";
import { buildRoom } from "../src/kitchenView.ts";
import { releaseObject } from "../src/lighting.ts";
import { checkPreview } from "../scripts/release.mjs";

test("Every residential plan opens, replays, operates and resets", async () => {
  const lib = decodeKitchen(readFileSync("public/homes.zip"));
  assert.equal(lib.plans.length, 18);
  // Match the last Python seed across room, inventory and all four surfaces.
  assert.deepEqual(recipeFor(lib, 6911), {
    seed: 6911,
    template: "garage",
    size: "generous",
    stock: "furnished",
    placement: 0,
    household: 11,
    density: "sparse",
    finishes: {
      floor: "natural",
      fronts: "maple",
      uppers: "linen",
      hardware: "nickel",
    },
  });
  const previous = globalThis.self,
    bitmap = globalThis.createImageBitmap;
  globalThis.self = globalThis;
  globalThis.createImageBitmap = async () => ({
    width: 1,
    height: 1,
    close() {},
  });
  try {
    for (const [i, plan] of lib.plans.entries()) {
      const recipe = recipeFor(lib, i);
      assert.equal(recipe.template, plan.template);
      const base = arrangePlan(plan, recipe);
      assert.deepEqual(base.rows, plan.rows);
      const full = arrangePlan(plan, {
        ...recipe,
        density: "cluttered",
        household: 7,
      });
      assert(full.rows.length > base.rows.length);
      assert.deepEqual(full.route, base.route);
      checkPreview(
        readFileSync("public/home-previews/" + i + ".webp"),
        "environment",
        plan.template,
      );
      const cell = await buildRoom(lib, full, recipe.finishes);
      assert(cell.actions.length > 0);
      if (plan.template === "laundry_room")
        assert(cell.actions.includes("washer / dispenser"));
      const state = () => {
        cell.root.updateMatrixWorld();
        const positions = [];
        cell.root.traverse((o) => {
          if (o.isMesh) positions.push(...o.matrixWorld.elements);
        });
        return positions;
      };
      const rest = state();
      for (const key of cell.actions) {
        cell.pose(key, 0.57);
        assert(
          state().some((n, j) => Math.abs(n - rest[j]) > 1e-6),
          key,
        );
        cell.pose(key, 1);
        cell.pose(key, 0);
        assert(
          state().every((n, j) => Math.abs(n - rest[j]) < 1e-6),
          key,
        );
      }
      releaseObject(cell.root);
    }
  } finally {
    globalThis.self = previous;
    globalThis.createImageBitmap = bitmap;
  }
});
