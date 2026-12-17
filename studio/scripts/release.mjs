import { strict as assert } from "node:assert";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { unzipSync } from "fflate";

export const types = { Models: "model", Rooms: "environment", Sets: "set" };

export function release() {
  const version = /^version\s*=\s*"(\d+\.\d+\.\d+)"/m.exec(
    readFileSync("../pyproject.toml", "utf8"),
  )?.[1];
  assert(version, "Missing RoboAssets release version");
  const archive = readFileSync(`../docs/browser-${version}.zip`);
  const files = unzipSync(archive);
  const html = Buffer.from(files["RoboAssets.html"]).toString("utf8");
  const marker = '<script type="application/json" id="data">';
  const start = html.indexOf(marker);
  assert(start !== -1, "Missing embedded catalog");
  const entries = JSON.parse(
    html.slice(start + marker.length, html.indexOf("</script>", start)),
  );
  return {
    version,
    entries,
    digest: createHash("sha256").update(archive).digest("hex"),
  };
}

// WebP files produced by Chromium have a VP8, VP8L or extended header.
// Only full-size studio renders may enter the visible catalog.
export function checkPreview(bytes, kind, name) {
  const data = Buffer.from(bytes ?? []);
  assert(
    data.length >= 30 &&
      data.toString("ascii", 0, 4) === "RIFF" &&
      data.readUInt32LE(4) + 8 === data.length &&
      data.toString("ascii", 8, 12) === "WEBP",
    `Missing or corrupt preview for ${name}`,
  );
  const format = data.toString("ascii", 12, 16);
  let size;
  if (format === "VP8X")
    size = [data.readUIntLE(24, 3) + 1, data.readUIntLE(27, 3) + 1];
  if (format === "VP8 ")
    size = [data.readUInt16LE(26) & 0x3fff, data.readUInt16LE(28) & 0x3fff];
  if (format === "VP8L") {
    const packed = data.readUInt32LE(21);
    size = [(packed & 0x3fff) + 1, ((packed >>> 14) & 0x3fff) + 1];
  }
  assert.deepEqual(
    size,
    kind === "model" ? [480, 360] : [864, 576],
    `Unexpected preview resolution for ${name}`,
  );
}
