import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import * as T from "three";
import { decodeKitchen, recipeFor, arrangePlan } from "../src/kitchen.ts";
import { buildRoom } from "../src/kitchenView.ts";
import { localModel } from "../scripts/local-models.mjs";
import { decodeTrials, workcell, releaseCell } from "../src/kitchenTasks.ts";
import { releaseObject } from "../src/lighting.ts";
import { sceneDrag } from "../src/sceneDrag.ts";

function imageLoader(t) {
  const { self, createImageBitmap } = globalThis;
  globalThis.self = globalThis;
  globalThis.createImageBitmap = async () => ({
    width: 1,
    height: 1,
    close() {},
  });
  t.after(() => Object.assign(globalThis, { self, createImageBitmap }));
}

class Canvas extends EventTarget {
  style = {};
  getBoundingClientRect() {
    return { left: 25, top: 50, width: 800, height: 600 };
  }
  setPointerCapture(id) {
    this.captured = id;
  }
  hasPointerCapture(id) {
    return this.captured === id;
  }
  releasePointerCapture() {
    this.captured = undefined;
  }
  send(type, dx = 0, dy = 0, options = {}) {
    this.dispatchEvent(
      Object.assign(new Event(type), {
        clientX: 425 + dx,
        clientY: 350 + dy,
        pointerId: 1,
        isPrimary: true,
        button: 0,
        pointerType: "mouse",
        ...options,
      }),
    );
  }
}

test("stock taps respect occlusion, leave orbit available and cancel on motion or a second touch", () => {
  const root = new T.Group();
  const article = new T.Mesh(new T.BoxGeometry(0.1, 0.1, 0.1));
  const door = article.clone();
  door.position.z = 0.2;
  root.add(article, door);
  const camera = aim(article, new T.Vector3(0, 0, 1));
  const canvas = new Canvas();
  let orbit = 0,
    taps = 0,
    joints = 0;
  const unbind = sceneDrag(
    canvas,
    camera,
    root,
    (node) => !!node.userData.pull,
    () => ({
      drag: () => {},
      tap: () => joints++,
    }),
    (node) => (node === article ? () => taps++ : undefined),
  );
  canvas.addEventListener("pointerdown", () => orbit++);
  const tap = () => {
    canvas.send("pointerdown");
    canvas.send("pointerup");
  };
  tap();
  assert.equal(taps, 0);
  door.userData.pull = true;
  tap();
  assert.equal(joints, 1);
  assert.equal(taps, 0);
  door.visible = false;
  canvas.send("pointermove");
  assert.equal(canvas.style.cursor, "pointer");
  tap();
  assert.equal(taps, 1);
  assert.equal(orbit, 2);
  canvas.send("pointerdown");
  canvas.send("pointermove", 12);
  canvas.send("pointerup");
  assert.equal(orbit, 3);
  for (const end of ["pointercancel", "lostpointercapture"]) {
    canvas.send("pointerdown");
    canvas.send(end);
    canvas.send("pointerup");
  }
  canvas.send("pointerdown");
  canvas.send("pointerup", 9);
  canvas.send("pointerdown", 0, 0, { pointerType: "touch" });
  canvas.send("pointerdown", 0, 0, {
    pointerType: "touch",
    pointerId: 2,
    isPrimary: false,
  });
  canvas.send("pointerup");
  canvas.send("pointerup", 0, 0, { pointerId: 2 });
  assert.equal(taps, 1);
  assert.equal(canvas.captured, undefined);
  canvas.send("pointerdown");
  unbind();
  canvas.send("pointerup");
  assert.equal(taps, 1);
  article.geometry.dispose();
  article.material.dispose();
});

function aim(node, offset) {
  node.updateWorldMatrix(true, true);
  const center = new T.Box3().setFromObject(node).getCenter(new T.Vector3());
  const camera = new T.PerspectiveCamera(40, 4 / 3, 0.001, 20);
  camera.position.copy(center).add(offset);
  camera.lookAt(center);
  camera.updateMatrixWorld();
  return camera;
}

