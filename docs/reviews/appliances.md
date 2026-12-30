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

[Load the standalone dishwasher](http://127.0.0.1:3019/?id=dishwasher) by extending a rack and choosing **Load lower rack** for the plate or **Load upper rack** for the cup. The worktop holds unloaded articles. Each rack keeps its own wash, rinse and wetness estimates. Unloading preserves those values. A dish that misses part of a stage can finish with a **Partial** result. Reset restores the original soiled articles. [Furnished kitchens](../kitchen-design.md#dishwasher-controls) use the existing stock when available.

![Studio dishwasher operating in cutaway view](dishwasher-wash.png)

The operating views update the existing Active `dishwasher` from `4783c2c`. Native and Studio checks covered rest, both extended racks, closed-door spray, interruption, resumption and clean unloading. The released geometry and preview are unchanged. The control audit now lists all nine native joints and five mesh keys. The design remains a generic comparison with the Bosch reference. Its fascia, handle, worktop and load positions differ from the reference photos.

| Verified dishwasher artifact | SHA-256 |
| --- | --- |
| GLB | `57e44118f43977c594c3990ecfa3c6f21797158e7066530551d7669f1c814e2c` |
| GGG | `7a1ac9634e2de4ca462ee00f9b354be27a8f98808d0aab598f376fac947bc414` |
| WebP preview | `27a3e2754e9952cb7ba61579ddd4d5a6a5a673bd3964af73f1b4139c98443f7b` |

## Simulation scope

Both models have spring keys with 1.8 mm of travel. `Device` reads physical press and release thresholds, runs the timer and switches a lumped electrical and thermal load with a door cutoff. Studio animates the microwave turntable. Its native joint accepts one revolution of manual travel. Food temperature is omitted.

The dishwasher arm reverses within its one-turn hinge range. The controller estimates eight vertical jets from nozzle positions and clips them at the tub ceiling or a dish footprint. Spray runs for the wash and rinse stages, then stops for the last quarter of the program. Exposure and drying are fractions of powered stage time. Detergent chemistry, splash contacts, drainage, air flow and measured cleaning performance are outside this model.

In Python, `unit = ra.Device("dishwasher")` exposes `unit.wash.load("plate")` and `unit.wash.load("cup")`. Use `unload` with the same names. Both operations require at least 99% door travel and 95% travel of the corresponding rack. Inspect `unit.wash.dishes` for condition, `unit.wash.jets()` for outlet and endpoint pairs in metres, and `unit.wash.placements()` for guided poses. The visual water columns in `unit.snapshot()` have no collision. For free-body manipulation, see the [gripper trials](../kitchen-design.md).

[Working animation](../appliances.webp) · [Joint and controller tests](../../tests/test_appliances.py) · [Studio cycle tests](../../studio/tests/devices.test.mjs) · [Kitchen assembly tests](../../studio/tests/kitchen.test.mjs)

The current Studio model downloads, configurable kitchens and native catalog use the revised assemblies. Earlier pinned recipes retain their original geometry. The archived offline browser and preassembled room downloads remain release snapshots.

## Refrigerators and countertop appliances

This pass updates 18 existing Active IDs from `90a0a53`. All 18 meshes are original RoboAssets work under [CC BY 4.0](../../LICENSE-CONTENT). The manufacturer pages and supplier photographs are visual references only. The [review ledger](kitchen-appliances.csv) records the source, example photo digest, modeled bounds in millimetres (X width, Y depth, Z height), license and published GLB, GGG and preview digests for each ID. All axes are simulation estimates. Closed Studio previews and open GLB renders were inspected. Exact commercial geometry, materials, ratings and calibration remain unverified.

| [French-door refrigerator](http://localhost:3019/?id=refrigerator_french_door) | [Espresso machine](http://localhost:3019/?id=espresso_machine) |
| --- | --- |
| ![Open doors and extended freezer in Studio](refrigerator-open.png) | ![Live Studio shot with the wand swung out](espresso-running.png) |

### Cold storage

![Ten refrigerator designs with their doors and drawers open and closed](../catalog/refrigerators.jpg)

The open and stocked views of the [GE GTS19KYNRFS](https://www.geappliances.com/appliance/GE-19-2-Cu-Ft-Garage-Ready-Top-Freezer-Refrigerator-GTS19KYNRFS) guided the light liner, glass panel edges and runners in the original refrigerator, column and top freezer. The [GE GFE28GYNFS](https://www.geappliances.com/appliance/GE-ENERGY-STAR-27-7-Cu-Ft-Fingerprint-Resistant-French-Door-Refrigerator-GFE28GYNFS) supplied a comparison for the wide shelves, center support and drawer construction. The remaining designs use component comparisons. Their door splits, shelf counts, handle positions and finishes retain the RoboAssets family differences. All 11 remain Q0.

Open each leaf and pull the freezer drawers independently. Shelf tops still match the original placement planes. Molded brackets, back stops, lips and ribs are visual details. The glass is translucent in GLB, opaque in RoboGraphics. Shelf heights, produce inserts and dispenser trim stay fixed. Each fridge has one shared thermal volume. A freezer door or drawer affects that same volume. The separate Studio setpoint is a preview control.

### Countertop station

![Countertop assemblies at rest and at full travel](countertop-motion.jpg)

| ID and visual comparison | Construction, operation and differences |
| --- | --- |
| [`espresso_machine` · Breville BES500](https://www.breville.com/en-us/product/bes500) | Steel cup deck, rear reservoir, double spouts and drip grate. The captive basket twists 60° and cuts pump power when unlocked. The wand swings 39° on the left. The reference has its wand on the right and a different button cluster. The [pump and removable tank](#espresso-machine) feed two streams. Steam and extraction chemistry are omitted. |
| [`slot_toaster` · Proctor Silex 22215](https://www.proctorsilex.com/durable-wide-slot-toaster-22215) | Two wire-lined slots, side carriage and browning dial. The front panel and lever placement differ. The dial controls a series resistor in Python. Studio lowers the carriage during a timed toast and releases it afterwards. The native carriage remains independently driven. |
| [`electric_kettle` · Hamilton Beach 40885](https://hamiltonbeach.com/stainless-steel-1-7-liter-electric-kettle-40885) | Hinged lid, gauge, rounded grip and filter at the pouring lip. The reference photo shows a red shell. Our kettle retains a steel finish, straight-sided spout and separate control base. |
| [`rice_cooker` · Aroma ARC-914SBD](https://www.aromaco.com/products/digital-rice-grain-multicooker-arc-914sbd) | Open the domed lid to see the dark inner pot and rolled rim. The vent and bowl stay attached. One cook switch replaces the multi-program keypad. |
| [`stand_mixer` · KitchenAid KSM150PSER](https://www.kitchenaid.com/p.KSM150PSER.html) | The [Empire Red side view](https://www.webstaurantstore.com/kitchenaid-ksm150pser-empire-red-artisan-series-5-qt-countertop-mixer/519KSM150ER.html) guided the red rounded head, metal stripe, wire whisk and steel bowl. The speed control drives the shaft. The column is simplified, the head stays fixed and the bowl has no handle. |
| [`waffle_iron` · Hamilton Beach 26009MN](https://hamiltonbeach.com/belgian-style-waffle-maker-26009mn) | Hinged upper grid and matching lower pockets. The base retains its red finish and a continuous grid in place of the reference's divided pattern. |
| [`sandwich_press` · Breville BSG520](https://www.breville.com/en-us/product/bsg520) | The dark ribbed face follows the brushed lid. The hinge is fixed-height and the lower surface is divided. The handle is shorter and top-mounted. |

Use **Stop** to stop a running device and **Reset cycle** in [Kitchen Designer](http://localhost:3019/kitchens/?seed=20) to clear the readout. The countertop model's power switch and moving fittings have native joints. Hollow liners, guard wires and individual ridges use simplified solid contact proxies. Heat cycles model loads and temperatures. Food deformation and coffee extraction chemistry are outside these models.

```python
import roboassets as ra

machine = ra.Device("espresso_machine")
machine.switch()
machine.turn(1, key="portafilter", steps=140)
assert not machine.running
machine.switch(False)
machine.turn(-1, key="portafilter", steps=140)
machine.turn(1, key="steam_wand", steps=140)

fridge = ra.Device("refrigerator_french_door")
fridge.step({"door_right": 30}, steps=160)
print(fridge.screen)
fridge.reset()
```

The native switch stays latched when the basket unlocks. Switch it off before relocking to keep the pump off. Studio requires a fresh **Pull shot** to resume. Saved kitchen recipes retain their original seeds. Archived fixed scenes keep their pinned versions.

## Espresso machine

This revision updates the existing Active `espresso_machine` from `d94219e`. The [Breville Bambino Plus BES500](https://www.breville.com/en-us/product/bes500) is a visual comparison. The controls, left-hand wand and side withdrawal are RoboAssets design choices. Dimensions, mass, flow and sensor thresholds are estimates. The 124 × 44 mm open cartridge has a 1 L usable capacity. Its grip, posts, walls and foot slide 190 mm to the left, clear of the upper cabinet. The tank stays on this guided path and uses a solid contact envelope. Refill adds water to the reservoir directly.

The [native trial](../../README.md#pull-an-espresso-shot) checks the free cup against both outlet positions and models delivered liquid as water particles. It uses a flat support at grate height and a 1.30 scale `porcelain_demitasse`. The tray slots and surrounding machine housing do not participate in particle collisions. Cup shape, offset and grid spacing can affect capture. The native controller reports pump delivery separately from actual capture. Studio uses guided tray positions, a simplified handle, a 4 mL/s flow estimate and the interior profile to compute the surface height.

![Two dispensing streams in a furnished kitchen](espresso-kitchen.png)

## Range and sink

The existing Active fixtures [oven](http://localhost:3019/?id=oven) and [sink](http://localhost:3019/?id=sink) have new mechanisms and original meshes under [CC BY 4.0](../../LICENSE-CONTENT). This revision adds no catalog IDs. The product references below document construction and proportions. The product photos and drawings are not bundled.

| Oven with upper shelf extended | Sink with both valves open |
| --- | --- |
| ![Open glass door, wire rack and rails](oven-live.png) | ![Stream from the swung spout](sink-live.png) |

The [GE JGSS66SELSS range](https://www.geappliances.com/appliance/GE-30-Slide-In-Front-Control-Gas-Range-JGSS66SELSS) informed the wire shelves, enamel cavity and front controls. Both racks travel 320 mm and retain continuous support surfaces for stable contacts with dishes. The window uses a continuous collision panel. The original 600 mm range has four radiant elements. The wider kitchen installation has four gas burners and omits the reference griddle. The fan cover and rails are fixed. The knobs turn through 270°. Set the oven to 80–200 °C and use a short 0–60 second simulation timer. Zero leaves the heater untimed. The controller stops heating when the door or either shelf opens. Studio uses accelerated heating. Neither model simulates cooking food.

The faucet follows the [Delta Windemere 21996LF drawing](https://s1.img-b.com/faucet.com/mediabase/specifications/delta/120009/delta-21996lf-specification-sheet.pdf) with 203 mm between valves and 70 mm levers. The sink keeps its 216 mm outlet reach and 1.05 radian swing for existing tasks. The side sprayer is omitted. Hot and cold feeds use nominal 55 °C and 15 °C supply temperatures. The native model uses valve flows and a finite supply. The [native transfer example](../../README.md#fill-and-pour-at-the-kitchen-mixer) uses particle contacts with open vessels, a scripted cup grip and a free bowl. The basin collects fallen particles without simulating splashback. Studio uses simplified vessel meshes, lever angles, rim positions and a guided cup motion to estimate received volumes and mixed temperatures. Excess water enters the basin. The tap stops when the basin reaches 16 L. Studio tracks spills and drainage without simulating spray, splashes or heat loss.

![Radiant range, gas conversion and sink at rest and full travel](range-and-sink.jpg)

The kitchen tests check rack travel, seating of cookware and fixture clearances. The Studio tests exercise the installed controls and vessel positions in all 150 plans. These are simulated checks without physical product validation.
