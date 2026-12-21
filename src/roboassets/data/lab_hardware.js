// Link-local instrument hardware, in millimetres. Each assembly uses its own
// mounting pattern. Nothing in this file enters the solver or the task camera.
const metal = "#b0b7bc",
  satin = "#687e91",
  iron = "#293b4a",
  rubber = "#111b25",
  copper = "#c47540",
  bronze = "#dba158",
  ivory = "#e9e1d1",
  blueSteel = "#2260a5",
  oxide = "#c03625",
  enamel = "#185357",
  signalOrange = "#f27c16",
  glass = "#b9e1e2";
const both = [-1, 1];

// Sweep a circular section along a cubic Bezier. Transport the section basis
// along the cable so a near-vertical bend does not reverse a ring of normals.
function sweepHose(control, radius) {
  const sub = (a, b) => a.map((v, i) => v - b[i]);
  const cross = ([x, y, z], [a, b, c]) => [y * c - z * b, z * a - x * c, x * b - y * a];
  const unit = (a) => {
    const m = Math.hypot(...a);
    return a.map((v) => v / m);
  };
  const rows = [],
    out = [];
  let u;
  for (let k = 0; k <= 16; k++) {
    const t = k / 16,
      s = 1 - t;
    const [a, b, c, d] = control;
    const p = a.map((v, i) => s * s * s * v + 3 * t * s * s * b[i] + 3 * t * t * s * c[i] + t * t * t * d[i]);
    const tangent = unit(
      sub(b, a).map((v, i) => s * s * v + 2 * t * s * (c[i] - b[i]) + t * t * (d[i] - c[i])),
    );
    if (!u) u = Math.abs(tangent[2]) > 0.9 ? [1, 0, 0] : [0, 0, 1];
    const v = unit(cross(tangent, u));
    u = cross(v, tangent);
    rows.push(
      Array.from({ length: 10 }, (_, j) => {
        const theta = (j * Math.PI) / 5;
        const n = u.map((e, i) => e * Math.cos(theta) + v[i] * Math.sin(theta));
        return [...p.map((e, i) => (e + radius * n[i]) * 0.001), ...n];
      }),
    );
  }
  for (let k = 1; k < rows.length; k++)
    for (let j = 0; j < 10; j++) {
      const a = rows[k - 1],
        b = rows[k],
        next = (j + 1) % 10;
      out.push(...a[j], ...a[next], ...b[next], ...a[j], ...b[next], ...b[j]);
    }
  return out;
}

function shop(parts, link = null) {
  const box = (color, x, y, z, w, d, h, r = 0, angle = 0, axis = 2) =>
    parts.push({ color, link, position: [x, y, z], size: [w, d, h], r, angle, axis });
  const turn = (color, x, y, z, r, length, axis = 2, sides = 20) =>
    parts.push({ color, link, position: [x, y, z], size: [r, length], axis, sides });
  const line = (color, radius, ...hose) => parts.push({ color, link, radius, hose });
  // Recessed bearing race, hollow all the way through the bore.
  function race(color, x, y, z, r, bore, h, axis = 2) {
    const d = Math.min(0.18 * h, 0.25 * (r - bore)),
      l = h / 2;
    turn(color, x, y, z, r, h, axis, 36);
    parts.at(-1).profile = [
      [bore, -l],
      [r - d, -l],
      [r, d - l],
      [r, l - d],
      [r - d, l],
      [bore + d, l],
      [bore, l - d],
      [bore, -l],
    ];
  }
  function bolt(x, y, z, r, front = false) {
    const layer = (color, t, s, h, n) =>
      turn(color, x, y - (front ? t : 0) * r, z + (front ? 0 : t) * r, r * s, h * r, front ? 1 : 2, n);
    layer(rubber, 0.06, 1.24, 0.18, 14);
    layer(metal, 0.32, 1, 0.42, 12);
    layer(rubber, 0.54, 0.51, 0.04, 6);
  }
  function flange(x, y, z, r, axis = 2) {
    const disk = (color, t, w, h, n = 32) =>
      turn(color, x, y - (axis === 1 ? t : 0) * r, z + (axis === 2 ? t : 0) * r, w * r, h * r, axis, n);
    disk(iron, 0.03, 1, 0.16);
    disk(metal, 0.14, 0.84, 0.09);
    disk(rubber, 0.2, 0.68, 0.065);
    disk(bronze, 0.27, 0.5, 0.13, 6);
    disk(iron, 0.35, 0.29, 0.05, 12);
    for (let i = 0; i < 6; i++) {
      const a = (i * Math.PI) / 3;
      bolt(
        x + 0.73 * r * Math.cos(a),
        y + (axis === 2 ? 0.73 * Math.sin(a) : -0.18) * r,
        z + (axis === 2 ? 0.18 : 0.73 * Math.sin(a)) * r,
        r * 0.09,
        axis === 1,
      );
    }
  }
  // A panel-mount socket faces the operator (-Y).
  function socket(x, y, z, r) {
    turn(bronze, x, y, z, r, 0.7 * r, 1, 6);
    turn(metal, x, y - 0.49 * r, z, 0.79 * r, 0.56 * r, 1);
    turn(rubber, x, y - 0.8 * r, z, 0.64 * r, 0.12 * r, 1);
    for (const s of both)
      for (const t of both)
        turn(bronze, x + s * r * 0.27, y - r, z + t * r * 0.27, 0.105 * r, r * 0.35, 1, 8);
  }
  function motor(x, y, z, r, h, paint = enamel) {
    turn(iron, x, y, z + h * 0.5, r * 0.9, h, 2, 40);
    for (const t of [0.06, 0.94]) turn(satin, x, y, z + h * t, r, h * 0.12, 2, 40);
    for (let i = 0; i < 16; i++) {
      const a = (i * Math.PI) / 8;
      box(
        paint,
        x + 0.92 * r * Math.cos(a),
        y + 0.92 * r * Math.sin(a),
        z + h / 2,
        0.19 * r,
        0.11 * r,
        0.74 * h,
        0.035 * r,
        a,
      );
    }
    flange(x, y, z + h, 0.74 * r);
    box(paint, x, y - r, z + 0.5 * h, 1.05 * r, 0.4 * r, 0.62 * h, 0.09 * r);
    socket(x, y - 1.22 * r, z + 0.5 * h, 0.28 * r);
  }
  function rule(x, y, z, h, w) {
    box(iron, x, y, z, w, 0.08 * w, h, 0.025 * w);
    for (let i = -10; i <= 10; i++)
      box(
        ivory,
        x - w * (i % 5 ? 0.2 : 0.07),
        y - 0.05 * w,
        z + (i * h) / 22,
        w * (i % 5 ? 0.44 : 0.75),
        0.04 * w,
        h / 92,
      );
  }
  function housing(x, y, z, w, d, h, paint = iron) {
    box(paint, x, y, z, w, d, h, 0.08 * Math.min(w, d, h));
    box(rubber, x, y, z + 0.46 * h, w * 1.013, d * 1.01, h * 0.045);
    box(satin, x, y, z + 0.52 * h, w * 1.02, d * 1.02, h * 0.095, 0.035 * h);
    for (const i of both)
      for (const j of both) bolt(x + i * w * 0.39, y + j * d * 0.37, z + 0.57 * h, 0.055 * Math.min(w, d));
    for (let i = 0; i < 6; i++)
      box(rubber, x + w * (i * 0.069 - 0.365), y - 0.5 * d, z, w * 0.035, 0.038 * d, h * 0.56, 0.008 * w);
    socket(x + 0.24 * w, y - 0.51 * d, z, Math.min(0.16 * w, 0.29 * h));
  }
  function feet(x, y, z, w, d, h) {
    box(iron, x, y, z - h / 2, w, d, h, 0.15 * h);
    box(satin, x, y, z - h * 0.13, w * 0.99, d * 0.99, 0.24 * h, 0.035 * h);
    for (const i of both)
      for (const j of both) {
        bolt(x + i * w * 0.415, y + j * d * 0.38, z, 0.32 * h);
        turn(rubber, x + i * w * 0.415, y + j * d * 0.38, z - h, h * 0.68, 0.55 * h);
      }
  }
  return { box, turn, line, race, bolt, flange, socket, motor, rule, housing, feet };
}

