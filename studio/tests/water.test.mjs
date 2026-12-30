import { test } from "node:test";
import assert from "node:assert/strict";
import * as T from "three";
import { initial, press, advance, bindDevice } from "../../browser/devices.ts";
import { names, vessels, pourPose, underTap } from "../../browser/water.ts";
import { sinkWater } from "../src/sinkWater.ts";

const sink = bindDevice(
  { name: "sink", family: "fixtures" },
  {
    parts: [],
    joints: ["hot", "cold", "spout"].map((name) => ({ name, travel: 1 })),
  },
);
const click = (s, k) => press(sink, s, k, {});
const start = () => click(click(initial(), "Set out vessels"), "Run water");
const close = (a, b) => assert(Math.abs(a - b) < 1e-8, a + " vs " + b);
function check(s) {
  const w = s.water;
  close(
    w.delivered,
    w.basin.volume +
      w.drained +
      w.spilled +
      names.reduce((v, k) => v + w[k].volume, 0),
  );
  for (const k of names)
    assert(w[k].volume >= 0 && w[k].volume <= vessels[k].capacity);
  close(s.value, w.basin.volume);
  return s;
}
test("aim the stream, mix taps, overflow and drain without losing water", () => {
  let s = start();
  assert.equal(underTap(s.water, 0), "cup");
  assert.equal(underTap(s.water, 0.26), undefined);
  assert.equal(underTap(s.water, 0.72), "bowl");
  s = check(advance(sink, s, 1, { hot: 1 }));
  close(s.water.cup.temperature, 55);
  s = check(advance(sink, s, 1, { cold: 1 }));
  close(s.water.cup.temperature, 35);
  s = check(advance(sink, s, 2, { spout: 0.72 }));
  close(s.water.bowl.temperature, 15);
  s = check(advance(sink, s, 1, { spout: 0.26 }));
  close(s.value, 0.0575);
  s = check(advance(sink, s, 15, {}));
  close(s.water.cup.volume, vessels.cup.capacity);
  assert(s.value > 0.3);
  s = check(advance(sink, click(s, "Open drain"), 5, { spout: 0.26 }));
  close(s.value, 0);
  s = check(advance(sink, click(s, "Close drain"), 300, {}));
  assert(!s.running && s.water.spilled > 0);
  s = check(advance(sink, click(s, "Open drain"), 60, {}));
  close(s.value, 0);
  assert(s.water.drained >= 16);
});
test("fill the pot directly and preserve both temperatures when swapping vessels", () => {
  let s = click(start(), "Move pot to center");
  assert.equal(underTap(s.water, 0), "pot");
  s = check(advance(sink, s, 2, { hot: 1 }));
  close(s.water.pot.volume, 0.115);
  close(s.water.cup.volume, 0);
  const root = new T.Group();
  sinkWater(root)(0, 3.45, s.value, s.water);
  const x = (key) => root.getObjectByName("sink_" + key).position.x;
  assert(Math.abs(x("pot")) < vessels.pot.radius);
  assert(x("pot") - x("cup") > 0.097 + 0.042);
  assert(x("bowl") - x("pot") > 0.097 + 0.088);
  s = check(advance(sink, click(s, "Move cup to center"), 1, { cold: 1 }));
  close(s.water.pot.volume, 0.115);
  close(s.water.pot.temperature, 55);
  close(s.water.cup.volume, 0.0575);
  close(s.water.cup.temperature, 15);
  s = click(s, "Move pot to center");
  assert.equal(click(s, "Pour into bowl").water.pour, null);
  s = click(click(s, "Empty vessels"), "Remove vessels");
  assert(!s.water.potCentered);
});
test("interrupt a pour, preserve temperature and return the cup without refilling it", () => {
  let s = click(advance(sink, start(), 3, { hot: 1, cold: 1 }), "Stop");
  const full = s.water.cup.volume;
  const partial = check(advance(sink, click(s, "Pour into pot"), 1.3, {}));
  assert(partial.water.pot.volume > 0 && partial.water.pot.volume < full);
  close(partial.water.pot.temperature, 35);
  close(s.water.cup.volume, full);
  s = check(click(partial, "Stop pour"));
  s = check(advance(sink, click(s, "Pour into bowl"), 3, {}));
  close(s.water.cup.volume, 0);
  close(s.water.bowl.temperature, 35);
  assert(click(s, "Remove vessels").water.placed);
  s = check(click(click(s, "Empty vessels"), "Remove vessels"));
  close(s.value, full);
  assert(!s.water.placed);
});
test("water stays level, and the cup and pour clear the fixture throughout the motion", () => {
  const root = new T.Group();
  const draw = sinkWater(root);
  const startPose = click(advance(sink, start(), 2, { cold: 1 }), "Stop");
  for (const name of ["pot", "bowl"]) {
    let s = click(startPose, "Pour into " + name);
    for (let i = 0; i < 60; i++) {
      s = check(advance(sink, s, 0.05, {}));
      draw(0, 0, s.value, s.water);
      root.updateMatrixWorld(true);
      const cup = root.getObjectByName("sink_cup"),
        liquid = root.getObjectByName("cup_water");
      const stream = root.getObjectByName("cup_stream");
      const bounds = new T.Box3().setFromObject(cup, true);
      assert(bounds.max.y < 1.1025);
      if (liquid.visible)
        assert(
          new T.Box3().setFromObject(liquid, true).getSize(new T.Vector3()).y <
            1e-6,
        );
      if (stream.visible) {
        const rim = vessels[name];
        assert(
          Math.hypot(stream.position.x - rim.x, stream.position.z - rim.z) <
            rim.radius,
        );
      }
      if (s.water.pour)
        assert.equal(pourPose(s.water.pour).pouring, stream.visible);
    }
    close(s.water[name].volume, startPose.water.cup.volume);
  }
  draw(0, 0, 0, initial().water);
  assert(!root.getObjectByName("sink_cup").parent.visible);
});
