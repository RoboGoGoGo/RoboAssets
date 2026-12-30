"use client";
import { useEffect, useRef, useState } from "react";
import {
  decodeTrials,
  workcell,
  taskView,
  releaseCell,
} from "../../../src/kitchenTasks";
import "../kitchens.css";
import { CameraPanel } from "../../../src/CameraPanel";
import { observe, type Observer } from "../../../src/observation";

type Bundle = ReturnType<typeof decodeTrials>;
function Replay({ bundle, id }: { bundle: Bundle; id: string }) {
  const [observer, setObserver] = useState<Observer>();
  const trial = bundle.trials[id];
  const [index, seek] = useState(0),
    [playing, play] = useState(false);
  const end = trial.frames.length - 1,
    frame = trial.frames[index];
  const canvas = useRef<HTMLCanvasElement>(null);
  const pose = useRef<(n: number) => void>(() => {});
  const [message, status] = useState("Loading recording…");
  useEffect(() => {
    let done = false;
    let cleanup = () => {};
    workcell(bundle, trial)
      .then((cell) => {
        if (done) return releaseCell(cell);
        cleanup = () => releaseCell(cell);
        const view = taskView(canvas.current!, cell, jump);
        setObserver(observe(cell.group, trial.item, true, view.paint));
        pose.current = (n) => {
          cell.pose(n);
          view.paint();
        };
        status("");
        cleanup = () => {
          view.dispose();
          releaseCell(cell);
        };
      })
      .catch(() => {
        if (!done)
          status(
            "3D unavailable. Use the timeline to inspect the contact results.",
          );
      });
    return () => {
      done = true;
      cleanup();
    };
  }, [trial, bundle]);
  useEffect(() => pose.current(index), [index, message]);
  useEffect(() => {
    if (!playing) return;
    const timer = setInterval(() => seek((n) => Math.min(n + 1, end)), 40);
    return () => clearInterval(timer);
  }, [playing, end]);
  useEffect(() => {
    if (index === end) play(false);
  }, [index, end]);
  function jump(n: number) {
    play(false);
    seek(n);
  }
  return (
    <div className="kitchen-work">
      <section aria-label={trial.title}>
        <div className="kitchen-stage">
          <canvas
            ref={canvas}
            aria-label={trial.title}
            aria-describedby={observer ? "replay-help" : undefined}
          />
          {message && <span>{message}</span>}
        </div>
        {observer && (
          <p id="replay-help" className="scene-help">
            Drag the blue fingers or object left or right to scrub the
            recording. Tap to advance one phase. Drag elsewhere to orbit.
          </p>
        )}
        <div className="kitchen-info">
          <strong>
            {frame[0]} · {frame[1].toFixed(2)} /{" "}
            {trial.frames[end][1].toFixed(2)} s
          </strong>
          <span>
            {frame[16] ? "Both fingers in contact" : "No two-sided grip"}
          </span>
        </div>
        <label>
          Playback position
          <input
            type="range"
            aria-valuetext={`${frame[0]}, ${frame[1].toFixed(2)} seconds`}
            min={0}
            max={end}
            value={index}
            onChange={(e) => jump(+e.target.value)}
          />
        </label>
        <div className="kitchen-fields">
          <button
            className="btn primary"
            onClick={() => {
              if (index === end) seek(0);
              play(!playing);
            }}
          >
            {playing ? "Pause" : "Play"}
          </button>
          <button className="btn" onClick={() => jump(0)}>
            Rewind
          </button>
        </div>
        <div className="kitchen-fields" role="group" aria-label="Jump to phase">
          <strong>Jump to phase</strong>
          {trial.frames.map(
            ([name], i) =>
              (i === 0 || trial.frames[i - 1][0] !== name) && (
                <button
                  className="btn"
                  key={i}
                  aria-current={frame[0] === name ? "step" : undefined}
                  onClick={() => jump(i)}
                >
                  {name}
                </button>
              ),
          )}
        </div>
        <CameraPanel
          observer={observer}
          revision={index}
          context={{ id, index, frame }}
        />
      </section>
      <aside>
        <h2>{trial.title}</h2>
        <p>
          The blue pads are the gripper fingers. They move the object through
          contact and friction. A separate motor moves the door or drawer.
        </p>
        <h2>Recorded result · {trial.success ? "Passed" : "Failed"}</h2>
        {trial.door_angle_at_rest != null && (
          <p>
            Final door angle{" "}
            {((trial.door_angle_at_rest * 180) / Math.PI).toFixed(2)}° from
            closed
          </p>
        )}
        <p>Peak lift {(trial.lift * 1000).toFixed(1)} mm</p>
        <p>Two-sided grip while lifted {trial.held.toFixed(2)} s</p>
        <p>Final position error {(trial.error * 1000).toFixed(2)} mm</p>
        <p>
          These measurements cover the full recording. The simulation uses
          simplified collision shapes and omits the robot arm and mobile base.
        </p>
      </aside>
    </div>
  );
}
export default function KitchenReplays() {
  const [bundle, set] = useState<Bundle>(),
    [id, select] = useState("milk"),
    [error, fail] = useState(false);
  useEffect(() => {
    const abort = new AbortController();
    fetch("/kitchen-tasks.zip", { signal: abort.signal })
      .then((r) => r.arrayBuffer())
      .then((b) => {
        if (!abort.signal.aborted) set(decodeTrials(new Uint8Array(b)));
      })
      .catch(() => {
        if (!abort.signal.aborted) fail(true);
      });
    return () => abort.abort();
  }, []);
  return (
    <main className="kitchen-designer">
      <a className="back" href="/?section=downloads">
        ← Downloads
      </a>
      <header>
        <div className="replay-intro">
          <h1>Kitchen gripper replays</h1>
          <p>
            Each recording shows a single station simulated in MuJoCo. Playback
            is independent of your room and robot settings.
          </p>
        </div>
        {bundle && (
          <label className="replay-picker">
            Recording
            <select value={id} onChange={(e) => select(e.target.value)}>
              {Object.entries(bundle.trials).map(([k, r]) => (
                <option key={k} value={k}>
                  {r.title}
                </option>
              ))}
            </select>
          </label>
        )}
      </header>
      {bundle ? (
        <Replay bundle={bundle} id={id} key={id} />
      ) : error ? (
        "Could not load recordings."
      ) : (
        "Loading recordings…"
      )}
    </main>
  );
}
