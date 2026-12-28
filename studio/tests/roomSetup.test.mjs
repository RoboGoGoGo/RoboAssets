import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { decodeAsset } from "../src/assets.ts";
import { roomParts, omitted } from "../src/roomSetup.ts";
import { observe } from "../src/observation.ts";
import { releaseObject } from "../src/lighting.ts";
import {
  arrangePlan,
  decodeKitchen,
  recipeFor,
  readKitchen,
} from "../src/kitchen.ts";
import { checkPreview } from "../scripts/release.mjs";

test("All fixed layouts exclude optional robots, payloads and robot actions in downloads and scenes", async () => {
  const catalog = JSON.parse(
    gunzipSync(readFileSync("public/catalog/index.gz")),
  );
  const rooms = catalog.items.filter((i) => i.kind === "environment");
  assert.equal(rooms.length, 44);
  const saved = globalThis.self,
    bitmap = globalThis.createImageBitmap;
  globalThis.self = globalThis;
  globalThis.createImageBitmap = async () => ({
    width: 1,
    height: 1,
    close() {},
  });
  try {
    for (const item of rooms) {
      const name = item.name;
      const packet = JSON.parse(
        readFileSync(
          "public/catalog/" + catalog.version + "/" + name + ".json",
        ),
      );
      checkPreview(
        readFileSync("public/room-previews/" + name + ".webp"),
        "environment",
        name,
      );
      const demo = decodeAsset(packet, { ...item, robot: "preset" });
      assert(demo.roomViews.length);
      if (item.robots.length > 1) {
        for (const robot of item.robots) {
          const active = { ...item, robot };
          const solo = decodeAsset(packet, active);
          assert.deepEqual(
            solo.instances.map((i) => i.asset),
            roomParts(active),
          );
          const ids = new Set(solo.instances.map((i) => i.name));
          assert(ids.has(robot));
          assert.equal(
            ids.has("large_parcel"),
            robot === "parcel_delivery_robot",
          );
          assert.equal(
            ids.has("parcel_robot_lid"),
            robot === "parcel_delivery_robot",
          );
          assert(!solo.roomViews.some((view) => view.title === "Dock both"));
        }
      }
      const asset = decodeAsset(packet, item);
      const skip = omitted(item);
      assert.equal(
        asset.instances.length,
        demo.instances.length - skip.size,
        name,
      );
      assert.deepEqual(
        asset.instances.map((i) => i.asset),
        roomParts(item),
        name,
      );
      assert.deepEqual(
        JSON.parse(new TextDecoder().decode(asset.native)).instances,
        asset.instances,
      );
      assert(asset.glb.byteLength < demo.glb.byteLength);
      const { scene } = await new GLTFLoader().parseAsync(
        asset.glb.slice().buffer,
        "",
      );
      for (const id of skip) assert(!scene.getObjectByName(id), id);
      for (const row of asset.instances)
        assert(scene.getObjectByName(row.name), row.name);
      assert.equal(Object.keys(observe(scene).snapshot("").lenses).length, 4);
      assert.deepEqual(
        asset.roomViews.map((v) => v.title),
        item.robots.includes("mobile_panda")
          ? ["Open refrigerator", "Open freezer", "Open cabinets"]
          : [],
      );
      releaseObject(scene);
    }
  } finally {
    globalThis.self = saved;
    globalThis.createImageBitmap = bitmap;
  }
});
test("Room recipes start without robots and add one optional body at a time", () => {
  for (const libName of ["kitchens", "homes"]) {
    const lib = decodeKitchen(readFileSync("public/" + libName + ".zip"));
    for (const plan of lib.plans) {
      const recipe = recipeFor(lib, plan.seed);
      const base = arrangePlan(plan, recipe);
      assert.deepEqual(base.rows, plan.rows);
      assert.equal(Object.keys(plan.robots).length, 3);
      for (const [name, row] of Object.entries(plan.robots)) {
        assert(!base.rows.some((p) => p.name === name));
        const params = new URLSearchParams({
          seed: String(recipe.seed),
          robot: name,
        });
        const active = readKitchen(lib, params);
        assert.equal(active.robot, name);
        const scene = arrangePlan(plan, active);
        assert.deepEqual(scene.rows, [...base.rows, row]);
      }
      assert.throws(
        () => arrangePlan(plan, { ...recipe, robot: "missing" }),
        RangeError,
      );
    }
  }
});
