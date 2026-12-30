import * as T from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

// Studio visual supplements use metres in glTF Y-up space. Existing links and
// collision geometry stay in the native asset. Additional meshes are visual only.
export function applianceDetails(
  id: string,
  root: T.Object3D,
  nodes: Map<string, T.Object3D>,
) {
  const details = new T.Group();
  details.name = "appliance_detail";
  const replaced = new Set<string>();
  let flow: T.Group | undefined, coffee: T.Mesh | undefined;
  function add(
    name: string,
    geometry: T.BufferGeometry,
    material: T.Material,
    x: number,
    y: number,
    z: number,
  ) {
    const child = new T.Mesh(geometry, material);
    child.name = name;
    child.position.set(x, y, z);
    child.castShadow = !material.transparent;
    child.receiveShadow = true;
    details.add(child);
    return child;
  }
  const steel = new T.MeshStandardMaterial({
    color: 0xb4b9bd,
    metalness: 0.9,
    roughness: 0.28,
  });
  const seal = new T.MeshStandardMaterial({ color: 0x242627, roughness: 0.67 });
  if (id === "bench_blender" || id === "coffee_grinder") {
    const blender = id === "bench_blender";
    for (const name of [
      "wall0",
      "wall1",
      "back",
      ...(blender ? ["bar0", "bar1"] : ["window"]),
    ]) {
      if (nodes.has(name)) replaced.add(name);
    }
    const bottom = blender ? 0.132 : 0.107,
      top = blender ? 0.341 : 0.175;
    const r = blender ? 0.073 : 0.057;
    // A hollow, tapered, square-section jar. Corner fillets merge into the
    // circular base. Inner surfaces and the rolled top edge catch highlights.
    const vertices: number[] = [],
      indices: number[] = [];
    const rings = [
      [bottom, r * 0.84, 2],
      [bottom + 0.004, r * 0.87, 2.4],
      [bottom + 0.018, r * 0.9, 3.4],
      [top - 0.005, r, 5],
      [top - 0.001, r + 0.0006, 5],
      [top, r, 5],
      [top, r - 0.003, 5],
      [top - 0.001, r - 0.004, 5],
      [top - 0.005, r - 0.004, 5],
      [bottom + 0.018, r * 0.9 - 0.004, 3.4],
      [bottom + 0.004, r * 0.87 - 0.004, 2.4],
      [bottom, r * 0.84 - 0.004, 2],
    ];
    const count = 96;
    rings.forEach(([y, radius, n], i) => {
      for (let j = 0; j < count; j++) {
        const a = (j * 2 * Math.PI) / count;
        const factor =
          radius /
          (Math.abs(Math.cos(a)) ** n + Math.abs(Math.sin(a)) ** n) ** (1 / n);
        vertices.push(factor * Math.cos(a), y, factor * Math.sin(a));
        const b = i * count + j,
          c = i * count + ((j + 1) % count);
        if (i) indices.push(b - count, b, c, c, c - count, b - count);
      }
    });
    const jar = new T.BufferGeometry();
    jar.setAttribute("position", new T.Float32BufferAttribute(vertices, 3));
    jar.setIndex(indices);
    jar.computeVertexNormals();
    add(
      "vessel",
      jar,
      new T.MeshPhysicalMaterial({
        color: blender ? 0xbddde0 : 0x626971,
        roughness: 0.13,
        transparent: blender,
        opacity: blender ? 0.26 : 1,
        depthWrite: !blender,
        metalness: blender ? 0 : 0.78,
        clearcoat: 0.7,
        side: T.DoubleSide,
      }),
      0,
      0,
      0,
    );
    add(
      "gasket",
      new T.CylinderGeometry(r * 0.87, r * 0.89, 0.005, 80),
      seal,
      0,
      bottom + 0.001,
      0,
    );
    if (blender) {
      for (const y of [0.161, 0.311]) {
        add(
          "handle_mount_" + y,
          new RoundedBoxGeometry(0.065, 0.019, 0.025, 4, 0.004),
          seal,
          0.091,
          y,
          0,
        );
        add(
          "handle_trim_" + y,
          new RoundedBoxGeometry(0.008, 0.02, 0.026, 4, 0.002),
          steel,
          0.084,
          y,
          0,
        );
      }
      for (let i = 0; i <= 12; i++) {
        const y = 0.162 + i * 0.012;
        const radius =
          0.9 * r + (0.1 * r * (y - bottom - 0.018)) / (top - bottom - 0.023);
        add(
          "graduation_" + i,
          new T.BoxGeometry(i % 3 === 0 ? 0.021 : 0.012, 0.001, 0.0006),
          seal,
          0,
          y,
          radius + 0.0003,
        );
      }
    }
  } else if (id === "espresso_machine") {
    const porcelain = new T.MeshStandardMaterial({
      color: 0xfaf6ed,
      roughness: 0.21,
    });
    add(
      "demitasse",
      new T.LatheGeometry(
        [
          [0, 0],
          [0.028, 0],
          [0.03, 0.002],
          [0.031, 0.009],
          [0.035, 0.04],
          [0.037, 0.066],
          [0.036, 0.068],
          [0.034, 0.068],
          [0.033, 0.067],
          [0.031, 0.04],
          [0.027, 0.009],
          [0.026, 0.007],
          [0, 0.007],
        ].map(([x, y]) => new T.Vector2(x, y)),
        80,
      ),
      porcelain,
      0,
      0.04,
      0.065,
    );
    add(
      "cup_handle",
      new T.TorusGeometry(0.017, 0.004, 12, 48, Math.PI * 1.2),
      porcelain,
      0.036,
      0.077,
      0.065,
    ).rotation.z = -Math.PI * 0.6;
    coffee = add(
      "crema",
      new T.CylinderGeometry(0.03, 0.03, 0.002, 64),
      new T.MeshStandardMaterial({ color: 0xae612e, roughness: 0.46 }),
      0,
      0.049,
      0.065,
    );
    flow = new T.Group();
    details.add(flow);
    for (const x of [-0.016, 0.016]) {
      const stream = add(
        "pour_" + x,
        new T.CylinderGeometry(0.0018, 0.0012, 1, 12),
        new T.MeshStandardMaterial({ color: 0x68290b, roughness: 0.18 }),
        x,
        0.5,
        0.045,
      );
      flow.add(stream);
    }
  } else if (id === "oven") {
    const zones = ["front_left", "front_right", "rear_left", "rear_right"].map(
      (key, i) => {
        // The two 0.2 mm decals can share a depth-buffer step with the glass.
        for (const [prefix, units] of [
          ["ring_", -2],
          ["zone_", -4],
        ] as const) {
          const layer = nodes.get(prefix + i);
          if (layer instanceof T.Mesh) {
            layer.material = layer.material.clone();
            layer.material.polygonOffset = true;
            layer.material.polygonOffsetUnits = units;
          }
        }
        const radius = i === 1 || i === 2 ? 0.082 : 0.109;
        const ring = add(
          key + "_heat",
          new T.RingGeometry(0.03, radius, 64),
          new T.MeshBasicMaterial({
            color: 0xff4217,
            transparent: true,
            polygonOffset: true,
            polygonOffsetUnits: -6,
          }),
          i % 2 ? 0.145 : -0.145,
          0.901,
          i > 1 ? -0.143 : 0.143,
        );
        ring.rotation.x = -Math.PI / 2;
        return { key, ring };
      },
    );
    root.add(details);
    return {
      details,
      replaced,
      update(_on: boolean, _value: number, q: Record<string, number>) {
        for (const { key, ring } of zones) {
          ring.visible = q[key] > 0;
          (ring.material as T.Material).opacity = 0.7 * (q[key] ?? 0);
        }
      },
    };
  } else if (id === "sink") {
    const water = sinkWater(details);
    root.add(details);
    return {
      details,
      replaced,
      update(on: boolean, value: number, q: Record<string, number>) {
        water(q.spout ?? 0, on ? (q.hot ?? 0) + (q.cold ?? 0) : 0, value);
      },
    };
  } else return;
  root.add(details);
  return {
    details,
    replaced,
    update(on: boolean, volume: number) {
      if (flow && coffee) {
        coffee.visible = volume > 0;
        coffee.position.y = 0.049 + Math.min(40, volume) * 0.00039;
        flow.visible = on;
        flow.position.y = coffee.position.y;
        flow.scale.y = 0.215 - flow.position.y;
      }
    },
  };
}

// The outlet swings about the deck post. Volume is in litres.
export function sinkWater(parent: T.Object3D) {
  const water = new T.MeshPhysicalMaterial({
    color: 0x84cee5,
    roughness: 0.1,
    transparent: true,
    opacity: 0.48,
    depthWrite: false,
  });
  const stream = new T.Mesh(new T.CylinderGeometry(0.009, 0.006, 1, 16), water);
  const surface = new T.Mesh(new T.BoxGeometry(0.5, 1, 0.33), water);
  stream.name = "faucet_stream";
  surface.name = "basin_water";
  parent.add(stream, surface);
  stream.visible = surface.visible = false;
  return (spout: number, rate: number, litres: number) => {
    surface.visible = litres > 0;
    const depth = litres / 182;
    surface.scale.y = depth;
    surface.position.set(0, 0.6944 + depth / 2, 0.04);
    stream.visible = rate > 0;
    const radius = Math.sqrt(rate);
    const angle = 1.05 * spout;
    const height = 1.1025 - 0.6944 - depth;
    stream.scale.set(radius, height, radius);
    stream.position.set(
      0.216 * Math.sin(angle),
      1.1025 - height / 2,
      0.216 * Math.cos(angle) - 0.205,
    );
  };
}
