import { racks, type Rack } from "../../browser/wash.ts";
import { bindDevice, type Device } from "../../browser/devices.ts";
import type { Library, Plan } from "./kitchen.ts";

// The installed model can change with the household while its placement ID
// stays fixed. Resolve both controls and names from the installed assembly.
export function kitchenDevices(lib: Library, plan: Plan) {
  const devices: {
    cold?: Device;
    counter?: Device;
    oven?: Device;
    sink?: Device;
    dishwasher?: Device;
    rackStock?: Rack[];
  } = {};
  for (const row of plan.rows) {
    const { name, controls } = lib.models[row.model];
    if (name === "dishwasher")
      devices.rackStock = racks.filter((r) =>
        plan.inventory.some(
          ({ base, carrier }) =>
            carrier?.[0] === row.name &&
            carrier[1] === r &&
            plan.rows.some((item) => item.name === base.name),
        ),
      );
    const cold = name.startsWith("refrigerator_");
    // A separate coffee grinder can share the counter with the station.
    if (
      !cold &&
      name !== "dishwasher" &&
      name !== "sink" &&
      name !== "oven" &&
      !(
        controls.some((j) => j.name === "control") &&
        plan.inventory.some(
          ({ base, options, carrier }) =>
            base.name === row.name && options && !carrier,
        )
      )
    )
      continue;
    const device = bindDevice(
      { name, family: cold ? "refrigerators" : "appliances" },
      {
        joints: controls,
        parts: controls.flatMap((j) =>
          j.nodes.map((part) => ({ name: part, visible: true, link: j.name })),
        ),
      },
    );
    if (device)
      devices[
        name === "dishwasher" || name === "sink" || name === "oven"
          ? name
          : cold
            ? "cold"
            : "counter"
      ] = device;
  }
  return devices;
}

// Vessel origins include handles. Match the seating tolerances in pans_on_hob.
export function pansOnHob(lib: Library, plan: Plan) {
  const range = plan.rows.find((r) => r.name === "oven");
  const pans: Record<string, string> = {};
  if (!range) return pans;
  for (const row of plan.rows) {
    const offset = lib.models[row.model].burner_x_m;
    if (offset === undefined) continue;
    const dx = row.center[0] + Math.cos(row.yaw) * offset - range.center[0];
    const dy = row.center[1] + Math.sin(row.yaw) * offset - range.center[1];
    const cos = Math.cos(range.yaw),
      sin = Math.sin(range.yaw);
    for (const joint of lib.models[range.model].controls) {
      if (!joint.burner) continue;
      const [x, y, z] = joint.burner.center;
      if (
        Math.abs(row.center[2] - range.center[2] - z - 0.0115) <= 0.006 &&
        Math.hypot(cos * dx + sin * dy - x, cos * dy - sin * dx - y) <= 0.055
      )
        pans[joint.name] = row.name;
    }
  }
  return pans;
}
