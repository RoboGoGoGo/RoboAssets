import { useEffect, useRef, useState, useMemo } from "react";
import type { Asset } from "./assets";
import type { Item } from "./catalog";
import type { Settings } from "./viewer";
import { furnitureControls, interpolate } from "./furniture";

export function useFurniture(
  item: Item,
  asset: Asset | undefined,
  settings: Settings,
  update: (patch: Partial<Settings>) => void,
) {
  const controls = useMemo(() => furnitureControls(item, asset), [item, asset]);
  const [click, setClick] = useState(true);
  const frame = useRef(0);
  const [running, setRunning] = useState<{ name: string; to: number }>();
  useEffect(() => () => cancelAnimationFrame(frame.current), [asset]);
  if (!controls.length) return;
  function stop() {
    cancelAnimationFrame(frame.current);
    setRunning(undefined);
  }
  function closing(name: string) {
    return running?.name === name
      ? running.to === 1
      : (settings.fractions[name] ?? 0) >= 0.5;
  }
  function toggle(name: string) {
    cancelAnimationFrame(frame.current);
    const { fractions } = settings;
    const from = fractions[name] ?? 0;
    const to = closing(name) ? 0 : 1;
    const duration = window.matchMedia("(prefers-reduced-motion: reduce)")
      .matches
      ? 0
      : Math.abs(to - from) * 650;
    const start = performance.now();
    setRunning({ name, to });
    function step() {
      const elapsed = performance.now() - start;
      const done = elapsed >= duration;
      update({
        fractions: {
          ...fractions,
          [name]: done ? to : interpolate(from, to, elapsed / duration),
        },
      });
      if (done) setRunning(undefined);
      else frame.current = requestAnimationFrame(step);
    }
    step();
  }
  function select(part: string) {
    if (
      !click ||
      settings.mode !== "solid" ||
      settings.explode ||
      settings.isolate
    )
      return false;
    const joint = controls.find((j) => j.members.includes(part));
    if (joint) toggle(joint.name);
    return !!joint;
  }
  return { controls, click, setClick, running, stop, toggle, closing, select };
}
