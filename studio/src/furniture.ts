import type { Asset } from "./assets.ts";
import { category, type Item } from "./catalog.ts";

export function furnitureControls(item: Item, asset?: Asset) {
  if (
    item.kind !== "model" ||
    (category(item) !== "furniture" &&
      item.family !== "refrigerators" &&
      ![
        "oven",
        "sink",
        "microwave",
        "dishwasher",
        "refrigerator",
        "espresso_machine",
        "electric_kettle",
        "waffle_iron",
        "sandwich_press",
        "rice_cooker",
      ].includes(item.name)) ||
    !asset?.model ||
    asset.rig
  )
    return [];
  const visible = new Set(
    asset.model.parts.filter((p) => p.visible).map((p) => p.name),
  );
  return asset.joints.filter(
    (j) =>
      /^(?:(?:left_|right_)?door|door_right|freezer(?:_right)?|portafilter|water_tank|steam_wand|spout|cold|hot|upper_rack|lower_rack|(?:pedestal_)?drawer|bin|basket|slider?|desktop|board|rest|tilt|lift|lid|drop|open|pullout|pull)(?:_\d+)*$/.test(
        j.name,
      ) && j.members.some((m) => visible.has(m)),
  );
}

export function motionLabel(name: string, closing: boolean) {
  if (name === "hot" || name === "cold")
    return closing ? "Turn off" : "Turn on";
  if (name === "spout") return closing ? "Return" : "Swing";
  if (name === "water_tank") return closing ? "Seat" : "Remove";
  if (name === "portafilter") return closing ? "Lock" : "Unlock";
  if (name === "steam_wand") return closing ? "Return" : "Swing out";
  if (name === "board" || name === "rest") return closing ? "Raise" : "Lower";
  if (name.startsWith("desktop")) return closing ? "Lower" : "Raise";
  return closing ? "Close" : "Open";
}

export function interpolate(from: number, to: number, progress: number) {
  const f = Math.min(1, Math.max(0, progress));
  return from + (to - from) * f * f * (3 - 2 * f);
}
