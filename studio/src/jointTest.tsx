import { useLayoutEffect, useMemo, useRef, useState } from "react";
import type { Asset } from "./assets";
import { noteName } from "./controlGroups";
import { label } from "./catalog";
import { dt, mechanism } from "./fixture";

type Positions = Record<string, number>;
type Props = {
  asset: Asset;
  behavior: string | null;
  fractions: Positions;
  commanded: Positions;
  move: (fractions: Positions) => void;
};

export function JointTest({
  asset,
  behavior,
  fractions,
  commanded,
  move,
}: Props) {
  const [index, setIndex] = useState(0);
  const [effort, setEffort] = useState<string>();
  const [progress, setProgress] = useState("");
  const joints = asset.model!.joints;
  const joint = joints[index];
  const drive = useMemo(
    () => mechanism(asset, behavior, joint),
    [asset, behavior, joint],
  );
  const request = useRef(0);
  const last = useRef(commanded);
  const value = effort ?? String(drive.suggested);
  const locked =
    behavior === "latched" &&
    joint.name === "door" &&
    !(fractions.door > 0) &&
    !(fractions.release >= 0.65);
  function stop() {
    cancelAnimationFrame(request.current);
    setProgress("");
  }
  useLayoutEffect(() => () => cancelAnimationFrame(request.current), []);
  // A slider or Reset supersedes the simulation. Device feedback derives
  // a fresh display pose from each command, even when no joint changed.
  useLayoutEffect(() => {
    if (commanded !== last.current) stop();
  }, [commanded]);
  function run(force: number) {
    stop();
    let state = { q: (fractions[joint.name] ?? 0) * joint.travel, v: 0 };
    let step = 0;
    const start = performance.now();
    function animate(now: number) {
      const target = Math.min(1000, Math.floor((now - start) / (dt * 1000)));
      while (step < target) {
        state = drive.step(state.q, state.v, step < 125 ? force : 0);
        step++;
      }
      const next = { ...fractions };
      for (const name of drive.names) next[name] = state.q / joint.travel;
      last.current = next;
      move(next);
      setProgress(
        (step * dt).toFixed(2) +
          " s · " +
          state.v.toFixed(3) +
          (joint.pivot ? " rad/s" : " m/s"),
      );
      if (step < 1000) request.current = requestAnimationFrame(animate);
    }
    request.current = requestAnimationFrame(animate);
  }
  return (
    <details
      className="joint-test"
      onToggle={(e) => {
        if (!e.currentTarget.open) stop();
      }}
    >
      <summary>Joint physics</summary>
      <div>
        <label>
          Joint
          <select
            value={index}
            onChange={(e) => {
              stop();
              setEffort(undefined);
              setIndex(Number(e.target.value));
            }}
          >
            {joints.map((j, i) => (
              <option key={j.name} value={i}>
                {asset.name === "stage_piano"
                  ? noteName(j.name)
                  : label(j.name)}
              </option>
            ))}
          </select>
        </label>
        <label>
          {joint.pivot ? "Torque (N·m)" : "Force (N)"}
          <input
            type="number"
            step="any"
            min={0}
            max={1e6}
            value={value}
            onChange={(e) => setEffort(e.target.value)}
          />
        </label>
      </div>
      <p>
        {locked
          ? "Move Release to at least 65% to unlock the door."
          : "Apply a 0.25 s pulse, or release from the current pose. Other independent joints stay fixed."}
      </p>
      <div>
        {[-1, 1, 0].map((sign) => (
          <button
            key={sign}
            type="button"
            className="btn"
            disabled={
              locked ||
              (sign !== 0 && !(Number(value) > 0 && Number(value) <= 1e6))
            }
            onClick={() => run(sign === 0 ? 0 : sign * Number(value))}
          >
            {sign === 0 ? "Release" : sign === 1 ? "+ Pulse" : "− Pulse"}
          </button>
        ))}
      </div>
      <output aria-live="off" aria-label="Joint telemetry">
        {progress}
      </output>
    </details>
  );
}
