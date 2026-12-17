// Allow a repeated "make run" to find an already running local Studio,
// without killing the process or mistaking an unrelated app for this one.
import { readFileSync } from "node:fs";

const port = Number(process.argv[2]);
const origin = `http://127.0.0.1:${port}`;
try {
  const index = readFileSync(
    new URL("../public/catalog/index.gz", import.meta.url),
  );
  const response = await fetch(origin + "/catalog/index.gz", {
    signal: AbortSignal.timeout(1500),
    redirect: "error",
  });
  if (response.ok && index.equals(Buffer.from(await response.arrayBuffer()))) {
    console.log("RoboAssets Studio is already running at", origin);
  } else process.exitCode = 1;
} catch {
  process.exitCode = 1;
}
