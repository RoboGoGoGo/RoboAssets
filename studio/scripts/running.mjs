// Keep "make run" independent of the terminal. A checkout-local socket lets
// "make stop" reach only our own child, even if a port or PID gets reused.
import { managedStudio } from "./control-socket.mjs";
import { fork, spawn } from "node:child_process";
import { once } from "node:events";
import { closeSync, mkdirSync, openSync } from "node:fs";
import { connect, createServer } from "node:net";

process.chdir(import.meta.dirname + "/..");
const port = Number(process.argv[2]);
if (!Number.isInteger(port) || port < 1 || port > 65535) {
  console.error("Choose a port from 1 through 65535.");
  process.exit(1);
}
const origin = `http://127.0.0.1:${port}`;
const socket = `generated/studio-${port}.sock`;
const log = `generated/studio-${port}.log`;

async function serve() {
  let task;
  let stopping = false;
  const stopTask = () => {
    if (stopping) return;
    stopping = true;
    if (task?.pid && task.exitCode === null && task.signalCode === null) {
      // The setup step can have its own npm subprocesses.
      if (process.platform === "win32") task.kill();
      else process.kill(-task.pid, "SIGTERM");
    }
  };
  const control = createServer({ allowHalfOpen: true }, (client) => {
    client.on("error", () => client.destroy());
    client.once("data", (command) => {
      if (command.toString() !== "stop") return client.destroy();
      if (task) task.once("exit", () => client.end("stopped"));
      else client.end("stopped");
      stopTask();
    });
  });
  try {
    await once(control.listen(socket), "listening");
  } catch (error) {
    if (error.code !== "EADDRINUSE") throw error;
    // Another "make run" won the race.
    process.send("existing");
    return;
  }
  process.on("SIGTERM", stopTask);
  async function run(command, args) {
    if (stopping) return;
    task = spawn(command, args, {
      detached: process.platform !== "win32",
      stdio: "inherit",
    });
    const [code, signal] = await once(task, "exit");
    task = undefined;
    if (!stopping && code !== 0)
      throw new Error(`${command} failed (${signal ?? code}).`);
  }
  try {
    // Acknowledge the manager, not the potentially minutes-long catalog build.
    process.send("starting");
    console.log(
      new Date().toISOString(),
      "Starting RoboAssets Studio at",
      origin,
    );
    await run("make", ["-C", "..", "setup"]);
    await run(process.execPath, ["scripts/prepare.mjs", "--if-needed"]);
    await run(process.execPath, [
      "node_modules/next/dist/bin/next",
      "dev",
      "--webpack",
      "-H",
      "127.0.0.1",
      "-p",
      String(port),
    ]);
  } finally {
    control.close();
  }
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
  mkdirSync("generated", { recursive: true });
  if (await managedStudio(socket)) {
    console.log("RoboAssets Studio is already running or starting at", origin);
  } else {
    const fd = openSync(log, "a");
    let child;
    try {
      child = fork(import.meta.filename, [String(port), "--serve"], {
        detached: true,
        stdio: ["ignore", fd, fd, "ipc"],
      });
    } finally {
      closeSync(fd);
    }
    const status = await new Promise((resolve, reject) => {
      child.once("error", reject);
      child.once("exit", () =>
        reject(new Error(`Could not start Studio. See studio/${log}`)),
      );
      child.once("message", resolve);
    });
    child.disconnect();
    child.unref();
    console.log(
      status === "existing"
        ? "RoboAssets Studio is already running or starting at"
        : "Starting RoboAssets Studio in the background at",
      origin,
    );
  }
  console.log(`Startup log: studio/${log}`);
}

try {
  if (process.argv[3] === "--serve") await serve();
  else if (process.argv[3] === "--stop") await stop();
  else await start();
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
