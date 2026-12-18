// Studio and the offline viewer use the same product lines and default IDs.
// A standalone item can share a name with a product, even in the same family.
type Entry = {
  name: string;
  family?: string;
  line?: string;
  size: readonly number[];
};

export function defaultWidth<T>(line: readonly T[]) {
  return line[Math.floor(line.length / 2)];
}

// An exact product name and a buildable intermediate width can open the
// nearest preview. The preview and all download IDs still refer to real files.
export function widthRequest<T extends Entry>(
  line: readonly T[] | undefined,
  query?: string,
) {
  if (!line?.length || !query || !/mm\s*$/i.test(query)) return;
  const key = query
    .trim()
    .toLowerCase()
    .replace(/[_\s-]+/g, "_");
  const match = /^(.+)_(\d+)_?mm$/.exec(key);
  if (!match || match[1] !== line[0].line) return;
  const mm = Number(match[2]);
  if (mm < line[0].size[0] || mm > line[line.length - 1].size[0]) return;
  const preview = line.reduce((best, item) =>
    Math.abs(item.size[0] - mm) < Math.abs(best.size[0] - mm) ? item : best,
  );
  if (preview.size[0] !== mm) return { mm, preview };
}

export function widthCode(
  item: { family: string; line?: string; motion: string },
  width: number,
) {
  return `import roboassets as ra

model = ra.create(
    "${item.family}/${item.line}",
    width_mm=${width},${item.motion === "free" ? '\n    fidelity="L1",' : ""}
)
obj = ra.Place("${item.line}", model)`;
}

export function indexDesigns<T extends Entry>(items: readonly T[]) {
  const lines = new Map<string, T[]>();
  for (const item of items) {
    if (!item.line) continue;
    const key = item.family + "/" + item.line;
    const line = lines.get(key);
    if (line) line.push(item);
    else lines.set(key, [item]);
  }
  const widths = new Map<string, T[]>();
  for (const line of lines.values()) {
    line.sort((a, b) => a.size[0] - b.size[0]);
    for (const item of line) widths.set(item.name, line);
  }
  const designs = items.filter((item) => {
    const line = widths.get(item.name);
    return !line || item === defaultWidth(line);
  });
  return { designs, widths };
}

// Apply search and physical constraints to the actual presets. Choose a
// matching width before counting or paginating, even if the default is hidden.
export function matchingWidth<T extends Entry>(
  line: readonly T[],
  matches: (item: T) => boolean,
  order?: string,
): T | undefined {
  if (order === "small") return line.find(matches);
  const middle = defaultWidth(line);
  if (order !== "large" && matches(middle)) return middle;
  let best: T | undefined;
  for (const item of line) {
    if (!matches(item)) continue;
    if (
      !best ||
      order === "large" ||
      Math.abs(item.size[0] - middle.size[0]) <
        Math.abs(best.size[0] - middle.size[0])
    )
      best = item;
  }
  return best;
}
