import {
  accessible,
  handling,
  racks,
  washTime,
  washView,
} from "../../browser/wash";
import type { Positions, State } from "../../browser/devices";

export function DishwasherPanel({
  state,
  q,
  run,
  toggle,
}: {
  state: State;
  q: Positions;
  run: (command: string) => void;
  toggle: (name: string) => void;
}) {
  const wash = washView(state);
  const seconds = washTime(state);
  const cutaway = wash.interior ? "Show exterior" : "Show interior";
  return (
    <div className="dishwasher-panel">
      <div>
        {state.source || "Normal"} · {Math.ceil(seconds - state.elapsed)} s left
        {wash.spraying && " · Spraying"}
      </div>
      <progress
        aria-label="Cycle progress"
        value={state.elapsed}
        max={seconds}
      />
      <div className="robot-poses">
        <button className="btn" onClick={() => toggle("door")}>
          {q.door >= 0.5 ? "Close door" : "Open door"}
        </button>
        <button
          className="btn"
          disabled={q.door > 0}
          onClick={() => run(cutaway)}
        >
          {cutaway}
        </button>
      </div>
      {racks.map((r) => {
        const load = wash[r];
        const action = handling(r, load.loaded);
        const percent = Math.floor(
          Math.min(load.washed, load.rinsed) * 100 + 1e-6,
        );
        const condition =
          load.washed < 0.999999
            ? load.washed > 0
              ? Math.floor(load.washed * 100) + "% washed"
              : "Soiled"
            : percent < 100
              ? percent + "% rinsed"
              : "Clean";
        return (
          <div key={r}>
            <div className="robot-poses">
              <button className="btn" onClick={() => toggle(r)}>
                {q[r] >= 0.5 ? "Retract" : "Extend"} {r.replace("_", " ")}
              </button>
              <button
                className="btn"
                disabled={!accessible(r, q)}
                onClick={() => run(action)}
              >
                {action}
              </button>
            </div>
            <span>
              {load.loaded ? "In rack" : "Outside"} · {condition} ·{" "}
              {load.wet < 1e-6 ? "Dry" : Math.round(100 * load.wet) + "% wet"}
            </span>
          </div>
        );
      })}
      <p>
        Extend a rack to move its dishes. Close the door to seat both racks. Run
        wash resumes a paused cycle.
      </p>
    </div>
  );
}