function fitInstrument(scene, name, [a, b, c], parts) {
  const { box, turn, line, race, bolt, flange, socket, motor, rule, housing, feet } = shop(parts);
  const group = instruments[scene][1];
  if (group === "Elastic solids" || group === "Viscoelasticity") fitPress(scene, name, a, b, c, parts);
  if (group === "Electric drives" || group === "Vibrations") fitDrive(scene, name, a, b, c, parts);
  if (group === "Liquid") fitTank(scene, name, a, b, c, parts);
  if (group === "Thermal" || group === "Pneumatics") fitControl(scene, name, a, b, c, parts);
  if (group === "Granular" || group === "Fabric") fitFrame(scene, name, a, b, c, parts);
  if (scene === "tumble" && name === "Free block") {
    // A pair of recessed inspection panels on the underside of the free body.
    for (const i of both) {
      box(iron, i * 59, 0, -c, 95, 81, 3, 1);
      box(satin, i * 59, 0, -c - 1, 87, 74, 2, 0.7);
      for (const j of both) for (const k of both) turn(rubber, i * 59 + j * 38, k * 31, -c - 2.5, 3, 1, 2, 6);
      flange(i * 64, 0, c + 4, 18);
      turn(bronze, -22 * i, b, 0, 9, 5, 1, 6);
    }
  }
  if (group === "Cables") {
    if (scene === "swing" && name === "Frame") {
      feet(0, -32, -c, 210, 158, 15);
      rule(0, -b - 1, -46, 212, 14);
      for (const i of both) race(bronze, 0, 0, 144 * i, 22, 16, 11);
    }
    if (scene === "swing" && name === "Payload") {
      race(bronze, 0, 0, 0, 21, 17, 8);
      flange(0, -18, 0, 10, 1);
    }
    if (/^Left post|^Right post/.test(name)) {
      const s = name === "Left post" ? -1 : 1;
      box(satin, 0, 0, -c + 1, 48, 90, 9, 2);
      for (const y of both) bolt(0, y * 34, -c + 6, 3);
      rule(0, -b - 2, 0, 112, 10);
      if (scene === "pluck" && s < 0) {
        housing(-26, 0, c - 18, 36, 31, 38, blueSteel);
        turn(metal, -29, 0, c + 8, 11, 13);
        turn(iron, -29, 0, c + 17, 14, 6, 2, 12);
      }
    }
    if (scene === "sag" && name === "Payload") {
      turn(bronze, 0, 0, 0, 20, 16, 2, 32);
      for (const s of both) race(iron, 0, 0, s * 8, 20, 14, 3);
      flange(0, -18, 0, 9, 1);
    }
    if (scene === "drape" && name.startsWith("Guide")) {
      race(satin, 0, -8, 0, 36, 29, 4, 1);
      flange(0, -34, 0, 15, 1);
      race(bronze, 0, 16, 0, 32, 28, 3, 1);
    }
    if (scene === "pulley" && name === "Guide 1") {
      race(bronze, 0, -14, 0, 45, 40, 3, 1);
      for (let i = 0; i < 6; i++)
        bolt(31 * Math.cos((i * Math.PI) / 3), -16, 31 * Math.sin((i * Math.PI) / 3), 2, true);
    }
    if (scene === "hoist" && name === "Frame") {
      motor(0, 0, c - 7, 27, 38, blueSteel);
      for (const s of both) turn(metal, s * 17, -10, 0, 3.5, 2 * c);
      rule(0, -16, 0, 280, 15);
      feet(0, -33, -c, 142, 158, 13);
    }
    if (scene === "swing" && name === "Crossbar") {
      flange(0, -b, 0, 14, 1);
      for (const s of both) {
        turn(metal, s * 54, 0, 12, 8, 8);
        bolt(s * 54, 0, 16, 4);
      }
    }
    if (["route", "tow"].includes(scene) && name === "Work surface") {
      for (const s of both) {
        box(satin, 0, s * 124, 10, 458, 17, 12, 2);
        box(rubber, 0, s * 124, 16, 443, 5, 1);
        for (let x = -200; x <= 200; x += 50) bolt(x, s * 124, 17, 3.7);
      }
      if (scene === "route") {
        race(metal, 0, 0, 11, 45, 38, 10);
        flange(0, 0, 44, 17);
      } else {
        for (const s of both) {
          box(iron, s * 215, 0, 10, 25, 224, 10, 2);
          for (const t of both) bolt(s * 215, t * 87, 15, 4);
        }
      }
    }
    if (scene === "tow" && /Tow hook|Trailing load/.test(name)) flange(0, 0, c, 12);
    if (scene === "route" && name.endsWith("clamp")) {
      turn(bronze, 0, 0, 11, 9, 11);
      bolt(0, 0, 17, 5);
    }
  }
  if (group === "Dynamics") {
    if (scene === "bowling" && name === "Lane") {
      for (const s of both) {
        box("#b97642", 0, s * 182, 12, 700, 13, 25, 3);
        box(iron, 0, s * 179, 25, 700, 9, 3, 1);
        for (let i = -3; i <= 3; i++) bolt(i * 102, s * 179, 26, 2);
        for (let i = 0; i < 5; i++) turn(iron, 60 + 9 * i, s * (18 + i * 19), 9, 2.4, 0.5);
      }
      box("#b07b53", 346, 0, 33, 12, 361, 67, 3);
      box(rubber, 338, 0, 36, 5, 345, 46, 1);
    }
    if (scene === "dominoes" && name === "Track") {
      for (const s of both) {
        box("#b97642", 0, s * 68, c, 609, 22, 7, 2);
        for (let i = -5; i <= 5; i++) {
          box(bronze, 50 * i, s * 67, c + 3.6, 1.4, 16, 0.4);
          bolt(50 * i, s * 80, c, 2.4);
        }
      }
    }
    if (scene === "stack" && name.startsWith("Block")) {
      for (const s of both) {
        box(iron, 0, s * b, 0, 69, 1, 26, 1);
        box(satin, 0, s * (b + 0.5), 0, 57, 1.1, 21, 0.5);
        for (const j of both) bolt(j * 23, -b - 1.2, 0, 2.2, true);
        box(rubber, s * a, 0, 0, 1, 40, 10, 0.5);
      }
    }
    if (scene === "friction" && name.startsWith("Sled")) {
      box(metal, 0, 0, -c + 4, 83, 71, 6, 1);
      race(iron, 0, 0, c + 2, 23, 13, 5);
      turn(bronze, 0, 0, c + 3, 12, 7, 2, 6);
      for (const i of both) bolt(i * 29, 0, c, 3);
    }
    if (scene === "ramp" && name === "Support") {
      flange(0, -b, 36, 23, 1);
      rule(0, -b - 1, -22, 58, 15);
      feet(195, 0, -80, 526, 184, 15);
      for (const s of both) {
        box(satin, 0, s * 69, -23, 62, 8, 117, 2);
        for (const x of both) bolt(20 * x, -73, -63, 4, true);
      }
    }
  }
}

// Test-frame hardware. Fasteners and instrument heads follow the crosshead,
// while guides, scales and optical gates stay attached to the bed.
function fitPress(scene, name, a, b, c, parts) {
  const { box, turn, line, race, bolt, flange, socket, motor, rule, housing, feet } = shop(parts);
  const drives = {
    buckle: [blueSteel, 248],
    foam: [enamel, 225],
    twist: [iron, 225],
    shear: [oxide, 85],
    squeeze: [blueSteel, 68],
    stiffening: [enamel, 68],
    relax: [blueSteel, 61],
    hysteresis: [oxide, 61],
    twistrate: [iron, 111],
  };
  if (drives[scene]) {
    const [paint, z] = drives[scene];
    if (/^Base |^Clamp$/.test(name)) {
      const y = b * 1.62;
      // Bolt a reducer onto the upper bridge. Twin guide bars pass behind
      // the sample on the two long-stroke frames.
      box(satin, 0, y, z - 0.18 * a, a * 1.32, b * 0.51, 0.35 * a, 0.04 * a);
      housing(0, y, z + 0.08 * a, 1.08 * a, 0.73 * b, 0.43 * a, paint);
      for (const s of both) {
        turn(metal, s * 0.58 * a, y - 0.3 * b, z / 2, 0.066 * a, z);
        turn(bronze, s * 0.58 * a, y - 0.3 * b, z * 0.91, 0.105 * a, 0.16 * a);
        bolt(s * 0.76 * a, -0.68 * b, c, 0.056 * a);
      }
      if (scene === "buckle" || scene === "foam") {
        rule(-0.57 * a, y - 0.4 * b, 0.52 * z, z * 0.81, 0.22 * a);
        feet(0, 0.43 * b, -2 * c, 2.52 * a, 3.26 * b, 0.24 * a);
      }
      if (scene === "relax" || scene === "hysteresis") {
        housing(0, -1.17 * b, -0.04 * a, 1.49 * a, 0.52 * b, 0.48 * a, paint);
        line(rubber, 1.1, [0.72 * a, -b, 0], [a, -b, 7], [a, 0.9 * b, 7], [0.52 * a, y, 8]);
      }
    }
    if (/^Platen |Moving jaw/.test(name)) {
      if (["twist", "twistrate"].includes(scene)) {
        race(bronze, 0, 0, 1.52 * c, 0.82 * a, 0.65 * a, 0.07 * a);
        for (let k = 0; k < 36; k++) {
          const t = (k * Math.PI) / 18;
          box(
            iron,
            0.74 * a * Math.cos(t),
            0.74 * a * Math.sin(t),
            1.52 * c + 0.04 * a,
            (k % 3 ? 0.07 : 0.14) * a,
            0.018 * a,
            0.024 * a,
            0,
            t,
          );
        }
      } else if (scene === "shear") {
        for (const j of both) {
          turn(metal, 0, j * 0.72 * b, c + 0.18 * a, 3, 2 * a, 0);
          turn(blueSteel, 0, j * 0.72 * b, c + 0.18 * a, 5, 0.7 * a, 0);
        }
      } else {
        for (const j of both) {
          box(paint, j * 0.79 * a, 0, c, 0.15 * a, 1.7 * b, 0.16 * a, 0.018 * a);
          bolt(j * 0.79 * a, -b * 0.64, c + 0.08 * a, 0.05 * a);
        }
        if (scene === "stiffening" || scene === "squeeze") socket(0, -b, 0, Math.min(c * 0.82, 3));
      }
    }
  }
  if ((scene === "stretch" || scene === "beam") && name === "Support") {
    const stretch = scene === "stretch";
    feet(stretch ? 149 : 57, 0, -60, stretch ? 432 : 206, 165, 16);
    box(iron, 0, 0, -52, 51, 116, 16, 2);
    for (const s of both) {
      bolt(s * 19, -46, -44, 4);
      turn(metal, s * 15, 42, -4, 5, 112);
    }
    if (stretch) {
      for (const s of both) turn(satin, 160, 54 * s, -41, 6, 357, 0);
      housing(333, 0, -33, 48, 77, 43, blueSteel);
    } else {
      rule(-7, -51, 1, 83, 14);
      socket(10, -51, -26, 7);
    }
  }
  if (scene === "stretch" && name === "Moving jaw") {
    box(blueSteel, 9, 0, -71, 20, 95, 129, 3);
    box(satin, 10, 0, -130, 48, 124, 17, 2);
    for (const s of both) turn(bronze, 10, s * 54, -131, 10, 51, 0);
  }
  if (scene === "ringdown" && name.startsWith("Clamp")) {
    feet(64, 0, -50, 182, 65, 9);
    box(iron, 0, 0, -37, 42, 53, 25, 2);
    socket(0, -27, -37, 6);
    for (const s of both) bolt(s * 14, 0, -24, 3);
    turn(satin, 131, 21, -10, 4, 89);
    box(oxide, 131, 21, 31, 17, 17, 15, 2);
    turn(rubber, 131, 12, 31, 5, 4, 1);
  }
  if ((scene === "forcehold" && name === "Carriage") || (scene === "pinch" && name === "Lift carriage")) {
    motor(0, 0, c + 23, 14, 24, scene === "pinch" ? enamel : blueSteel);
    for (const i of both) {
      box(iron, i * 0.66 * a, 0, c + 10, 13, 22, 9, 1.2);
      turn(bronze, i * 0.66 * a, 0, c + 16, 4, 5);
      line(
        rubber,
        1.52,
        [i * 0.66 * a, 0, c + 17],
        [i * 0.6 * a, 0, c + 53],
        [i * 18, 1, c + 39],
        [i * 13, 0, c + 37],
      );
    }
  }
  if (scene === "creep" && name === "Clamp") {
    motor(0, 0, 10, 16, 27);
    box(iron, 0, -b, 0, 88, 7, 17, 2);
    for (let i = -2; i <= 2; i++) bolt(i * 15, -b - 4, 0, 2.7, true);
    rule(-36, -17, -79, 133, 12);
  }
  if (["flexure", "indent", "strike", "recovery"].includes(scene)) {
    if (name === "Base" || name === "Support 1") {
      const x = scene === "flexure" ? 68 : 0,
        y = (x ? 45 : b) * 0.93,
        z = x ? 91 : 116 + c;
      const paint = { indent: blueSteel, recovery: enamel, flexure: iron, strike: oxide }[scene];
      box(satin, x, y, z, 51, 29, 17, 2);
      for (const s of both) turn(metal, x + s * 18, y - 6, z * 0.5, 3, z);
      if (scene === "strike") housing(x, y, z + 19, 44, 29, 22, paint);
      else motor(x, y, z + 8, 14, 26, paint);
      rule(x - 19, y - 12, z * 0.48, 78, 9);
    }
    if (name === "Slide") {
      const y = scene === "flexure" ? 45 : scene === "recovery" ? 46 : 56;
      box(satin, 0, y / 2, c * 0.45, 18, y + 4, 10, 1);
      box(iron, 0, y, c * 0.45, 45, 17, 13, 1.5);
      for (const s of both) bolt(s * 16, y, c * 0.45 + 7, 2.7);
      race(bronze, 0, 0, c * 0.62, 13, 8, 5);
    }
  }
  if ((scene === "bounce" && name === "Floor") || (scene === "rebound" && name === "Landing plate")) {
    const h = scene === "bounce" ? 178 : 98;
    for (const s of both) {
      const x = s * a * 0.91;
      box(satin, x, b * 0.78, h / 2, 12, 14, h, 1);
      rule(x, b * 0.78 - 8, h / 2, h * 0.9, 11);
      box(iron, x, b * 0.78, c + 6, 22, 19, 12, 1);
      socket(x, b * 0.78 - 10, c + 6, 4);
    }
    housing(0, -b - 4, 0, Math.min(86, a), 20, Math.min(19, c * 3), blueSteel);
  }
}

