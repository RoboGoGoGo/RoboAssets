# Kitchen designer

Open [Environments, page 2](http://localhost:3019/?section=environments&page=2) in Studio or select [150 kitchen plans](http://localhost:3019/?section=environments&q=kitchen+plans) above the gallery. Each card opens the pictured layout, size and finishes in [Kitchen designer](http://localhost:3019/kitchens/?seed=276493). Search for a layout, size or object, such as `compact galley` or `French door`. The Environments link returns to your gallery page and search.

Page 2 features 24 different templates across all five sizes. The filtered gallery includes every template and size. The 44 fixed rooms are still separate assets.

**Random kitchen** changes the whole recipe. **Shuffle layout**, **Shuffle inventory**, **Shuffle setup**, **Move objects** and **Shuffle finishes** change one aspect at a time. The counter setups are everyday, breakfast, produce, baking, cooking and cleanup. Each changes the supplies by the coffee station and what is in the sink. The 25 placements combine five mug positions with five tomato and lemon arrangements on the counter and cutting board.

In [kitchen 20](http://localhost:3019/kitchens/?seed=20), choose **Inspect machine** and **Pull shot**. Move the **Portafilter** slider or select **Move cup aside** to stop the pump. Return the slider to zero and choose **Place cup** if needed. **Pull shot** resumes the remaining dose up to 40 mL. **Empty cup** clears the shot.

Select **Remove tank** to slide the reservoir out to the left. **Empty tank** and **Refill tank** work only at full travel. Choose **Seat tank** before brewing. The pump requires water, a seated tank, a locked portafilter and a cup under both spouts. The **Steam wand** slider swings the wand without generating steam.

The station controls follow the installed appliance when you shuffle the household. Try [kitchen 0](http://localhost:3019/kitchens/?seed=0) for the toaster. The browning dial affects the heat level and starting a cycle lowers the carriage.

**Cool** runs the fridge. Open a door or drawer to raise the temperature. **Colder** and **Warmer** adjust the Studio target between 2 and 8 °C. **Reset cycle** clears a device's operating state. **Reset fixture** restores the selected joint. These are accelerated previews. Saved recipes retain the installed equipment and start at rest. See the [native controls and limitations](reviews/appliances.md#refrigerators-and-countertop-appliances).

**Show cabinet and fridge contents** hides the hinged cabinet and refrigerator doors, including their racks. Use **Restore doors** to return to the normal view. Changing the fixture or moving the travel slider also restores the doors. This cutaway only changes the preview. The saved kitchen keeps all of its doors.

Kitchens open without a robot. Choose **Add robot** to park a Mobile Panda, tray service robot or vacuum robot. Mobile Panda enables the Onboard and Wrist cameras. The mug route and grasp poses require the original counter cup. [Swap this mug](kitchen-swaps.md#mugs) to inspect alternatives with the robot parked. **Remove robot** keeps the kitchen and its furnishings. In Python, pass `robot="mobile_panda"`, `robot="tray_service_robot"` or `robot="vacuum_robot"` to `ra.kitchen`. The generator accepts the same IDs with `--robot`.

Camera observations include the ceiling, the two walls hidden in the orbit view and a short hall beyond the doorway. The windows use opaque blue glazing so RGB, depth and labels agree. In native renders, a warm overhead light casts shadows and cool fill approximates daylight. Studio also places a local light under each wall cabinet. The native renderer approximates their contribution with ambient light.

**Show ceiling** switches to a lower view under the ceiling. **Show route to mug** traces the robot base path with green dots. Tap a door or drawer in 3D to open or close it. Drag a handle along its hinge or slide to stop partway. **Fixture** and **Travel** follow the movement. The designer previews one door or drawer at a time. The stovetop controls stay independent. Drag elsewhere to orbit, or hold Shift and drag to pan.

**Save recipe** records the seed, layout, size, household, density, stock, placement, finishes and optional robot. The address bar also tracks these choices. Loading a seed by itself restores the default choices for that seed. The recipe and URL preserve manual changes.

[Download 10,000 example recipes](kitchen-recipes.zip) or [compare the 30 standard-size layouts](kitchen-layouts.jpg). Each row in `recipes.jsonl` is a complete Python input. The balanced sample visits all 150 floor plans, with 66 or 67 setups per plan. Each row has a distinct combination of template, size, counter setup and placement before considering colors.

![Thirty standard-size kitchens with different station schedules and finishes](kitchen-layouts.jpg)

## Stovetop and cookware

Turn any of the four knobs in [Kitchen designer](http://localhost:3019/kitchens/?seed=276493) or use its slider. The blue jets show the setting. Tap **Lift lid** to raise the saucepan lid 16 cm and **Replace lid** to lower it. Drag the knob on the lid for partial travel. **Reset stove** closes all four valves and returns the lid. The recipe stores the kitchen at rest.

| Resting setup | Burners on and lid lifted |
| --- | --- |
| ![Four valves at zero with the saucepan on the rear right grate](range-rest.jpg) | ![Visible front left jets and the open saucepan with its lid raised](range-active.jpg) |

In Python, opt into the cooking setup when building a new task. Keep the returned placements for rendering and export. The original placements remain usable for earlier tasks.

```python
import roboassets as ra

room = ra.kitchen(276493)
places = ra.cooking_setup(room.places)
stove = next(p for p in places if p.name == "oven")
world = ra.make_world([stove], dt=0.005)
control = world.key("oven.front_left", "effort")
world.step({control: 0.04}, steps=140)
print(stove.state(world)["burner_front_left.watts"])
world.step({control: -0.04}, steps=140)
world.reset()
ra.save_layout("cooking.zip", "kitchen", places)
```

The independent valve joints are `front_left`, `rear_left`, `rear_right` and `front_right`. Each has a matching turn site and a cookware site such as `pan_rear_right`. The range keeps the existing oven door, hinge and pan support height. Each knob travels 270°. Power increases with opening. Each zone has a finite fuel budget, electrical enable, heat capacity and ambient cooling. `burner_front_left.watts` measures delivered heat and `zone_front_left.temperature` gives the zone temperature in kelvin. The 1.7 and 3.2 kW inputs, 45% efficiency and thermal parameters are simulation estimates.

The saucepan lid is an independent rigid body named `pbr_hemlagad_saucepan_lid`. Its knob has `left_side` and `right_side` grasp sites. Use `pan, lid = ra.split_lid(place)` for a separate saucepan or enameled Dutch oven. Stored cookware stays assembled. The split preserves the total mass with estimated lid masses of 210 g and 1.45 kg respectively. The lid uses a polygonal contact shape. The pan uses a closed box and the burner grates share a flat support collider. Heat stays in the zone when cookware moves. The model omits combustion chemistry, liquid transfer, heating food and cutting. A robot still needs a controller to manipulate the equipment.

## Dishwasher controls

In [kitchen 20](http://localhost:3019/kitchens/?seed=20), choose **Inspect dishwasher** to frame the appliance. Extend either rack to unload or reload its dishes as a group. The kitchen keeps unloaded articles off scene and shows their condition under **Outside**. A rack without installed dishes uses a guided plate or cup. Reset returns the kitchen to its initial load.

Select **Close door** to retract both racks and close the front. Choose **Quick** and **Run wash** for a 30-second cycle. **Show exterior** restores the front during the cycle. **Show interior** reveals the arm and jets without opening the latch. Opening the door or pulling out a rack pauses the cycle. Close the door and choose **Run wash** to resume, or **Stop** to cancel. Progress is local to this session.

## Oven and sink controls

In a furnished kitchen, choose either oven rack under the fixture selector and move the travel slider. The door opens to give the shelf clearance. Return the shelf before selecting **Preheat**. The two oven sliders set temperature and cycle length. The stovetop reports whether each burner has a pan.

In the **Sink** controls, select **Set out vessels** to see the cup, bowl and pot up close. The panel shows which opening is under the spout.

1. Choose **Run water** or move the **Hot** and **Cold** handles independently. Watch the volume and mixed temperature for each vessel. Choose **Stop** to shut off the tap.
2. Use **Move pot to center** to fill the pot directly or swivel the spout toward the bowl with the fixture slider. Moving a vessel preserves its contents.
3. With the cup in the center, use **Pour into bowl** or **Pour into pot**. Choose **Stop pour** to keep part of the water in the cup.
4. Missed water and overflow collect in the basin. **Empty vessels** transfers their contents into the basin. **Open drain** drains it over time. **Empty basin** clears it immediately. Use **Remove vessels** when all three are empty to return to the room view.

Studio estimates flow and uses guided motions. For particle contacts and movable receivers, use the [native sink example](../README.md#fill-and-pour-at-the-kitchen-mixer). [See the construction references and simulation limits](reviews/appliances.md#range-and-sink).

Use the same sites and joint names in Python. `pans_on_hob` checks seating within 55 mm horizontally and 6 mm vertically. Supply a live world to detect a vessel being lifted or tilted.

```python
import roboassets as ra

places = ra.cooking_setup(ra.kitchen(20).places)
print(ra.pans_on_hob(places))
oven = ra.Device("oven")
oven.turn(0.15, key="temperature", steps=110)
oven.turn(0.15, key="timer", steps=110)
oven.switch()
print(oven.step(steps=50)["inside.temperature"])  # kelvin
oven.switch(False)
sink = ra.Device("sink")
sink.turn(0.15, key="hot", steps=110)
sink.turn(0.15, key="cold", steps=110)
print(sink.screen)
```

## Door swings and landing space

In the [white oak townhouse](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=tidy&household=87&placement=19&fronts=white_oak&uppers=white_oak&counter=quartz&floor=limestone&tile=mist&hardware=black&appliances=graphite&page=8), pull the refrigerator from the left, beside the counter. Its right hinge lets you move groceries directly to the worktop without reaching around the door. Single-door refrigerators at the opposite end of a run reverse this arrangement. French doors keep both outside hinges. Panel-ready fronts and pulls follow the cabinet and hardware finishes.

Adjacent upper doors meet handle to handle and swing apart. Base cabinets pair independently because drawers, appliances and windows break up the two rows in different places. These views isolate the appliance wall and show several doors open together for inspection.

| Closed | Open |
| --- | --- |
| ![Black pulls at the center of each pair and on the left of the fridge](townhouse-closed.webp) | ![Upper doors swung apart and fridge door clear of the worktop](townhouse-open.webp) |

## What’s in the kitchen

Gallery plans have 119–281 independently placed objects, including the room fixtures. Upper cabinets hold different items by work area. Look above the grinder for cups and biscuits, above the prep counter for baking supplies, and inside the lower cabinets for cookware and pantry staples. Refrigerators have a second row of produce, sauces and drinks. The sink area has a sponge and dishcloth.

[![Farmhouse kitchen with the refrigerator and cabinet doors hidden, showing the groceries, tableware and Dutch oven beside the stand mixer](kitchen-storage.webp)](http://localhost:3019/kitchens/?seed=276493)

Search the gallery for a [stand mixer](http://localhost:3019/?section=environments&q=kitchen+plans+stand+mixer) or [waffle iron](http://localhost:3019/?section=environments&q=kitchen+plans+waffle+iron). Other templates have a toaster, electric kettle, sandwich press, rice cooker or espresso machine. Each has matching tools or ingredients on the counter. Select an appliance under **Fixture** and move **Travel** to try a control, carriage, lid, shaft or dial. **Reset fixture** returns it to rest. These controls move the modeled parts. They do not heat food or dispense drinks.

## What varies

| Template | Arrangement |
| --- | --- |
| `one_wall` | One appliance wall with a continuous work area and open floor in front |
| `galley` | Washing and cooking on opposite runs with an open end for the robot |
| `l_shape` | Sink and dishwasher on the return, with the range on the main wall |
| `u_shape` | Range on the left, sink at the back and refrigerator on the right |
| `prep_island` | Appliance wall facing a freestanding worktop with two stools |
| `l_island` | Two perpendicular runs and a breakfast island |
| `wet_island` | Sink and dishwasher in the island facing the cooking wall |
| `peninsula` | A return connects the breakfast counter to the sink run |

The 22 additional templates use the same construction system. They vary the station sequence, which wall or island carries the working fixtures, and the use of the space across the entry. The [station schedules](../src/roboassets/kitchen_plans.py) give the exact arrangement of each plan.

| Arrangement | Additional templates |
| --- | --- |
| Single run with open larder or dining table | `studio_alcove`, `loft_dining` |
| Opposing runs with shelves, dining nook or pantry | `railroad_flat`, `condo_gallery`, `townhouse_passage` |
| Corner with sink or range on the return | `cottage_breakfast`, `bungalow_dining`, `ranch_corner`, `garden_flat` |
| Three runs with a separate entry aisle | `courtyard`, `split_level`, `craftsman`, `suburban_horseshoe` |
| Work island with seating | `farmhouse_table`, `loft_breakfast`, `ranch_prep_island`, `family_baking`, `corner_breakfast` |
| Washing island | `great_room`, `chef_island` |
| Attached breakfast bar | `townhouse_bar`, `family_peninsula` |

Each template has compact, standard, generous, wide and grand versions. “Wide” describes the aisle allowance. A narrower refrigerator can reduce the overall room width. These change room dimensions, cabinet widths, appliance selection and tools. The three refrigerator types are top-freezer, panel-front and French-door. The cooking vessels sit on the large rings and the other cookware sits in cabinets. The mobile Panda is an independent body.

The 150 physical plans each support 11,520 finish combinations. Base cabinets, uppers, counters, floors, backsplash, pulls and appliances have 8, 5, 4, 4, 3, 3 and 2 choices respectively. Seeds 0–1,727,999 visit each plan and finish combination once. Seeds 0–276,479 retain the original template, size and palette mapping with the revised architecture and furnishings. New plans start at 276,480. Counter setup and placement are derived from the seed and can be overridden separately. Studio numbers placements 1–25 and the recipe stores 0–24. The same geometry can be used for appearance variation without changing friction, mass or contacts. Patterns are renderer dependent. The generated scenes stay outside the fixed catalog counts.

## Dimensions and limits

The designs use 24-inch base depth, 36-inch work height and 15-inch upper depth. References include the [US SEKTION cabinet guide](https://www.ikea.com/us/en/files/pdf/e5/d4/e5d4911b/sektion-bw_mar_2026.pdf) and [Canadian SEKTION sizes](https://www.ikea.com/ca/en/p/sektion-base-cabinet-white-80265398/). The range is 30 inches wide. The large refrigerator uses the existing 912 mm model, comparable in width to [36-inch French-door refrigerators](https://www.whirlpool.com/blog/kitchen/large-capacity-refrigerators.html).

The nominal work aisle setting is 60, 69, 78, 81 or 84 inches. It sets the spacing of opposing runs in the galley and freestanding island plans. In open and return layouts it is a planning allowance. Appliance handles, doors and the robot occupy part of the space. For context, the [NKBA planning guidelines, work aisle section](https://nkba-ps.com/images/downloads/Awards/nkba_kitchen_planning_guidelines_pre_2023.pdf#page=5) recommend 42 inches for one cook and 48 for multiple cooks.

These are generic US and Canadian residential layouts for simulation. The [IKEA Canada layout guide](https://www.ikea.com/ca/en/customer-service/knowledge/articles/f0da8b9c-6318-4c8c-9dee-6c668f6c9310.html) informed the run types and the [corner kitchen examples](https://www.ikea.com/ca/en/rooms/kitchen/gallery/l-shaped-kitchens-pubec5cf310/) informed connections to dining areas. The room dimensions and station sequences are authored estimates. The front remains open for inspection. The ceiling, downlights, cased entry, window openings and other trim are included in native layouts. Gallery previews hide the ceiling. Cabinet doors, drawers, appliance doors and taps have joints. Windows, outlets, hood and lights are visual fixtures. The default room omits water, heating, electrical service and ventilation. The optional stovetop models local heating. Collision checks cover initial placements and one moving fixture at a time. For each floor plan and mug position the access test checks base clearance during travel and turns, the straight docking sweep, an interpolated reach and both gripper contacts. The test uses the everyday setup with doors closed. The route is a geometric check. It does not simulate driving dynamics, lift the mug or validate simultaneous fixture operations. Recheck changed objects, robot bodies and tasks. The layouts have no building-code or installation certification.

## Review coverage

The [review sheet](kitchen-review.csv) lists the 150 plans, estimated floor dimensions in millimetres, station sequences, object counts and preview checksums. The batch extends eight layouts to 30 and three sizes to five. No individual product IDs were added to Active. All plans were inspected in the cutaway renders. The fixture sweeps, mobile base clearance and gripper alignments were checked programmatically. The standard-size comparison above shows one variant per template. Window glazing is a colored surface and the surrounding rooms beyond each opening are omitted.

## Inventory and motion

The [mobile Panda](http://localhost:3019/?id=mobile_panda) has a 194 mm lifting tube in a 194.5 mm top guide. The guide stays engaged throughout the 340 mm stroke. Both wheel stripes rotate with the hub caps. The [travel test](../tests/test_panda.py) checks a full wheel revolution while raising the column, including the limits of travel. These dimensions describe the simulated base.

Use `household` (0–255) to choose compatible groceries, utensils, cookware and a small appliance with its tools. Household 0 keeps the gallery assortment. The shared library includes 384 model names, including room fixtures. The five `density` levels are sparse, tidy, everyday, busy and cluttered. They progressively fill available spaces while keeping the route to the mug clear. Set `stock` separately to choose the activity. Save the full recipe to retain overrides. Older recipes without these two new fields use the seed defaults. Seed-only setup choices have changed with the expanded set of activities.

In Studio the stored objects follow moving drawers, freezer trays and refrigerator door racks. Open the fixtures individually to inspect them. The narrow door racks hold flat packages. Taller beverages stand on the main shelves. The designer previews these motions geometrically. Native layouts place the individual items at rest and leave their motion to the simulator.

## Generate and replay

Run from the RoboAssets module with the package installed. GLB export uses the exchange extra.

~~~sh
python examples/generate_kitchens.py build/sample --balanced --count 10000
python examples/generate_kitchens.py build/galley --template galley --size compact --finish fronts=navy --count 1000
python examples/generate_kitchens.py build/native --seed 276493 --stock breakfast --density busy --household 17 --placement 14 --count 4 --format zip
python examples/generate_kitchens.py build/render --recipe kitchen_20.json --format glb
~~~

Each command writes a new recipe file and refuses to overwrite it. With pinned choices, the batch skips repeated configurations. Use the recipe first to select scenes before exporting large batches. GLB stores resting geometry. Native ZIP keeps the individual GGG objects, joints and placements.

~~~python
import json

import roboassets as ra
from roboassets.kitchen_design import mug_route

room = ra.kitchen(276493, robot="mobile_panda", stock="produce", placement=14, finishes={"fronts": "navy", "counter": "quartz"})
print(mug_route(room.places))
ra.save_layout("my_kitchen.zip", "kitchen", room.places)

with open("recipes.jsonl") as stream:
    for line in stream:
        spec = json.loads(line)
        if spec["template"] == "wet_island":
            selected = ra.kitchen(**spec)
            break
~~~

Use `ra.kitchen_recipe(seed)` to inspect choices without constructing meshes. See [the generator](../src/roboassets/kitchen_design.py) for the available finish names. After changing templates, run `python examples/export_kitchen_studio.py` to refresh the shared Studio meshes, placements and gallery index. Run `python examples/render_kitchen_previews.py` with Blender on your path to rebuild 864 × 576 WebP gallery images. Pass plan indices such as `37 59` to render a subset. The index in the preview filename is the position in `studio/data/kitchen-plans.json`, which also stores the seed to use for replay. The packaged viewer uses the same finish keys and seeds.

## Contact trials

In Studio, choose **Downloads → [Kitchen gripper replays](http://localhost:3019/kitchens/tasks/)**. Each recording shows a separate simulated station and uses its own gripper and fixtures. Changing the room or adding a robot in the designer leaves the recordings unchanged. Choose a recording, then play, pause, rewind or jump to a phase. Retrieve a carton of milk, take a fork out of the top drawer, load or unload a ramekin, serve a bagel on a plate, clear a cup to the sink or put a tin in the cupboard. Drag the blue gripper pads or the object left or right to move through recorded frames. Tap to advance one phase, or drag the background to orbit. The results summarize the full recording.

Install the `tasks` extra and run `python examples/run_kitchen_tasks.py`. With the exchange extra installed, append `--export studio/public/kitchen-tasks.zip` to refresh the replays. Tests include a negative control for every transfer with the fingers held open.

Each isolated station uses a gravity-compensated Cartesian gripper with six force-limited position servos. The object has a free joint. The solver uses the catalog mass and a box or cylinder fitted to its dimensions. Contact and friction carry the object, including during drawer travel. A separate servo drives the fixture along its catalog joint. The cabinet, refrigerator, drawer, oven, microwave and dishwasher use box colliders from their authored parts. Landing surfaces, table, plate and sink are simplified. Visual meshes can differ from the collision shapes. Finger contact is sampled at 100 Hz and playback at 25 Hz.

Three loading trials share one approach, grasp and withdrawal sequence. The gripper carries a ramekin to the upper oven rack, microwave turntable or upper dishwasher basket. It releases the dish, retraces the approach and clears the door swing. The door servo then closes. The dish must stay clear of the moving door and settle on the designated support. Final door angle must be below 0.01 radians. Racks stay seated for these loads. The recordings end at closure, before any heating or washing.

The success check requires two-sided contact during lift, clearance from the surrounding fixtures, release onto the destination, a settled object within 10 mm of target and at least 97% of the commanded fixture travel where applicable. These are scripted station tests. They omit the complete arm, handle grasp, navigation, other stored items and food processing. The mobile Panda route above is evaluated separately.
