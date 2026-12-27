import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { gunzipSync } from "node:zlib";
import { decodeAsset, assetBase } from "../src/assets.ts";
import { createCatalog, readRoute } from "../src/catalog.ts";
import { mechanism } from "../src/fixture.ts";
import { prototypeFor, quince, sliceThickness } from "../src/prototypes.ts";
import { linkTransforms } from "../src/pose.ts";
import { Vector3 } from "three";

test("Quince has independent bow and fence controls without changing release counts", () => {
  const catalog = createCatalog(
    JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz"))),
  );
  const route = readRoute("?reuse=extended&id=" + quince.name);
  assert.equal(prototypeFor(route.id), quince);
  assert.equal(prototypeFor("missing"), undefined);
  assert.equal(catalog.byName.has(quince.name), false);
  const base = "public" + assetBase(catalog, quince) + quince.name;
  const asset = decodeAsset(JSON.parse(readFileSync(base + ".json")), quince);
  assert.equal(readFileSync(base + ".webp").toString("ascii", 8, 12), "WEBP");
  for (const fraction of [0, 0.25, 0.5, 0.75, 1]) {
    const transforms = linkTransforms(asset, { bow: 1, fence: fraction });
    const face = new Vector3(0.024, 0.025, 0).applyMatrix4(
      transforms.get("fence"),
    );
    const wire = new Vector3(0.02, 0.022, 0.091).applyMatrix4(
      transforms.get("bow"),
    );
    assert.ok(wire.y > 0.2);
    assert.ok(
      Math.abs((face.x - wire.x) * 1000 - sliceThickness(fraction)) < 1e-8,
    );
  }
  for (const joint of asset.model.joints) {
    const m = mechanism(asset, quince.behavior, joint);
    let state = { q: 0, v: 0 };
    for (const sign of [1, -1]) {
      for (let i = 0; i < 1000; i++)
        state = m.step(state.q, state.v, sign * m.suggested);
      assert.equal(state.q, sign === 1 ? joint.travel : 0);
    }
  }
});
