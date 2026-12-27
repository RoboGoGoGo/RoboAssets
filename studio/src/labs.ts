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

// The signed-off ZIP remains a standalone offline recording. When Studio has
// a local solver, use the viewer's own bounded editor, timeline and charts.
// Only the parent fetches from Studio. The iframe keeps its opaque origin.
export function interactiveReplay(html: string) {
  const start = html.indexOf('const response = await fetch("/run", {');
  const end = html.indexOf("load(await response.json());", start);
  const flag = "live = scenes.length > 0";
  if (start < 0 || end < 0 || !html.includes(flag))
    throw Error("Unsupported laboratory viewer");
  const bridge = `const result = await new Promise((resolve, reject) => {
      const channel = new MessageChannel();
      channel.port1.onmessage = ({data}) => {
        channel.port1.close();
        if (data.error) reject(new Error(data.error));
        else resolve(data);
      };
      parent.postMessage({type:"run-laboratory", actions}, "*", [channel.port2]);
    });
    load(result);`;
  return (
    html.slice(0, start) +
    bridge +
    html.slice(end + "load(await response.json());".length)
  )
    .replace(flag, "live = true")
    .replace(
      "</body>",
      '<script>document.getElementById("inputs-tab").click();</script></body>',
    );
}