function fitDrive(scene, name, a, b, c, parts) {
  const { box, turn, line, race, bolt, flange, socket, motor, rule, housing, feet } = shop(parts);
  if (["motor", "generator", "regen"].includes(scene)) {
    if (name === "Bed") {
      const paint = { motor: enamel, generator: blueSteel, regen: oxide }[scene];
      housing(-114, -66, 34, 111, 42, 49, paint);
      for (const i of both) {
        turn(bronze, -125 + i * 18, -65, 62, 6, 9);
        line(
          i > 0 ? oxide : rubber,
          3,
          [-125 + i * 18, -65, 66],
          [-116 + i * 27, -75, 127],
          [-127 + i * 34, -59, 141],
          [-125 + i * 18, -23, 141],
        );
      }
      if (scene !== "motor") {
        for (const i of both)
          line(
            i > 0 ? oxide : rubber,
            2.6,
            [-65, -59 + i * 6, 36],
            [17, -76 + i * 12, 32],
            [103, -97 + i * 4, 24],
            [156, -50, 44 + i * 8],
          );
      }
    }
    if (name === "Rotor") {
      for (const s of both) race(bronze, s * a * 1.09, 0, 0, b * 0.88, b * 0.82, 1.6, 0);
    }
    if (name === "Resistive load") {
      for (const i of both) socket(i * 16, -b, 11, 9);
      for (let k = -2; k <= 2; k++) box(rubber, 0, -b, -15 + 5 * k, 51, 2, 2);
    }
    if (name.startsWith("Capacitor")) {
      for (const s of both) race(metal, 0, 0, s * c * 0.76, a + 2, a - 2, 8);
      flange(0, 0, c, 29);
    }
    if (scene === "motor" && name === "Bearing") {
      for (const s of both) turn(bronze, s * 13, 0, 33, 15, 5, 0);
      line(rubber, 2.5, [0, -20, 44], [16, -33, 22], [31, -40, -45], [27, -12, -47]);
    }
  }
  if (scene === "reaction" && name === "Body") {
    for (const s of both) {
      box(metal, s * 64, 0, c + 2, 22, 136, 4, 1);
      for (const t of both) {
        turn(bronze, s * 63, t * 51, c + 7, 9, 9, 2, 6);
        bolt(s * 63, t * 51, c + 12, 5);
        line(
          s > 0 ? oxide : rubber,
          2.1,
          [s * 69, t * 31, c],
          [s * 81, t * 36, 51],
          [s * 85, t * 43, 48],
          [s * 89, t * 43, c],
        );
      }
    }
  }
  if (scene === "differential" && name === "Chassis") {
    for (const s of both) {
      box(iron, 26, s * 28, 28, 26, 16, 13, 2);
      turn(metal, 40, s * 28, 28, 6.5, 7, 0);
      turn("#143557", 44, s * 28, 28, 5, 2, 0);
      line(oxide, 1.5, [19, s * 28, 34], [3, s * 39, 43], [-33, s * 46, 35], [-40, s * 33, 23]);
      box(satin, -39, s * 19, 25, 9, 27, 4, 1);
      bolt(-39, s * 20, 28, 2.5);
    }
  }
  if (scene === "winch" && name === "Drum") {
    for (const s of both) turn(satin, s * 23, 0, 0, 26, 4, 0, 40);
    for (let i = -7; i <= 7; i++) race(bronze, i * 2.7, 0, 0, 20, 17, 2.5, 0);
  }
  if (scene === "winch" && name === "Mast") {
    rule(0, -b - 2, -7, 287, 22);
    housing(0, -b - 13, -134, 46, 28, 57, blueSteel);
  }
  if (scene === "voicecoil" && name === "Yoke") {
    for (const i of both) {
      turn(bronze, -4, i * 22, c + 5, 8, 13);
      line(
        i > 0 ? oxide : rubber,
        2.7,
        [-4, i * 22, c + 11],
        [32, i * 35, 79],
        [39, i * 38, 24],
        [46, i * 24, 11],
      );
    }
    flange(0, -b, 0, 22, 1);
  }
  if (["resonance", "absorber", "beats"].includes(scene)) {
    if (name.startsWith("Track")) {
      const x = scene === "resonance" ? 147 : 0;
      box(satin, 0, 39, 22, 399, 9, 14, 2);
      box(iron, 0, 39, 29, 392, 6, 1);
      for (let i = -18; i <= 18; i++) box(ivory, i * 10, 39, 30, 0.85, i % 5 ? 3 : 6, 0.4);
      housing(x, 46, 42, 49, 25, 27, scene === "beats" ? enamel : blueSteel);
    }
    if (/Carriage|carriage|Absorber/.test(name)) {
      if (scene === "beats") {
        for (let i = 0; i < (name === "Carriage" ? 2 : 4); i++) turn(bronze, 0, 0, c + 5 + i * 5, 17, 4.6);
      } else if (scene === "resonance") {
        motor(0, 0, c + 6, 17, 23);
      } else {
        box(iron, 0, 0, c + 8, 39, 48, 11, 2);
        flange(0, 0, c + 14, name === "Absorber" ? 17 : 11);
      }
    }
  }
  if (scene === "torsion" && name === "Shaft") {
    for (let k = -5; k <= 5; k++) race(k % 2 ? bronze : metal, k * 6, 0, 0, 19, 11, 5, 0);
    for (const s of both) turn(iron, s * 43, 0, 0, 21, 16, 0, 32);
  }
  if (scene === "wave" && name === "Base") {
    for (const s of both) {
      housing(s * 219, 27, 58, 46, 35, 101, s < 0 ? blueSteel : iron);
      turn(bronze, s * 219, 27, 113, 14, 10);
      rule(s * 218, 8, 58, 81, 18);
    }
    box(satin, 0, 39, 28, 438, 12, 38, 1);
    for (let i = -7; i <= 7; i++) box(iron, i * 26, 32, 29, 9, 3, 23, 1);
  }
  if (["rocking", "shock", "isolation"].includes(scene) && name === "Base") {
    const h = { rocking: 184, shock: 270, isolation: 211 }[scene];
    for (const i of both) {
      box(satin, i * 129, 50, h * 0.5, 13, 17, h, 2);
      rule(i * 129, 40, h * 0.5, h * 0.88, 13);
      box(iron, i * 129, 50, 19, 29, 24, 16, 1);
      turn(bronze, i * 129, 50, h, 9, 7);
    }
    if (scene === "isolation") {
      for (let i = 0; i < 4; i++) turn(satin, 0, 0, 14 + 5 * i, 32, 3);
    } else if (scene === "rocking") {
      for (const s of both) race(bronze, s * 82, 0, c + 4, 31, 23, 8);
    } else housing(0, -50, 27, 69, 24, 31, oxide);
  }
  if ((scene === "shock" && name === "Sensor") || (scene === "isolation" && name === "Isolated payload")) {
    for (const s of both) {
      turn(metal, s * 55, 0, c + 7, 19, 12);
      turn(bronze, s * 55, 0, c + 16, 12, 8, 2, 6);
    }
  }
}

