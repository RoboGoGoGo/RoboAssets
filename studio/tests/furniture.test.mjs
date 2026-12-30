import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gunzipSync, inflateSync } from "node:zlib";
import { createCatalog } from "../src/catalog.ts";
import {
  furnitureControls,
  interpolate,
  motionLabel,
} from "../src/furniture.ts";

test("every articulated active furniture joint has a visible click target", () => {
  const manifest = JSON.parse(
    gunzipSync(readFileSync("public/catalog/index.gz")),
  );
  const rows = createCatalog(manifest).search(
    { category: "furniture" },
    new Set(),
  ).result;
  let ikea = 0,
    ikeaJoints = 0,
    models = 0,
    count = 0;
  for (const item of rows) {
    if (item.motion !== "articulated") continue;
    models++;
    if (item.product?.name.startsWith("IKEA ")) ikea++;
    const packet = JSON.parse(
      readFileSync(
        "public/catalog/" + manifest.version + "/" + item.name + ".json",
      ),
    );
    const model = JSON.parse(
      inflateSync(Buffer.from(packet.native, "base64").subarray(6)),
    ).asset;
    const controls = furnitureControls(item, { ...packet, model });
    assert.equal(controls.length, model.joints.length, item.name);
    for (const j of controls) {
      count++;
      if (item.product?.name.startsWith("IKEA ")) ikeaJoints++;
      assert(j.travel > 0);
      assert(
        model.parts.some(
          (p) => p.link === j.name && p.visible && j.members.includes(p.name),
        ),
        item.name,
      );
    }
  }
  assert.equal(ikea, 522);
  assert.equal(ikeaJoints, 1858);
  assert.equal(models, 1098);
  assert.equal(count, 4021);
  for (let i = 0; i <= 100; i++) {
    const f = i / 100;
    const v = interpolate(0, 1, f);
    assert(v >= 0 && v <= 1);
    assert(Math.abs(v - interpolate(1, 0, 1 - f)) < 1e-10);
  }
});

test("Rowan lowers each surface from storage and raises it on return", () => {
  for (const name of ["board", "rest"]) {
    assert.equal(motionLabel(name, false), "Lower");
    assert.equal(motionLabel(name, true), "Raise");
  }
});

test("native cold storage and espresso fittings have reversible actions", () => {
  const manifest = JSON.parse(
    gunzipSync(readFileSync("public/catalog/index.gz")),
  );
  const rows = manifest.items.filter(
    (item) =>
      item.family === "refrigerators" ||
      ["refrigerator", "espresso_machine"].includes(item.name),
  );
  assert.equal(rows.length, 12);
  for (const item of rows) {
    const packet = JSON.parse(
      readFileSync(
        "public/catalog/" + manifest.version + "/" + item.name + ".json",
      ),
    );
    const model = JSON.parse(
      inflateSync(Buffer.from(packet.native, "base64").subarray(6)),
    ).asset;
    const buttons = furnitureControls(item, { ...packet, model });
    const keys = buttons.map((j) => j.name);
    assert.deepEqual(
      keys,
      item.name === "espresso_machine"
        ? ["water_tank", "portafilter", "steam_wand"]
        : model.joints.map((j) => j.name),
    );
    for (const key of keys)
      assert.notEqual(motionLabel(key, true), motionLabel(key, false));
  }
});
