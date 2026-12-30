import * as T from "three";
import { racks, type Rack, type WashView } from "../../browser/wash.ts";

// The standalone test articles occupy the same footprint as the native
// plate and cup. A furnished kitchen instead supplies its own rack articles.
function dish(rack: Rack) {
  const plate = rack === "lower_rack";
  const profile = plate
    ? [
        [0, 2],
        [51, 2],
        [53, 0],
        [57, 0],
        [60, 3],
        [77, 5],
        [104, 14],
        [106, 16],
        [105, 18],
        [101, 18],
        [75, 9],
        [60, 7],
        [0, 7],
      ]
    : [
        [0, 1],
        [29, 1],
        [31, 0],
        [34, 0],
        [36, 5],
        [42, 106],
        [41, 108],
        [39, 108],
        [38, 106],
        [32, 9],
        [28, 6],
        [0, 6],
      ];
  const pot = new T.Mesh(
    new T.LatheGeometry(
      profile.map(([r, h]) => new T.Vector2(r / 1000, h / 1000)),
      64,
    ),
    new T.MeshStandardMaterial({
      color: plate ? 0xf6f0dc : 0x429898,
      roughness: 0.25,
    }),
  );
  pot.name = plate ? "wash_plate" : "wash_cup";
  const stain = new T.MeshStandardMaterial({
    color: 0x985027,
    transparent: true,
    depthWrite: false,
  });
  for (let i = 0; i < 12; i++) {
    const dot = new T.Mesh(
      new T.SphereGeometry(0.003 + (i % 4) * 0.001, 10, 6),
      stain,
    );
    const radius = (plate ? 0.036 : 0.017) * (1 + 0.4 * Math.sin(i * 12));
    dot.position.set(
      radius * Math.cos(2.4 * i),
      plate ? 0.007 : 0.006,
      radius * Math.sin(2.4 * i),
    );
    dot.scale.set(1, 0.18, 0.7);
    pot.add(dot);
  }
  return { pot, stain };
}

