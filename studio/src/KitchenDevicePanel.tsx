import { useEffect, useMemo, useState } from "react";
import {
  advance,
  initial,
  pose,
  press,
  readout,
  type Device,
  type Positions,
} from "../../browser/devices";
import { kitchenLabel } from "./kitchen";

export function useKitchenDevice(
  device: Device | undefined,
  action: string,
  amount: number,
) {
  const [state, set] = useState(initial);
  const prefix = device?.id + " / ";
  const joint = action.startsWith(prefix) ? action.slice(prefix.length) : "";
  const position = joint ? amount : 0;
  const q = useMemo<Positions>(
    () => (joint ? { [joint]: position } : {}),
    [joint, position],
  );
  useEffect(() => set(initial()), [device]);
  useEffect(() => {
    if (!device || !state.running) return;
    let last = performance.now();
    const tick = () => {
      const now = performance.now();
      const dt = (now - last) / 1000;
      last = now;
      set((s) => advance(device, s, dt, q));
    };
    tick();
    const timer = setInterval(tick, device.kind === "motor" ? 80 : 250);
    return () => clearInterval(timer);
  }, [device, q, state.running]);
  // Only update the 3D pose when a moving control changes. A running
  // compressor or volume reading can refresh the panel independently.
  const positionState = device?.kind === "motor" ? state : undefined;
  const running = state.running;
  const levels = useMemo(() => {
    const output: Positions = {};
    if (device && running && device.kind !== "chill") {
      const current = positionState ?? { ...initial(), running };
      for (const [name, value] of Object.entries(pose(device, current, q)))
        output[prefix + name] = value;
    }
    return output;
  }, [device, running, positionState, q, prefix]);
  if (!device) return;
  return {
    levels,
    panel: (
      <div
        className="kitchen-fields"
        role="group"
        aria-label={kitchenLabel(device.id)}
      >
        <span>
          <strong>{kitchenLabel(device.id)}</strong> ·{" "}
          {readout(device, state, q)}
          {state.message && " · " + state.message}
        </span>
        {device.actions.map((key) => (
          <button
            key={key}
            className="btn"
            disabled={
              key === "Stop"
                ? !state.running
                : key === device.start && state.running
            }
            onClick={() => set((s) => press(device, s, key, q))}
          >
            {key}
          </button>
        ))}
        <button className="btn" onClick={() => set(initial())}>
          Reset cycle
        </button>
      </div>
    ),
  };
}
