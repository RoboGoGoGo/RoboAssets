// Preview the static export over loopback. Production hosts serve out/ directly.
import { createServer } from "node:http";
import { readFile, realpath } from "node:fs/promises";
import { extname, resolve, sep } from "node:path";
import { pathToFileURL } from "node:url";
import { once } from "node:events";

const types = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript",
  ".css": "text/css",
  ".json": "application/json",
  ".gz": "application/gzip",
  ".zip": "application/zip",
  ".txt": "text/plain; charset=utf-8",
  ".webp": "image/webp",
  ".svg": "image/svg+xml",
  ".woff2": "font/woff2",
  ".woff": "font/woff",
  ".ico": "image/x-icon",
  ".jpg": "image/jpeg",
  ".png": "image/png",
};
export async function serve(port = 0) {
  const directory = await realpath("out");
  const server = createServer(async (req, res) => {
    try {
      if (req.method !== "GET" && req.method !== "HEAD")
        return res.writeHead(405).end();
      const path = decodeURIComponent(
        new URL(req.url, "http://localhost").pathname,
      );
      const index = path.endsWith("/") ? "index.html" : "";
      const file = await realpath(resolve(directory, "." + path + index));
      if (!file.startsWith(directory + sep)) return res.writeHead(404).end();
      const bytes = await readFile(file);
      res.writeHead(200, {
        "Content-Type": types[extname(file)] ?? "application/octet-stream",
        "Content-Length": bytes.length,
        "X-Content-Type-Options": "nosniff",
      });
      res.end(bytes);
    } catch {
      res.writeHead(404).end();
    }
  });
  server.listen(port, "127.0.0.1");
  await once(server, "listening");
  return { server, origin: `http://127.0.0.1:${server.address().port}` };
}

if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(process.argv[1]).href
) {
  const { origin } = await serve(Number(process.env.PORT ?? 3019));
  console.log("RoboAssets Studio ·", origin);
}
