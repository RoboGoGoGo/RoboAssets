import { managedStudio } from "../scripts/control-socket.mjs";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { once } from "node:events";
import {
  copyFileSync,
  mkdirSync,
  renameSync,
  mkdtempSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { createServer } from "node:net";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";

test("make run returns, reuses Studio and releases the port on stop", async (t) => {
  // Keep the real checkout's Next lock and any active Studio out of the test.
  const probe = createServer();
  try {
    await once(probe.listen(0, "127.0.0.1"), "listening");
  } catch (error) {
    if (error.code === "EPERM") return t.skip("Loopback is unavailable");
    throw error;
  }
  const port = probe.address().port;
  probe.close();
  await once(probe, "close");

  const cwd = mkdtempSync(join(tmpdir(), "roboassets-launch-"));
  const make = (target) =>
    execFileSync("make", [target, `PORT=${port}`], {
      cwd,
      timeout: 8000,
      encoding: "utf8",
    });
  t.after(() => rmSync(cwd, { recursive: true, force: true }));
  for (const dir of [
    "scripts",
    "generated",
    "public/catalog",
    "node_modules/next/dist/bin",
  ])
    mkdirSync(join(cwd, "studio", dir), { recursive: true });
  copyFileSync("../Makefile", join(cwd, "Makefile"));
  for (const file of ["running.mjs", "control-socket.mjs"])
    copyFileSync("scripts/" + file, join(cwd, "studio/scripts", file));
  for (const file of [
    "package-lock.json",
    "node_modules/.package-lock.json",
    "scripts/prepare.mjs",
  ])
    writeFileSync(join(cwd, "studio", file), "");
  writeFileSync(join(cwd, "studio/public/catalog/index.gz"), "test catalog");
  writeFileSync(
    join(cwd, "studio/node_modules/next/dist/bin/next"),
    `
    require("node:http").createServer((req, res) => {
      res.end(req.url === "/catalog/index.gz" ? "test catalog" : String(process.pid));
    }).listen(Number(process.argv.at(-1)), "127.0.0.1");
  `,
  );
  const url = `http://127.0.0.1:${port}/`;
  const pid = async () =>
    (await fetch(url, { signal: AbortSignal.timeout(2000) })).text();
  // Simulate a launcher killed before Node could unlink its control socket.
  const dead = createServer();
  await once(dead.listen(join(cwd, "unused.sock")), "listening");
  renameSync(
    join(cwd, "unused.sock"),
    join(cwd, "studio", "generated", `studio-${port}.sock`),
  );
  dead.close();
  await once(dead, "close");
  try {
    assert.match(make("run"), /is ready/);
    const first = await pid();
    assert.match(make("run"), /already running/);
    assert.equal(await pid(), first);
    assert.match(make("stop"), /Stopped/);
    await assert.rejects(pid);
    assert.match(make("stop"), /No managed/);
  } finally {
    make("stop");
  }
});

test("only remove an unchanged socket after a refused connection", async () => {
  const socket = {
    isSocket: () => true,
    uid: process.getuid?.(),
    dev: 1,
    ino: 42,
    ctimeMs: 2,
  };
  let file = socket;
  const removed = [];
  const options = {
    stat: () => file,
    check: async () => {},
    remove: (name) => removed.push(name),
  };
  const run = () => managedStudio("test.sock", options);
  const fail = (code) => {
    throw Object.assign(new Error(code), { code });
  };
  assert.equal(await run(), true);
  file = undefined;
  assert.equal(await run(), false);
  file = { ...socket, isSocket: () => false };
  await assert.rejects(run, /Expected a Studio socket/);
  file = socket;
  options.check = async () => fail("EPERM");
  await assert.rejects(run, /EPERM/);
  options.check = async () => fail("ENOENT");
  assert.equal(await run(), false);
  options.check = async () => {
    file = { ...socket, ino: 43 };
    fail("ECONNREFUSED");
  };
  assert.equal(await run(), true);
  assert.deepEqual(removed, []);
  options.check = async () => fail("ECONNREFUSED");
  assert.equal(await run(), false);
  assert.deepEqual(removed, ["test.sock"]);
});
