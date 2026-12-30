// Real-time sink approximation in metres, litres, seconds and °C. The L3
// simulation supplies the capacities. Streams are routed by the rim position.
export const vessels = {
  cup: { x: 0, z: 0.011, radius: 0.038, height: 0.108, capacity: 0.441864 },
  bowl: {
    x: 0.15,
    z: -0.018,
    radius: 0.083,
    height: 0.072,
    capacity: 0.891348,
  },
  pot: { x: -0.15, z: 0.011, radius: 0.091, height: 0.094, capacity: 2.122659 },
};
export type Vessel = keyof typeof vessels;
export const names = Object.keys(vessels) as Vessel[];
type Pool = { volume: number; temperature: number };
const empty = (): Pool => ({ volume: 0, temperature: 0 });
export function drySink() {
  return {
    placed: false,
    potCentered: false,
    drain: false,
    basin: empty(),
    cup: empty(),
    pot: empty(),
    bowl: empty(),
    delivered: 0,
    drained: 0,
    spilled: 0,
    pour: null as null | {
      target: "pot" | "bowl";
      time: number;
      initial: number;
    },
  };
}
export type Water = ReturnType<typeof drySink>;
export const waterActions = [
  "Set out vessels",
  "Move pot to center",
  "Move cup to center",
  "Pour into bowl",
  "Pour into pot",
  "Stop pour",
  "Empty vessels",
  "Remove vessels",
  "Open drain",
  "Close drain",
  "Empty basin",
];

export function waterMoving(w: Water) {
  return !!w.pour || (w.drain && w.basin.volume > 0);
}
export function outlet(spout: number) {
  const angle = 1.05 * spout;
  return { x: 0.216 * Math.sin(angle), z: 0.216 * Math.cos(angle) - 0.205 };
}
export function vesselX(w: Water, key: Vessel) {
  // Offset the wider pot so both neighbours clear the rim.
  if (w.potCentered && key !== "bowl") return key === "pot" ? -0.042 : -0.196;
  return vessels[key].x;
}
export function underTap(w: Water, spout: number) {
  if (!w.placed) return;
  const point = outlet(spout);
  return names.find((key) => {
    const rim = vessels[key];
    return (
      !(key === "cup" && w.pour) &&
      Math.hypot(point.x - vesselX(w, key), point.z - rim.z) <= rim.radius
    );
  });
}

function mix(
  pool: Pool,
  amount: number,
  temperature: number,
  capacity: number,
) {
  const total = pool.volume + amount;
  if (!total) return 0;
  pool.temperature =
    (pool.volume * pool.temperature + amount * temperature) / total;
  pool.volume = Math.min(capacity, total);
  return total - pool.volume;
}
function catchWater(w: Water, amount: number, temperature: number, dt = 0) {
  // Drain during the same interval, even across a long background tab pause.
  mix(w.basin, amount, temperature, Infinity);
  const out = w.drain ? Math.min(w.basin.volume, 0.3 * dt) : 0;
  w.drained += out;
  w.basin.volume -= out;
  w.spilled += Math.max(0, w.basin.volume - 16);
  w.basin.volume = Math.min(w.basin.volume, 16);
  if (!w.basin.volume) w.basin = empty();
}
function copy(w: Water): Water {
  return {
    ...w,
    cup: { ...w.cup },
    bowl: { ...w.bowl },
    pot: { ...w.pot },
    basin: { ...w.basin },
    pour: w.pour && { ...w.pour },
  };
}

export function waterCommand(previous: Water, action: string) {
  const w = copy(previous);
  let message = "";
  switch (action) {
    case "Set out vessels":
      w.placed = true;
      break;
    case "Remove vessels":
      if (w.pour || names.some((k) => w[k].volume))
        message = "Empty the vessels first";
      else {
        w.placed = false;
        w.potCentered = false;
      }
      break;
    case "Move pot to center":
    case "Move cup to center":
      if (w.placed && !w.pour) w.potCentered = action === "Move pot to center";
      break;
    case "Pour into pot":
    case "Pour into bowl":
      if (!w.placed || !w.cup.volume) message = "Fill the cup first";
      else if (w.potCentered) message = "Move cup to center first";
      else if (!w.pour)
        w.pour = {
          target: action === "Pour into pot" ? "pot" : "bowl",
          time: 0,
          initial: w.cup.volume,
        };
      break;
    case "Stop pour":
      w.pour = null;
      break;
    case "Empty vessels":
      w.pour = null;
      for (const key of names) {
        catchWater(w, w[key].volume, w[key].temperature);
        w[key] = empty();
      }
      break;
    case "Empty basin":
      w.drained += w.basin.volume;
      w.basin = empty();
      break;
    case "Open drain":
      w.drain = true;
      break;
    case "Close drain":
      w.drain = false;
      break;
  }
  return { water: w, message };
}

