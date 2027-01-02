import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { Script } from "node:vm";
import { POST } from "../app/api/laboratory/route.ts";
import { test } from "node:test";
import { href, readRoute } from "../src/catalog.ts";
import {
  disciplines,
  labById,
  searchLabs,
  interactiveReplay,
  unpackReplay,
} from "../src/labs.ts";

test("laboratory routes preserve search without taking over asset IDs", () => {
  const route = {
    reuse: "extended",
    lab: "napkin",
    discipline: "Fabric",
    q: "corner lift",
  };
  assert.deepEqual(readRoute(href(route).slice(1)), route);
  assert.deepEqual(
    readRoute("?reuse=extended&lab=napkin&discipline=Fabric&q=corner+lift"),
    route,
  );
  assert.deepEqual(readRoute("?lab=all"), { reuse: "extended", lab: "all" });
  assert.deepEqual(readRoute("?reuse=archive&lab=all&category=robots"), {
    reuse: "extended",
    lab: "all",
  });
  for (const other of [
    "?id=napkin",
    "?reuse=review",
    "?reuse=extended&id=napkin",
    "?reuse=extended&section=saved",
    "?reuse=extended&compare=napkin",
  ])
    assert.deepEqual(
      readRoute(other + "&lab=napkin&discipline=Fabric"),
      readRoute(other),
    );
});

test("related recordings share cards and filtered links go to the matching trial", () => {
  const groups = searchLabs();
  assert.equal(groups.length, 131);
  assert.equal(disciplines.length, 14);
  assert.equal(groups.flat().length, 137);
  assert.equal(labById.size, 137);
  assert.equal(groups.filter((group) => group.length > 1).length, 5);
  assert.deepEqual(
    searchLabs("VACUUM pickup", "Manipulation").map((group) =>
      group.map((lab) => lab.id),
    ),
    [["curved_pick", "vacuum_pick"]],
  );
  assert.equal(searchLabs("parcel", "Manipulation")[0][0].id, "vacuum_pick");
  assert.equal(searchLabs("TEAM_LIFT")[0][0].id, "team_lift");
  assert.equal(searchLabs("crate", "Thermal").length, 0);
  assert.equal(searchLabs("corner lift", "Fabric")[0][0].id, "napkin");
});

test("every package opens offline with its own preview and two complete runs", async () => {
  const previews = new Set();
  for (const lab of labById.values()) {
    const base = "public/laboratory/" + lab.id;
    const bytes = readFileSync(base + ".zip");
    const photo = readFileSync(base + ".jpg");
    assert.equal(photo.readUInt16BE(), 0xffd8);
    assert.equal(createHash("sha256").update(photo).digest("hex"), lab.preview);
    previews.add(lab.preview);
    const html = await unpackReplay(lab, bytes);
    const connected = interactiveReplay(html);
    assert.match(html, /live = scenes.length > 0/);
    assert.match(connected, /live = true/);
    assert.match(connected, /run-laboratory/);
    assert.match(connected, /getElementById\("inputs-tab"\).click/);
    assert.doesNotMatch(connected, /fetch\("\/run"/);
    for (const [, code] of connected.matchAll(/<script>([\s\S]*?)<\/script>/g))
      new Script(code, { filename: lab.id });
    const data = JSON.parse(
      html.split('type="application/json">')[1].split("</script>")[0],
    );
    assert.deepEqual(data.scenes, []);
    assert.equal(data.comparison.label, lab.comparison);
    assert.equal(data.run.instruction, lab.instruction);
    for (const run of [data.run, data.comparison.run]) {
      assert.equal(run.example, lab.id);
      assert.equal(run.hz, lab.hz);
      assert.equal(run.frames.length, lab.steps + 1);
      assert.ok(run.mesh.length);
      for (const [i, frame] of run.frames.entries()) {
        assert.equal(frame.step, i);
        assert.ok(frame.state.every(Number.isFinite));
        if (i) assert.equal(frame.action.length, run.actions.length);
      }
    }
    assert.ok(
      data.run.frames.some((frame) => frame.success),
      lab.id,
    );
    assert.notDeepEqual(
      data.run.frames.map((f) => f.action),
      data.comparison.run.frames.map((f) => f.action),
      lab.id,
    );
  }
  assert.equal(previews.size, labById.size);
  await assert.rejects(
    unpackReplay(
      labById.get("servo"),
      readFileSync("public/laboratory/door.zip"),
    ),
    /differs/,
  );
});

test("the viewer submits controls through a private reply port and handles solver errors", async () => {
  const lab = labById.get("servo");
  const html = interactiveReplay(
    await unpackReplay(lab, readFileSync("public/laboratory/servo.zip")),
  );
  const code = html.match(
    /async function simulate\(actions\) \{[\s\S]*?\n\}/,
  )[0];
  const actions = [[35, 0.35]];
  for (const reply of [{ example: lab.id }, { error: "Offline" }]) {
    const elements = {};
    let loaded, message;
    const context = {
      actions,
      busy: false,
      MessageChannel,
      run: { steps: 85, actions: ["a", "b"], low: [0, 0], high: [50, 1] },
      $: (id) => (elements[id] ??= { click() {} }),
      stop() {},
      play() {},
      text() {},
      load(run) {
        loaded = run;
      },
      error(value) {
        message = value;
      },
      parent: {
        postMessage(data, target, [port]) {
          assert.equal(data.type, "run-laboratory");
          assert.equal(data.actions, actions);
          port.postMessage(reply);
          port.close();
        },
      },
    };
    await new Script(code + "\nsimulate(actions)").runInNewContext(context);
    assert.equal(context.busy, false);
    assert.equal(message, reply.error);
    assert.deepEqual(loaded, reply.error ? undefined : reply);
  }
  assert.throws(() => interactiveReplay("<html></html>"), /Unsupported/);
});

test("only local requests for a known laboratory and a bounded request size reach the solver", async () => {
  const host = "127.0.0.1:3019";
  const origin = "http://" + host;
  async function status(
    headers = {},
    payload = { id: "servo", actions: [[35, 0.35]] },
  ) {
    const body = JSON.stringify(payload);
    const response = await POST(
      new Request(origin + "/api/laboratory/", {
        method: "POST",
        headers: {
          host,
          origin,
          "content-type": "application/json",
          "content-length": String(body.length),
          ...headers,
        },
        body,
      }),
    );
    return response.status;
  }
  assert.equal(await status({ origin: "http://localhost:3020" }), 403);
  assert.equal(
    await status({ host: "remote.example", origin: "http://remote.example" }),
    403,
  );
  assert.equal(await status({ "content-type": "text/plain" }), 403);
  assert.equal(await status({ "content-length": "65537" }), 413);
  assert.equal(await status({}, { id: "missing", actions: [] }), 400);
  assert.equal(await status({}, { id: "servo", task: {} }), 400);
});
