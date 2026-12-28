# Checking camera angles for vision-language-action tasks

The **VLA cameras** panel opens below the 3D view in [Kitchen designer](http://localhost:3019/kitchens/), [Residential designer](http://localhost:3019/homes/), a [fixed room](http://localhost:3019/?id=home_kitchen) or a [recorded trial](http://localhost:3019/kitchens/tasks/). All cameras appear side by side. Select a tile to adjust that camera while keeping the other views visible. **Show frustum** draws the selected camera’s field of view in the 3D scene.

Rooms open with four external views. Choose **Mobile Panda** under **Add robot** to include the Onboard and Wrist views. The audit uses the full demonstration setups.

**Demo** opens at 960 × 600 per camera. Choose **VLA** for 320 × 200 per camera, the resolution used by the audit. One switch changes every view and the exported data together.

## Try two checks

1. In the [white oak townhouse](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=tidy&household=87&placement=19&fronts=white_oak&uppers=white_oak&counter=quartz&floor=limestone&tile=mist&hardware=black&appliances=graphite&page=8), keep the doors visible. Select **Station** and **whole milk**. Choose the refrigerator door under **Fixture**. Move **Travel** from 0% to 100%. The milk should become visible as the door swings away from the counter. **Show cabinet and fridge contents** removes parts from the preview, including sensor views. Use **Restore doors** before checking visibility.
2. Reset the fixture, add **Mobile Panda**, select **cortado mug** and compare all cameras. Change **Panda pose** from **Parked** through **Docked** to **Grasp**. Check the head during approach and the wrist during alignment. The kitchen poses are kinematic snapshots. For a continuous sequence with recorded contacts, use the trial replay.

The [townhouse at Demo resolution](townhouse-cameras.png) shows the grasp from all six cameras at 960 × 600 each.

In the island kitchen below, the upper two rows show a parked Panda and the lower two show the grasp at VLA resolution. Each group starts with Front left, Front right and Overhead, followed by Station, Head and Wrist.

![Six synchronized camera views of an island kitchen before approach and at grasp](camera-views.png)

The four external cameras use the initial scene and selected target. Selecting a new target reframes the front and station cameras. Moving an object leaves the external cameras fixed. The mobile Panda has a virtual **Onboard** camera mounted 0.75 m above the moving torso plate and a **Wrist** camera. The onboard eye reaches about 1.62 m above the floor during a pickup and looks down over the arm. Its Python sensor name is `onboard`, replacing the earlier fixed `head` view. The Cartesian trials use a virtual camera that follows the finger pads, with a higher mount for drawer work. The mounts describe optical viewpoints. No physical camera housings or cables are simulated.

## Reading the audit

At 320 × 200, all 150 gallery kitchens gave the following results for the mug at grasp. A single visible pixel counts as visible. Tiny regions may be insufficient for a policy.

| View | Kitchens showing mug | Showing mug and fingers | Median mug pixels |
| --- | ---: | ---: | ---: |
| Wrist | 150 | 150 | 10,266 |
| Head | 150 | 150 | 101 |
| Station | 149 | 149 | 154 |
| Front left | 66 | 66 | 0 |
| Front right | 140 | 86 | 2 |
| Overhead | 38 | 35 | 0 |

The wrist sees no mug in the parked or docked pose. The head sees the mug and fingers in every docked kitchen. A stationary view of the milk sees it in zero closed refrigerators and all 150 fully opened refrigerators. The selected drawer item is hidden when shut and visible at half and full travel in all plans. In seven recorded trials, the moving gripper camera sees both target and fingers in 1,478 of 1,523 frames.

The [compressed audit records](camera-audit.jsonl.gz) contain 14,693 measurements. They cover six poses and two storage operations at three travel settings in each kitchen, 18 parked residential scenes, 154 starting and saved poses across 44 fixed rooms, and every recorded trial frame. Each line identifies the scene, pose, camera and target. Fixed rooms use a default target throughout each sequence. Select the intended task object when reviewing a specific action.

- **Coverage** is the fraction of image pixels belonging to the target. **Occlusion** compares visible pixels with the target silhouette rendered alone inside the frame. A missing silhouette yields null. A cropped object can still have zero occlusion.
- **Finger pixels** count visible recognized gripper parts. They do not establish contact or a successful grasp.
- The audit found no lens warnings in these samples. It checks if the optical center lies inside a mesh or within 18 mm of a visible triangle. This is an approximate clearance check, limited to the sampled poses. The report covers the gallery defaults with variation disabled.

Run from Studio with the local catalog prepared. Supply one or more of `kitchens homes fixed tasks` to limit the pass.

```sh
cd studio
node --experimental-strip-types scripts/camera-audit.mjs | gzip -n > ../docs/camera-audit.jsonl.gz
```

## Capturing observations

Adjust right, up and forward offsets in camera-local metres, yaw and pitch in degrees, vertical field of view and output resolution. Seed 0 disables variation. A positive seed repeats the same perturbations to position (up to 15 mm per axis), rotation (2°), focal length (5%), light direction, exposure (22%) and RGB noise. **Save cameras** records the sensor settings and target. Save the room recipe separately and restore it before loading the cameras.

**Export all frames** downloads every camera from one synchronized snapshot. Pause playback and wait for the camera count to appear before exporting. The ZIP includes `scene.json`, `cameras.json` and a directory per camera. The software renderer uses opaque triangles, base colors and simple directional shading. Textures, reflections, transparency, lens distortion and real sensor calibration are outside this preview. Pause playback to inspect a particular time. Browser rendering can skip intermediate frames during replay.

| File | Contents |
| --- | --- |
| `rgb.png` | Shaded color preview |
| `depth_m.f32` | Row-major float32 axial depth in metres, zero for background |
| `instances.u32` | Row-major uint32 indices into the instance name array, zero for background |
| `frame.json` | Width, height, pinhole intrinsics, near and far planes, lighting, camera pose, instance names and visibility metrics |

Binary arrays use the browser machine’s byte order. The origin is at the top left with pixel centers at half-integers. For column i, row j and depth z, the camera point is `[(i+0.5-cx)*z/fx, -(j+0.5-cy)*z/fy, -z]`. Apply the column-major `cameraToWorld` matrix to get the Studio scene point in metres, with +Y up. Native RoboAssets uses +Z up. A native point (x, y, z) maps to (x, z, −y) in Studio.
