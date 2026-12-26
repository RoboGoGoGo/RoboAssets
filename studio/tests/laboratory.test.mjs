import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { href, readRoute } from "../src/catalog.ts";
import { disciplines, labById, searchLabs, unpackReplay } from "../src/labs.ts";

test("laboratory routes preserve search without taking over asset IDs", () => {
  const route = {
    reuse: "extended",
    lab: "napkin",
    discipline: "Fabric",
    q: "corner lift",
  };
  assert.deepEqual(readRoute(href(route).slice(1)), route);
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
