import type { Joint } from "./assets.ts";

export type Positions = Record<string, number>;

export function travelLimits(name: string) {
  return {
    left: -140,
    right: name.startsWith("notions_box_")
      ? 40
      : name.startsWith("hoop_rack_")
        ? 60
        : 140,
    forward: 145,
  };
}

export function toolLinks(joints: Joint[]) {
  return joints.filter(
    (j) => !j.name.startsWith("drawer_") && j.name !== "load_bed",
  );
}

// A press needs the loading bed home before its ram descends. The bed
// returns to the user's position on the upstroke. Storage stays untouched.
export function toolPose(joints: Joint[], start: Positions, t: number) {
  const next = { ...start };
  const press = joints.some((j) => j.name === "load_bed");
  const edge = Math.min(t, 1 - t);
  if (press) {
    const outside = Math.max(0, Math.min(1, 2 - 10 * edge));
    next.load_bed = (start.load_bed ?? 0) * outside;
  }
  for (const j of toolLinks(joints)) {
    const from = start[j.name] ?? 0;
    if (j.pivot) next[j.name] = (from + t) % 1;
    else if (press) {
      // Retract before moving the bed even when starting with a lowered ram.
      next[j.name] =
        from * Math.max(0, 1 - 10 * edge) +
        Math.sin((Math.PI * Math.max(0, edge - 0.2)) / 0.6) ** 2;
    } else {
      // Start from the current position, even if already at the far stop.
      const target = from > 0.5 ? 0 : 1;
      next[j.name] = from + (target - from) * Math.sin(Math.PI * t) ** 2;
    }
  }
  return t === 1 ? start : next;
}

// Feed dogs advance only during the raised part of the stroke. Distances
// are fractions of the swatch's 60 mm travel. The handwheel is cyclic.
export function stitchPose(start: Positions, turns: number) {
  const phase = turns % 1;
  const pitch = (2 + 3 * (start.stitch_length ?? 0)) / 60;
  const progress = Math.min(
    1,
    (start.fabric_feed ?? 0) +
      pitch * (Math.floor(turns) + Math.max(0, (phase - 0.8) * 5)),
  );
  const feed = progress > 1 - 1e-10 ? 1 : progress;
  return {
    ...start,
    handwheel: phase,
    needle: phase < 0.8 ? Math.sin((Math.PI * phase) / 0.8) ** 2 : 0,
    presser_foot: 0,
    thread_spool: Math.min(
      1,
      (start.thread_spool ?? 0) + (feed - (start.fabric_feed ?? 0)),
    ),
    fabric_feed: feed,
    sewn: feed,
  };
}
