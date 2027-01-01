import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { decodeAsset } from "../src/assets.ts";
import { decodeWater, waterDemo } from "../src/water.ts";
import { waterSurface } from "../src/waterSurface.ts";
import index from "../data/water.json" with { type: "json" };

const catalog = JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz")));
function model(name) {
  const packet = JSON.parse(
    readFileSync(`public/catalog/${catalog.version}/${name}.json`),
  );
  return decodeAsset(
    packet,
    catalog.items.find((i) => i.name === name),
  ).glb;
}

test("water playback is bound to the exact recording and stock mesh", async () => {
  assert.equal(waterDemo("tomato"), undefined);
  assert.equal(waterDemo("__proto__"), undefined);
  const name = "picardie_3";
  const raw = readFileSync("public/water/" + name + ".zip");
  await assert.rejects(
    decodeWater(name, model("picardie_gray"), raw),
    /model has changed/,
  );
  const bad = Buffer.from(raw);
  bad[31] ^= 1;
  await assert.rejects(decodeWater(name, model(name), bad), /does not match/);
});

function volume(g) {
  const p = g.attributes.position.array,
    f = g.index.array;
  let value = 0;
  for (let i = 0; i < g.drawRange.count; i += 3) {
    const a = f[i] * 3,
      b = f[i + 1] * 3,
      c = f[i + 2] * 3;
    value +=
      p[a] * (p[b + 1] * p[c + 2] - p[b + 2] * p[c + 1]) +
      p[a + 1] * (p[b + 2] * p[c] - p[b] * p[c + 2]) +
      p[a + 2] * (p[b] * p[c + 1] - p[b + 1] * p[c]);
  }
  return value / 6;
}

for (const name of Object.keys(index)) {
  test("water volume and vessel clearance through " + name, async () => {
    const data = await decodeWater(
      name,
      model(name),
      readFileSync("public/water/" + name + ".zip"),
    );
    const { geometry, update } = waterSurface(data);
    const p = geometry.attributes.position.array;
    const amount = data.particles * 125;
    let gap = Infinity;
    for (let i = 0; i < data.frames; i++) {
      const vertices = update(i);
      assert.equal(
        data.volume[i].reduce((a, b) => a + b, 0),
        amount,
      );
      assert.ok(
        Math.abs((volume(geometry) * 1e9) / amount - 1) < 0.025,
        "displayed volume, frame " + i,
      );
      // No wet vertex may pierce a glass wall during settling, lifting or transfer.
      if (data.held !== "glass" || i * data.step > 1.64) continue;
      const pose = data.poses[i][0],
        wall = data.profiles[0];
      for (let j = 3; j <= vertices * 3; j += 3) {
        const z = p[j + 2] - pose[11];
        const r = Math.hypot(p[j] - pose[3], p[j + 1] - pose[7]);
        gap = Math.min(gap, z - wall[0][0], wall.at(-1)[0] - z);
        for (let k = 1; k < wall.length; k++) {
          const [a, r0] = wall[k - 1],
            [b, r1] = wall[k];
          if (z > b) continue;
          gap = Math.min(gap, r0 + ((z - a) * (r1 - r0)) / (b - a) - r);
          break;
        }
      }
    }
    assert.ok(gap > 0.00026, "glass interior");
    if (data.held === "whisk") {
      assert.equal(data.changedSides.length, data.frames);
      assert.equal(data.changedSides[0], 0);
      const batter = name === "pbr_vardagen_dough_whisk";
      assert.equal(data.fluid === "batter", batter);
      assert.ok(data.changedSides.at(-1) > (batter ? 10 : 25));
      assert.ok(
        data.volume.every((v) => v[data.columns.indexOf("bowl")] === amount),
      );
      const checkTint = (frame) => {
        const vertices = update(frame);
        const rgb = geometry.attributes.color.array.slice(
          3,
          3 * (vertices + 1),
        );
        assert.ok(rgb.every((v) => v >= 0 && v <= 1));
        return rgb;
      };
      const start = checkTint(0);
      const middle = checkTint(65);
      assert.notDeepEqual(start, middle);
      assert.deepEqual(checkTint(0), start);
    } else {
      assert.equal(geometry.attributes.color, undefined);
      assert.ok(data.volume.at(-1)[data.columns.indexOf("receiver")] > 0);
    }
    // Seeking backwards and replaying must not retain vertices from the stream.
    update(0);
    const start = volume(geometry);
    update(data.frames - 1);
    update(0);
    assert.equal(volume(geometry), start);
    geometry.dispose();
  });
}

test("the entire lift, pour and whisk stay inside phone and desktop frames", async () => {
  const T = await import("three");
  const { GLTFLoader } = await import("three/addons/loaders/GLTFLoader.js");
  const { frameWater } = await import("../src/waterView.ts");
  const { self, createImageBitmap } = globalThis;
  globalThis.self = globalThis;
  globalThis.createImageBitmap = async () => ({
    width: 1,
    height: 1,
    close() {},
  });
  try {
    const gltf = new GLTFLoader();
    for (const name of Object.keys(index)) {
      const data = await decodeWater(
        name,
        model(name),
        readFileSync("public/water/" + name + ".zip"),
      );
      const scale = 4.5;
      const world = new T.Matrix4()
        .makeRotationX(-Math.PI / 2)
        .scale(new T.Vector3().setScalar(scale));
      for (const [i, bytes] of data.models.entries()) {
        const { scene } = await gltf.parseAsync(
          new Uint8Array(bytes).buffer,
          "",
        );
        scene.rotation.x = Math.PI / 2;
        scene.updateMatrixWorld(true);
        const points = [],
          point = new T.Vector3();
        scene.traverse((o) => {
          if (!o.isMesh) return;
          const p = o.geometry.attributes.position;
          for (let k = 0; k < p.count; k++) {
            points.push(
              point
                .fromBufferAttribute(p, k)
                .applyMatrix4(o.matrixWorld)
                .clone(),
            );
          }
        });
        assert.ok(points.length);
        for (const aspect of [0.54, 1.96]) {
          const camera = new T.PerspectiveCamera(32, aspect, 0.02, 60);
          frameWater(camera, new T.Vector3(), data.held, scale);
          camera.updateMatrixWorld(true);
          const projection = camera.projectionMatrix
            .clone()
            .multiply(camera.matrixWorldInverse)
            .multiply(world);
          let reach = 0;
          for (const pose of data.poses) {
            const m = new T.Matrix4()
              .fromArray([...pose[i], 0, 0, 0, 1])
              .transpose()
              .premultiply(projection);
            for (const p of points) {
              point.copy(p).applyMatrix4(m);
              reach = Math.max(reach, Math.abs(point.x), Math.abs(point.y));
            }
          }
          assert.ok(
            reach < 0.94,
            [name, data.bodies[i], aspect, reach].join(" "),
          );
        }
      }
    }
  } finally {
    Object.assign(globalThis, { self, createImageBitmap });
  }
});
