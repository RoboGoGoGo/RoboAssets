import { bindDevice, type Device } from "../../browser/devices.ts";
import type { Library, Plan } from "./kitchen.ts";

// The installed model can change with the household while its placement ID
// stays fixed. Resolve both controls and names from the installed assembly.
export function kitchenDevices(lib: Library, plan: Plan) {
  const devices: { cold?: Device; counter?: Device } = {};
  for (const row of plan.rows) {
    const { name, controls } = lib.models[row.model];
    const cold = name.startsWith("refrigerator_");
    // A separate coffee grinder can share the counter with the station.
    if (
      !cold &&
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
    if (device) devices[cold ? "cold" : "counter"] = device;
  }
  return devices;
}
