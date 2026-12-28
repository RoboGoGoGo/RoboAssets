"use client";
import { useState, useEffect, useRef } from "react";
import { strToU8, zipSync } from "fflate";
import {
  defaults,
  resolutions,
  frustumGuide,
  neutral,
  parseSettings,
  type Adjustment,
  type Observer,
  type Settings,
} from "./observation.ts";
import {
  cameraGrid,
  imagePixels,
  type Capture,
  type GridCapture,
} from "./sensorFrame.ts";
import "./cameraPanel.css";

function save(name: string, bytes: Uint8Array) {
  const url = URL.createObjectURL(new Blob([bytes.slice()]));
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
}
const json = (v: unknown) => strToU8(JSON.stringify(v, null, 2));
function exportFrames(
  frames: Record<string, Capture>,
  settings: Settings,
  context: unknown,
) {
  const files: Record<string, Uint8Array> = {
    "cameras.json": json(settings),
    "scene.json": json(context),
  };
  for (const [name, c] of Object.entries(frames)) {
    const prefix = name + "/";
    files[prefix + "frame.json"] = json({
      target: c.target,
      instances: c.names,
      metrics: c.metrics,
      ...c.calibration,
    });
    files[prefix + "depth_m.f32"] = new Uint8Array(c.depth.buffer);
    files[prefix + "instances.u32"] = new Uint8Array(c.instance.buffer);
    const canvas = document.createElement("canvas");
    canvas.width = c.calibration.width;
    canvas.height = c.calibration.height;
    canvas
      .getContext("2d")!
      .putImageData(new ImageData(c.color, canvas.width), 0, 0);
    files[prefix + "rgb.png"] = Uint8Array.from(
      atob(canvas.toDataURL().split(",")[1]),
      (s) => s.charCodeAt(0),
    );
  }
  save("observations.zip", zipSync(files, { level: 1 }));
}
function Feed({
  frame,
  mode,
  name,
  select,
  selected,
}: {
  frame: Capture;
  mode: string;
  name: string;
  select: () => void;
  selected: boolean;
}) {
  const canvas = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const el = canvas.current!;
    el.getContext("2d")!.putImageData(
      new ImageData(imagePixels(frame, mode), el.width),
      0,
      0,
    );
  }, [frame, mode]);
  const m = frame.metrics;
  return (
    <button
      type="button"
      className="sensor-feed"
      aria-pressed={selected}
      onClick={select}
    >
      <canvas
        ref={canvas}
        width={frame.calibration.width}
        height={frame.calibration.height}
        aria-label={name + " " + mode}
      />
      <strong>{name}</strong>
      <span>
        {m.pixels} target px · {(100 * m.coverage).toFixed(2)}% of image
      </span>
      <span>
        {!m.projected
          ? "Outside view or too small"
          : !m.pixels
            ? "Fully occluded"
            : (m.occlusion! * 100).toFixed(1) + "% occluded"}{" "}
        · {m.gripper} finger px
      </span>
      {!!m.collisions.length && (
        <b>Lens intersects or is within 18 mm of {m.collisions.join(", ")}</b>
      )}
    </button>
  );
}