// Transparent test cells. Heights refer to the inside of the tank. Hardware
// mounted on a rim stays outside the volume swept by the measured surface.
function fitTank(scene, name, a, b, c, parts) {
  const { box, turn, line, race, bolt, flange, socket, motor, rule, housing, feet } = shop(parts);
  const level = {
    cascade: 224,
    dam: 224,
    deflector: 220,
    entry: 224,
    fountain: 224,
    hammer: 40,
    jets: 224,
    jetspin: 200,
    liftfilm: 200,
    oar: 176,
    paddle: 224,
    plunge: 240,
    raft: 224,
    relay: 176,
    shield: 200,
    slosh: 224,
    softscale: 170,
    splashpad: 200,
    stir: 192,
    touchjet: 200,
    twistflow: 180,
    waterbrake: 200,
    wetbeam: 210,
    wetpaddle: 150,
  }[scene];
  if (name === "Rim 2") {
    // Two-piece corner clamps leave the inner face flush with the acrylic.
    for (const s of both) {
      box(satin, s * (a - 4), 0, 2, 16, 14, 7, 1);
      for (const j of both) bolt(s * (a - 4) + j * 4, 0, 6, 1.6);
    }
    if (scene === "dam") {
      // Guide rails for the initial separation plane, with the gate removed.
      for (const y of [-96, 0]) {
        box(iron, -63, y, -level / 2, 9, 7, level, 1);
        rule(-63, y - 4, -level / 2, level - 18, 8);
      }
      box(satin, -63, -48, 4, 18, 110, 9, 1);
      for (const y of [-96, 0]) turn(bronze, -63, y, 12, 6, 10, 2, 6);
    }
    if (["entry", "plunge", "stir", "jetspin", "paddle"].includes(scene)) {
      const reach = { entry: 80, plunge: 80, stir: 112, jetspin: 100, paddle: 48 }[scene];
      const x = scene === "paddle" ? -69 : 0;
      for (const i of both) {
        box(iron, x, i * reach - reach, 10, 32, 18, 25, 2);
        bolt(x, i * reach - reach, 24, 4);
      }
      box(satin, x, -reach, 16, 23, 2 * reach + 22, 12, 1);
      if (scene === "entry") {
        race(bronze, x, -reach, 24, 24, 16, 10);
        for (const s of both) turn(iron, s * 17, -reach, 3, 6, 27);
      }
      if (scene === "plunge") {
        turn(blueSteel, 0, -reach, 33, 22, 32, 2, 36);
        flange(0, -reach, 50, 21);
        for (const s of both) turn(metal, 0, -reach + s * 24, 22, 4, 48);
      }
      if (scene === "stir" || scene === "jetspin") {
        motor(0, -reach, 22, 20, 37, scene === "stir" ? enamel : blueSteel);
        line(rubber, 2.3, [0, -reach - 24, 41], [-54, -reach - 47, 70], [-53, 0, 35], [-36, 0, 1]);
      }
      if (scene === "paddle") {
        box(iron, 21, -48, 29, 178, 17, 14, 1);
        for (const s of both) turn(metal, 23, -48 + s * 9, 33, 3, 162, 0);
        housing(-62, -48, 46, 37, 26, 21, oxide);
      }
    }
    if (["oar", "relay", "wetpaddle"].includes(scene)) {
      const count = scene === "relay" ? 2 : 1;
      for (let i = 0; i < count; i++) {
        const x = i ? a - 23 : 23 - a;
        housing(x, 0, 16, 42, 23, 25, i ? iron : blueSteel);
        line(rubber, 2, [x, 10, 16], [x + 39, 22, 45], [x + 23, 12, -21], [x + 19, 2, -8]);
      }
    }
    if (scene === "shield" || scene === "liftfilm") {
      const x = scene === "shield" ? -5 : 0;
      box(satin, x, -100, 7, 13, 216, 12, 1);
      if (scene === "shield") {
        for (const y of [-39, -161]) {
          turn(iron, x, y, -15, 4, 47);
          bolt(x, y, 13, 4);
        }
      } else {
        housing(0, -100, 22, 49, 32, 25, enamel);
        for (const i of both) turn(bronze, 0, -100 + i * 44, 3, 7, 22);
      }
    }
    if (scene === "wetbeam") {
      for (const x of both) {
        const px = 53 * x;
        housing(px, 3, 14, 36, 24, 19, x > 0 ? blueSteel : iron);
        line(x > 0 ? blueSteel : rubber, 2.5, [px, 0, 23], [px, 22, 51], [px + 29, 0, 12], [px + 22, 0, 0]);
      }
    }
  }
  if (name === "Bed") {
    if (["twistflow", "liftfilm", "shield", "waterbrake", "touchjet", "jetspin"].includes(scene)) {
      // The small zero-gravity cells sit on an instrumentation base.
      feet(0, 0, -6, 2 * a + 17, 2 * b + 22, 22);
      for (const i of both) {
        socket(i * (a - 42), -b - 10, -17, 8);
        for (const j of both) {
          box(iron, i * (a - 9), j * (b - 9), 6, 22, 22, 16, 1.6);
          turn(bronze, i * (a - 8), j * (b - 8), 15, 6, 5, 2, 6);
        }
      }
      for (let j = -4; j <= 4; j++) box(rubber, 8 * j, -b - 11, -17, 3, 1, 13, 0.4);
    }
    // Side connections with captive compression nuts.
    if (["jets", "cascade", "fountain", "touchjet"].includes(scene)) {
      const pumpX = scene === "fountain" ? 0 : -a + 29;
      box(iron, pumpX, b + 14, 0, 66, 41, 12, 2);
      motor(pumpX, b + 18, 6, 19, 39, enamel);
      for (const s of both) {
        turn(bronze, pumpX + 22 * s, b + 12, 17, 6, 19, 2, 6);
        line(
          blueSteel,
          3,
          [pumpX + 22 * s, b + 12, 26],
          [pumpX + 37 * s, b + 25, 51],
          [pumpX + 34 * s, b - 10, 31],
          [pumpX + 21 * s, b - 6, 9],
        );
      }
    }
    if (scene === "slosh") {
      feet(0, 0, -17, 391, 154, 14);
      for (const i of both) {
        turn(metal, 0, i * 43, -12, 5, 371, 0);
        for (const j of both) box(iron, 150 * j, i * 43, -10, 21, 18, 16, 1);
      }
      housing(-174, 0, -4, 46, 57, 27, oxide);
    }
    if (scene === "hammer" || scene === "waterbrake") {
      const z = level * 0.5 + 6;
      box(iron, -a - 6, 0, z, 15, 2 * b, level + 9, 2);
      for (const j of both) {
        turn(metal, -a / 2, b * j, z, 3, a + 11, 0);
        turn(bronze, -a, b * j, z, 6, 10, 0, 6);
      }
      if (scene === "hammer") socket(-a - 5, -b, z, 6);
      else rule(-a - 6, -b - 1, z, 154, 11);
    }
    if (scene === "softscale" || scene === "splashpad") {
      const h = scene === "softscale" ? 24 : 43;
      feet(0, 0, -6, 2 * a + 19, 2 * b + 22, h);
      housing(0, -b - 6, -h * 0.58, Math.min(78, 1.7 * a), 17, h * 0.69, blueSteel);
      if (scene === "splashpad") {
        for (const s of both) turn(bronze, s * 82, 0, -26, 19, 47);
      }
    }
    if (scene === "raft") {
      for (const s of both) {
        box(iron, s * 101, b - 5, 117, 13, 8, 222, 1);
        rule(s * 101, b - 11, 118, 194, 12);
      }
    }
  }
  if (scene === "raft" && name === "Float") {
    for (const j of both) {
      box("#b97642", 0, j * 23, 18, 88, 17, 2, 0.6);
      for (const i of both) bolt(i * 33, j * 23, 19, 2.3);
    }
    box(iron, 0, -35, 0, 84, 1, 7);
  }
  if (scene === "cascade" && name.startsWith("Deflector")) flange(0, -55, 0, 16, 1);
  if (scene === "deflector" && name === "Backing") {
    for (const s of both) {
      box(iron, s * 69, 0, -1, 10, 118, 11, 1);
      for (const j of both) bolt(s * 69, j * 48, 5, 3);
    }
    flange(0, -56, 0, 19, 1);
  }
  if (scene === "fountain" && name === "Inlet") {
    race(bronze, 0, 0, 11, 29, 17, 9);
    for (let i = 0; i < 8; i++)
      bolt(23 * Math.cos((i * Math.PI) / 4), 23 * Math.sin((i * Math.PI) / 4), 16, 2);
  }
  if (scene === "jets" && name.startsWith("Nozzle")) {
    const side = name.endsWith("1") ? -1 : 1;
    turn(iron, side * 26, 0, 0, 13, 31, 0);
    line(blueSteel, 5, [side * 38, 0, 0], [side * 73, 0, 0], [side * 42, 33, -150], [side * 7, 39, -155]);
  }
  if (scene === "jetspin" && name === "Paddle") {
    turn(metal, 0, 0, 59, 6, 114);
    for (const i of both) turn(bronze, 0, 0, 31 + i * 5, 12, 6, 2, 6);
    for (const j of both) socket(0, -b, j * 12, 6);
  }
  if (scene === "paddle" && name === "Probe") {
    turn(metal, 0, 0, 125, 5, 195);
    box(blueSteel, 0, 0, 215, 25, 31, 23, 2);
    turn(bronze, 0, 0, 34, 11, 13, 2, 6);
  }
  if (scene === "plunge" && name === "Probe") {
    turn(metal, 0, 0, 50, 8, 100);
    parts.at(-1).motion = "plungeRod";
    turn(bronze, 0, 0, 41, 16, 14, 2, 6);
  }
  if (scene === "stir" && name === "Probe") {
    turn(metal, 0, 0, 92, 5, 138);
    const start = parts.length;
    box(satin, -29, 0, 155, 68, 14, 9, 1);
    turn(iron, -58, 0, 162, 11, 19);
    turn(bronze, 0, 0, 155, 9, 13, 2, 6);
    for (let j = start; j < parts.length; j++) parts[j].motion = "stirCrank";
    turn(bronze, 0, 0, 33, 11, 12, 2, 6);
  }
  if (scene === "touchjet" && name === "Guide") {
    rule(0, -b - 1, 0, 76, 12);
    socket(0, -b, 47, 8);
  }
  if (scene === "twistflow" && name === "Root") {
    for (const s of both) {
      box(iron, 0, s * 54, 5, 55, 12, 18, 2);
      for (const i of both) bolt(i * 19, s * 54, 14, 3);
    }
    flange(0, -62, 3, 12, 1);
  }
  if (scene === "wetpaddle" && name === "Carriage") {
    for (const i of both) turn(bronze, i * 13, 0, 12, 6, 12);
    socket(0, -b, 0, 8);
  }
  if (["relay", "oar"].includes(scene) && /^(Driver|Receiver)$/.test(name)) {
    race(metal, 0, 0, 0, 29.6, 27, 5);
    turn(bronze, 0, 0, 28, 8, 10, 2, 6);
  }
}

