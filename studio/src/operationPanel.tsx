import { useLayoutEffect, useRef, useState } from "react";
import type { Asset } from "./assets";
import { label } from "./catalog";
import {
  stitchPose,
  toolPose,
  toolLinks,
  travelLimits,
  type Positions,
} from "./operation";

type Props = {
  asset: Asset;
  sewingView: (scope: "machine" | "needle" | "all") => void;
  fractions: Positions;
  move: (positions: Positions) => void;
};
export function OperationPanel({ asset, fractions, move, sewingView }: Props) {
  const sewing = asset.name.endsWith("_sewing_desk");
  const [active, setActive] = useState(false);
  const frame = useRef(0);
  const last = useRef(fractions);
  const limits = travelLimits(asset.name);
  function stop() {
    cancelAnimationFrame(frame.current);
    setActive(false);
  }
  useLayoutEffect(() => () => cancelAnimationFrame(frame.current), []);
  useLayoutEffect(() => {
    if (last.current !== fractions) stop();
  }, [fractions]);
  function run(one = false) {
    stop();
    setActive(true);
    const start = performance.now();
    const turns = one
      ? 1
      : Math.ceil(
          ((1 - (fractions.fabric_feed ?? 0)) * 60) /
            (2 + 3 * (fractions.stitch_length ?? 0)),
        );
    const duration = sewing ? (one ? 1050 : turns * 350) : 2400;
    function play(now: number) {
      const t = Math.min(1, Math.max(0, (now - start) / duration));
      const next = sewing
        ? stitchPose(fractions, turns * t)
        : toolPose(asset.joints, fractions, t);
      last.current = next;
      move(next);
      if (t < 1) frame.current = requestAnimationFrame(play);
      else setActive(false);
    }
    frame.current = requestAnimationFrame(play);
  }
  const done = (fractions.fabric_feed ?? 0) >= 1;
  return (
    <div className="operation">
      <div className="robot-poses">
        {active ? (
          <button className="btn" onClick={stop}>
            Stop
          </button>
        ) : sewing ? (
          <>
            <button className="btn" disabled={done} onClick={() => run()}>
              Sew seam
            </button>
            <button className="btn" disabled={done} onClick={() => run(true)}>
              One stitch
            </button>
            <button
              className="btn"
              onClick={() =>
                move({
                  ...fractions,
                  needle: 0,
                  handwheel: 0,
                  presser_foot: 1,
                  fabric_feed: 0,
                  sewn: 0,
                  thread_spool: 0,
                })
              }
            >
              Reload fabric
            </button>
          </>
        ) : (
          <button className="btn" onClick={() => run()}>
            Run cycle
          </button>
        )}
      </div>
      {sewing ? (
        <>
          <div className="robot-poses" role="group" aria-label="Sewing views">
            <button className="btn" onClick={() => sewingView("needle")}>
              Needle view
            </button>
            <button className="btn" onClick={() => sewingView("machine")}>
              Machine view
            </button>
            <button className="btn" onClick={() => sewingView("all")}>
              Whole desk
            </button>
          </div>
          <p>
            Move the machine on the desk. Sew with the foot down or reload with
            the foot raised. The seam is a visual guide.
          </p>
          <div className="sliders">
            {(
              [
                [
                  "machine_x",
                  "Move machine sideways",
                  limits.left,
                  limits.right,
                ],
                ["machine_front", "Pull machine forward", 0, limits.forward],
              ] as const
            ).map(([key, title, min, max]) => (
              <label key={key} className="joint">
                <span>{title}</span>
                <output>{fractions[key] ?? 0} mm</output>
                <input
                  type="range"
                  min={min}
                  max={max}
                  value={fractions[key] ?? 0}
                  onChange={(e) =>
                    move({ ...fractions, [key]: Number(e.target.value) })
                  }
                  aria-label={title}
                />
              </label>
            ))}
          </div>
        </>
      ) : (
        <p>
          {toolLinks(asset.joints)
            .map((j) => label(j.name))
            .join(" · ")}
          . Adjust each link below.
        </p>
      )}
    </div>
  );
}
