import { managedStudio } from "../scripts/control-socket.mjs";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { once } from "node:events";
import {
  appendFileSync,
  copyFileSync,
  existsSync,
  readFileSync,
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
import { setTimeout as delay } from "node:timers/promises";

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
  // Even installation on a clean checkout must leave the terminal free.
  appendFileSync(
    join(cwd, "Makefile"),
    "\nsetup: hold-setup\nhold-setup:\n\t@cd studio && node scripts/hold.mjs\n",
  );
  writeFileSync(
    join(cwd, "studio/scripts/hold.mjs"),
    `
    import { writeFileSync, existsSync } from "node:fs";
    import { setTimeout } from "node:timers/promises";
    writeFileSync("setup-started", "");
    while (!existsSync("setup-done")) await setTimeout(20);
  `,
  );
  for (const file of ["running.mjs", "control-socket.mjs"])
    copyFileSync("scripts/" + file, join(cwd, "studio/scripts", file));
  for (const file of ["package-lock.json", "node_modules/.package-lock.json"])
    writeFileSync(join(cwd, "studio", file), "");
  // Only the command *after* make run can release preparation. A foreground
  // prepare or a background process holding the output pipe would time out.
  writeFileSync(
    join(cwd, "studio/scripts/prepare.mjs"),
    `
    import { appendFileSync, existsSync } from "node:fs";
    import { setTimeout } from "node:timers/promises";
    appendFileSync("attempts", "x");
    while (!existsSync("release")) await setTimeout(20);
    `,
  );
  const waitFor = async (check) => {
    for (let i = 0; i < 200; i++) {
      if (await check()) return;
      await delay(25);
    }
    assert.fail("Studio did not reach expected startup phase");
  };
  const attempts = join(cwd, "studio/attempts");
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
    assert.match(make("run"), /in the background/);
    await waitFor(() => existsSync(join(cwd, "studio/setup-started")));
    assert.match(make("run"), /already running/);
    writeFileSync(join(cwd, "studio/setup-done"), "");
    await waitFor(() => existsSync(attempts));
    assert.match(make("run"), /already running/);
    assert.match(make("stop"), /Stopped/);
    assert.match(make("run"), /in the background/);
    await waitFor(() => readFileSync(attempts, "utf8") === "xx");
    writeFileSync(join(cwd, "studio/release"), "");
    await waitFor(() => pid().catch(() => false));
    const first = await pid();
    assert.match(make("run"), /already running/);
    assert.equal(await pid(), first);
    assert.equal(readFileSync(attempts, "utf8"), "xx");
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