// Secondary display transforms use the recorded probe center. The stir crank
// spans the 58 mm orbit and the ram ends at the fixed 256 mm guide height.
function hardwarePose(motion, pose) {
  const result = pose.slice();
  if (motion === "stirCrank") {
    const x = pose[0] - 0.112,
      y = pose[1] - 0.112,
      r = Math.hypot(x, y);
    if (r) result.splice(3, 6, x / r, -y / r, 0, y / r, x / r, 0);
  } else if (motion === "plungeRod") {
    result[11] = (0.256 - pose[2]) / 0.1;
  }
  return result;
}

// Air circuit assemblies and low-voltage test fixtures. Hoses stay on the
// stationary manifold. No tube is stretched across an actuated piston.
function fitControl(scene, name, a, b, c, parts) {
  const { box, turn, line, race, bolt, flange, socket, motor, rule, housing, feet } = shop(parts);
  if (instruments[scene][1] === "Pneumatics") {
    const horizontal = scene === "meterout";
    if (/^Gauge \d+$/.test(name)) {
      race(metal, 0, -b - 1.5, 0, a * 1.03, a * 0.87, 3, 1);
      for (let j = -16; j <= 16; j++) {
        const t = Math.PI / 2 + j * 0.135;
        box(
          j < -11 ? oxide : iron,
          0.76 * a * Math.cos(t),
          -b - 1.55,
          0.76 * a * Math.sin(t),
          a * (j % 4 ? 0.069 : 0.13),
          a * 0.025,
          0.58,
          0,
          t,
          1,
        );
      }
      if (scene !== "airclamp" && scene !== "vacuum") {
        turn(iron, 0, 0, -c, 0.26 * a, 10);
        turn(bronze, 0, 0, -c - 6, 0.23 * a, 9, 2, 6);
      }
    }
    if (/^Cylinder .*head/.test(name)) {
      for (const s of both)
        for (const t of both) {
          if (horizontal) turn(bronze, 0, s * 19, t * 13, 3.7, 14, 0, 6);
          else turn(bronze, s * 19, t * 13, 0, 3.7, 14, 2, 6);
        }
      if (horizontal) flange(0, -24, 0, 9, 1);
      else socket(0, -23, 0, 5);
    }
    if (/^Port |^Transfer line|^Line$/.test(name)) {
      for (const s of both) {
        turn(bronze, s * a * 0.69, 0, 0, 7, 10, 0, 6);
        turn(iron, s * (a * 0.69 - 6), 0, 0, 6, 3, 0);
      }
    }
    if (name === "Mount" || name === "Rail") {
      const pos = { airlift: -57, cushion: -57, compressor: 2, airspring: 0, tandem: 0, meterout: 108 }[
        scene
      ];
      housing(pos, -16, 22, 49, 37, 28, scene === "cushion" ? oxide : blueSteel);
      for (const i of both) {
        turn(bronze, pos + i * 12, -16, 41, 6, 10, 2, 6);
        const target =
          scene === "compressor"
            ? i * 52
            : scene === "meterout"
              ? -16
              : ["airspring", "tandem"].includes(scene)
                ? i * 58
                : 34;
        line(
          i < 0 ? rubber : blueSteel,
          2.65,
          [pos + i * 12, -16, 46],
          [pos + i * 24, -25, 86],
          [target + i * 15, -49, 41],
          [target, -20, 20],
        );
      }
    }
    if (name === "Valve") {
      turn(bronze, 0, 0, 6, 12, 23, 2, 6);
      turn(metal, 0, 0, 23, 5, 20);
      turn(oxide, 0, 0, 34, 15, 8, 2, 32);
      bolt(0, 0, 38, 3.7);
    }
    if (scene === "vacuum" || scene === "airclamp") {
      if (name === "Crossbar") {
        housing(0, 8, 17, 32, 25, 20, scene === "vacuum" ? enamel : blueSteel);
        line(blueSteel, 2.3, [-10, 8, 28], [-29, 9, 42], [-26, -16, 21], [-33, -16, -6]);
        for (const s of both) bolt(s * 10, -15, 7, 2.2);
      }
      if (scene === "vacuum" && name === "Load") {
        for (let j = 0; j < 4; j++) turn(rubber, 0, 0, 14 + j * 2, 16 - 1.8 * j, 2.1);
        turn(bronze, 0, 0, 24, 8, 6, 2, 6);
      }
      if (scene === "airclamp" && name === "Pressure plate") {
        turn(satin, 0, 0, 5, 18, 5);
        for (const s of both) bolt(s * 20, -19, c, 2.7);
      }
    }
    if (scene === "compressor" && name === "Receiver") {
      for (const s of both) {
        race(metal, 0, 0, s * 48, 36, 32, 6);
        bolt(0, -36, s * 48, 3, true);
      }
      turn(iron, 0, 0, c, 24, 6);
      turn(bronze, 0, 0, c + 4, 14, 6, 2, 6);
    }
    if (scene === "cushion" && name === "Falling mass") flange(0, 0, c, 22);
    if (scene === "airlift" && name === "Load") {
      for (const i of both) race(bronze, i * 25, 0, c + 4, 15, 8, 8);
    }
    if (scene === "airspring" && name.endsWith("button")) {
      race(iron, 0, 0, c, 25, 18, 3);
      turn(satin, 0, 0, c, 16, 4);
    }
    if (scene === "meterout" && name === "Sled") {
      turn(satin, 0, 0, c + 5, 12, 11);
      turn(oxide, 0, 0, c + 13, 14, 7, 2, 12);
      bolt(0, 0, c + 17, 3);
    }
    return;
  }
  // Thermal stands are much smaller than the drive benches (1–4 mm posts).
  if (scene === "cutout") {
    if (name === "Left terminal") {
      feet(24, 0, -4, 72, 29, 3);
      for (const s of both) {
        box(ivory, 24 + 24 * s, 0, -2, 11, 24, 4, 0.6);
        turn(bronze, 24 + 24 * s, -9, 1, 2.3, 6);
        bolt(24 + 24 * s, -9, 4, 1.6);
      }
      box(enamel, 24, 0, -3, 35, 23, 2, 0.4);
      for (let i = -1; i <= 1; i++) box(copper, 24, i * 4, -1.95, 32, 0.7, 0.1);
    }
    if (name === "Breaker") turn(metal, -6, 0, 0, 1.9, 5, 1);
    if (name.endsWith("terminal")) bolt(0, 3, c, 1.35);
  }
  if (scene === "brakeheat" && name === "Mount") {
    feet(0, 0, -3, 109, 89, 6);
    for (const s of both) {
      box(satin, s * 39, 0, 9, 12, 23, 19, 1);
      turn(iron, s * 39, 0, 19, 8, 5, 2, 6);
      line(oxide, 0.95, [s * 39, -11, 15], [s * 41, -27, 20], [s * 32, -29, 3], [s * 25, -29, 0]);
    }
    housing(0, -36, 4, 26, 11, 8, iron);
  }
  if (scene === "fin" && name === "Hot block") {
    feet(27, 0, -12, 94, 49, 5);
    for (let i = -2; i <= 2; i++) box(iron, -6, 5 * i, 0, 3, 2, 21, 0.4);
    for (const s of both) {
      turn(bronze, 0, s * 8, 14, 2, 4);
      line(
        s > 0 ? oxide : rubber,
        0.85,
        [0, s * 8, 16],
        [-6, s * 13, 22],
        [-13, s * 13, 6],
        [-12, s * 13, -12],
      );
    }
  }
  if (scene === "heatbend" && name.endsWith("clamp")) {
    const j = name.startsWith("Bonded") ? 1 : -1;
    feet(21, 0, -9, 67, 17, 2.6);
    turn(bronze, 0, 0, 10, 2.4, 3, 2, 6);
    line(j > 0 ? oxide : rubber, 0.8, [0, 0, 11], [-9, 1, 17], [-8, 1, 1], [-8, 1, -9]);
    rule(0, -b - 0.7, 0, 13, 4);
  }
  if (scene === "heatgrip" && name === "Actuator") {
    feet(23, 0, -13, 69, 29, 3);
    for (const j of both) {
      turn(bronze, 0, 4 * j, 14, 2.5, 4, 2, 6);
      line(j > 0 ? oxide : rubber, 0.9, [0, j * 4, 16], [-10, j * 7, 21], [-9, j * 7, 0], [-8, j * 7, -13]);
    }
  }
  if (scene === "heatprobe" && name.startsWith("Base")) {
    for (const s of both) {
      turn(satin, 4.8, s * 10, 14, 1.1, 26);
      box(iron, 2.5, s * 8, 26, 7, 6, 2, 0.3);
      turn(bronze, 0, s * 6, 25, 2.4, 5, 2, 6);
      line(
        s > 0 ? oxide : blueSteel,
        0.64,
        [0, s * 6, 27],
        [1, s * 9, 34],
        [7, s * 9, 33],
        [4.8, s * 10, 27],
      );
    }
    socket(0, -12, 0, 1.35);
  }
  if (scene === "insulation" && name.endsWith("mount")) {
    feet(0, 0, -2, 19, 26, 2.5);
    for (const s of both) {
      turn(bronze, 5 * s, -9, 0, 1.7, 4, 2, 6);
      line(s > 0 ? oxide : rubber, 0.52, [5 * s, -9, 2], [9 * s, -10, 8], [9 * s, 4, 8], [5 * s, 4, 8]);
    }
    if (name.startsWith("Coated")) box(ivory, 0, -7, 4, 14, 1, 3, 0.2);
  }
  if (scene === "scanheat") {
    if (name === "Track") {
      for (const s of both) {
        box(iron, 57 * s, 0, 0, 7, 8, 9, 0.6);
        bolt(57 * s, 0, 5, 1.45);
      }
      turn(metal, 0, 0, 3, 1.15, 119, 0);
      for (let i = -10; i <= 10; i++) box(rubber, i * 5, -2, 0, 0.6, 0.4, i % 5 ? 1.4 : 3);
    }
    if (name === "Carriage") {
      housing(0, 0, 6, 13, 14, 5, oxide);
      for (const s of both) turn(bronze, s * 3, 0, 9, 1.5, 2, 2, 6);
    }
  }
}

