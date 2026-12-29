// Keep unreviewed local geometry outside public/ and every static export.
import { createHash } from "node:crypto";
import { readFile, stat } from "node:fs/promises";
import { resolve } from "node:path";
import { deflate } from "node:zlib";
import { promisify } from "node:util";
import type { Model } from "../../../../src/catalog";

const root = resolve(process.cwd(), "../build/casa");
const index = resolve(root, "index.json");
const compress = promisify(deflate);
let cache: { time: number; items: Map<string, Model> } | undefined;

export function generateStaticParams() {
  return [{ file: "index.json" }];
}

async function installed() {
  const info = await stat(index).catch((error) => {
    if (error.code !== "ENOENT") throw error;
  });
  if (!info) return new Map<string, Model>();
  if (!cache || cache.time !== info.mtimeMs) {
    const rows: Model[] = JSON.parse(await readFile(index, "utf8"));
    cache = {
      time: info.mtimeMs,
      items: new Map(rows.map((r) => [r.name, r])),
    };
  }
  return cache.items;
}

export async function GET(
  request: Request,
  context: { params: Promise<{ file: string }> },
) {
  if (process.env.NODE_ENV !== "development") return Response.json([]);
  if (
    !/^(localhost|127\.0\.0\.1)(:\d+)?$/.test(request.headers.get("host") ?? "")
  )
    return new Response(null, { status: 403 });
  const { file } = await context.params;
  const items = await installed();
  if (file === "index.json") return Response.json([...items.values()]);
  const match = /^(robocasa_[a-z0-9_]+)\.(webp|json)$/.exec(file);
  const model = match && items.get(match[1]);
  if (!model?.local || !model.digests)
    return new Response(null, { status: 404 });
  const { name, digests } = model;
  const member = async (ext: "glb" | "ggg" | "webp") => {
    const data = await readFile(resolve(root, "models", name + "." + ext));
    if (createHash("sha256").update(data).digest("hex") !== digests[ext])
      throw Error("Imported file checksum mismatch");
    return data;
  };
  if (file.endsWith(".webp"))
    return new Response(new Uint8Array(await member("webp")), {
      headers: { "Content-Type": "image/webp" },
    });
  const [glb, ggg] = await Promise.all([member("glb"), member("ggg")]);
  return Response.json({
    name,
    file: (await compress(glb)).toString("base64"),
    native: ggg.toString("base64"),
  });
}
