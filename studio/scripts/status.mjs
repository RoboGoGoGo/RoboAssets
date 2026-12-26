import { strict as assert } from "node:assert";
import { readFileSync } from "node:fs";

export function applyStatus(items) {
  const statuses = JSON.parse(
    readFileSync("../src/roboassets/data/catalog_status.json", "utf8"),
  );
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
        "modular",
        "review",
        "photo",
        "preview",
        "grasp",
      ].includes(status),
      id,
    );
    items[id].status = status;
    delete items[id].reuse;
  }
}
