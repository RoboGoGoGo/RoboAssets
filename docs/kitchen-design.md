# Kitchen designer

Open [Environments, page 2](http://localhost:3019/?section=environments&page=2) in Studio or select [24 kitchen plans](http://localhost:3019/?section=environments&q=kitchen+plans) above the gallery. Each card opens the pictured layout, size and finishes in [Kitchen designer](http://localhost:3019/kitchens/?seed=20). Search for a layout, size or object, such as `compact galley` or `French door`. The Environments link returns to your gallery page and search.

**Random kitchen** changes the plan and finishes. **Shuffle finishes** keeps the current template and size. To make a single change, choose a material from the seven menus. Select a fixture and drag **Travel** to inspect its movement. Reset it before trying a different operation.

**Save recipe** records the seed, layout, size and selected finishes. The address bar also tracks these choices. Loading a seed by itself restores the default choices for that seed. The recipe and URL preserve manual changes.

[Download 10,000 example recipes](kitchen-recipes.zip) or [view the full gallery](kitchen-layouts.jpg). Each row in `recipes.jsonl` is a complete Python input. The examples use seeds 0 through 9,999.

![Three sizes of all eight kitchen plans, each with a different finish selection](kitchen-layouts.jpg)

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

Each template has compact, standard and generous versions. These change room dimensions, cabinet widths, appliance selection and tools. The three refrigerator types are top-freezer, panel-front and French-door. The cooking vessels sit on the large rings and the other cookware sits in cabinets. The mobile Panda is an independent body.

The 24 physical plans each support 11,520 finish combinations. Base cabinets, uppers, counters, floors, backsplash, pulls and appliances have 8, 5, 4, 4, 3, 3 and 2 choices respectively. Seeds 0–276,479 visit every combination once. The same geometry can be used for appearance variation without changing friction, mass or contacts. Patterns are renderer dependent. The generated scenes stay outside the fixed catalog counts.

## Dimensions and limits

The designs use 24-inch base depth, 36-inch work height and 15-inch upper depth. References include the [US SEKTION cabinet guide](https://www.ikea.com/us/en/files/pdf/e5/d4/e5d4911b/sektion-bw_mar_2026.pdf) and [Canadian SEKTION sizes](https://www.ikea.com/ca/en/p/sektion-base-cabinet-white-80265398/). The range is 30 inches wide. The large refrigerator uses the existing 912 mm model, comparable in width to [36-inch French-door refrigerators](https://www.whirlpool.com/blog/kitchen/large-capacity-refrigerators.html).

The nominal work aisle setting is 60, 69 or 78 inches. It sets the spacing of opposing runs in the galley and freestanding island plans. In open and return layouts it is a planning allowance. Appliance handles, doors and the robot occupy part of the space. For context, the [NKBA planning guidelines, work aisle section](https://nkba-ps.com/images/downloads/Awards/nkba_kitchen_planning_guidelines_pre_2023.pdf#page=5) recommend 42 inches for one cook and 48 for multiple cooks.

These are generic US and Canadian residential layouts for simulation. The room is a cutaway. Cabinet doors, drawers, appliance doors and taps have joints. Windows, outlets, hood and lights are visual fixtures. Water, heating, electrical service and ventilation are outside the simulation. Collision checks cover initial placements and one moving fixture at a time. Recheck simultaneous operations, access paths and robot reach for your task. The layouts have no building-code or installation certification.

## Generate and replay

Run from the RoboAssets module with the package installed. GLB export uses the exchange extra.

~~~sh
python examples/generate_kitchens.py build/sample --count 10000
python examples/generate_kitchens.py build/galley --template galley --size compact --finish fronts=navy --count 1000
python examples/generate_kitchens.py build/native --seed 20 --count 4 --format zip
python examples/generate_kitchens.py build/render --recipe kitchen_20.json --format glb
~~~

Each command writes a new recipe file and refuses to overwrite it. With pinned choices, the batch skips repeated configurations. Use the recipe first to select scenes before exporting large batches. GLB stores resting geometry. Native ZIP keeps the individual GGG objects, joints and placements.

~~~python
import json
import roboassets as ra

room = ra.kitchen(20, finishes={"fronts": "navy", "counter": "quartz"})
ra.save_layout("my_kitchen.zip", "kitchen", room.places)

with open("recipes.jsonl") as stream:
    for line in stream:
        spec = json.loads(line)
        if spec["template"] == "wet_island":
            selected = ra.kitchen(**spec)
            break
~~~

Use `ra.kitchen_recipe(seed)` to inspect choices without constructing meshes. See [the generator](../src/roboassets/kitchen_design.py) for the available finish names. After changing templates, run `python examples/export_kitchen_studio.py` to refresh the shared Studio meshes, placements and gallery index. Gallery previews in `studio/public/kitchen-previews/` are 864 × 576 WebP renders named by seed (0–23). The packaged viewer uses the same finish keys and seeds.
