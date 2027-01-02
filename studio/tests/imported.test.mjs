import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { test } from "node:test";
import { deflateSync, gunzipSync } from "node:zlib";
import { unzipSync } from "fflate";
import { createCatalog, readRoute, originLabel } from "../src/catalog.ts";
import { assetBase, decodeAsset, pythonCode } from "../src/assets.ts";
import { groupModels } from "../src/modelGroups.ts";
import { modelType } from "../src/objectTypes.ts";
import { typeChoices, typeModels } from "../src/typeChoices.ts";
import { collect } from "../src/pack.ts";

const manifest = JSON.parse(
  gunzipSync(readFileSync("public/catalog/index.gz")),
);
const search = (catalog, query) =>
  catalog.search(readRoute(query), new Set()).result;
const local = "../build/casa/";

test("RoboCasa utensils are searchable and preserve attribution on export", async (t) => {
  const catalog = createCatalog(manifest);
  assert(!catalog.models.some((item) => item.local));
  const items = search(catalog, "?source=robocasa");
  assert.equal(items.length, 12);
  assert.deepEqual(items, search(catalog, "?source=lightwheel"));
  assert.deepEqual(items, search(catalog, "?q=RoboCasa365"));
  assert.deepEqual(items, search(catalog, "?reuse=imported"));
  assert.equal(
    search(catalog, "?source=robocasa&motion=articulated").length,
    0,
  );
  t.mock.method(
    globalThis,
    "fetch",
    async (url) => new Response(readFileSync("public" + url)),
  );
  const files = unzipSync(
    await collect(catalog, items, new AbortController().signal, () => {}),
  );
  const credits = JSON.parse(
    new TextDecoder().decode(files["object-sources.json"]),
  );
  for (const item of items) {
    assert(pythonCode(item).includes(item.name));
    const credit = credits.find((r) => r.id === item.name);
    assert.equal(credit.credit, "Lightwheel AI");
    assert.equal(
      credit.license,
      "https://creativecommons.org/licenses/by/4.0/",
    );
    assert.match(credit.changes, /RoboCasa365 .*WoodenSpoon\d+\/model.xml/);
    for (const ext of ["glb", "ggg"]) {
      const bytes = files["objects/" + item.name + "." + ext];
      assert.equal(
        createHash("sha256").update(bytes).digest("hex"),
        item.digests[ext],
      );
    }
  }
});

test(
  "installed imports filter and animate alongside bundled models",
  { skip: !existsSync(local + "index.json") },
  () => {
    const rows = JSON.parse(readFileSync(local + "index.json"));
    const catalog = createCatalog({
      ...manifest,
      items: [...manifest.items, ...rows],
    });
    const items = search(catalog, "?source=robocasa");
    assert.equal(items.length, 3784);
    assert.equal(groupModels(items, catalog.widths).cards.length, 3755);
    assert(items.every((m) => modelType(m)));
    const choices = typeChoices(items, catalog.widths);
    assert.equal(
      choices.reduce((n, row) => n + row.count, 0),
      3755,
    );
    for (const { key, count } of choices) {
      const matches = search(catalog, "?source=robocasa&object=" + key);
      assert.equal(
        groupModels(matches, catalog.widths).cards.length,
        count,
        key,
      );
    }
    const duplicate = items.find(
      (m) => m.meshVariants && m.meshVariants[0] !== m.name,
    );
    const group = typeModels(catalog, modelType(duplicate), duplicate);
    assert.deepEqual(
      group.filter((m) => duplicate.meshVariants.includes(m.name)),
      [duplicate],
    );
    assert.equal(
      search(catalog, "?source=robocasa&motion=articulated").length,
      500,
    );
    const generated = search(catalog, "?source=luma");
    assert.equal(generated.length, 1589);
    assert.deepEqual(search(catalog, "?q=text-to-3D"), generated);
    assert.equal(search(catalog, "?source=robocasa&q=image-to-3D").length, 0);
    for (const item of items) {
      assert.equal(
        originLabel(item.quality.origin, item.sources).includes("text-to-3D"),
        item.name.startsWith("robocasa_aigen_objs_"),
      );
    }
    assert.equal(
      search(catalog, "?source=objaverse&reuse=imported").length,
      870,
    );
    const name = "robocasa_microwaves_microwave011";
    const item = catalog.byName.get(name);
    assert.equal(assetBase(catalog, item), "/api/imports/");
    const file = local + "models/" + name;
    const asset = decodeAsset(
      {
        name,
        file: deflateSync(readFileSync(file + ".glb")).toString("base64"),
        native: readFileSync(file + ".ggg").toString("base64"),
      },
      item,
    );
    assert.equal(asset.joints.length, 2);
    assert(Math.abs(asset.joints[0].travel - Math.PI / 2) < 1e-6);
    assert(asset.joints.every((j) => j.members.length > 0));
  },
);
