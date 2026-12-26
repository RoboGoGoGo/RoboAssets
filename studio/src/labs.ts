import records from "../data/laboratory.json" with { type: "json" };
import { unzipSync, strFromU8 } from "fflate";

export type Lab = (typeof records)[number];
export const labById = new Map(records.map((lab) => [lab.id, lab]));
export const disciplines = Array.from(
  new Set(records.map((lab) => lab.category)),
).sort();
const index = records.map((lab) => ({
  lab,
  text: [
    lab.title,
    lab.id.replaceAll("_", " "),
    lab.category,
    lab.group,
    lab.instruction,
    lab.comparison,
  ]
    .join(" ")
    .toLowerCase(),
}));

export function searchLabs(query = "", discipline = "") {
  const words = query
    .toLowerCase()
    .split(/[\s_]+/)
    .filter(Boolean);
  const groups = new Map<string, Lab[]>();
  for (const { lab, text } of index) {
    if (discipline && lab.category !== discipline) continue;
    if (!words.every((word) => text.includes(word))) continue;
    const matches = groups.get(lab.group);
    if (matches) matches.push(lab);
    else groups.set(lab.group, [lab]);
  }
  return [...groups.values()];
}

export async function unpackReplay(lab: Lab, bytes: ArrayBuffer) {
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  const hash = Array.from(new Uint8Array(digest), (n) =>
    n.toString(16).padStart(2, "0"),
  ).join("");
  if (hash !== lab.sha256)
    throw Error("Laboratory download differs from the catalog");
  const files = unzipSync(new Uint8Array(bytes), {
    filter: (file) => file.name === "replay.html",
  });
  return strFromU8(files["replay.html"]);
}