// Integrate vertical slices of a cylindrical cup. At the spill angle the
// horizontal free surface touches the low rim. Depth is measured from the
// inside floor, with x increasing toward that rim.
const slices = Array.from({ length: 48 }, (_, i) => {
  const x = ((2 * (i + 0.5)) / 48 - 1) * vessels.cup.radius;
  return { x, width: Math.sqrt(vessels.cup.radius ** 2 - x * x) };
});
export const cupDepth = 0.102;
const totalArea = slices.reduce((a, s) => a + s.width, 0);
function fill(intercept: number, slope: number) {
  let v = 0;
  for (const { x, width } of slices)
    v += Math.max(0, intercept + slope * x) * width;
  return v / (totalArea * cupDepth);
}
function lipAngle(amount: number) {
  if (amount <= 0) return Math.PI / 2;
  let lo = 0,
    hi = Math.PI / 2;
  for (let i = 0; i < 15; i++) {
    const angle = (hi + lo) / 2;
    const slope = Math.tan(angle);
    if (fill(cupDepth - vessels.cup.radius * slope, slope) > amount) lo = angle;
    else hi = angle;
  }
  return (lo + hi) / 2;
}

export function surfaceHeight(fraction: number, slope: number) {
  if (!slope) return fraction * cupDepth;
  const rise = Math.abs(slope) * vessels.cup.radius;
  let lo = -rise,
    hi = cupDepth - rise;
  for (let i = 0; i < 15; i++) {
    const mid = (lo + hi) / 2;
    if (fill(mid, slope) < fraction) lo = mid;
    else hi = mid;
  }
  return (lo + hi) / 2;
}
const poured = (seconds: number) =>
  Math.max(0, Math.min(1, (seconds - 0.9) / 0.85));
export function pourPose(p: NonNullable<Water["pour"]>) {
  const fraction = poured(p.time);
  const remaining = (p.initial * (1 - fraction)) / vessels.cup.capacity;
  const back = Math.min(1, Math.max(0, (p.time - 1.75) / 0.8));
  const reach = Math.max(0, Math.min(1, (p.time - 0.45) / 0.45)) * (1 - back);
  const lift = Math.min(1, p.time / 0.45) * (1 - back);
  const angle = lipAngle(remaining) * reach;
  const sign = p.target === "pot" ? -1 : 1;
  return {
    angle: angle * sign,
    x: sign * (0.06 * lift + 0.035 * reach),
    y: 0.178 * lift,
    z: vessels.cup.z + (vessels[p.target].z - vessels.cup.z) * lift,
    fraction,
    pouring: fraction > 0 && fraction < 1,
  };
}

export function advanceWater(
  previous: Water,
  seconds: number,
  spout: number,
  rate: number,
  temperature: number,
) {
  const w = copy(previous);
  const target = underTap(w, spout);
  if (w.pour) {
    const p = w.pour;
    const old = poured(p.time);
    p.time += seconds;
    const fraction = poured(p.time);
    const transfer = Math.min(w.cup.volume, (fraction - old) * p.initial);
    const over = mix(
      w[p.target],
      transfer,
      w.cup.temperature,
      vessels[p.target].capacity,
    );
    catchWater(w, over, w[p.target].temperature);
    w.cup.volume = p.initial * (1 - fraction);
    if (!w.cup.volume) w.cup = empty();
    if (p.time >= 2.55) w.pour = null;
  }
  const amount = (seconds * rate) / 60;
  w.delivered += amount;
  const runoff = target
    ? mix(w[target], amount, temperature, vessels[target].capacity)
    : amount;
  catchWater(w, runoff, target ? w[target].temperature : temperature, seconds);
  return w;
}
