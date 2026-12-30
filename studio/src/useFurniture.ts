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
    const to = closing(name) ? 0 : 1;
    const phases: Record<string, number>[] = [];
    if (item.name === "dishwasher" || item.name === "oven") {
      if (name.endsWith("_rack") && to) phases.push({ door: 1 });
      if (name === "door" && !to) phases.push({ lower_rack: 0, upper_rack: 0 });
    }
    phases.push({ [name]: to });
    const reduced = window.matchMedia(
      "(prefers-reduced-motion: reduce)",
    ).matches;
    setRunning({ name, to });
    function move(index: number, pose: Record<string, number>): void {
      if (index === phases.length) {
        setRunning(undefined);
        return;
      }
      const target = phases[index];
      const changes = Object.entries(target);
      const distance = Math.max(
        ...changes.map(([key, value]) => Math.abs(value - (pose[key] ?? 0))),
      );
      if (!distance) return move(index + 1, pose);
      const duration = reduced ? 0 : distance * 650;
      const start = performance.now();
      function step() {
        const elapsed = performance.now() - start;
        const done = elapsed >= duration;
        const next = { ...pose };
        for (const [key, value] of changes)
          next[key] = done
            ? value
            : interpolate(pose[key] ?? 0, value, elapsed / duration);
        update({ fractions: next });
        if (done) move(index + 1, next);
        else frame.current = requestAnimationFrame(step);
      }
      step();
    }
    move(0, fractions);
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
