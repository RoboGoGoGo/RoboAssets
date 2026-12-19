import { test } from "node:test";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import assert from "node:assert/strict";
import { decodeAsset, dropProxy } from "../src/assets.ts";
import { simulateDrop, hz } from "../src/drop.ts";

const catalog = JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz")));
function proxy(name) {
  const item = catalog.items.find((i) => i.name === name);
  const packet = JSON.parse(
    readFileSync(`public/catalog/${catalog.version}/${name}.json`),
  );
  return dropProxy(item, decodeAsset(packet, item));
}

const upright = { height: 0.1, tilt: 0, friction: 0.6 };

test("only independent free bodies enter the drop test", () => {
  for (const name of [
    "refrigerator",
    "family_sedan",
    "humanoid_robot",
    "espresso_bar",
  ])
    assert.equal(proxy(name), undefined);
});

test("free fall and rest heights respect each native primitive in metres", async () => {
  for (const [name, kind] of [
    ["corn_flakes", 3],
    ["nalgene_2104_0016", 2],
    ["golf_ball", 1],
  ]) {
    const part = proxy(name);
    assert.equal(part.size.length, kind);
    const reach = kind === 1 ? part.size[0] : part.size.at(-1) / 2;
    const frames = await simulateDrop(part, upright);
    assert.ok(Math.abs(frames[0].position.y - reach - upright.height) < 1e-6);
    const falling = frames[hz / 10];
    assert.ok(Math.abs(falling.speed - 0.981) < 0.001);
    assert.ok(
      Math.abs(falling.position.y - reach - upright.height + 0.04905) < 0.001,
    );
    const end = frames.at(-1);
    assert.ok(Math.abs(end.position.y - reach) < 0.001, name);
    assert.ok(end.speed < 0.01);
  }
});

test("a tilted bottle tips and friction changes its lateral travel", async () => {
  const part = proxy("nalgene_2104_0016");
  const input = structuredClone(part);
  const settings = { ...upright, tilt: 25 };
  const frames = await simulateDrop(part, settings);
  const slick = await simulateDrop(part, { ...settings, friction: 0 });
  assert.ok(Math.abs(frames.at(-1).position.y - part.size[0]) < 0.001);
  assert.ok(Math.abs(frames.at(-1).position.x) > 0.05);
  assert.ok(Math.abs(slick.at(-1).position.x) < 0.001);
  assert.deepEqual(await simulateDrop(part, settings), frames);
  assert.deepEqual(part, input);
});
