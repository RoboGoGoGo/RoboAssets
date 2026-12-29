# Native kitchen appliances

Two existing Active IDs, `microwave` and `dishwasher`, now have moving controls and detailed interiors. Both are original RoboAssets models under [CC BY 4.0](../../LICENSE-CONTENT). No photographs, manufacturer meshes or RoboCasa assets are bundled. Dimensions below are the modeled width, depth and height including pulls. Clearances, finishes, masses, forces and timings are estimates for simulation.

![Comparison of the microwave and dishwasher with neighboring designs, closed and open](appliance-comparison.jpg)

## Microwave

The [Toshiba EM131A5C-SS product photos](https://www.toshiba-lifestyle.com/us/all-cooking-appliances/microwave-ovens/1-2-cu-ft-microwave-oven-with-smart-humidity-sensor-em131a5c-ss) show a vertical pull, a screened left-hinged door, a keypad to the right and a glass plate inside a light cavity. The RoboAssets model keeps the countertop installation and handle coordinates at 520 × 448 × 315 mm. It differs from the twin-dial TILLREDA and the drop-front SOLNEBO. The right-hand bank has 14 keys and a simplified digital timer. Sensor cooking modes and the manufacturer's exact keypad layout are omitted.

Open the door by its handle or choose **Open Door**. The hinge turns 1.61 radians. The 315 mm tray is centered 46 mm left of the housing center. Place objects on `floor` at 54 mm above the base. The flat support proxy stays fixed while the tray mesh rotates. The tinted glass and perforations are GLB materials. RoboGraphics renders opaque surfaces.

Enter seconds, then press **Start** (GO). **+30 s** adds time. **Stop** pauses and **Clear** resets the timer. Opening the door interrupts heating.

## Dishwasher

The [Bosch SHE3AEM5N gallery](https://www.bosch-home.com/us/en/product/dishwashers/front-controls/SHE3AEM5N) and [specification sheet](https://media3.bosch-home.com/Documents/21844525_SHE3AEM5N_Spec_Sheet.pdf) informed the two-tier arrangement, coated wire construction, guide channels and roller details. The rack close-ups are construction references for this dishwasher family. The model retains a 600 × 673 × 900 mm installation with an independent fixed fascia, bar pull and worktop. Compared with VINTROSA it has separate rail travel, a slotted cutlery caddy, angled lower plate dividers and a shorter upper glass comb.

Select **Open Lower rack** or **Open Upper rack** in Studio. The front folds down 90 degrees before the rack moves. The lower basket extends 364 mm and the upper one 320 mm. Closing the door retracts both racks first. **Stop motion** holds the pose. **Reset device** returns the assembly to rest. In Python, command the door before extending a rack and retract both before closing. Raw joint efforts do not enforce a motion sequence.

**Quick**, **Normal** and **Heavy** select accelerated 30, 60 and 90 second programs. **Run wash** starts or resumes. Opening the door pauses the program. **Stop** cancels it. Wire floors and walls use continuous contact proxies for stable placement on `basket_0` and `basket_1`. The dividers and cutlery caddy are visual details. The dispenser lid and rollers stay fixed to their parent parts.

## Simulation scope

Both models have spring keys with 1.8 mm of travel. `Device` reads physical press and release thresholds, runs the timer and switches a lumped electrical and thermal load with a door cutoff. Studio animates the turntable or wash arm during operation. Native `turntable` and `spray_arm` joints each accept one revolution of manual travel. The models do not simulate water jets, detergent, drying, food temperature or cleaning performance.

[Working animation](../appliances.webp) · [Joint and controller tests](../../tests/test_appliances.py) · [Studio cycle tests](../../studio/tests/devices.test.mjs) · [Kitchen assembly tests](../../studio/tests/kitchen.test.mjs)

The current Studio model downloads, configurable kitchens and native catalog use the revised assemblies. Earlier pinned recipes retain their original geometry. The archived offline browser and preassembled room downloads remain release snapshots.
