import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { Box3, Vector3 } from "three";
import { decodeKitchen, recipeFor, readKitchen } from "../src/kitchen.ts";
import { gunzipSync } from "node:zlib";
import { createCatalog, pageSize } from "../src/catalog.ts";
import { designerLink, environmentCards } from "../src/kitchenGallery.ts";
import { checkPreview } from "../scripts/release.mjs";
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

test("Environments page 2 opens every pictured plan in Kitchen designer", () => {
  const catalog = createCatalog(
    JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz"))),
  );
  const route = { section: "environments", page: 2 };
  const { result } = catalog.search(route, new Set());
  const cards = environmentCards(result, route);
  assert.deepEqual(
    cards.filter((c) => c.kind === "environment"),
    result,
  );
  assert.equal(cards.length, result.length + lib.plans.length);
  const second = cards.slice(pageSize, 2 * pageSize);
  const images = new Set();
  for (const [i, card] of second.entries()) {
    assert.equal(card.kind, "kitchen");
    assert.equal(card.seed, i);
    const link = new URL(designerLink(route, card.seed), "http://localhost");
    assert.equal(link.pathname, "/kitchens/");
    assert.equal(link.searchParams.get("page"), "2");
    const recipe = readKitchen(lib, link.searchParams);
    assert.equal(recipe.size, card.size);
    assert.equal(recipe.seed, i);
    assert(card.search.includes(recipe.template.replaceAll("_", " ")));
    const image = readFileSync("public/kitchen-previews/" + i + ".webp");
    checkPreview(image, "environment", card.title);
    images.add(image.toString("base64"));
  }
  assert.equal(images.size, lib.plans.length);
  const search = (q) =>
    environmentCards(catalog.search({ ...route, q }, new Set()).result, {
      ...route,
      q,
    });
  assert.deepEqual(search("kitchen plans"), second);
  assert.deepEqual(search("compact galley"), [second[1]]);
  assert.equal(search("kitchen plans french door").length, 8);
  assert.equal(search("kitchen plans island").length, 9);
  assert.equal(search("kitchen plans missing-xyz").length, 0);
  for (const sort of ["small", "large"]) {
    const widths = environmentCards(result, { ...route, sort }).map((card) =>
      card.kind === "kitchen" ? card.width : card.size[0],
    );
    assert.deepEqual(
      widths,
      widths.toSorted((a, b) => (sort === "small" ? a - b : b - a)),
    );
  }
});
