import { useEffect, useRef, useState } from "react";
import { Pause, Play, RotateCcw, X } from "lucide-react";
import { plateRise, type ToolTest } from "./toolTests";
import type { SqueezeTest } from "./squeezeTest";
import type { PeelTest } from "./peelTest";
import type { SlideTest } from "./slideTest";

function formatForce(newtons: number) {
  const value = newtons.toFixed(2);
  return value === "-0.00" ? "0.00" : value;
}

export function ToolPanel({
  test,
  frame,
  show,
}: {
  test: ToolTest | SlideTest | PeelTest | SqueezeTest;
  frame: number;
  show: (frame?: number) => void;
}) {
  const [playing, setPlaying] = useState(false);
  const lever = "joint" in test;
  const peel = "specimen" in test;
  const squeeze = "glass" in test;
  const name = squeeze
    ? "Squeeze test"
    : lever
      ? "Lever test"
      : peel
        ? "Peel test"
        : "Slide test";
  const exit = "Exit " + name.toLowerCase();
  const reset = "Reset " + name.toLowerCase();
  const last = test.samples.length - 1;
  const render = useRef(show);
  const offset = useRef(0);
  render.current = show;
  useEffect(() => {
    if (!playing) return;
    const start = performance.now();
    let request = 0;
    function next(now: number) {
      const i =
        offset.current +
        Math.floor(Math.max(0, now - start) / (4000 * test.dt));
      render.current(Math.min(i, last));
      if (i < last) request = requestAnimationFrame(next);
      else setPlaying(false);
    }
    request = requestAnimationFrame(next);
    return () => cancelAnimationFrame(request);
  }, [playing, last, test]);
  const move = (to: number) => {
    setPlaying(false);
    show(to);
  };
  const toggle = () => {
    if (!playing) {
      offset.current = frame === last ? 0 : frame;
      if (frame === last) show(0);
    }
    setPlaying(!playing);
  };
  return (
    <div className="drop-panel tool-panel" role="group" aria-label={name}>
      <div>
        <strong>{name}</strong>
        <span>
          {lever
            ? "Spring return"
            : peel
              ? `Pre-cut ${test.produce.replaceAll("_", " ")} skin`
              : squeeze
                ? "Dry tea clumps"
                : "Pre-cut strip"}{" "}
          · ¼ speed
        </span>
        <button
          className="icon"
          aria-label={exit}
          title={exit}
          onClick={() => show()}
        >
          <X size={17} />
        </button>
      </div>
      <div>
        <button className="btn primary" onClick={toggle}>
          {playing ? <Pause size={15} /> : <Play size={15} />}
          {playing
            ? "Pause"
            : frame > 0 && frame < last
              ? "Resume"
              : lever
                ? "Press & release"
                : peel
                  ? "Draw peeler"
                  : squeeze
                    ? "Squeeze & release"
                    : "Pull plane"}
        </button>
        <button
          className="icon"
          aria-label={reset}
          title={reset}
          onClick={() => move(0)}
        >
          <RotateCcw size={16} />
        </button>
        <input
          type="range"
          min={0}
          max={last}
          aria-label={name + " time"}
          value={frame}
          aria-valuetext={(frame * test.dt).toFixed(2) + " seconds"}
          onChange={(e) => move(Number(e.target.value))}
        />
        <output>
          {lever
            ? `Plate lift ${plateRise(test, frame).toFixed(1)} mm`
            : peel
              ? `${test.samples[frame][0].toFixed(1)} mm · Blade ${((test.samples[frame][2] * 180) / Math.PI).toFixed(1)}°`
              : squeeze
                ? `${test.samples[frame][9]} / ${test.count} in glass · ${Math.abs((test.samples[frame][0] * 180) / Math.PI).toFixed(1)}°`
                : `Pull ${test.samples[frame][0].toFixed(1)} mm · ${formatForce(test.samples[frame][1])} N`}
        </output>
      </div>
    </div>
  );
}
