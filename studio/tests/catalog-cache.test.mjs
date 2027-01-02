import assert from "node:assert/strict";
import { workbenchPacks } from "../scripts/release.mjs";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import {
  catalogState,
  isPrepared,
  statusRefresh,
  workbenchRefresh,
} from "../scripts/catalog-cache.mjs";

test("a warm launch requires matching inputs and a complete catalog", (t) => {
  const root = mkdtempSync(join(tmpdir(), "roboassets-cache-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const folder = join(root, "models");
  mkdirSync(folder);
  const stamp = join(root, "state.json");
  const state = catalogState("0.21.0");
  const ready = () => isPrepared(stamp, state, folder);
  assert(!ready());
  writeFileSync(stamp, "{");
  assert(!ready());
  writeFileSync(
    stamp,
    JSON.stringify({ state, files: ["chair.json", "chair.webp"] }),
  );
  for (const name of [
    "LICENSE.txt",
    "LICENSE-CONTENT.txt",
    "notices.txt",
    "models/ask.json",
    "models/ask.webp",
    "models/chair.json",
  ])
    writeFileSync(join(root, name), "sample");
  assert(!ready());
  writeFileSync(join(root, "index.gz"), "sample");
  assert(!ready());
  writeFileSync(join(folder, "chair.webp"), "sample");
  assert(ready());
  const stale = join(folder, "quality-0.21.0.zip");
  writeFileSync(stale, "old archive");
  assert(!ready());
  rmSync(stale);
  function change(path, refresh = statusRefresh) {
    const updated = JSON.parse(state).map(([name, size, mtime]) => [
      name,
      size,
      name === path ? mtime + 1 : mtime,
    ]);
    return refresh(stamp, JSON.stringify(updated), folder);
  }
  assert.equal(statusRefresh(stamp, state, folder), false);
  assert(change("../src/roboassets/data/catalog_status.json"));
  assert(change("../src/roboassets/data/active_reviews.json"));
  assert(change("../src/roboassets/data/model_fit.json"));
  assert(change("../src/roboassets/data/model_fit.json", workbenchRefresh));
  assert(!change("../docs/objects01-0.21.0.zip"));
  assert(!change("scripts/prepare.mjs"));
  assert(!change("public/kitchens.zip"));
  assert(!change("public/kitchens.zip", workbenchRefresh));
  assert(change("../docs/workbench-0.21.0.zip", workbenchRefresh));
  assert(change("../docs/quality-0.21.0.zip", workbenchRefresh));
  assert(change("../docs/props45-0.21.0.zip", workbenchRefresh));
  assert(change("../src/roboassets/data/props.json", workbenchRefresh));
  assert(change("../docs/construction12-0.21.0.zip", workbenchRefresh));
  assert(change("../src/roboassets/data/construction.json", workbenchRefresh));
  assert(!change("../docs/construction12-0.21.0.zip", statusRefresh));
  assert(!change("../docs/refrigerators-0.21.0.zip", workbenchRefresh));
  assert(!change("scripts/prepare.mjs", workbenchRefresh));
  writeFileSync(
    stamp,
    JSON.stringify({ state, files: ["ask.json", "missing.webp"] }),
  );
  assert(!change("../src/roboassets/data/catalog_status.json"));
  assert(!isPrepared(stamp, catalogState("0.22.0"), folder));
});

test("Workbench originals use consecutive volumes for this version only", () => {
  const packs = [
    "workbench03-1.zip",
    "workbench-1.zip",
    "workbench02-1.zip",
    "workbench04-2.zip",
  ];
  assert.deepEqual(workbenchPacks("1", packs), [
    "workbench",
    "workbench02",
    "workbench03",
  ]);
  assert.throws(() => workbenchPacks("2", packs), /Nonconsecutive/);
});
