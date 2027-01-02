import { useEffect, useRef, useState } from "react";
import { Pause, Play, RotateCcw, X } from "lucide-react";
import { plateRise, type ToolTest } from "./toolTests";
import type { TongsRun } from "./tongsTest";
import { produce } from "./produce";
import type { CleanerTest } from "./cleanerTest";
import type { PressTest } from "./pressTest";
import type { SqueezeTest } from "./squeezeTest";
import type { WheelTest } from "./wheelTest";
import type { PeelTest } from "./peelTest";
import type { SlideTest } from "./slideTest";

function formatForce(newtons: number) {
  const value = newtons.toFixed(2);
  return value === "-0.00" ? "0.00" : value;
}

type Test =
  | WheelTest
  | ToolTest
  | SlideTest
  | PeelTest
  | SqueezeTest
  | PressTest
  | CleanerTest
  | TongsRun;

function controls(test: Test, frame: number) {
  if ("wheel" in test) {
    const [x, , angle] = test.samples[frame];
    return {
      name: "Roll test",
      title: "Roll wheel",
      info: "Pre-cut pizza · ½ speed",
      speed: 0.5,
      output: `${Math.round(x * 1000)} mm · ${Math.round((angle * 180) / Math.PI)}°`,
    };
  }
  if ("residue" in test) {
    const [angle, cleared, pressed] = test.samples[frame];
    const reverse = angle > Math.PI;
    const count = reverse ? cleared : pressed;
    const action = reverse ? "cleared" : "pressed";
    return {
      name: "Garlic press test",
      title: "Press & clean",
      info: "Rigid pieces · ½ speed",
      speed: 0.5,
      output: `${Math.round((angle * 180) / Math.PI)}° · ${count} / ${test.residue} ${action}`,
    };
  }
  if ("paste" in test) {
    const [q, , slide, , , pushed] = test.samples[frame];
    const ml = Math.max(0, pushed - test.paste.retained) / 1000;
    return {
      name: "Garlic press test",
      title: "Press & remove",
      info: "Pre-crushed garlic · estimated volume",
      speed: 1,
      output: `${slide > 0.0001 ? "Basket " + Math.round(slide * 1000) + " mm" : Math.round((q * 180) / Math.PI) + "°"} · ${ml.toFixed(2)} mL out`,
    };
  }
  if ("trials" in test) {
    const [, , , , , , , , , x, , z] = test.samples[frame];
    const mm = (v: number) => Math.max(0, 1000 * v).toFixed(1);
    return {
      name: "Tongs test",
      title: "Lift & place",
      info: "Guided · ½ speed",
      speed: 0.5,
      output: `Lift ${mm(z)} mm · Carry ${mm(x)} mm`,
    };
  }
  if ("joint" in test)
    return {
      name: "Lever test",
      title: "Press & release",
      info: "Spring return · ¼ speed",
      speed: 0.25,
      output: `Plate lift ${plateRise(test, frame).toFixed(1)} mm`,
    };
  if ("specimen" in test)
    return {
      name: "Peel test",
      title: "Draw peeler",
      info: `Pre-cut ${test.produce.replaceAll("_", " ")} skin · ¼ speed`,
      speed: 0.25,
      output: `${test.samples[frame][0].toFixed(1)} mm · Blade ${((test.samples[frame][2] * 180) / Math.PI).toFixed(1)}°`,
    };
  if ("glass" in test)
    return {
      name: "Squeeze test",
      title: "Squeeze & release",
      info: "Dry tea clumps · ¼ speed",
      speed: 0.25,
      output: `${test.samples[frame][9]} / ${test.count} in glass · ${Math.abs((test.samples[frame][0] * 180) / Math.PI).toFixed(1)}°`,
    };
  return {
    name: "Slide test",
    title: "Pull plane",
    info: "Pre-cut strip · ¼ speed",
    speed: 0.25,
    output: `Pull ${test.samples[frame][0].toFixed(1)} mm · ${formatForce(test.samples[frame][1])} N`,
  };
}

export function ToolPanel({
  test,
  frame,
  show,
  selectTomato,
}: {
  test: Test;
  selectTomato: (key: string) => Promise<void>;
  frame: number;
  show: (frame?: number) => void;
}) {
  const [playing, setPlaying] = useState(false);
  const { name, title, info, output, speed } = controls(test, frame);
  const [pending, busy] = useState(false);
  const [failed, retry] = useState(false);
  async function change(key: string) {
    setPlaying(false);
    busy(true);
    retry(false);
    try {
      await selectTomato(key);
    } catch {
      retry(true);
    } finally {
      busy(false);
    }
  }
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
        Math.floor((Math.max(0, now - start) * speed) / (1000 * test.dt));
      render.current(Math.min(i, last));
      if (i < last) request = requestAnimationFrame(next);
      else setPlaying(false);
    }
    request = requestAnimationFrame(next);
    return () => cancelAnimationFrame(request);
  }, [playing, last, test, speed]);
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
        <span>{info}</span>
        <button
          className="icon"
          aria-label={exit}
          title={exit}
          onClick={() => show()}
        >
          <X size={17} />
        </button>
      </div>
      {"trials" in test && (
        <div className="drop-settings tomato-transfer">
          <label>
            Tomato variety
            <select
              value={test.key}
              disabled={pending}
              onChange={(e) => change(e.target.value)}
            >
              {test.trials.map(({ key }) => (
                <option key={key} value={key}>
                  {produce[key].label} · {produce[key].mass_g} g
                </option>
              ))}
            </select>
          </label>
          <span role="status">
            {pending
              ? "Loading tomato…"
              : failed
                ? "Couldn’t load. Choose again."
                : produce[test.key].size_mm.join(" × ") + " mm"}
          </span>
        </div>
      )}
      <div>
        <button className="btn primary" disabled={pending} onClick={toggle}>
          {playing ? <Pause size={15} /> : <Play size={15} />}
          {playing ? "Pause" : frame > 0 && frame < last ? "Resume" : title}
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
        <output>{output}</output>
      </div>
    </div>
  );
}
