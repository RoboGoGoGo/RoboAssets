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
const props = search("?reuse=props");
const decode = (item) =>
  decodeAsset(
    JSON.parse(readFileSync("public" + catalog.base + item.name + ".json")),
    item,
  );

test("the new prop packs appear in Extended and Latest with direct ID search", () => {
  assert.equal(props.length, 2025);
  assert.equal(new Set(props.map((i) => i.family)).size, 26);
  assert.equal(new Set(props.map((i) => i.pack)).size, 45);
  assert.equal(new Set(props.map(itemTitle)).size, 2025);
  assert(!search("").some((i) => i.supplement === "props"));
  assert.deepEqual(
    new Set(search("?reuse=extended&sort=latest").slice(12, 2037)),
    new Set(props),
  );
  const item = props[0];
  assert.deepEqual(search("?reuse=props&q=" + item.name), [item]);
  assert.match(pythonCode(item), /props.load/);
});

test("all prop meshes load with matching rigid proxies and support lift, release and drop", async (t) => {
  // Node has no image decoder. The converter decodes the actual textures using Pillow.
  const original = globalThis.createImageBitmap;
  const self = globalThis.self;
  globalThis.self = globalThis;
  globalThis.createImageBitmap = async (blob) => {
    assert(blob.size > 0);
    return { close() {} };
  };
  t.after(() => {
    globalThis.createImageBitmap = original;
    globalThis.self = self;
  });
  const loader = new GLTFLoader();
  for (const item of props) {
    const asset = decode(item);
    const { scene, parser } = await loader.parseAsync(
      asset.glb.slice().buffer,
      "",
    );
    const credit = parser.json.asset.extras;
    assert(scene.getObjectByName(asset.model.parts[0].name), item.name);
    assert.equal(credit.source, item.quality.origin.source);
    assert.equal(credit.creator, item.quality.origin.creator);
    let faces = 0;
    scene.traverse((m) => {
      if (!m.isMesh) return;
      faces += (m.geometry.index ?? m.geometry.attributes.position).count / 3;
      m.geometry.dispose();
      m.material.map?.dispose();
      m.material.dispose();
    });
    assert(faces >= 52, item.name);
    const proxy = dropProxy(item, asset);
    assert(proxy, item.name);
    const drop = await simulateDrop(proxy, {
      height: 0.1,
      tilt: 0,
      friction: 0.6,
    });
    assert(Math.abs(drop[hz / 10].speed - 0.981) < 0.003, item.name);
    assert(drop.at(-1).speed < 0.01 && drop.at(-1).position.y > 0, item.name);
    const target = gripTarget(asset.model, proxy);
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
test("export a prop with creator, license and source", async (t) => {
  const item = props[0];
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
  assert(credit.license === item.quality.origin.license);
  assert.deepEqual(files["objects/" + item.name + ".glb"], asset.glb);
  assert.deepEqual(files["objects/" + item.name + ".ggg"], asset.native);
});
