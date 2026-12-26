import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { createCatalog, href, readRoute } from "../src/catalog.ts";
import { isArchive, archiveCounts } from "../src/archive.ts";
import { defaultWidth } from "../../browser/designs.ts";
const c = createCatalog(
  JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz"))),
);
const notes = JSON.parse(readFileSync("data/archive-evidence.json"));
const browse = (reuse, collection) =>
  c.search({ reuse, collection }, new Set()).result;
test("archive counts track filters and every distinct design", () => {
  assert.deepEqual(archiveCounts(browse("archive")), {
    archive: 14122,
    review: 1266,
    grid: 9000,
    modular: 2940,
    preview: 68,
    grasp: 848,
  });
  for (const collection of [
    undefined,
    "products",
    "parametric",
    "simulation",
  ]) {
    const all = browse("archive", collection);
    for (const [reuse, n] of Object.entries(archiveCounts(all))) {
      assert(isArchive(readRoute(href({ reuse, collection }).slice(1))));
      assert.equal(browse(reuse, collection).length, n);
    }
  }
  for (const reuse of [undefined, "exclude", "all"])
    assert(!isArchive({ reuse }));
});
test("each individual archive finding resolves to a measured width and a real comparison or recorded issue", () => {
  const key = (id) =>
    c.widths.has(id) ? defaultWidth(c.widths.get(id)).name : id;
  const designs = new Set();
  for (const item of c.models) {
    const reason = item.quality.status;
    if (!["review", "preview", "grasp"].includes(reason)) continue;
    const id = key(item.name);
    designs.add(id);
    const n = notes[id];
    assert(n, id);
    if (n.preset) assert.equal(key(n.preset), id);
    if (n.peer) {
      assert(c.byName.has(n.peer));
      assert.notEqual(key(n.peer), id);
      assert(n.delta >= 0 || n.iou > 0);
    }
    if (reason === "grasp") assert(Math.max(...n.gaps) > 1);
    if (reason === "preview") assert(n.peer && n.iou >= 0.985);
    if (reason === "review") assert(n.peer || n.finding || n.recipeCount > 1);
  }
  assert.deepEqual(new Set(Object.keys(notes)), designs);
});
