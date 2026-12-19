import { useEffect, useState } from "react";
import { Pause, Play, RotateCcw, X } from "lucide-react";
import type { DropFrame } from "./drop";
import type { Viewer } from "./viewer";
import { format } from "./catalog";

type Trial = { frames: DropFrame[]; hz: number };

export function DropPanel({
  viewer,
  exit,
}: {
  viewer: Viewer;
  exit: () => void;
}) {
  const proxy = viewer.proxy!;
  const span = Math.max(...proxy.size);
  const defaultHeight = Math.min(100, Math.round(span * 600));
  const [settings, setSettings] = useState({
    height: defaultHeight / 1000,
    tilt: proxy.size.length === 1 ? 0 : 25,
    friction: 0.6,
  });
  const [trial, setTrial] = useState<Trial>();
  const [failed, setFailed] = useState(false);
  const [index, setIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [rate, setRate] = useState(0.25);
  useEffect(() => {
    let active = true;
    import("./drop")
      .then(async ({ simulateDrop, hz }) => {
        if (!active) return;
        const frames = await simulateDrop(proxy, settings);
        if (active) setTrial({ frames, hz });
      })
      .catch(() => {
        if (active) setFailed(true);
      });
    return () => {
      active = false;
    };
  }, [proxy, settings]);

  const last = trial ? trial.frames.length - 1 : 0;
  const frame = trial?.frames[index];
  useEffect(() => {
    if (frame) viewer.showDrop(frame, settings.height);
  }, [viewer, frame, settings.height]);
  useEffect(() => {
    if (!playing || !trial) return;
    const start = performance.now();
    const tick = (now: number) => {
      const i = Math.min(
        last,
        index + Math.floor((Math.max(0, now - start) * rate * trial.hz) / 1000),
      );
      setIndex(i);
      if (i === last) setPlaying(false);
      else request = requestAnimationFrame(tick);
    };
    let request = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(request);
  }, [playing, trial, last, rate]);
  function seek(i: number) {
    setPlaying(false);
    setIndex(i);
  }
  const shape = ["", "Sphere", "Cylinder", "Box"][proxy.size.length];
  const heights = [0.25, 0.5, 1, 2].map((n) => Math.round(span * n * 1000));
  heights.push(defaultHeight);
  return (
    <div className="drop-panel" role="group" aria-label="Drop test">
      <div>
        <strong>{shape} proxy</strong>
        <span>
          {format(proxy.mass * 1000)} g est. · friction {format(proxy.friction)}
        </span>
        <button
          className="icon"
          aria-label="Exit drop test"
          title="Exit drop test"
          onClick={exit}
        >
          <X size={18} />
        </button>
      </div>
      {failed ? (
        <span role="alert">
          Physics unavailable. Exit to inspect the model.
        </span>
      ) : (
        <>
          <div className="drop-settings">
            {(["height", "tilt", "friction"] as const).map((key) => {
              if (key === "tilt" && proxy.size.length === 1) return null;
              const choices =
                key === "height"
                  ? [...new Set(heights)]
                      .sort((a, b) => a - b)
                      .map((mm) => mm / 1000)
                  : key === "tilt"
                    ? [0, 10, 25, 45, 60, 90]
                    : [0, 0.2, 0.6, 1, 1.2];
              return (
                <label key={key}>
                  {
                    {
                      height: "Height",
                      tilt: "Tilt",
                      friction: "Floor friction",
                    }[key]
                  }
                  <select
                    value={settings[key]}
                    onChange={(e) => {
                      seek(0);
                      setTrial(undefined);
                      setSettings({
                        ...settings,
                        [key]: Number(e.target.value),
                      });
                    }}
                  >
                    {choices.map((v) => (
                      <option key={v} value={v}>
                        {key === "height"
                          ? Math.round(v * 1000) + " mm"
                          : key === "tilt"
                            ? v + "°"
                            : v}
                      </option>
                    ))}
                  </select>
                </label>
              );
            })}
            <label>
              Playback
              <select
                value={rate}
                onChange={(e) => setRate(Number(e.target.value))}
              >
                {[0.1, 0.25, 0.5, 1].map((n) => (
                  <option key={n} value={n}>
                    {n}×
                  </option>
                ))}
              </select>
            </label>
          </div>
          <div>
            <button
              className="btn primary"
              disabled={!trial}
              onClick={() => {
                if (index === last) setIndex(0);
                setPlaying(!playing);
              }}
            >
              {playing ? <Pause size={15} /> : <Play size={15} />}
              {playing
                ? "Pause"
                : index === last && trial
                  ? "Replay"
                  : index
                    ? "Resume"
                    : "Drop"}
            </button>
            <button
              className="icon"
              title="Reset drop"
              aria-label="Reset drop"
              onClick={() => seek(0)}
            >
              <RotateCcw size={16} />
            </button>
            <input
              type="range"
              aria-label="Drop time"
              min={0}
              max={last}
              disabled={!trial}
              value={index}
              onChange={(e) => seek(Number(e.target.value))}
            />
            <output aria-label="Drop telemetry" aria-live="off">
              {frame && trial
                ? (index / trial.hz).toFixed(3) +
                  " s · " +
                  frame.speed.toFixed(2) +
                  " m/s"
                : "Preparing…"}
            </output>
          </div>
        </>
      )}
    </div>
  );
}
