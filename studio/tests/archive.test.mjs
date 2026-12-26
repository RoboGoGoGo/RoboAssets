import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { createCatalog, href, readRoute } from "../src/catalog.ts";
import {
  isArchive,
  archiveCounts,
  groupArchive,
  archiveVariants,
} from "../src/archive.ts";
import { defaultWidth } from "../../browser/designs.ts";
const c = createCatalog(
  JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz"))),
);
const notes = JSON.parse(readFileSync("data/archive-evidence.json"));
const browse = (reuse, collection) =>
  c.search({ reuse, collection }, new Set()).result;
test("archive counts track filters and every distinct design", () => {
  assert.deepEqual(archiveCounts(browse("archive")), {
    archive: 13161,
    review: 1252,
    grid: 7700,
    furnished: 401,
    modular: 2940,
    preview: 68,
    grasp: 800,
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

test("Furniture keeps every unoccupied design and archives bundled props", () => {
  const list = (reuse) =>
    c.search({ category: "furniture", reuse }, new Set()).result;
  const archived = list("archive");
  assert.equal(archived.length, 401);
  assert.deepEqual(archived, list("furnished"));
  assert.equal(list().length, 2193);
  const props = new Set([
    "floral_counters",
    "screen_consoles",
    "sewing_desks",
    "production_desks",
  ]);
  for (const item of list("all")) {
    const bundled = props.has(item.family) || item.name === "tv_stand";
    assert.equal(
      item.quality.status,
      bundled ? "furnished" : "active",
      item.name,
    );
  }
  assert.equal(
    c.search({ q: "bouquet_supply_floral_counter" }, new Set()).result.length,
    0,
  );
  assert.equal(
    c.search({ q: "tulip_tray_table" }, new Set()).result[0].name,
    "tulip_tray_table",
  );
});

test("geometry checks use exact archived presets and studies stay out of the catalog", () => {
  const checks = JSON.parse(readFileSync("data/geometry-checks.json"));
  const measured = c.models.filter(
    (m) => m.quality.status === "review" && m.motion === "free",
  );
  assert.deepEqual(
    new Set(Object.keys(checks)),
    new Set(measured.map((m) => m.name)),
  );
  const results = Object.values(checks);
  assert.equal(results.filter((x) => x.missing).length, 287);
  assert.equal(
    results.filter((x) => x.gaps && Math.max(...x.gaps) > 1).length,
    145,
  );
  assert.equal(results.filter((x) => x.collapsed).length, 5);
  for (const model of measured) {
    if (model.family === "mallets")
      assert(!c.byName.has("study_" + model.name));
  }
});

test("one archive card per construction after filtering, with all variants reachable", () => {
  const raw = browse("review");
  const { cards, counts } = groupArchive(raw, c.widths);
  assert.equal(raw.length, 1252);
  assert.equal(cards.length, 207);
  assert.equal(counts.size, 134);
  const keys = cards.flatMap((m) => archiveVariants(m, c.widths) ?? [m.name]);
  assert.equal(keys.length, raw.length);
  assert.deepEqual(new Set(keys), new Set(raw.map((m) => m.name)));
  const search = (options) =>
    groupArchive(
      c.search({ reuse: "review", ...options }, new Set()).result,
      c.widths,
    );
  const tools = search({ family: "mallets", sort: "large" });
  assert.equal(tools.cards.length, 1);
  assert.equal(tools.cards[0].size[0], 360);
  assert.equal(tools.counts.get(tools.cards[0].name), 10);
  assert.equal(
    archiveVariants(c.byName.get("panel_hammer_240mm"), c.widths).length,
    10,
  );
  const exact = "pbr_dash_pizza_griddle";
  assert.deepEqual(
    search({ q: exact }).cards.map((m) => m.name),
    [exact],
  );
  const selected = new Set(["panel_hammer_240mm", "brass_hammer_280mm"]);
  assert.deepEqual(
    new Set(c.search({ section: "saved" }, selected).result.map((m) => m.name)),
    selected,
  );
  assert.equal(
    archiveVariants(
      c.byName.get("scan_seagate_1tb_wireless_plus_mobile_device_storage"),
      c.widths,
    ),
    undefined,
  );
});
