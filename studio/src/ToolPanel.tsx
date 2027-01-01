import { useEffect, useRef, useState } from "react";
import { Pause, Play, RotateCcw, X } from "lucide-react";
import { plateRise, type ToolTest } from "./toolTests";

export function ToolPanel({
  test,
  frame,
  show,
}: {
  test: ToolTest;
  frame: number;
  show: (frame?: number) => void;
}) {
  const [playing, setPlaying] = useState(false);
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
    <div className="drop-panel tool-panel" role="group" aria-label="Lever test">
      <div>
        <strong>Lever test</strong>
        <span>Spring return · ¼ speed</span>
        <button
          className="icon"
          aria-label="Exit lever test"
          title="Exit lever test"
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
              : "Press & release"}
        </button>
        <button
          className="icon"
          aria-label="Reset lever test"
          title="Reset lever test"
          onClick={() => move(0)}
        >
          <RotateCcw size={16} />
        </button>
        <input
          type="range"
          min={0}
          max={last}
          aria-label="Lever test time"
          value={frame}
          aria-valuetext={(frame * test.dt).toFixed(2) + " seconds"}
          onChange={(e) => move(Number(e.target.value))}
        />
        <output>Plate lift {plateRise(test, frame).toFixed(1)} mm</output>
      </div>
    </div>
  );
}
