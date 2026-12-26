// Training cabinet. Studio drives the catch, L2 enforces the mechanical latch.
import type { Positions, State } from "./devices.ts";

export const cabinetKeys: Record<string, string> = {
  one: "1",
  two: "2",
  three: "3",
  four: "4",
  clear: "Erase",
  lock: "Lock",
};
export function moveDoor(state: State, fraction: number): State {
  if (!state.hold) return { ...state, message: "Enter 314 first" };
  return { ...state, value: fraction, message: "" };
}

export function cabinetPress(s: State, key: string): State {
  if (key === "Open / close") return moveDoor(s, s.value > 0 ? 0 : 1);
  if (key === "Lock") {
    if (s.value > 0) return { ...s, message: "Close the door first" };
    return { ...s, hold: false, text: "" };
  }
  if (key === "Erase") return { ...s, text: "" };
  if (s.hold) return { ...s, message: "Already unlocked" };
  const text = s.text + key;
  if (text.length < 3) return { ...s, text };
  return {
    ...s,
    text: "",
    hold: text === "314",
    message: text === "314" ? "Pull the handle" : "Try again",
  };
}
export function cabinetPose(s: State, down: string): Positions {
  const out: Positions = {
    door: s.hold ? s.value : 0,
    release: Number(s.hold),
  };
  for (const name of Object.keys(cabinetKeys))
    out[name] = Number(down === name + "_key");
  return out;
}
export function cabinetReadout(s: State) {
  if (s.hold) return s.value > 0 ? "OPEN" : "READY";
  return s.text ? s.text.padEnd(3, "_") : "LOCKED";
}
