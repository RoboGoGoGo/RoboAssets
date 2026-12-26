// A crashed launcher can leave a socket pathname after the listener is gone.
import { once } from "node:events";
import { lstatSync, unlinkSync } from "node:fs";
import { connect } from "node:net";

const inspect = (path) => lstatSync(path, { throwIfNoEntry: false });

async function probe(path) {
  const client = connect(path);
  client.setTimeout(2000, () =>
    client.destroy(new Error("Studio control socket timed out.")),
  );
  try {
    await once(client, "connect");
    // Existing launchers close on any command other than "stop".
    client.end("probe");
  } catch (error) {
    client.destroy();
    throw error;
  }
  client.on("error", () => client.destroy());
}

export async function managedStudio(
  path,
  { stat = inspect, check = probe, remove = unlinkSync } = {},
) {
  const before = stat(path);
  if (!before) return false;
  if (!before.isSocket() || (process.getuid && before.uid !== process.getuid()))
    throw new Error(
      `Cannot use ${path}. Expected a Studio socket owned by this user.`,
    );
  try {
    await check(path);
    return true;
  } catch (error) {
    if (error.code === "ENOENT") return false;
    if (error.code !== "ECONNREFUSED") throw error;
  }
  // Recheck after the asynchronous connect. Another start may have replaced it.
  const now = stat(path);
  if (!now) return false;
  if (
    !now.isSocket() ||
    now.dev !== before.dev ||
    now.ino !== before.ino ||
    now.ctimeMs !== before.ctimeMs
  )
    return true;
  remove(path);
  return false;
}
