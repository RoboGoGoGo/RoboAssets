import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { once } from "node:events";
import {
  copyFileSync,
  mkdirSync,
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
  for (const dir of ["scripts", "public/catalog", "node_modules/next/dist/bin"])
    mkdirSync(join(cwd, "studio", dir), { recursive: true });
  copyFileSync("../Makefile", join(cwd, "Makefile"));
  copyFileSync("scripts/running.mjs", join(cwd, "studio/scripts/running.mjs"));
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
