import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { decodeTrials, workcell, releaseCell } from "../src/kitchenTasks.ts";

test("All measured transports load, open, lift, release and reset", async () => {
  const previous = globalThis.self,
    bitmap = globalThis.createImageBitmap;
  globalThis.self = globalThis;
  globalThis.createImageBitmap = async () => ({
    width: 1,
    height: 1,
    close() {},
  });
  try {
    const bundle = decodeTrials(readFileSync("public/kitchen-tasks.zip"));
    assert.equal(Object.keys(bundle.trials).length, 9);
    for (const t of Object.values(bundle.trials)) {
      const cell = await workcell(bundle, t);
      const start = cell.article.position.clone();
      assert(t.success);
      assert(t.frames.some((f) => f[16] && f[5] > start.y + 0.05));
      for (const [i, f] of t.frames.entries()) {
        cell.pose(i);
        assert.deepEqual(cell.article.position.toArray(), [f[3], f[5], -f[4]]);
      }
      assert(!t.frames.at(-1)[16]);
      assert(cell.article.position.distanceTo(start) > 0.4);
      if (t.door_angle_at_rest != null) {
        assert(t.door_angle_at_rest < 0.01);
        assert(cell.moving.position.length() < 0.01);
        cell.pose(t.frames.findIndex((f) => f[0] === "Release"));
        assert(cell.moving.position.length() > 0.2);
      } else if (t.axis) assert(cell.moving.position.length() > 0.2);
      cell.pose(0);
      assert(cell.article.position.equals(start));
      assert(cell.moving.position.length() < 1e-5);
      releaseCell(cell);
    }
  } finally {
    globalThis.self = previous;
    globalThis.createImageBitmap = bitmap;
  }
});
