import type { Positions, State } from "./devices.ts";

export const hatchKeys: Record<string, string> = {
  front_up: "Raise front",
  front_down: "Lower front",
  rear_up: "Raise rear",
  rear_down: "Lower rear",
  front_halt: "Stop",
  rear_halt: "Stop",
};

// The source identifies the only leaf allowed away from its closed stop.
function blocked(s: State, side: string) {
  return (s.value > 0 || s.running) && s.source !== side;
}
export function hatchPress(s: State, key: string): State {
  if (key === "Stop") return { ...s, running: false, message: "Stopped" };
  const [direction, side] = key.split(" ");
  if (blocked(s, side))
    return { ...s, message: "Close the " + s.source + " first" };
  const running = direction === "Raise" ? s.value < 1 : s.value > 0;
  return { ...s, running, source: side, mode: direction };
}

export function slideHatch(s: State, side: string, value: number): State {
  if (blocked(s, side))
    return { ...s, message: "Close the " + s.source + " first" };
  return { ...s, running: false, source: side, value, message: "" };
}

export function moveHatch(s: State, dt: number): State {
  if (dt === 0) return s;
  const delta = dt / 2;
  const value =
    s.mode === "Raise"
      ? Math.min(1, s.value + delta)
      : Math.max(0, s.value - delta);
  return { ...s, value, running: value > 0 && value < 1 };
}
export function hatchPose(s: State, down: string): Positions {
  const out: Positions = { front: 0, rear: 0 };
  if (s.source) out[s.source] = s.value;
  for (const key of Object.keys(hatchKeys))
    out[key] = Number(down === key + "_cap");
  return out;
}
export function hatchReadout(s: State) {
  if (!s.value && !s.running) return "SHUT";
  const side = s.source === "front" ? "F" : "R";
  return (
    side + " " + (s.value === 1 ? "OPEN" : Math.round(s.value * 100) + "%")
  );
}