for (const [pack, seed, part, action] of [
  ["kitchens", 706812, "cabinet.door_pull", "cabinet / door"],
  ["homes", 2, "bedside_drawers.drawer_0_pull", "bedside_drawers / drawer_0"],
]) {
  test("Tap, drag, cancel and release " + part, async (t) => {
    imageLoader(t);
    const lib = decodeKitchen(readFileSync("public/" + pack + ".zip"));
    const recipe = recipeFor(lib, seed);
    const plan = lib.plans.find(
      (p) => p.template === recipe.template && p.size === recipe.size,
    );
    const room = await buildRoom(
      lib,
      arrangePlan(plan, recipe),
      recipe.finishes,
      localModel,
    );
    const node = room.root.getObjectByName(part);
    assert(node);
    const canvas = new Canvas();
    const camera = aim(node, new T.Vector3(-0.34, 0.16, 0.58));
    const changes = [];
    const dispose = room.bindFixtures(canvas, camera, (key, amount) => {
      changes.push([key, amount]);
      room.pose(key, amount);
    });
    let orbit = 0;
    canvas.addEventListener("pointerdown", () => orbit++);
    canvas.send("pointermove");
    assert.equal(canvas.style.cursor, "grab");
    canvas.send("pointerdown");
    canvas.send("pointerup");
    assert.deepEqual(changes, [[action, 1]]);
    assert.equal(orbit, 0);
    room.pose(action, 0.55);
    node.updateWorldMatrix(true, true);
    const projected = new T.Box3()
      .setFromObject(node)
      .getCenter(new T.Vector3())
      .project(camera);
    room.pose(action, 0);
    canvas.send("pointerdown");
    canvas.send("pointermove", 400 * projected.x, -300 * projected.y);
    canvas.send("pointerup", 400 * projected.x, -300 * projected.y);
    assert.equal(changes.at(-1)[0], action);
    assert(Math.abs(changes.at(-1)[1] - 0.55) < 0.05);
    room.pose(action, 0);
    const count = changes.length;
    canvas.send("pointerdown");
    canvas.send("pointercancel");
    assert.equal(canvas.captured, undefined);
    if (pack === "kitchens") {
      room.revealStorage(true);
      canvas.send("pointerdown");
      canvas.send("pointerup");
      assert.equal(orbit, 1);
      room.revealStorage(false);
    }
    dispose();
    canvas.send("pointerdown");
    canvas.send("pointerup");
    assert.equal(changes.length, count);
    releaseObject(room.root);
  });
}
test("Direct replay gestures select recorded frames in every station", async (t) => {
  imageLoader(t);
  const bundle = decodeTrials(readFileSync("public/kitchen-tasks.zip"));
  for (const trial of Object.values(bundle.trials)) {
    const cell = await workcell(bundle, trial);
    const pad = cell.group.getObjectByName("pad_left");
    const canvas = new Canvas();
    const camera = aim(pad, new T.Vector3(0, 0, 0.09));
    let frame;
    const dispose = cell.bindReplay(canvas, camera, (n) => {
      frame = n;
      cell.pose(n);
    });
    canvas.send("pointerdown");
    canvas.send("pointerup");
    assert.equal(
      frame,
      trial.frames.findIndex((f) => f[0] !== trial.frames[0][0]),
      trial.title,
    );
    cell.pose(0);
    canvas.send("pointerdown");
    canvas.send("pointermove", 280);
    assert.equal(frame, Math.round((trial.frames.length - 1) / 2), trial.title);
    canvas.send("pointermove", 800);
    assert.equal(frame, trial.frames.length - 1);
    canvas.send("pointerup", -800);
    assert.equal(frame, 0);
    dispose();
    releaseCell(cell);
  }
});