function fitFrame(scene, name, a, b, c, parts) {
  const { box, turn, line, race, bolt, flange, socket, motor, rule, housing, feet } = shop(parts);
  if (instruments[scene][1] === "Fabric") {
    if (name === "Top bar") {
      for (const i of both) {
        box(satin, i * 161, 0, 2, 31, 25, 27, 2);
        flange(i * 161, -13, 2, 11, 1);
        rule(i * 161, -12, -171, 261, 12);
      }
      if (scene === "curtain") {
        turn(metal, 0, -10, 8, 5, 322, 0);
        for (let k = -2; k <= 2; k++) {
          race(bronze, 80 * k, -10, 8, 9, 6, 8, 0);
          box(iron, 80 * k, -10, -4, 7, 5, 17, 1);
        }
      } else {
        for (const i of both) {
          turn(bronze, 168 * i, 0, 22, 10, 15);
          turn(iron, 168 * i, 0, 31, 13, 5, 2, 12);
          line(rubber, 2.4, [168 * i, 0, 27], [207 * i, 0, 37], [198 * i, 0, -210], [168 * i, 0, -254]);
        }
      }
    }
    if (scene === "hammock" && name.startsWith("Rail ")) {
      for (const j of both) {
        box(iron, 0, 134 * j, 1, 32, 25, 31, 3);
        turn(bronze, 0, 134 * j, 17, 10, 7, 2, 6);
        bolt(0, 134 * j, 21, 4);
      }
      turn(metal, 0, 0, 11, 5, 253, 1);
      rule(0, -146, -107, 156, 11);
    }
    if (name === "Table") {
      for (const s of both) {
        box(iron, s * 178, 0, c, 15, 284, 9, 1);
        turn(metal, s * 178, 0, c + 6, 3.8, 282, 1);
        for (const j of both) {
          box(satin, s * 178, j * 134, c + 4, 18, 21, 15, 1);
          bolt(s * 178, j * 134, c + 12, 3.5);
        }
      }
      if (scene === "fold") {
        box(iron, 0, 134, c + 4, 336, 14, 9, 1);
        for (let i = -16; i <= 16; i++) box(ivory, i * 10, 134, c + 9, 0.7, i % 5 ? 5 : 10, 0.4);
      } else {
        housing(-150, 130, c + 13, 43, 25, 27, blueSteel);
        turn(bronze, -150, 130, c + 32, 9, 10, 2, 6);
      }
    }
    if (name.startsWith("Clip ")) {
      turn(satin, 0, 0, c, 9, 4);
      turn(bronze, 0, 0, c + 4, 6, 5, 2, 6);
      bolt(0, 0, c + 7, 3);
    }
    return;
  }
  // Grain cells have a removable front guard with corner channels. Narrow
  // peg trays use the inside of the rails instead of the width of the bed.
  if (name === "Front rail") {
    const h = {
      pins: 364,
      hopper: 280,
      sieve: 280,
      avalanche: 280,
      shaker: 210,
      penetration: 150,
      mixer: 150,
      plow: 150,
    }[scene];
    box(glass, 0, -3, h * 0.5, 327, 2, h, 0.3);
    for (const i of both) {
      box(satin, i * 164, -4, h * 0.5, 11, 8, h, 1);
      box(iron, i * 164, -4, h - 4, 18, 15, 19, 1);
      bolt(i * 164, -12, h - 4, 3, true);
      for (let j = 1; j * 20 < h - 12; j++) box(iron, i * 155, -5, j * 20, j % 5 ? 8 : 21, 1, 1.3);
    }
  }
  if (scene === "shaker" && name === "Front rail") {
    feet(0, 49, -34, 369, 130, 13);
    for (const i of both) {
      turn(iron, i * 87, 49, -17, 27, 34);
      for (let j = 0; j < 4; j++) race(metal, i * 87, 49, -28 + 6 * j, 30, 26, 3);
    }
    housing(0, 33, -18, 65, 56, 32, blueSteel);
  }
  if (scene === "sieve" && name === "Left wall") {
    box(iron, -15, 0, -26, 28, 70, 71, 2);
    flange(-15, -36, -26, 23, 1);
    for (let i = -2; i <= 2; i++) box(metal, -29, 0, -25 + 11 * i, 4, 62, 5, 0.5);
  }
  if (scene === "sieve" && name.startsWith("Bar ")) {
    turn(bronze, 0, -b, 0, 4, 8, 1, 6);
    bolt(0, -b - 4, 0, 2.5, true);
  }
  if (scene === "avalanche" && name === "Retaining gate") {
    box(iron, 0, 0, c, 23, 98, 14, 2);
    for (const i of both) {
      turn(bronze, 0, i * 30, c + 11, 6, 11, 2, 6);
      bolt(0, i * 30, c + 17, 3.5);
    }
  }
  if (scene === "hopper" && name === "Slide") {
    box(satin, 0, -b - 8, 0, 88, 17, 14, 2);
    for (const i of both) bolt(i * 33, -b - 17, 0, 3, true);
    box(oxide, 0, -b - 18, 0, 33, 6, 7, 1);
  }
  if (scene === "pins" && name.startsWith("Peg")) {
    turn(metal, 0, -14, 0, 8, 4, 1);
    turn(bronze, 0, -17, 0, 5, 3, 1, 6);
  }
  if ((scene === "mixer" && name.endsWith("rake")) || (scene === "plow" && name === "Blade")) {
    const h = 119;
    turn(metal, 0, 0, h * 0.5, 5.5, h);
    turn(bronze, 0, 0, c + 5, 9, 11, 2, 6);
    housing(0, 0, h, 38, 29, 24, scene === "mixer" ? enamel : oxide);
  }
  if (scene === "penetration" && name === "Probe") {
    race(metal, 0, 0, 0, 30.5, 28, 3);
    turn(bronze, 0, 0, 30, 9, 8, 2, 6);
  }
  if (["penetration", "mixer", "plow"].includes(scene) && name === "Left wall") {
    for (const j of both) {
      box(iron, 165 + j * 164, 0, c + 5, 18, 106, 12, 2);
      turn(metal, 165, j * 28, c + 12, 5, 342, 0);
      bolt(165 + j * 164, -41, c + 12, 3.5);
    }
    if (scene === "penetration") {
      box(satin, 165, 0, c + 28, 44, 89, 14, 2);
      race(blueSteel, 165, 0, c + 39, 28, 18, 11);
      for (const j of both) turn(bronze, 165, j * 29, c + 20, 8, 23);
    }
  }
}

