import { useEffect, useMemo, useState } from "react";
import { Pause, Play, RotateCcw, X } from "lucide-react";
import {
  gripDt,
  simulateGrip,
  type GripTarget,
  type GripSettings,
} from "./grip";
import type { Viewer } from "./viewer";
import { padNote } from "./padPaths";

const defaults: Omit<GripSettings, "opening"> = {
  force: 10,
  padFriction: 0.8,
  height: 0.08,
};
const names = {
  open: "Closing",
  blocked: "Too wide",
  holding: "Holding",
  slipping: "Slipped",
  lost: "Contact lost",
  released: "Released",
};

export function GripPanel({
  target,
  path,
  viewer,
  warning,
  exit,
}: {
  target: GripTarget;
  path: string | number | undefined;
  viewer: Viewer;
  warning: string;
  exit: () => void;
}) {
  const checked = typeof path === "number" ? path : undefined;
  const [settings, setSettings] = useState(() => ({
    ...defaults,
    opening: (checked ?? 85) / 1000,
  }));
  const [index, setIndex] = useState(0);
  const [playing, play] = useState(false);
  const { fits, frames, capacity, liftForce } = useMemo(
    () => simulateGrip(target, settings),
    [target, settings],
  );
  const frame = frames[index];
  const last = frames.length - 1;
  const span = target.span * 1000;
  const opening = checked ?? Math.ceil(span) + 10;
  const weight = target.mass * 9.81;
  const required =
    weight / (2 * Math.sqrt(target.friction * settings.padFriction));
  useEffect(() => {
    // Let the parent viewport apply the trial mode before the first frame.
    let active = true;
    queueMicrotask(() => {
      if (active) viewer.showGrip(target, frame, settings);
    });
    return () => {
      active = false;
    };
  }, [viewer, target, frame, settings]);
  useEffect(() => {
    if (!playing) return;
    const start = performance.now();
    let request = requestAnimationFrame(tick);
    function tick(now: number) {
      const i = Math.min(
        last,
        index + Math.max(0, Math.floor((now - start) / (gripDt * 1000))),
      );
      setIndex(i);
      if (i < last) request = requestAnimationFrame(tick);
      else play(false);
    }
    return () => cancelAnimationFrame(request);
    // Start a new clock only on play. Seeking or changing a setting pauses it.
  }, [playing, last]);
  function seek(i: number) {
    play(false);
    setIndex(i);
  }
  function change(key: keyof GripSettings, value: number) {
    seek(0);
    setSettings({ ...settings, [key]: value });
  }
  const liftNewtons = Math.ceil(liftForce);
  const forces = new Set([0, 1, 2, 5, 10, 20, 40, 80, settings.force]);
  if (liftNewtons <= 80) forces.add(liftNewtons);
  return (
    <div className="drop-panel grip-panel" role="group" aria-label="Grip test">
      <div>
        <strong>Grip test</strong>
        <span>
          {span.toFixed(1)} mm span · {Math.round(target.mass * 1000)} g · μ{" "}
          {+target.friction.toFixed(3)}
        </span>
        <button
          className="icon"
          aria-label="Exit grip test"
          title="Exit grip test"
          onClick={exit}
        >
          <X size={18} />
        </button>
      </div>
      <div className="drop-settings">
        <label>
          Opening
          <select
            value={settings.opening}
            onChange={(e) => change("opening", Number(e.target.value))}
          >
            {[...new Set([40, 85, 140, 220, opening, Math.ceil(span) + 10])]
              .sort((a, b) => a - b)
              .map((x) => (
                <option key={x} value={x / 1000}>
                  {x} mm
                </option>
              ))}
          </select>
        </label>
        <label>
          Per jaw
          <select
            value={settings.force}
            onChange={(e) => change("force", Number(e.target.value))}
          >
            {[...forces]
              .sort((a, b) => a - b)
              .map((x) => (
                <option key={x} value={x}>
                  {x} N
                </option>
              ))}
          </select>
        </label>
        <label>
          Pad friction
          <select
            value={settings.padFriction}
            onChange={(e) => change("padFriction", Number(e.target.value))}
          >
            {[0, 0.2, 0.4, 0.6, 0.8, 1, 1.2].map((x) => (
              <option key={x} value={x}>
                {x}
              </option>
            ))}
          </select>
        </label>
        <label>
          Lift
          <select
            value={settings.height}
            onChange={(e) => change("height", Number(e.target.value))}
          >
            {[20, 40, 80, 160].map((x) => (
              <option key={x} value={x / 1000}>
                {x} mm
              </option>
            ))}
          </select>
        </label>
      </div>
      <p role="status">
        {!fits ? (
          <>
            <strong>Too wide.</strong>{" "}
            <button
              className="link-text"
              onClick={() => change("opening", opening / 1000)}
            >
              Open to {opening} mm
            </button>
          </>
        ) : (
          <>
            Vertical capacity {capacity.toFixed(2)} N · weight{" "}
            {weight.toFixed(2)} N ·{" "}
            {Number.isFinite(required)
              ? `static minimum ${required.toFixed(2)} N per jaw`
              : "no traction"}
            {liftNewtons > settings.force && liftNewtons <= 80 && (
              <>
                {" · "}
                <button
                  className="link-text"
                  onClick={() => change("force", liftNewtons)}
                >
                  Try {liftNewtons} N for this lift
                </button>
              </>
            )}
          </>
        )}
      </p>
      <p>
        {warning && <strong>{warning} </strong>}
        {padNote(path, settings.opening)} Guided lift assumes contact and
        ignores tilt.
      </p>
      <div>
        <button
          className="btn"
          disabled={!fits}
          onClick={() => {
            if (index === last) setIndex(0);
            play(!playing);
          }}
        >
          {playing ? <Pause size={14} /> : <Play size={14} />}
          {playing ? "Pause" : index > 0 && index < last ? "Resume" : "Lift"}
        </button>
        <button
          className="icon"
          aria-label="Reset grip test"
          title="Reset grip test"
          onClick={() => seek(0)}
        >
          <RotateCcw size={16} />
        </button>
        <input
          type="range"
          aria-label="Grip test time"
          disabled={!fits}
          min={0}
          max={last}
          value={index}
          onChange={(e) => seek(Number(e.target.value))}
        />
        <output>
          {index === 0 && fits
            ? "Ready"
            : index > 280
              ? names[frames[280].state] + " → Released"
              : names[frame.state]}{" "}
          · {(frame.height * 1000).toFixed(1)} mm
        </output>
      </div>
    </div>
  );
}
