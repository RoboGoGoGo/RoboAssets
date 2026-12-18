import type { Control } from "./assets";
import { label } from "./catalog.ts";

type Group = { id: string; name: string; fields: Control[]; hand?: string };
const digits = ["thumb", "index", "middle", "ring", "little"];

export function noteName(name: string) {
  return name.slice(4).toUpperCase().replace("S", "♯");
}

export function controlGroups(name: string, fields: Control[]): Group[] {
  const select = (
    id: string,
    match: (key: string) => boolean,
    hand?: string,
  ): Group => ({
    id,
    name: label(id),
    fields: fields.filter((f) => match(f.name)),
    hand,
  });
  if (name === "stage_piano") {
    return [2, 3, 4, 5, 6].map((octave) => {
      // Put the top C with the last complete octave.
      const group = select(
        String(octave),
        (key) => Math.min(+key.at(-1)!, 6) === octave,
      );
      group.name =
        noteName(group.fields[0].name) +
        " – " +
        noteName(group.fields.at(-1)!.name);
      return group;
    });
  }
  function fingers(prefix: string) {
    return digits.map((d) =>
      select(prefix + d, (k) => k.startsWith(prefix + d + "_"), prefix),
    );
  }
  if (name === "wheeled_humanoid") {
    const arms = (side: string) =>
      select(
        side + "_arm",
        (k) =>
          k.startsWith(side + "_") &&
          !/_(wheel|steer)$/.test(k) &&
          !digits.includes(k.split("_")[1]),
      );
    return [
      select("head_and_torso", (k) => !/^(left|right)_/.test(k)),
      arms("left"),
      arms("right"),
      ...fingers("left_"),
      ...fingers("right_"),
      select("wheels", (k) => /_(wheel|steer)$/.test(k)),
    ];
  }
  if (fields.some((j) => j.name === "index_mcp")) {
    const arm = select("arm", (k) => !digits.includes(k.split("_")[0]));
    return arm.fields.length ? [arm, ...fingers("")] : fingers("");
  }
  return [];
}
