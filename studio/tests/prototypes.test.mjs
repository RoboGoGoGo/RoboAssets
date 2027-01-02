import { equipmentMeasurement } from "../src/measureEquipment.ts";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { gunzipSync } from "node:zlib";
import { decodeAsset, assetBase } from "../src/assets.ts";
import { createCatalog, href, readRoute } from "../src/catalog.ts";
import { mechanism } from "../src/fixture.ts";
import {
  prototypeFor,
  quince,
  searchEquipment,
  sliceThickness,
} from "../src/prototypes.ts";
import { linkTransforms } from "../src/pose.ts";
import { Vector3 } from "three";

test("Quince has independent bow and fence controls without changing release counts", () => {
  const catalog = createCatalog(
    JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz"))),
  );
  const route = readRoute("?reuse=extended&id=" + quince.name);
  assert.equal(route.reuse, "extended");
  assert.equal(route.equipment, "reviewed");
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
    for (const scale of [0.75, 1, 1.25]) {
      assert.ok(
        Math.abs(
          (face.x - wire.x) * 1000 * scale - sliceThickness(fraction, scale),
        ) < 1e-8,
      );
    }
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

test("the equipment gallery preserves the search when opening an individual fixture", () => {
  const query = {
    reuse: "extended",
    equipment: "reviewed",
    q: "pasta",
    id: "fettuccia_pasta_drying_fan",
  };
  assert.deepEqual(readRoute(href(query).slice(1)), query);
  assert.equal(searchEquipment().length, 21);
  assert.deepEqual(
    searchEquipment("pasta fan").map((item) => item.name),
    [query.id],
  );
  assert.equal(searchEquipment("walnut material impossible").length, 0);
  assert.equal(
    readRoute("?section=sets&equipment=all&reuse=extended").equipment,
    undefined,
  );
});

test("reviewed equipment and previews are disjoint, with stable bookmarks", () => {
  assert.equal(readRoute("?equipment=all").equipment, "reviewed");
  assert.equal(
    readRoute("?reuse=extended&equipment=all").equipment,
    "previews",
  );
  assert.equal(readRoute("?reuse=all&equipment=all").equipment, "combined");
  const active = searchEquipment("", "reviewed");
  const previews = searchEquipment("", "previews");
  assert.equal(active.length, 17);
  assert.equal(previews.length, 4);
  assert.deepEqual(
    new Set([...active, ...previews]),
    new Set(searchEquipment()),
  );
  for (const item of searchEquipment()) {
    assert.ok(item.equipment.finding);
    const id = item.name;
    const route = readRoute("?id=" + id);
    assert.equal(route.reuse, "extended");
    assert.equal(
      route.equipment,
      active.includes(item) ? "reviewed" : "previews",
    );
    const combined = { reuse: "extended", equipment: "combined", id };
    assert.deepEqual(readRoute(href(combined).slice(1)), combined);
  }
});
test("all equipment joints have native handles and complete travel in Studio", () => {
  const specs = searchEquipment();
  let count = 0;
  for (const item of specs) {
    const base = "public/prototypes/" + item.name;
    const asset = decodeAsset(JSON.parse(readFileSync(base + ".json")), item);
    const active = linkTransforms(
      asset,
      Object.fromEntries(asset.joints.map((j) => [j.name, 0.35])),
    );
    assert.ok(
      !readFileSync(base + ".webp").equals(readFileSync(base + "-travel.webp")),
    );
    for (const [i, joint] of asset.model.joints.entries()) {
      count++;
      assert.ok(active.get(joint.name).elements.every(Number.isFinite));
      const site = asset.model.sites[i];
      assert.ok(
        site.actions.length === 2 &&
          asset.joints[i].members.includes(site.part),
        item.name,
      );
      const fixture = mechanism(asset, item.behavior, joint);
      let state = { q: 0, v: 0 };
      for (const sign of [1, -1]) {
        for (let k = 0; k < 1000; k++) {
          state = fixture.step(state.q, state.v, sign * fixture.suggested);
          assert.ok(
            Number.isFinite(state.v) && state.q >= 0 && state.q <= joint.travel,
          );
        }
        assert.equal(
          state.q,
          sign === 1 ? joint.travel : 0,
          item.name + "." + joint.name,
        );
      }
    }
  }
  assert.equal(count, 32);
});

test("equipment readings follow the moving faces, including scaled and asymmetric poses", () => {
  const examples = [
    ["maris_potato_ricer", 120.5, 1.5],
    ["silken_tofu_press", 133, 2],
    ["lento_cake_leveler", 14.5, 94.5],
    ["camellia_tea_sachet_wringer", 39.5, 2.5],
    ["cirque_expanding_trivet", 166, 218],
    ["pippin_bottle_capper", 52, 0],
    ["scripta_cookbook_stand", 280, 52],
  ];
  for (const [id, start, end] of examples) {
    const asset = decodeAsset(
      JSON.parse(readFileSync("public/prototypes/" + id + ".json")),
      prototypeFor(id),
    );
    for (const f of [0, 0.25, 0.5, 1]) {
      const fractions = Object.fromEntries(
        asset.joints.map((j) => [j.name, f]),
      );
      for (const scale of [0.75, 1, 1.25]) {
        const { label, mm } = equipmentMeasurement(asset, fractions, scale);
        assert.ok(
          label && Math.abs(mm - (start + (end - start) * f) * scale) < 1e-7,
          id,
        );
      }
    }
    if (id === "cirque_expanding_trivet") {
      assert.equal(
        equipmentMeasurement(asset, { left: 1 }).mm.toFixed(1),
        "192.0",
      );
    }
  }
});
