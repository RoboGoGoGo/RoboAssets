// Rack loads are persistent. Removing and replacing a load preserves its condition.
export const racks = ["lower_rack", "upper_rack"] as const;
export type Rack = (typeof racks)[number];
export function emptyWash() {
  const load = () => ({ loaded: false, washed: 0, rinsed: 0, wet: 0 });
  return {
    lower_rack: load(),
    upper_rack: load(),
    cutaway: undefined as boolean | undefined,
  };
}
export type Wash = ReturnType<typeof emptyWash>;
export function handling(rack: Rack, loaded: boolean) {
  return (loaded ? "Unload " : "Load ") + rack.replace("_", " ");
}
export const washActions = [
  ...racks.flatMap((r) => [handling(r, false), handling(r, true)]),
  "Show interior",
  "Show exterior",
];
export function accessible(rack: Rack, q: Record<string, number>) {
  return q.door >= 0.99 && q[rack] >= 0.95;
}
export function handleLoad(
  wash: Wash,
  command: string,
  q: Record<string, number>,
) {
  if (command.startsWith("Show "))
    return {
      wash: { ...wash, cutaway: command === "Show interior" },
      message: "",
    };
  const rack = racks.find((r) => command === handling(r, wash[r].loaded));
  if (!rack) return { wash, message: "Check rack contents" };
  if (!accessible(rack, q))
    return {
      wash,
      message: "Open the door and extend the " + rack.replace("_", " "),
    };
  return {
    wash: { ...wash, [rack]: { ...wash[rack], loaded: !wash[rack].loaded } },
    message: "",
  };
}

// Integrate stage overlap, so a long frame spanning two phases gives the
// same exposure as many small frames. No credit while out of the machine.
export function washInterval(wash: Wash, from: number, to: number) {
  const dose = (start: number, end: number) =>
    Math.max(0, Math.min(to, end) - Math.max(from, start)) / (end - start);
  const clean = dose(0, 5 / 12),
    rinse = dose(5 / 12, 0.75),
    dry = dose(0.75, 1);
  const next = { ...wash };
  for (const r of racks) {
    const load = wash[r];
    if (!load.loaded) continue;
    next[r] = {
      loaded: true,
      washed: Math.min(1, load.washed + clean),
      rinsed: Math.min(1, (clean > 0 ? 0 : load.rinsed) + rinse),
      wet: Math.max(0, (clean + rinse > 0 ? 1 : load.wet) - dry),
    };
  }
  return next;
}
export function washTime(s: { source: string }) {
  return s.source === "Quick" ? 30 : s.source === "Heavy" ? 90 : 60;
}
export function washView(
  s: {
    source: string;
    wash: Wash;
    elapsed: number;
    running: boolean;
  },
  display = "",
) {
  const progress = s.elapsed / washTime(s);
  return {
    ...s.wash,
    display,
    elapsed: s.elapsed,
    spraying: s.running && progress < 0.75,
    rinse: progress >= 5 / 12,
    interior: s.wash.cutaway ?? s.running,
  };
}
export type WashView = ReturnType<typeof washView>;
