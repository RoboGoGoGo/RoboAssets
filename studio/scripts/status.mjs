import { strict as assert } from "node:assert";
import { readFileSync } from "node:fs";

export function applyStatus(items) {
  const statuses = JSON.parse(
    readFileSync("../src/roboassets/data/catalog_status.json", "utf8"),
  );
  const reviews = JSON.parse(
    readFileSync("../src/roboassets/data/active_reviews.json", "utf8"),
  );
  const measurements = JSON.parse(
    readFileSync("../src/roboassets/data/model_fit.json", "utf8"),
  );
  assert.deepEqual(
    Object.keys(measurements).sort(),
    Object.keys(items).sort(),
    "Run python examples/index_model_fit.py to measure the published presets",
  );
  for (const [id, reason] of Object.entries(reviews)) {
    assert.equal(statuses[id], "active", id);
    assert(
      ["grid", "review", "photo", "preview", "grasp"].includes(reason),
      id,
    );
  }
  assert.deepEqual(
    Object.keys(statuses).sort(),
    Object.keys(items).sort(),
    "Screen all published presets before rebuilding Studio",
  );
  for (const [id, status] of Object.entries(statuses)) {
    assert(
      [
        "active",
        "grid",
        "furnished",
        "modular",
        "review",
        "photo",
        "preview",
        "grasp",
      ].includes(status),
      id,
    );
    const [x, y, z, mass, grip] = measurements[id];
    items[id].fit = { side: Math.max(x, y, z), mass, grip };
    items[id].status = status;
    if (reviews[id]) items[id].review = reviews[id];
    else delete items[id].review;
    delete items[id].reuse;
  }
}
