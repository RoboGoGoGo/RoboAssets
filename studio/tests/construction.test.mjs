import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { gunzipSync } from "node:zlib";
import { unzipSync } from "fflate";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { createCatalog, itemTitle, readRoute } from "../src/catalog.ts";
import { decodeAsset, dropProxy, pythonCode } from "../src/assets.ts";
import { gripTarget, simulateGrip } from "../src/grip.ts";
import { hz, simulateDrop } from "../src/drop.ts";
import { collect } from "../src/pack.ts";

const catalog = createCatalog(
  JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz"))),
);
const search = (query) => catalog.search(readRoute(query), new Set()).result;
const parts = search("?reuse=construction");
const decode = (item) =>
  decodeAsset(
    JSON.parse(readFileSync("public" + catalog.base + item.name + ".json")),
    item,
  );

test("construction parts are searchable in Extended and absent from Active", () => {
  assert.equal(parts.length, 2400);
  assert.equal(new Set(parts.map((i) => i.family)).size, 64);
  assert.equal(search("").length, 9463);
  assert(!search("").some((i) => i.supplement === "construction"));
  const newest = search("?reuse=extended&sort=latest").slice(0, parts.length);
  assert.deepEqual(new Set(newest), new Set(parts));
  const additions = search("?reuse=extended&q=construction12");
  assert.equal(additions.length, 200);
  assert.deepEqual(new Set(newest.slice(0, 200)), new Set(additions));
  assert(additions.every((item) => item.quality.added_batch === 72));
  assert(additions.some((item) => item.name === "ldraw_31622"));
  const arm = catalog.byName.get("ldraw_6572");
  assert.match(itemTitle(arm), /Suspension Arm/);
  assert(search("?reuse=extended&q=suspension+arm").includes(arm));
  assert.deepEqual(search("?reuse=construction&q=ldraw_6572"), [arm]);
  assert.match(pythonCode(arm), /construction_parts.load\("ldraw_6572"\)/);
});

test("each construction GLB loads in Three.js and has an operable rigid proxy", async () => {
  const loader = new GLTFLoader();
  for (const item of parts) {
    const asset = decode(item);
    const { glb, model } = asset;
    const { scene } = await loader.parseAsync(glb.slice().buffer, "");
    const mesh = scene.getObjectByName("piece");
    assert(mesh.isMesh, item.name);
    assert(mesh.geometry.attributes.position.count >= 36, item.name);
    mesh.geometry.dispose();
    mesh.material.dispose();
    const proxy = dropProxy(item, asset);
    assert(proxy, item.name);
    const drop = await simulateDrop(proxy, {
      height: 0.1,
      tilt: 0,
      friction: 0.6,
    });
    const end = drop.at(-1);
    assert(Math.abs(drop[hz / 10].speed - 0.981) < 0.001, item.name);
    assert(
      end.speed < 0.01 &&
        end.position.y > 0 &&
        end.position.y < drop[0].position.y,
      item.name,
    );
    const target = gripTarget(model, proxy);
    assert(target?.span > 0, item.name);
    const { frames } = simulateGrip(target, {
      opening: target.span + 0.005,
      force: Math.max(10, 20 * target.mass),
      padFriction: 0.8,
      height: 0.08,
    });
    assert.equal(frames[280].state, "holding", item.name);
    assert.equal(frames[281].state, "released", item.name);
    assert.equal(frames.at(-1).height, 0, item.name);
  }
});

test("export a part with creator, license and source", async (t) => {
  const item = catalog.byName.get("ldraw_6572");
  const asset = decode(item);
  t.mock.method(
    globalThis,
    "fetch",
    async (path) => new Response(readFileSync("public" + path)),
  );
  const files = unzipSync(
    await collect(catalog, [item], new AbortController().signal, () => {}),
  );
  const [credit] = JSON.parse(
    new TextDecoder().decode(files["object-sources.json"]),
  );
  assert.equal(credit.source, item.quality.origin.source);
  assert(credit.credit.includes(item.quality.origin.creator));
  assert(credit.license.includes("licenses/by/4.0"));
  assert.deepEqual(files["objects/ldraw_6572.glb"], asset.glb);
  assert.deepEqual(files["objects/ldraw_6572.ggg"], asset.native);
});
