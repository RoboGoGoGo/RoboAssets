import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { gunzipSync } from "node:zlib";
import {
  createCatalog,
  href,
  modelSources,
  readRoute,
} from "../src/catalog.ts";

const catalog = createCatalog(
  JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz"))),
);
const search = (route) =>
  catalog.search(readRoute(href(route).slice(1)), new Set()).result;

test("model source covers the catalog independently of product names", () => {
  for (const item of catalog.models)
    assert(modelSources(item).length, item.name);
  assert.equal(search({ source: "ldraw" }).length, 2400);
  assert.equal(search({ source: "google" }).length, 850);
  assert.equal(search({ source: "polyhaven" }).length, 150);
  assert.equal(search({ source: "objaverse", reuse: "props" }).length, 2025);
  assert.equal(search({ source: "robogogogo" })[0].name, "rg_mobile_duo");
  assert.equal(search({ source: "roboassets", origin: "adapted" }).length, 0);
  assert.deepEqual(readRoute("?source=constructor"), {});
  assert(
    search({ source: "objaverse", category: "kitchen", motion: "free" }).every(
      (m) => m.motion === "free",
    ),
  );
});
