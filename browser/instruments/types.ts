import type { Positions, State } from "../devices.ts";

// Input geometry and behavior stay beside each other for each instrument.
// "key" is the native momentary joint. Sliders and powered joints use pose.
export type Instrument = {
  id: string;
  kind: string;
  controls: readonly { action: string; part: string; key?: string }[];
  guidance: string;
  emitter?: string;
  press(s: State, action: string, q: Positions): State;
  readout(s: State, q: Positions): string;
  advance?(s: State, seconds: number, q: Positions): State;
  pose?(s: State, q: Positions): Positions;
  move?(s: State, joint: string, value: number): State;
  illuminated?(s: State): boolean;
};
