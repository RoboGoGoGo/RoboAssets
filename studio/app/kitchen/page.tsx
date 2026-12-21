"use client";
import { useEffect, useRef, useState } from "react";
import {
  ArrowLeft,
  Download,
  Move3d,
  RotateCcw,
  Focus,
  ChevronRight,
} from "lucide-react";
import { display, loadKitchen, views, type View } from "./scene";
import { releaseObject } from "../../src/lighting";
import "./room.css";

type Viewer = ReturnType<typeof display>;
function title(text: string) {
  return text.replaceAll("_", " ").replace(/^./, (a) => a.toUpperCase());
}
export default function Kitchen() {
  const canvas = useRef<HTMLCanvasElement>(null);
  const [viewer, setViewer] = useState<Viewer>();
  const [error, setError] = useState(false);
  const [view, setView] = useState<View>("Kitchen");
  const [step, setStep] = useState(0);
  const [selected, select] = useState(0);
  const [angle, setAngle] = useState(0);
  const [distance, setDistance] = useState({ drive: 0, lift: 0 });
  const [focused, setFocused] = useState(false);
  useEffect(() => {
    const abort = new AbortController();
    let live: Viewer | undefined;
    loadKitchen(abort.signal)
      .then((model) => {
        if (abort.signal.aborted) {
          releaseObject(model.scene);
          return;
        }
        live = display(canvas.current!, model);
        live.move(0);
        setViewer(live);
      })
      .catch((e) => {
        if (!abort.signal.aborted) {
          console.error(e);
          setError(true);
        }
      });
    return () => {
      abort.abort();
      live?.dispose();
    };
  }, []);
  function inspect(v: View) {
    setView(v);
    setFocused(false);
    viewer?.frame(v);
  }
  function move(i: number) {
    if (!viewer) return;
    if (angle !== 0) {
      viewer.fixture(selected, 0);
      setAngle(0);
    }
    setDistance(viewer.move(i));
    setStep(i);
  }
  function open(i: number, u: number) {
    if (!viewer) return;
    if (step !== 0) move(0);
    viewer.fixture(i, u);
    select(i);
    setAngle(u);
  }
  const part = viewer?.fixtures[selected];
  const last = (viewer?.poses.length ?? 1) - 1;
  return (
    <main className="kitchen">
      <header>
        <a href="/?section=environments">
          <ArrowLeft size={17} />
          RoboAssets Studio
        </a>
        <span>/</span>Home kitchen
        <a className="download" href="/home_kitchen.zip" download>
          <Download size={16} />
          Download assets
        </a>
      </header>
      <div className="workbench">
        <section aria-label="Kitchen model">
          <canvas
            ref={canvas}
            aria-label="Orbit the furnished kitchen with the mobile Panda"
          />
          <nav>
            {views.map((v) => (
              <button
                key={v}
                aria-pressed={v === view && !focused}
                onClick={() => inspect(v)}
              >
                {v}
              </button>
            ))}
          </nav>
          {!viewer && (
            <strong role="status">
              {error
                ? "Could not load the kitchen. Check WebGL and reload."
                : "Loading the kitchen…"}
            </strong>
          )}
          <div className="hint">
            <Move3d size={16} />
            Drag to orbit · Scroll to zoom · Right-drag to pan
          </div>
        </section>
        <aside>
          <div className="intro">
            <small>RoboAssets / Kitchen</small>
            <h1>Mobile Panda</h1>
            <p>
              One seven-axis arm, a parallel gripper and a height-adjustable
              wheeled base.
            </p>
          </div>
          <fieldset disabled={!viewer}>
            <div className="group">
              <h2>Approach the mug</h2>
              <button
                aria-label="Reset scene"
                title="Reset scene"
                onClick={() => {
                  open(0, 0);
                  move(0);
                  inspect("Kitchen");
                }}
              >
                <RotateCcw size={16} />
              </button>
            </div>
            <div className="steps">
              {viewer?.poses.map(({ title }, i) => (
                <button
                  key={title}
                  aria-pressed={Math.round(step) === i}
                  onClick={() => move(i)}
                >
                  <span>{i + 1}</span>
                  {title}
                  <ChevronRight size={15} />
                </button>
              ))}
            </div>
            <input
              type="range"
              aria-label="Robot approach"
              value={step}
              min={0}
              max={last}
              step={0.01}
              onChange={(e) => move(+e.target.value)}
            />
            <div className="values">
              <span>
                Drive <b>{distance.drive} mm</b>
              </span>
              <span>
                Lift <b>{distance.lift} mm</b>
              </span>
            </div>
          </fieldset>
          <fieldset disabled={!viewer}>
            <div className="group">
              <h2>Inspect a fixture</h2>
              <button
                title="Focus camera"
                aria-label="Focus camera"
                onClick={() => {
                  if (part) {
                    setFocused(true);
                    viewer?.focus(part.instance);
                  }
                }}
              >
                <Focus size={18} />
              </button>
            </div>
            <select
              aria-label="Fixture joint"
              value={selected}
              onChange={(e) => {
                const i = +e.target.value;
                open(i, 0);
                if (focused && viewer)
                  viewer.focus(viewer.fixtures[i].instance);
              }}
            >
              {viewer?.fixtures.map((f, i) => (
                <option key={i} value={i}>
                  {title(f.instance)} · {title(f.name)}
                </option>
              ))}
            </select>
            <input
              aria-label="Fixture travel"
              type="range"
              value={angle}
              min={0}
              max={1}
              step={0.01}
              onChange={(e) => open(selected, +e.target.value)}
            />
            <div className="values">
              <span>Travel</span>
              <b>
                {part
                  ? part.pivot
                    ? Math.round((part.travel * angle * 180) / Math.PI) + "°"
                    : Math.round(part.travel * angle * 1000) + " mm"
                  : "—"}
              </b>
            </div>
          </fieldset>
          <p className="note">
            Kinematic preview. Each fixture moves independently with the robot
            parked. The mug stays on the counter.
          </p>
        </aside>
      </div>
    </main>
  );
}
