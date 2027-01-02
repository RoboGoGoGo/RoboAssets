import paths from "../../src/roboassets/data/pad_paths.json" with { type: "json" };

// A numeric entry is the widest opening checked for the centered 12 mm pads.
// Specimen keys are independent of stock IDs. Never reuse a stock result on
// a different fruit or a rescaled mesh.
export function padPath(key: string, specimen = false, scale = 1) {
  const table: Record<string, number | string> = specimen
    ? paths.specimens
    : paths.stock;
  return scale === 1 && Object.hasOwn(table, key) ? table[key] : undefined;
}

const reason: Record<string, string> = {
  blocked: "The mesh blocks the pads on descent.",
  below_support: "The pads extend below the support surface.",
  no_margin: "The 85 mm opening leaves too little clearance.",
  early: "A pad meets the mesh ahead of its mark.",
  late: "A pad reaches its mark before meeting the mesh.",
  no_face: "A pad misses the mesh.",
};

export function padNote(path: number | string | undefined, opening: number) {
  if (typeof path === "number") {
    return path / 1000 === opening
      ? `12 mm pads clear the mesh from above at ${path} mm.`
      : `Checked opening for a top-down approach is ${path} mm.`;
  }
  return path ? reason[path] : "Pad clearance is unverified.";
}
