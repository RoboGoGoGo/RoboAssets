// Keep "make run" independent of the terminal. A checkout-local socket lets
// "make stop" reach only our own child, even if a port or PID gets reused.
import { execFileSync, spawn } from "node:child_process";
import { once } from "node:events";
import { closeSync, mkdirSync, openSync, readFileSync } from "node:fs";
import { connect, createServer } from "node:net";
import { setTimeout as delay } from "node:timers/promises";

process.chdir(import.meta.dirname + "/..");
const port = Number(process.argv[2]);
if (!Number.isInteger(port) || port < 1 || port > 65535) {
  console.error("Choose a port from 1 through 65535.");
  process.exit(1);
}
const origin = `http://127.0.0.1:${port}`;
const socket = `generated/studio-${port}.sock`;
const log = `generated/studio-${port}.log`;

async function running(index) {
  try {
    const response = await fetch(origin + "/catalog/index.gz", {
      signal: AbortSignal.timeout(1500),
      redirect: "error",
    });
    return (
      response.ok && index.equals(Buffer.from(await response.arrayBuffer()))
    );
  } catch {
    return false;
  }
}

async function serve() {
  const control = createServer({ allowHalfOpen: true }, (client) => {
    client.on("error", () => client.destroy());
    client.once("data", (command) => {
      if (command.toString() !== "stop") return client.destroy();
      next.once("exit", () => client.end("stopped"));
      next.kill();
    });
  });
  await once(control.listen(socket), "listening");
  const next = spawn(
    process.execPath,
    [
      "node_modules/next/dist/bin/next",
      "dev",
      "--webpack",
      "-H",
      "127.0.0.1",
      "-p",
      String(port),
    ],
    { stdio: "inherit" },
  );
  process.on("SIGTERM", () => next.kill());
  await once(next, "exit");
  control.close();
}

async function stop() {
  const client = connect(socket);
  client.setTimeout(10000, () =>
    client.destroy(new Error("Studio is still stopping.")),
  );
  try {
    await once(client, "connect");
    client.write("stop");
    const [reply] = await once(client, "data");
    if (reply.toString() !== "stopped")
      throw new Error("Studio failed to stop.");
    console.log("Stopped RoboAssets Studio at", origin);
  } catch (error) {
    if (!["ENOENT", "ECONNREFUSED"].includes(error.code)) throw error;
    console.log("No managed RoboAssets Studio at", origin);
  } finally {
    client.destroy();
  }
}

async function start() {
  console.log("Checking the RoboAssets catalog for", origin);
  execFileSync(process.execPath, ["scripts/prepare.mjs", "--if-needed"], {
    stdio: "inherit",
  });
  const index = readFileSync("public/catalog/index.gz");
  if (await running(index)) {
    console.log("RoboAssets Studio is already running at", origin);
    return;
  }
  mkdirSync("generated", { recursive: true });
  const fd = openSync(log, "a");
  const child = spawn(
    process.execPath,
    [import.meta.filename, String(port), "--serve"],
    {
      detached: true,
      stdio: ["ignore", fd, fd],
    },
  );
  closeSync(fd);
  console.log("Starting RoboAssets Studio at", origin);
  const deadline = Date.now() + 30000;
  while (
    child.exitCode === null &&
    child.signalCode === null &&
    Date.now() < deadline
  ) {
    if (await running(index)) {
      child.unref();
      console.log("RoboAssets Studio is ready at", origin);
      return;
    }
    await delay(100);
  }
  child.kill();
  throw new Error(`Could not start Studio at ${origin}. See studio/${log}`);
}

try {
  if (process.argv[3] === "--serve") await serve();
  else if (process.argv[3] === "--stop") await stop();
  else await start();
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
