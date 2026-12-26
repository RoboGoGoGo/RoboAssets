import type { Instrument } from "./types.ts";

const wind = [0, 1, 2.5, 4];
export const gale = {
  id: "gale_cup_anemometer",
  kind: "anemometer",
  controls: [
    { action: "Power", part: "power_cap", key: "power" },
    { action: "Wind", part: "wind_cap", key: "wind" },
    { action: "Hold", part: "hold_cap", key: "hold" },
    { action: "Units", part: "units_cap", key: "units" },
  ],
  guidance:
    "Power on and cycle Wind through 1, 2.5, 4 and 0 m/s. Hold freezes the reading while the rotor spins. Drag Rotor to stop the wind and set the angle.",
  press(s, action) {
    if (action === "Power") {
      s.connected = !s.connected;
      s.channel = 0;
      s.hold = false;
    } else if (!s.connected) s.message = "Power on first";
    else if (action === "Wind") s.channel = (s.channel + 1) % wind.length;
    else if (action === "Units") s.shift = !s.shift;
    else if (action === "Hold") {
      s.hold = !s.hold;
      if (s.hold) s.memory = wind[s.channel];
    }
    s.running = s.channel !== 0;
    return s;
  },
  advance(s, seconds) {
    // Nominal calibration of two metres of wind travel per revolution.
    const revs = s.turns + (wind[s.channel] * seconds) / 2;
    return { ...s, turns: revs - Math.floor(revs) };
  },
  readout(s) {
    if (!s.connected) return "OFF";
    const speed = s.hold ? s.memory : wind[s.channel];
    return (
      (s.hold ? "H " : "") +
      (s.shift ? (speed * 3.6).toFixed(1) + " km/h" : speed.toFixed(1) + " m/s")
    );
  },
  move(s, name, value) {
    return name === "rotor"
      ? { ...s, running: false, channel: 0, turns: value }
      : s;
  },
  pose: (s) => ({ rotor: s.turns }),
} as const satisfies Instrument;