// World assemblies use the fixture's neutral coordinates. shop(parts, link)
// binds every screw, cover and cable to the same transform as its carrier.
function fitWorld(scene, parts) {
  const { box, turn, line, race, bolt, flange, socket, motor, rule, housing, feet } = shop(parts);
  const first = shop(parts, "fixture.0"),
    second = shop(parts, "fixture.1");
  const head = shop(parts, "probe.0"),
    tool = shop(parts, "probe.1"),
    body = shop(parts, "body.0");
  switch (scene) {
    case "team_lift":
      for (const i of both) {
        const x = i * 96;
        motor(x, 0, 179, 15, 24, i < 0 ? blueSteel : enamel);
        turn(bronze, x, -28, 18, 6, 8, 1, 6);
        line(rubber, 2.4, [x, -18, 190], [x + i * 45, -32, 195], [x + i * 32, -45, 18], [x, -31, 18]);
        const pad = i < 0 ? head : tool;
        pad.box(iron, -23, 0, 17, 27, 38, 7, 1.4);
        for (const j of both) pad.bolt(-25, j * 12, 21, 2.7);
        body.box("#b97642", i * 29, 0, 36, 8, 56, 2, 0.4);
        for (const t of both) body.bolt(i * 29, 21 * t, 37, 1.9);
      }
      break;
    case "snap_strip":
      for (const s of both) {
        box(iron, s * 62, 20, 98, 12, 67, 14, 1.6);
        turn(metal, s * 62, 48, 80, 5, 160);
        rule(s * 55, -16, 55, 76, 10);
        flange(s * 55, -16, 99, 12, 1);
      }
      box(satin, 0, 48, 161, 143, 20, 13, 2);
      box(iron, 0, 23, 164, 27, 69, 13, 2);
      race(bronze, 0, 0, 169, 13, 6.2, 9);
      head.turn(bronze, 0, 0, 24, 13, 6, 2, 6);
      head.turn(metal, 0, 0, 96, 5.9, 65);
      for (let i = 0; i < 5; i++) shop(parts, "node." + i).race(iron, 0, 0, 0, 9.3, 8, 2, 0);
      break;
    case "tripod_pick":
      // Cantilevered Z slide over the three independent radial jaws.
      for (const i of both) {
        box(iron, 43 * i, 90, 133, 17, 25, 266, 2);
        turn(metal, 43 * i, 76, 136, 5, 270);
        box(satin, 43 * i, 88, 9, 41, 41, 18, 2);
        for (const s of both) bolt(43 * i + 13 * s, 87, 19, 3);
        head.turn(bronze, 43 * i, 76, 135, 10, 36);
      }
      box(iron, 0, 88, 269, 114, 33, 16, 3);
      turn(metal, 0, 89, 138, 6, 268);
      motor(0, 89, 277, 19, 27);
      head.box(satin, 0, 67, 136, 110, 53, 15, 2);
      head.box(iron, 0, 22, 136, 42, 70, 15, 3);
      head.race(bronze, 0, 0, 139, 22, 15, 16);
      head.race(metal, 0, 0, 106, 53, 35, 7);
      head.flange(0, 0, 203, 17);
      for (let i = 0; i < 3; i++) {
        const finger = shop(parts, "probe." + (i * 2 + 1)),
          t = (i * 2 * Math.PI) / 3;
        finger.turn(bronze, 0, 0, 22, 7, 5, 2, 6);
        finger.flange(0, -9, 75, 8, 1);
        head.box(iron, 45 * Math.cos(t), 45 * Math.sin(t), 101, 41, 14, 9, 1, t);
        head.bolt(59 * Math.cos(t), 59 * Math.sin(t), 106, 3);
      }
      break;
    case "vacuum_pick":
    case "curved_pick":
      motor(0, 43, 223, 17, 30, scene === "curved_pick" ? enamel : blueSteel);
      turn(metal, 0, 43, 110, 4, 217);
      head.box(iron, 0, 21, 37, 20, 59, 16, 2);
      head.turn(bronze, 0, 43, 38, 10, 23, 2, 6);
      head.housing(-24, 0, 53, 27, 18, 18, blueSteel);
      head.line(blueSteel, 2.2, [-24, 0, 63], [-29, -28, 81], [3, -13, 68], [0, -8, 38]);
      head.turn(bronze, 0, 0, 16, 9, 6, 2, 6);
      if (scene === "curved_pick") body.race(iron, 0, 0, 0, 30.3, 29, 4);
      else
        for (const s of both) {
          body.box("#b97642", s * 36, 0, 0, 5, 59, 52, 0.6);
          for (const j of both) body.bolt(s * 36, -30, j * 18, 1.8, true);
        }
      break;
    case "motor_lift":
    case "coil_lift":
      if (scene === "coil_lift") {
        for (let z = 14; z < 162; z += 5) race(copper, 0, 50, z, 13, 6, 4.2);
        for (const s of both) turn(iron, 0, 50, 88 + s * 74, 16, 9);
      } else {
        motor(0, 50, 204, 16, 24, blueSteel);
        for (let i = 1; i <= 18; i++) turn(bronze, 0, 50, i * 9, 5.2, 2);
      }
      housing(-41, 48, 14, 31, 34, 27, iron);
      line(oxide, 1.9, [-45, 46, 29], [-52, 78, 75], [-42, 66, 180], [-14, 50, 188]);
      for (const s of both) {
        head.turn(bronze, s * 69, 27, 1, 10, 14);
        head.bolt(s * 41, 28, 6, 2.5);
      }
      break;
    case "soft_landing":
      head.flange(0, 0, 26, 16);
      for (const s of both) {
        turn(bronze, s * 69, 26, 17, 8, 14);
        box(satin, s * 68, 19, 15, 21, 16, 8, 1);
        socket(s * 68, 11, 15, 6);
        line(rubber, 2, [68 * s, 19, 14], [89 * s, 18, 25], [77 * s, -24, -3], [33 * s, -13, -5]);
      }
      race(iron, 0, 0, -9, 43, 36, 7);
      break;
    case "jaw_center":
      for (const s of both) {
        turn(satin, s * 90, 0, 10, 10, 26, 0);
        turn(bronze, s * 106, 0, 10, 9, 11, 0, 6);
        turn(iron, s * 115, 0, 10, 15, 7, 0, 32);
        for (let i = 0; i < 8; i++)
          turn(
            metal,
            s * 119,
            11 * Math.cos((i * Math.PI) / 4),
            10 + 11 * Math.sin((i * Math.PI) / 4),
            1.6,
            2,
            0,
          );
        const jaw = s < 0 ? head : tool;
        jaw.flange(s * 8, -34, -8, 8, 1);
        for (let j = -3; j <= 3; j++) jaw.box(satin, s * 11, j * 5, 8, 6, 2, 15, 0.5);
      }
      break;
    case "gears":
      for (const [x, r, joint, count] of [
        [-30, 60, first, 8],
        [60, 30, second, 6],
      ]) {
        turn(iron, x, 0, 34, 0.52 * r, 30, 2, 48);
        race(bronze, x, 0, 48, 0.54 * r, 0.35 * r, 7);
        joint.race(metal, x, 0, 88, r * 0.85, r * 0.79, 2.4);
        joint.turn(bronze, x, 0, 98, 10, 4, 2, 6);
        joint.bolt(x, 0, 101, 4);
        for (let i = 1; i < count; i++) {
          const t = (i * 2 * Math.PI) / count,
            cx = x + r * 0.65 * Math.cos(t),
            cy = r * 0.65 * Math.sin(t);
          joint.turn(iron, cx, cy, 88.4, 0.105 * r, 1);
          joint.race(satin, cx, cy, 89, 0.124 * r, 0.092 * r, 1.5);
        }
      }
      break;
    case "balance":
      flange(0, -45, 180, 19, 1);
      for (const s of both) {
        turn(metal, s * 17, 33, 95, 4, 158);
        box(iron, s * 20, 42, 24, 37, 45, 21, 3);
        bolt(s * 27, 37, 35, 4);
        first.box(satin, s * 143, 0, 170, 45, 55, 5, 1);
        first.bolt(s * 156, 15, 191, 3);
      }
      rule(0, 32, 90, 124, 19);
      housing(0, -27, 33, 99, 39, 37);
      break;
    case "fan":
      // Rolled wire guard on stand-offs. Keep the hub and blade tips visible.
      for (const r of [48, 76, 102, 116]) race(metal, 0, -32, 140, r, r - 2, 3, 1);
      for (let i = 0; i < 8; i++) {
        const t = (i * Math.PI) / 4;
        box(satin, 72 * Math.cos(t), -34, 140 + 72 * Math.sin(t), 91, 3, 4, 0.6, t, 1);
      }
      for (const s of both) {
        turn(iron, s * 116, 7, 140, 5, 83, 1);
        box(satin, s * 67, 48, 140, 106, 9, 12, 1);
      }
      second.flange(0, -23, 140, 17, 1);
      line(rubber, 3, [16, 55, 145], [99, 63, 135], [100, 55, 41], [49, 51, 26]);
      break;
    case "burner":
      for (const z of [66, 87]) race(copper, 0, 0, z, 92, 88, 3);
      race(metal, 0, 0, 96, 90, 83, 6);
      box(satin, 116, 0, 82, 54, 27, 18, 2);
      for (const s of both) bolt(110, s * 8, 92, 3);
      for (let i = 0; i < 9; i++) box(rubber, 142 + i * 7, 0, 93, 2, 21, 2, 0.5);
      for (let i = -5; i <= 5; i++) box(satin, i * 18, -172, 14, 11, 2, 8, 1);
      first.bolt(0, -130, 53, 5);
      break;
    case "fridge":
      first.box(iron, 0, -111, 52, 177, 5, 41, 4);
      for (let i = -10; i <= 10; i++) first.box(satin, i * 7.6, -114, 52, 3, 3, 31, 0.6);
      first.box(rubber, -44, -111, 249, 79, 5, 32, 3);
      for (const s of both) first.bolt(78, -130, 174 + s * 47, 3.8, true);
      first.box(metal, -48, -114, 250, 55, 3, 5, 1);
      for (const s of both) {
        box(satin, 109 * s, 0, 66, 2, 156, 58, 1);
        for (let j = -6; j <= 6; j++) box(iron, 111 * s, j * 10, 66, 2, 5, 39, 0.5);
      }
      break;
    case "pump":
    case "tap":
      for (const s of both) {
        const x = 100 * s,
          z = s === (scene === "pump" ? 1 : -1) ? 218 : 18;
        race(glass, x, 0, z + 32, 42, 40, 63);
        race(metal, x, 0, z + 64, 45, 39, 5);
        for (let i = 0; i < 7; i++) box(iron, x, -42, z + i * 9, i % 3 ? 8 : 16, 1, 0.8);
        turn(bronze, x * 0.65, 0, 129, 13, 16, 0, 6);
        turn(iron, x * 0.79, 0, 129, 11, 6, 0);
      }
      if (scene === "pump") {
        for (let i = 0; i < 5; i++) race(satin, -100, 0, 109 + 8 * i, 40, 36, 3);
        first.bolt(-100, 0, 164, 5);
        line(blueSteel, 3, [-129, 0, 130], [-176, -8, 125], [-170, -45, 23], [-125, -42, 11]);
      } else {
        turn(bronze, -100, 0, 140, 16, 10, 2, 6);
        first.bolt(-100, 0, 150, 5);
        for (let j = 0; j < 3; j++) turn(satin, 100, 0, 74 + j * 5, 13, 4);
      }
      break;
    case "latch":
      box(iron, -40, -75, 168, 118, 43, 7, 2);
      for (const i of both) for (const j of both) bolt(-40 + i * 48, -75 + j * 13, 172, 3.5);
      race(metal, -112, -75, 145, 22, 16, 5, 0);
      line(rubber, 3, [12, -78, 159], [55, -90, 184], [117, -81, 159], [103, -65, 141]);
      for (const i of both) second.turn(bronze, -16, i * 44, 76, 10, 5, 0, 6);
      break;
    case "cart":
      head.flange(0, -17, 0, 22, 1);
      for (const x of [-91, 271]) {
        box(satin, x, 48, 23, 48, 66, 24, 3);
        rule(x, 32, 132, 175, 17);
        flange(x, 9, 270, 14, 1);
      }
      motor(-91, 40, 295, 17, 25, blueSteel);
      turn(iron, 90, 49, 300, 3, 352, 0);
      head.box(satin, 0, 41, 26, 56, 28, 15, 2);
      break;
    case "turret":
      for (let i = 0; i < 6; i++) race(iron, 0, 0, 21 + i * 10, 54, 50, 4);
      head.flange(0, 0, 21, 21);
      head.socket(23, -25, 3, 8);
      head.line(oxide, 2.2, [23, -27, 3], [9, -49, -6], [-26, -49, 7], [-33, -22, 2]);
      tool.turn(bronze, -18, 0, 0, 12, 12, 0, 6);
      for (const s of both) first.bolt(222, -40, 110 + s * 28, 4, true);
      break;
    case "launch":
      for (const i of both) {
        turn(metal, 45 * i, 45, 49, 4, 135);
        first.turn(bronze, 45 * i, 45, 35, 8, 25);
        first.bolt(41 * i, -43, 45, 3);
      }
      for (const z of [-11, -5, 1, 7, 13]) race(satin, 0, 0, z, 41, 37, 3);
      housing(-63, -60, 1, 51, 31, 33, blueSteel);
      line(blueSteel, 3, [-49, -48, 4], [-36, -42, 21], [-22, -44, 20], [-19, -31, 4]);
      box(iron, 0, 66, 300, 49, 29, 18, 3);
      flange(0, 51, 300, 9, 1);
      break;
    case "catch":
      for (const s of both) {
        box(iron, 64 + s * 132, 0, 17, 21, 129, 14, 2);
        for (const t of both) {
          bolt(64 + s * 132, t * 47, 25, 3);
          first.turn(bronze, s * 29, t * 49, 20, 11, 22, 0);
        }
        first.box(satin, 0, s * 60, 63, 97, 8, 7, 1);
      }
      first.race(rubber, 0, 0, 61, 39, 33, 3);
      turn(metal, 65, 0, 18, 4, 269, 0);
      break;
    case "gripper":
      for (const i of both) {
        const jaw = i < 0 ? first : second;
        jaw.turn(bronze, i * 73, 0, 66, 7, 5, 2, 6);
        jaw.line(rubber, 2, [i * 73, 0, 68], [i * 96, -5, 81], [i * 99, -7, 58], [i * 86, -6, 51]);
        turn(iron, i * 105, 0, 6, 11, 24, 0);
        turn(bronze, i * 117, 0, 6, 9, 8, 0, 6);
        flange(i * 95, -50, 4, 8, 1);
      }
      break;
    default:
      fitStation(scene, parts);
  }
}

