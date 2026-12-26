import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gunzipSync, inflateSync } from "node:zlib";
import { createCatalog } from "../src/catalog.ts";
import { furnitureControls, interpolate } from "../src/furniture.ts";

test("every articulated IKEA furniture joint has a visible click target", () => {
  const manifest = JSON.parse(
    gunzipSync(readFileSync("public/catalog/index.gz")),
  );
  const rows = createCatalog(manifest).search(
    { q: "ikea", category: "furniture" },
    new Set(),
  ).result;
  let models = 0,
    count = 0;
  for (const item of rows) {
    if (item.motion !== "articulated") continue;
    models++;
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
      assert(j.travel > 0);
      assert(
        model.parts.some(
          (p) => p.link === j.name && p.visible && j.members.includes(p.name),
        ),
        item.name,
      );
    }
  }
  assert.equal(models, 522);
  assert.equal(count, 1858);
  for (let i = 0; i <= 100; i++) {
    const f = i / 100;
    const v = interpolate(0, 1, f);
    assert(v >= 0 && v <= 1);
    assert(Math.abs(v - interpolate(1, 0, 1 - f)) < 1e-10);
  }
});
