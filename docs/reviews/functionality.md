# Functionality and scene capture

[Open the 829 devices](http://127.0.0.1:3019/?feature=operate) · [Per-preset audit](functionality.csv) · [Action definitions](device-controls.jsonl)

## What was checked

The screen covers the 9,463 active designs and every one of their 13,660 published presets. Rows with `id == design` identify historical lines. The ten mallet lines share one [Active tool](geometry-product.md) with a separate two-sided impact test. The 11,322 extended designs remain outside this screen.

| Check | Designs | Presets | Evidence |
| --- | ---: | ---: | --- |
| Free body | 7,412 | 10,969 | Drop 10 mm at 0.27 rad yaw, check displacement and reset |
| Fixed scene | 327 | 647 | Build colliders and step a world with a separate moving probe |
| Articulated | 1,724 | 2,044 | Drive each joint to its limit, reverse and reset |
| Studio device actions | 829 | 1,193 | Exercise each declared input and check finite output and normalized pose |
| At least one selectable control on the mesh | 332 | 608 | Resolve the binding against the released mesh nodes |
| Panel inputs only | 497 | 585 | Task state can change without a physical button |
| Native catalog behavior flag | 79 | 103 | Run the separate L2 behavior tests |

The last four rows overlap the motion groups. All 5,825 native joints completed travel. Six vertical desktops needed a test force that accounted for their weight. An initial fixed 100 N effort was insufficient. The final check adds the moving link's weight on upward slides. [GÅRDSMÄSTARE](http://127.0.0.1:3019/?id=ikea_30540728) drifted 1.107 mm sideways on landing, then stabilized. The CSV retains that warning. Fixed scene assembly checks do not test contact at each surface. The checks do not certify grasps, clearances under simultaneous motion, durability or task success.

Studio has device actions on 736 of 903 Electronics designs and 71 of 1,517 Kitchen & dining designs. The [electronics review](electronics.md) also covers every extended device. The remaining 167 and 1,446 active designs respectively include passive items and equipment awaiting controls. A blank operation leaves the item's device functionality unverified. Motion, robot rigs, vehicle controls and other existing mechanisms are independent. Filtering on **Device controls** selects this task model. **Powered** selects the native powered family.

## Guided lift and device actions

[Grip test](../grip.md) uses the free body's mass, friction and two marked sites. This trial is separate from the device actions counted above. A rigid scan can support a guided lift even when its switches and internal mechanisms have no simulation. Exit the grip, drop or drive test before using **Scene capture**. For the lift trajectory, use the [Python frames](../grip.md#python).

## Collect a transition

1. Open the [microwave](http://127.0.0.1:3019/?id=microwave) in the complete solid view. In **Scene capture**, enter “Start a ten-second cycle” and choose **Capture before**.
2. Click **1** on the machine, then **0** and **Start**. Open the door to test the interlock, or let the countdown finish.
3. Choose **Save after and download pair**. The ZIP contains `before.png`, `after.png` and `transition.json`. The latter records the instruction, elapsed milliseconds, input events, and both observations. Capture stays local to the current page. Navigating away discards an unfinished pair.
4. Use **Save image and state** for one PNG and JSON observation. **Save posed GLB** exports visual geometry at its current pose in metres. The regular GLB and GGG buttons keep the original released assets.

The camera uses glTF Y-up metres and column-major matrices. Multiply a posed model point by model, view and projection in that order, then divide by clip W. For image coordinates, scale normalized X by half the width after adding one, and scale one minus normalized Y by half the height. The browser regression test uses this transform to press a physical microwave key. The PNG omits Studio controls, grid and selection outline. A change in viewpoint is captured in the camera matrices at each endpoint. The action list covers requested controls, poses and room views. It is not a continuous sensor stream or a robot trajectory. Validate downstream tasks separately before training.

## Operation contract

[The runtime](../../browser/devices.ts) resolves an explicit profile by ID or family and binds it to the packet's parts and joint limits. The JSON Lines file contains one versioned definition per supported preset. `bindings` maps visible mesh names to actions, `guarded` lists interlock links, and `joints` gives travel in metres or radians. A control without a binding is panel-only. Pass normalized joint positions to `press`, `advance`, `pose` and `readout`. Each placement needs its own state. For example, in Node with TypeScript support run the following from the repository root.

```js
import { readFileSync } from "node:fs";
import { initial, press, advance, readout } from "./browser/devices.ts";
const records = readFileSync("docs/reviews/device-controls.jsonl", "utf8").trim().split("\n").map(JSON.parse);
const device = records.find(row => row.id === "espresso_machine");
const started = press(device, initial(), "Pull shot", {});
const state = advance(device, started, 3, {});
console.log(readout(device, state, {})); // 12 mL
```

Studio uses illustrative rates and simplified state transitions. Keypads emit keystrokes, camera controls count shutter events, and a scale uses an explicit sample load. A radio reports tuning without audio. Heat, wash, motor and dispensing previews do not provide calibrated thermal, fluid, electrical or food-processing results. A control mapped to a mesh is a click target. Physical contact actuation requires separate native modeling. For example, use `ra.Device("microwave")` for press force, door and electrical behavior. See [native tests](../../tests/test_powered.py).

## Appearance and evidence

The GLB screen validated headers, primitive counts, and controller bindings for all active packets. 7,565 presets carry a base-color texture and 5,712 have normal maps. The `satin` column flags candidates for subtle roughness detail on untextured opaque surfaces in Studio, spanning 6,624 presets and 2,744 designs. Authored maps and existing UVs take precedence. These counts describe eligible geometry. The separate [scoop checks](../scoops.md) include a product photo comparison and a fixed-handle spring test in addition to the catalog's free-body check.

Studio adds on-model readouts where a display is available. The blender and grinder have a contoured vessel, and the espresso machine has a cup, streams and a rising coffee surface. These are visual supplements. Their added surfaces, including the cup, have no independent collision or grasp model. The [native espresso scene](../../README.md#pull-an-espresso-shot) uses a movable L3 receiver and particle contacts. The current machine downloads include the tank slide. The current pose export includes visible supplements. Browser inspection covered selected devices. No new product-photo approval follows from this screen. Retain the model origin and license when exporting or sharing observations.

## Reproduce locally

With the project dependencies, RoboPhysics and prepared Studio catalog available, run these commands from the RoboAssets repository.

```sh
mkdir -p build/function
python examples/audit_functionality.py >build/function/final.csv
(cd studio && node --experimental-strip-types scripts/audit-operations.mjs) >build/function/operations.jsonl
python examples/audit_functionality.py --report build/function/final.csv build/function/operations.jsonl docs/reviews
python -m pytest -q tests/test_interactions.py::test_controls tests/test_reference.py::test_typing_and_touch tests/test_reference.py::test_microwave_and_display tests/test_refrigerators.py::test_refrigerator_actuation tests/test_powered.py
(cd studio && node --experimental-strip-types --test tests/devices.test.mjs)
node studio/tests/capture.mjs
```

The last command expects a running Studio on port 3019 or an explicit `STUDIO_ORIGIN`. It verifies a mesh click, the downloaded pair, a lid interlock, exported geometry, calculator arithmetic, keypad input and a passive control case.