// Bench fixtures for the linear, rotary and fluid stations.
function fitStation(scene, parts) {
  const { box, turn, line, race, bolt, flange, socket, motor, rule, housing } = shop(parts);
  const first = shop(parts, "fixture.0"),
    second = shop(parts, "fixture.1"),
    head = shop(parts, "probe.0");
  switch (scene) {
    case "gantry":
      head.turn(iron, -69, 0, 0, 19, 8, 0);
      for (const i of both) {
        head.box(satin, -41 + i * 21, 0, -29, 23, 42, 14, 2);
        for (const j of both) head.bolt(-41 + i * 21, 16 * j, -21, 3);
        for (const j of both) bolt(155 + i * 17, 80 + j * 25, 85, 3.5);
      }
      turn(metal, -42, 40, 20, 4, 170, 1);
      housing(-42, -41, 24, 37, 26, 24);
      line(rubber, 2.6, [-42, -53, 24], [-111, -66, 42], [-91, 17, 15], [-63, 17, 15]);
      race(metal, 155, 80, 89, 13, 9, 6);
      break;
    case "button":
      socket(121, -42, 40, 11);
      line(rubber, 3, [121, -51, 40], [121, -81, 2], [69, -43, 6], [67, -35, 11]);
      turn(bronze, 67, -35, 14, 7, 7, 2, 6);
      race(metal, 118, 0, 82, 10, 7, 6);
      for (const i of both) {
        box(iron, 119, i * 42, 69, 58, 1, 3);
        for (let j = 0; j < 6; j++) box(iron, 100 + j * 7, i * 42, 24, 3, 2, 10, 0.5);
        bolt(-34, i * 20, 59, 3);
      }
      for (let j = 0; j < 4; j++) race(iron, -48 + 8 * j, 0, 45, 19, 16, 3, 0);
      break;
    case "drawer":
      for (const i of both) {
        // Nested channels with a brass end stop on each slide.
        box(iron, 318, i * 161, 82, 238, 6, 31, 1.5);
        first.box(metal, 180, i * 154, 81, 194, 4, 10, 0.8);
        first.turn(bronze, 94, i * 157, 81, 7, 4, 1);
        for (const x of [234, 365, 428]) turn(metal, x, i * 157, 73, 3.5, 4, 1);
        first.turn(bronze, 46, 68 * i, 119, 8, 6, 1);
        for (const y of [-110, 110]) first.turn(iron, 69, y, 90 + 49 * i, 4, 3, 0, 8);
        box(iron, 337, i * 174, 27, 221, 8, 11, 2);
      }
      socket(-4, -33, 47, 11);
      line(rubber, 4, [-4, -42, 47], [-39, -98, 19], [22, -147, 8], [25, -113, 4]);
      turn(bronze, 25, -113, 7, 11, 10, 2, 6);
      break;
    case "door":
      for (let i = 0; i < 12; i++) race(bronze, 0, 0, 70 + 5 * i, 15, 10, 4);
      for (const z of [65, 135]) first.race(bronze, 185, -18, z, 9, 4.5, 4, 1);
      first.turn(rubber, 185, -30, 100, 6.2, 49);
      flange(-9, 0, 205, 13);
      head.flange(0, 0, -78, 11);
      for (let k = 0; k <= 24; k++) {
        const a = (k * Math.PI) / 48;
        turn(k % 6 ? satin : bronze, 177 * Math.cos(a), 177 * Math.sin(a), 7.5, k % 6 ? 1.6 : 3, 1.4);
      }
      break;
    case "press":
    case "release": {
      const plate = shop(parts, "fixture.2");
      for (const i of both) {
        for (const j of both) {
          plate.bolt(62 * i, 62 * j, 91, 4);
          bolt(98 * i, 16 * j, 301, 3.6);
        }
        if (scene === "press") {
          second.box(satin, i * 79, 0, 161, 35, 25, 12, 2);
          second.race(bronze, i * 98, 0, 161, 14, 9.2, 27);
          for (const j of both) second.bolt(i * 48, j * 48, 170, 4);
        } else {
          const jaw = i < 0 ? first : second;
          jaw.box(satin, i * 51, 0, 278, 29, 52, 10, 1);
          jaw.flange(i * 51, -26, 257, 9, 1);
          jaw.turn(bronze, i * 51, 0, 280, 7, 30, 0, 6);
          for (let k = 0; k < 8; k++) jaw.box(rubber, i * 39, -25, 226 + 6 * k, 5, 3, 3, 0.5);
        }
      }
      if (scene === "press") {
        race(satin, 0, 0, 306, 24, 11, 11);
        race(bronze, 0, 0, 314, 18, 11, 6);
        second.race(iron, 0, 0, 174, 22, 10, 9);
        first.turn(rubber, 63, 0, 271, 10, 13);
      } else {
        turn(metal, 0, 0, 280, 5, 213, 0);
        housing(0, 0, 313, 71, 42, 24, blueSteel);
        line(rubber, 3, [17, -25, 313], [85, -55, 321], [121, -46, 301], [98, -21, 291]);
      }
      break;
    }
    case "conveyor":
      for (const i of both) {
        for (const x of [-18, 162]) {
          box(satin, x, i * 50, 23, 11, 19, 26, 2);
          bolt(x, i * 50, 37, 3.2);
        }
        for (let x = 18; x < 144; x += 36) bolt(x, i * 49, 55, 2.2);
      }
      housing(0, 76, 38, 47, 30, 41, enamel);
      turn(iron, 0, 60, 50, 12, 10, 1);
      line(rubber, 3, [22, 76, 34], [93, 107, 12], [153, 71, 6], [153, 52, 18]);
      for (let k = 0; k < 5; k++) {
        const roll = shop(parts, "fixture." + k);
        for (const i of both) roll.race(rubber, k * 36, 23 * i, 50, 17.95, 16, 7, 1);
      }
      break;
    case "pendulum":
      head.flange(0, -22, 0, 13, 1);
      head.race(bronze, 0, 0, -157, 10, 6, 11);
      head.turn(metal, 0, 0, -180, 25.3, 6, 1);
      for (const i of both) {
        box(iron, 222 * i, 37, 158, 16, 13, 254, 2);
        for (const z of [44, 270]) bolt(222 * i, 30, z, 4, true);
        for (const y of [-12, 85]) bolt(i * 145, y, 15, 6);
      }
      for (let k = -29; k <= 29; k++) {
        const a = (k * Math.PI) / 60;
        box(iron, 201 * Math.sin(a), 33, 260 - 201 * Math.cos(a), 1.5, 2, k % 5 ? 8 : 15, 0, a, 1);
      }
      break;
    case "push":
    case "impact":
      for (const i of both) {
        for (const x of scene === "impact" ? [130, 300, 425] : [220]) {
          box(iron, x, i * 78, 29, 18, 18, 36, 2);
          turn(bronze, x, i * 68, 36, 7.5, 6, 1, 6);
          turn(rubber, x, i * 64, 36, 5, 4, 1);
          turn(i > 0 ? signalOrange : glass, x, i * 61, 36, 3.7, 3, 1);
          bolt(x, i * 78, 48, 3);
        }
        race(bronze, -40 + i * 7, 0, 25, 28, 24, 5, 0);
      }
      socket(-77, -50, 25, 11);
      line(rubber, 4, [-77, -59, 25], [-101, -99, 55], [1, -135, 11], [38, -95, -13]);
      turn(bronze, 38, -96, -13, 9, 11, 1, 6);
      break;
    case "station":
      motor(-300, 0, 275, 43, 53, blueSteel);
      turn(bronze, -249, 0, 301, 16, 37, 0, 6);
      line(iron, 10, [-234, 0, 301], [-155, 0, 314], [-104, 26, 361], [-33, 0, 361]);
      turn(bronze, -38, 0, 361, 14, 21, 0, 6);
      for (const z of [281, 334, 374]) race(metal, 0, 0, z, 38, 33, 10);
      race(bronze, 0, 0, 222, 17, 10, 10);
      rule(0, 96, 178, 165, 20);
      housing(-267, -81, 35, 130, 63, 92);
      for (const i of both) {
        for (const j of both) second.bolt(81 * i, 81 * j, 11, 6);
        second.race(iron, 0, 0, 49 + i * 29, 46, 40, 4);
      }
      break;
  }
}