const controls: [keyof Adjustment, string, number, number, number][] = [
  ["x", "Right (m)", -5, 5, 0.01],
  ["y", "Up (m)", -5, 5, 0.01],
  ["z", "Forward (m)", -5, 5, 0.01],
  ["yaw", "Yaw (°)", -180, 180, 1],
  ["pitch", "Pitch (°)", -90, 90, 1],
  ["fov", "Vertical FOV (°)", 15, 130, 1],
];
type Props = { observer?: Observer; revision: unknown; context: unknown };
export function CameraPanel({ observer, revision, context }: Props) {
  const [open, toggle] = useState(true),
    [guide, show] = useState(false);
  const [mode, channel] = useState("RGB"),
    [config, change] = useState(defaults);
  const [capture, update] = useState<GridCapture>();
  const [error, warn] = useState("");
  const active = observer?.targets.includes(config.target)
    ? config.target
    : (observer?.first ?? "");
  const { width, seed, adjust: offsets } = config;
  const grid = useRef<ReturnType<typeof cameraGrid> | null>(null);
  useEffect(() => {
    if (!observer || !open) {
      update(undefined);
      return;
    }
    const renderer = cameraGrid(
      observer,
      { ...defaults, target: active, width, seed, adjust: offsets },
      update,
    );
    grid.current = renderer;
    return () => {
      renderer.cancel();
      grid.current = null;
    };
  }, [observer, open, active, width, seed, offsets]);
  useEffect(() => {
    grid.current?.request(revision, context);
  }, [observer, open, active, width, seed, offsets, revision]);
  const options = capture?.fovs ?? {};
  const selected =
    capture && !capture.frames[config.camera] ? defaults.camera : config.camera;
  useEffect(() => {
    if (!observer || !open || !guide || !capture) return;
    const dispose = frustumGuide(
      observer.root,
      capture.frames[selected].camera,
    );
    observer.refresh?.();
    return () => {
      dispose();
      observer.refresh?.();
    };
  }, [observer, open, guide, capture, selected]);
  if (!observer) return null;
  // An onboard calibration may outlive the robot while editing a room.
  // Only export adjustments for the cameras in this capture.
  const settings = {
    ...config,
    target: active,
    camera: selected,
    adjust: Object.fromEntries(
      Object.entries(offsets).filter(([key]) => Object.hasOwn(options, key)),
    ),
  };
  const current =
    capture &&
    capture.revision === revision &&
    capture.settings.target === active &&
    capture.settings.width === width &&
    capture.settings.seed === seed &&
    capture.settings.adjust === offsets;
  const targets = new Set([observer.first]);
  if (observer.targets.includes("whole_milk")) targets.add("whole_milk");
  for (const name of observer.targets) targets.add(name);
  const delta = config.adjust[selected] ?? neutral;
  function edit(patch: Partial<Settings>) {
    change({ ...config, target: active, camera: selected, ...patch });
    warn("");
  }
  function adjust(patch: Partial<Adjustment>) {
    edit({ adjust: { ...config.adjust, [selected]: { ...delta, ...patch } } });
  }
  return (
    <details
      open={open}
      className="camera-panel"
      onToggle={(e) => toggle(e.currentTarget.open)}
    >
      <summary>VLA cameras</summary>
      {open && (
        <>
          <div
            className="sensor-presets"
            role="group"
            aria-label="Camera resolution"
          >
            {Object.entries(resolutions).map(([name, w]) => (
              <button
                className="btn"
                key={name}
                type="button"
                aria-pressed={width === w}
                onClick={() => edit({ width: w })}
              >
                {name} · {w} × {(w * 5) / 8}
              </button>
            ))}
            {width !== resolutions.Demo && width !== resolutions.VLA && (
              <span>
                Loaded · {width} × {(width * 5) / 8}
              </span>
            )}
            <span>
              {!capture
                ? "Rendering cameras…"
                : !current
                  ? "Updating…"
                  : `${Object.keys(capture.frames).length} cameras`}
            </span>
          </div>
          <div className="sensor-grid" aria-busy={!current}>
            {Object.entries(capture?.frames ?? {}).map(([name, frame]) => (
              <Feed
                key={name}
                frame={frame}
                name={name}
                mode={mode}
                selected={name === selected}
                select={() => edit({ camera: name })}
              />
            ))}
          </div>
          <div className="sensor-controls">
            <label>
              Target
              <select
                value={active}
                onChange={(e) => edit({ target: e.target.value })}
              >
                {Array.from(targets, (k) => (
                  <option value={k} key={k}>
                    {k.replaceAll("_", " ")}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Channel
              <select value={mode} onChange={(e) => channel(e.target.value)}>
                {["RGB", "Depth", "Segmentation"].map((k) => (
                  <option key={k}>{k}</option>
                ))}
              </select>
            </label>
          </div>
          <div className="sensor-buttons">
            <button
              className="btn"
              aria-pressed={guide}
              onClick={() => show(!guide)}
            >
              {guide ? "Hide" : "Show"} frustum
            </button>
            <button className="btn" onClick={() => change(defaults)}>
              Reset cameras
            </button>
          </div>
          <p>
            Select a view to adjust its camera or show its frustum. All views
            share one pose and use simplified material colors. Brighter depth
            pixels are closer.
          </p>
          <details>
            <summary>Adjust {selected.toLowerCase()} camera</summary>
            <div className="sensor-controls">
              {controls.map(([key, label, min, max, step]) => (
                <label key={key}>
                  {label} ·{" "}
                  {key === "fov"
                    ? delta.fov || options[selected] || 58
                    : delta[key]}
                  <input
                    type="range"
                    min={min}
                    max={max}
                    step={step}
                    value={
                      key === "fov"
                        ? delta.fov || options[selected] || 58
                        : delta[key]
                    }
                    onChange={(e) =>
                      adjust({
                        [key]: Math.max(min, Math.min(max, +e.target.value)),
                      })
                    }
                  />
                </label>
              ))}
            </div>
            <button className="btn" onClick={() => adjust(neutral)}>
              Reset angle and position
            </button>
          </details>
          <div className="sensor-controls">
            <label>
              Variation seed
              <input
                type="number"
                value={config.seed}
                min={0}
                max={2147483647}
                onChange={(e) =>
                  edit({
                    seed: Math.max(
                      0,
                      Math.min(2147483647, Math.floor(+e.target.value)),
                    ),
                  })
                }
              />
            </label>
            <button
              className="btn"
              onClick={() =>
                edit({ seed: 1 + Math.floor(Math.random() * 2147483646) })
              }
            >
              Randomize
            </button>
            <button className="btn" onClick={() => edit({ seed: 0 })}>
              No variation
            </button>
          </div>
          <p>
            Nonzero seeds vary camera position, angle, focal length, lighting,
            exposure and RGB noise. Save the scene recipe separately.
          </p>
          <div className="sensor-buttons">
            <button
              className="btn"
              onClick={() => save("cameras.json", json(settings))}
            >
              Save cameras
            </button>
            <label className="btn">
              Load cameras
              <input
                hidden
                type="file"
                accept=".json"
                onChange={async (e) => {
                  const file = e.target.files?.[0];
                  e.target.value = "";
                  if (file)
                    try {
                      change(
                        parseSettings(
                          JSON.parse(await file.text()),
                          Object.keys(options),
                          observer.targets,
                        ),
                      );
                      warn("");
                    } catch {
                      warn(
                        "Choose a valid camera recipe with a target in this scene.",
                      );
                    }
                }}
              />
            </label>
            <button
              className="btn primary"
              disabled={!current}
              onClick={() =>
                capture &&
                exportFrames(capture.frames, settings, capture.context)
              }
            >
              Export all frames
            </button>
          </div>
          {error && <p role="alert">{error}</p>}
        </>
      )}
    </details>
  );
}
