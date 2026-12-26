import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gunzipSync, inflateSync } from "node:zlib";
import { unzipSync } from "fflate";
import { strike } from "../src/strike.ts";
import { createCatalog, variants } from "../src/catalog.ts";
import { decodeAsset } from "../src/assets.ts";

const pack = unzipSync(readFileSync("public/reviews/striking-studies.zip"));
const { models, version } = JSON.parse(Buffer.from(pack["index.json"]));
test("both faces transfer momentum from every saved tool and each run starts at rest", async () => {
  for (const item of models) {
    const source = pack["mallets/" + item.name + ".ggg"];
    const { asset } = JSON.parse(inflateSync(source.subarray(6)));
    for (const face of ["front", "back"]) {
      const frames = await strike(asset, face);
      assert.equal(frames[0].travel, 0);
      assert(Math.abs(frames[8].travel) < 0.01, item.name);
      assert(frames[20].speed > 0.1, item.name);
      assert(frames.at(-1).travel > 1, item.name);
    }
  }
});
test("Active offers one tool and keeps head and size selections independent", () => {
  const c = createCatalog(
    JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz"))),
  );
  const tools = (q) => c.search({ family: "mallets", q }, new Set()).result;
  assert.equal(tools().length, 1);
  assert.equal(tools()[0].name, "rubber_mallet_280mm");
  for (const { name, size } of models) {
    const [item] = tools(name);
    assert.equal(item.name, name);
    assert.deepEqual(item.size, size);
    const [heads, lengths] = variants(item, c.models);
    assert.equal(heads.choices.length, 10);
    assert.equal(lengths.choices.length, 5);
    for (const choice of heads.choices)
      assert.equal(c.byName.get(choice.name).size[0], size[0]);
    for (const choice of lengths.choices)
      assert.equal(c.byName.get(choice.name).line, item.line);
    const path = "public/catalog/" + version + "/" + name;
    const asset = decodeAsset(JSON.parse(readFileSync(path + ".json")), item);
    assert.deepEqual(asset.native, pack["mallets/" + name + ".ggg"]);
    assert.deepEqual(asset.glb, pack["mallets/" + name + ".glb"]);
    assert(
      readFileSync(path + ".webp").equals(pack["previews/" + name + ".webp"]),
    );
  }
});