export function dishwasherDetails(
  root: T.Object3D,
  stock?: Record<Rack, T.Object3D[]>,
) {
  // Compute dish footprints in the closed tub frame before moving the carriers.
  const footprints = racks.map((rack, i) => {
    if (!stock?.[rack].length)
      return [
        i
          ? { x: 0.106, z: -0.065, radius: 0.042 }
          : { x: -0.131, z: -0.104, radius: 0.106 },
      ];
    return stock[rack].map((article) => {
      const bounds = new T.Box3().setFromObject(article, true);
      const center = root.worldToLocal(bounds.getCenter(new T.Vector3()));
      const size = bounds.getSize(new T.Vector3());
      // Swaps on the rack keep their authored centre but can change radius.
      const footprint = {
        x: center.x,
        z: center.z,
        radius: Math.min(size.x, size.z) / 2,
      };
      article.userData.rack = footprint;
      return footprint;
    });
  });
  const screens =
    stock && typeof document !== "undefined" ? kitchenDisplay(root) : undefined;
  const samples = racks.map((r) => {
    if (stock?.[r].length) return;
    const sample = dish(r);
    root.add(sample.pot);
    return sample;
  });
  // One instanced draw for the eight water columns and their broken tips.
  const count = 32;
  const spray = new T.InstancedMesh(
    new T.SphereGeometry(0.003, 7, 5),
    new T.MeshBasicMaterial({
      color: 0x75d6ff,
      transparent: true,
      opacity: 0.78,
      depthWrite: false,
    }),
    8 * count,
  );
  spray.name = "wash_spray";
  spray.userData.instance = "dishwasher";
  spray.frustumCulled = false;
  spray.visible = false;
  spray.count = 0;
  root.add(spray);
  const drop = new T.Object3D();
  return (q: Record<string, number>, wash?: WashView) => {
    for (const [i, r] of racks.entries()) {
      const sample = samples[i];
      const load = wash?.[r];
      for (const article of stock?.[r] ?? [])
        article.visible = load?.loaded ?? true;
      if (!sample) continue;
      const { pot, stain } = sample;
      pot.visible = !!load && (load.loaded || !stock);
      if (!load) continue;
      pot.position.set(
        i ? 0.106 : -0.131,
        load.loaded ? (i ? 0.542 : 0.242) : 0.9,
        load.loaded
          ? (q[r] ?? 0) * (i ? 0.32 : 0.364) - (i ? 0.065 : 0.104)
          : 0.04,
      );
      pot.rotation.x = load.loaded ? Math.PI : 0;
      if (load.loaded) pot.position.y += i ? 0.108 : 0.018;
      pot.material.roughness = 0.3 - 0.22 * load.wet;
      stain.opacity = 0.92 * (1 - load.washed);
    }
    screens?.(wash?.display ?? "Normal");
    const closed = !(q.door > 0.01 || q.upper_rack > 0 || q.lower_rack > 0);
    spray.visible = !!wash?.spraying && closed;
    spray.count = spray.visible ? 8 * count : 0;
    if (spray.visible && wash) {
      const theta = (q.spray_arm ?? 0) * 2 * Math.PI;
      const speed = wash.rinse ? 3.15 : 3.48;
      for (let i = 0; i < 8; i++) {
        const angle = theta + (i % 2) * Math.PI;
        const c = Math.cos(angle),
          s = Math.sin(angle);
        const r = 0.052 + 0.043 * Math.floor(i / 2);
        const x = r * c - 0.006 * s,
          z = -r * s - 0.006 * c;
        let top = 0.765;
        for (const [level, rack] of racks.entries()) {
          if (
            wash[rack].loaded &&
            footprints[level].some(
              (p) => Math.hypot(x - p.x, z - p.z) < p.radius,
            )
          ) {
            top = level ? 0.542 : 0.242;
            break;
          }
        }
        const end =
          (speed -
            Math.sqrt(Math.max(0, speed * speed - 19.62 * (top - 0.201)))) /
          9.81;
        for (let j = 0; j < count; j++) {
          const index = i * count + j;
          const u = (j + ((wash.elapsed * 14 + i * 0.37) % 1)) / count;
          const t = end * u;
          const spread = 0.012 * u * u;
          const height = ((speed - 9.81 * t) * end) / count;
          const radius = Math.min(0.003, height * 0.48);
          drop.position.set(
            x + spread * Math.sin(index * 5),
            0.201 + t * (speed - 4.905 * t),
            z + spread * Math.cos(index * 3),
          );
          drop.scale.set(
            radius,
            Math.max(radius, height * (0.87 - 0.62 * u)),
            radius,
          );
          drop.scale.divideScalar(0.003);
          drop.updateMatrix();
          spray.setMatrixAt(index, drop.matrix);
        }
      }
      spray.instanceMatrix.needsUpdate = true;
    }
    return !!wash?.interior && closed;
  };
}

// Kitchen GLBs contain a printed program name. Cover the print with the
// controller's readout at the same fixed fascia position.
function kitchenDisplay(root: T.Object3D) {
  const canvas = document.createElement("canvas");
  canvas.width = 320;
  canvas.height = 128;
  const ctx = canvas.getContext("2d")!;
  const map = new T.CanvasTexture(canvas);
  map.colorSpace = T.SRGBColorSpace;
  const screen = new T.Mesh(
    new T.PlaneGeometry(0.084, 0.036),
    new T.MeshBasicMaterial({ map }),
  );
  screen.position.set(0, 0.825, 0.305);
  screen.name = "dishwasher.readout";
  root.add(screen);
  let last = "";
  return (text: string) => {
    if (text === last) return;
    last = text;
    ctx.fillStyle = "#061519";
    ctx.fillRect(0, 0, 320, 128);
    ctx.font = "bold 81px monospace";
    ctx.fillStyle = "#99f5e1";
    ctx.textAlign = "center";
    ctx.fillText(text, 160, 92, 292);
    map.needsUpdate = true;
  };
}
