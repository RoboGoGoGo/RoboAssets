# RoboAssets

**Build a mechanical asset once, then use its geometry, interaction points and physical properties in different environments.** RoboAssets is a NumPy package for authoring, checking and placing objects. Optional adapters connect to [RoboPhysics](https://github.com/RoboGoGoGo/RoboPhysics) and [RoboGraphics](https://github.com/RoboGoGoGo/RoboGraphics).

[Guide to the asset engine](docs/README.md) · [Run Studio](studio/README.md#run-locally) · [Python setup](#install) · [Test a grip](docs/grip.md) · [Author a model](docs/authoring.md)

**[9,463 active entries across 465 families](http://127.0.0.1:3019/)** · [All Real Products](http://127.0.0.1:3019/?collection=products) · [All IKEA](http://127.0.0.1:3019/?q=ikea) · [Active IDs](docs/reviews/active-ids.txt) · [Screening evidence and limitations](docs/reviews/active.md)

[Extended Models → Kitchen equipment](http://localhost:3019/?reuse=extended&equipment=combined) includes 21 mechanisms with 32 joints. Try the [17 reviewed designs](http://localhost:3019/?reuse=extended&equipment=reviewed), including the rotisserie, or inspect the [4 previews](http://localhost:3019/?reuse=extended&equipment=previews), including the bottle capper. [Download the models and read the review notes](docs/equipment.md).

[Workbench originals](docs/workbench.md) · [Kestrel twin-paddle key](http://localhost:3019/?sort=latest&id=kestrel_twin_paddle_key) · [Oriole darkroom safelight](http://localhost:3019/?sort=latest&id=oriole_darkroom_safelight)

[Electronics review](docs/reviews/electronics.md) · [736 active devices with controls](http://localhost:3019/?category=electronics&feature=operate) · [2 devices in Extended Models for close-up review](http://localhost:3019/?category=electronics&reuse=extended&feature=electronics_review)

[Operate 829 designs](http://127.0.0.1:3019/?feature=operate) · [Capture before and after images with actions and camera data](docs/reviews/functionality.md) · [Audit all active presets](docs/reviews/functionality.csv)

[Browse 2,025 everyday props](http://localhost:3019/?reuse=props) in 26 families, including cookware, seating, hand tools and animal figures. Try a guided lift or drop and download a pack of 45. [Python examples, credits and collision limits](docs/props.md) cover estimated scale, mass and rigid boxes.

[Extended Models](http://127.0.0.1:3019/?reuse=extended) contains **15,759 entries** in the shared Studio catalog. The 12 RoboCasa365 utensils, 2,025 everyday props and [2,400 construction parts](http://127.0.0.1:3019/?reuse=construction) join 10,640 template and modular combinations, 401 furnished assemblies and 281 other entries with review notes. See [construction downloads, limits and Python examples](docs/construction.md). In Python, use `roboassets.construction_parts.names()` for the parts, `roboassets.props.names()` for the props and `ra.designs(scope="extended")` for the 11,322 base entries. Existing IDs, saved projects and [full release downloads](docs/catalog.md) remain available.

Open [Laboratory models](http://127.0.0.1:3019/?reuse=extended&lab=all) under **Extended Models** for 137 trials in 131 groups. In local Studio with RoboPhysics, change the inputs of a [cooperative lift](http://127.0.0.1:3019/?reuse=extended&lab=team_lift), run from reset and compare the sensor traces. [Downloads](docs/lab-models.md#laboratory-models-in-studio) include the model, task and two offline recordings.

[Open the oven racks](http://localhost:3019/?id=oven) · [Mix hot and cold water](http://localhost:3019/?id=sink) · [Operate the range and sink in a kitchen](docs/kitchen-design.md#oven-and-sink-controls)

[Run the espresso machine in a furnished kitchen](http://127.0.0.1:3019/kitchens/?seed=20) or [inspect the group head](http://127.0.0.1:3019/?id=espresso_machine). Select **Inspect machine** in the kitchen, then **Pull shot**. Move the cup aside to pause or slide the tank out for a refill. [Simulate both jets in Python](#pull-an-espresso-shot). All 150 kitchen plans use the revised shelves and countertop fittings. [Construction references, actions and limitations](docs/reviews/appliances.md#refrigerators-and-countertop-appliances).

[Browse ten refrigerators](http://127.0.0.1:3019/?category=kitchen&family=refrigerators) and move each door and freezer drawer in Studio. From the front, four models have a [left handle](http://127.0.0.1:3019/?family=refrigerators&q=left+handle), two have a [right handle](http://127.0.0.1:3019/?family=refrigerators&q=right+handle) and four have [paired handles](http://127.0.0.1:3019/?family=refrigerators&q=paired+handles). The [refrigerator pack](docs/refrigerators-0.21.0.zip) includes textured GLBs, joint definitions, previews and native GGG files. These are original appliance designs. Use `ra.search(family="refrigerators")` and `ra.load("refrigerator_french_door", fidelity="L2")` in Python. Every opening exchanges heat with one shared thermal volume. The dispenser remains fixed. Studio shows the cooling response and a 2–8 °C target. Use `ra.Device("refrigerator_french_door")` for the native thermal model.

[Customize size, colors, finishes and contact friction](docs/reviews/customization.md) · [Results for all 13,660 active presets](docs/reviews/customization.csv)

<details>
<summary>Template packs and interaction examples</summary>

**[Operate 2000](docs/operate.md)** · [Browse in Studio](http://127.0.0.1:3019/?reuse=all&sort=latest&origin=created&q=operate+2000) · [Inventory](docs/operate.csv)

Use **Run cycle** or the individual sliders on all 2,000 bench instruments. Twenty families combine ten tool configurations with ten storage bases. Each assembly has working equipment and at least one drawer. Material changes and sensor output are outside the simulation.

Open the [Spool Tree supply sewing desk](http://127.0.0.1:3019/?id=spool_tree_supply_sewing_desk). Under **Motion preview**, position the machine on the desk, choose **One stitch** or **Sew seam**, then **Reload fabric**. All [100 existing sewing desks](docs/craft.md#sewing) support this operation.

**[Craft 2000](docs/craft.md)** · [Browse in Studio](http://127.0.0.1:3019/?reuse=all&sort=latest&origin=created&q=craft+2000) · [Inventory](docs/craft.csv)

Explore sewing desks, music production stations, florist counters and coffee bars with 1,050 hinges and 1,410 slides across 400 units. The other 1,600 rigid configurations include kitchen tools, audio equipment, workshop tools, lighting, outdoor furniture and toys. Each gallery pairs ten base designs with ten equipment options.

**[Habitat 2000](docs/habitat.md)** · [Browse in Studio](http://127.0.0.1:3019/?reuse=all&sort=latest&origin=created&q=habitat+2000) · [Inventory](docs/habitat.csv)

Browse 20 families of original designs. The 400 entryway benches, screen consoles, potting stations and laundry units have 440 hinges and 1,000 slides. Another 1,600 rigid configurations cover kitchen appliances, electronics, tools, garden equipment, drums and wooden toys. Each family combines ten bases with ten options.

**[Living 2000](docs/living.md)** · [Browse in Studio](http://127.0.0.1:3019/?reuse=all&sort=latest&origin=created&q=living+2000) · [Inventory](docs/living.csv)

Explore 2,000 RoboAssets configurations across 20 families. The 400 desks, washstands, workbenches and café counters include 1,430 moving hinges and slides. The other 1,600 are rigid models of kitchenware, electronics, tools, garden equipment, furniture and toys.

**[Originals 1000 configurations](docs/originals.md)** · [Browse in Studio](http://127.0.0.1:3019/?reuse=all&sort=latest&origin=created&q=originals+1000) · [Inventory](docs/originals.csv)

200 interactive cabinets have 560 hinges and 460 slides. The other 800 rigid designs cover cameras, hand tools, audio equipment, espresso machines, chairs, lamps and pottery.

</details>

**Model origin** · [Created by RoboAssets](http://127.0.0.1:3019/?origin=created) · [Adapted from others](http://127.0.0.1:3019/?origin=adapted)

Origin describes who built the 3D model. An original model can represent a reference product. Adaptations credit the source of the mesh or robot design. See `ra.quality(name).origin`, the catalog audit or the `origins` field in a saved ZIP for source, license and modification details. Panda models have original geometry and adapted engineering data.

**[Browse RoboCasa365 in Studio](http://127.0.0.1:3019/?source=robocasa)** · Choose **Source** on the homepage to filter by collection or geometry provider. The [shared pack](docs/imported-0.21.0.zip) includes 12 Lightwheel AI utensils under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). A [full local import](docs/reviews/robocasa.md) brings that to 3,784 entries. Check each model's source, license and review notes before reuse. The [inventory](docs/reviews/robocasa.csv) maps the 3,906 source files to catalog IDs or records why they have no standalone model.

**[Object library](docs/captures.md)** · [Browse all 1,000](http://127.0.0.1:3019/?reuse=all&sort=latest&q=object%20library) · [Sources and licenses](docs/captures.csv)

850 Google Research scans and 150 Poly Haven props include textured GLBs and estimated rigid box proxies. Some scans show packaged products or separate color variants.

**[1,000 everyday products](docs/daily.md)** · [Visual review list](docs/daily-review.csv) · [Mouse comparison](docs/mouse-review.jpg) · [Charging comparison](docs/charging-review.jpg) · [Dock comparison](docs/dock-review.jpg) · [Product inventory](docs/daily.csv) · Six downloads covering appliances, electronics, groceries, tools, bathroom products and household objects. The 1,000 textured models have 923 layouts when size counts and [282 layouts after normalizing dimensions](docs/daily-layouts.csv).

**[IKEA assortment](docs/ikea.md)** · [2,390 product IDs](docs/ikea.csv) in twelve downloads, with 400 interactive fixtures and 1,235 joints. These approximate models use 944 base recipes. [149 revised models](docs/reviews/README.md) · [386 earlier revisions](docs/ikea-review.csv). The inventory flags shared geometry, estimated dimensions and possible sets.

**[Access 200](docs/access200.md)** · Raise a desk, slide out a basket or reach into a pantry. These 200 interactive models add 726 joints. [Download all 200](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/access200-0.21.0.zip) · [View the inventory](docs/access200.csv) · [Browse in Studio](http://127.0.0.1:3019/?q=access200&sort=latest)

[![Eight examples from Access 200](docs/access200.jpg)](docs/access200.md)

**[Motion 200](docs/motion200.md)** · Open 304 drawers and 198 hinged doors, slide panels, tilt shoe bins and lift bench lids across 200 interactive models. [Download all 200](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/motion200-0.21.0.zip) · [View the inventory](docs/motion200.csv) · [Browse in Studio](http://127.0.0.1:3019/?q=motion200&sort=latest)

[![Eight examples from Motion 200](docs/motion200.jpg)](docs/motion200.md)

**[Objects 200](docs/objects200.md)** · 200 designs in eight families, from cabinet pulls and clocks to kitchen tools, cleaning supplies and wooden toys. [Download all 200](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/objects200-0.21.0.zip) · [View the inventory](docs/objects200.csv) · [Browse in Studio](http://127.0.0.1:3019/?q=objects200&sort=latest)

[![Eight examples from Objects 200](docs/objects200.jpg)](docs/objects200.md)

**[Spaces 200](docs/spaces200.md)** · 200 new designs for workspaces, bedrooms, kitchens and patios across eight families. [Download all 200](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/spaces200-0.21.0.zip) · [View the inventory](docs/spaces200.csv) · [Browse in Studio](http://127.0.0.1:3019/?q=spaces200&sort=latest)

[![Eight examples from Spaces 200](docs/spaces200.jpg)](docs/spaces200.md)

**[Home 200](docs/home200.md)** · 200 new household models across eight families. [Download all 200](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/home200-0.21.0.zip) · [View the inventory](docs/home200.csv) · [Browse in Studio](http://127.0.0.1:3019/?q=home200&sort=latest)

[![Eight examples from Home 200](docs/home200.jpg)](docs/home200.md)

**[Studio 200](docs/studio200.md)** · 25 designs in each of eight categories. [Download all 200](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/studio200-0.21.0.zip) · [View the inventory](docs/studio200.csv) · [Browse in Studio](http://127.0.0.1:3019/?q=studio200&sort=latest)

[![Eight examples from Studio 200](docs/studio200.jpg)](docs/studio200.md)

[22 textured models](#textured-models) in the retail supplement, including the two knives also packaged in Studio 200.

[![Textured fruit, kitchenware, fittings, woven furniture, pottery and exercise equipment](docs/textured.jpg)](#textured-models)

[16 loose ingredients for sorting](#sort-fresh-produce) with grasp spans from 32 to 108 mm. [View the produce gallery](docs/catalog.md#produce).

[218 everyday products](http://127.0.0.1:3019/?reuse=all&collection=products&q=consumer218) across 28 families. [Download the models](docs/retail-0.21.0.zip) or [try a mixed scene](#everyday-products).

**In 0.21** · [120 product families](#choose-the-right-size) add 720 designs with five stock widths each. Try a matched dowel pair, a vise with moving jaws, an open drinking vessel or a spring-return ticket press.

[![A hand plane, fruit tray, tram, selector dial, binder and ten more adjustable designs](docs/product-lines.jpg)](#choose-the-right-size)

[Nine wrist tools](#fit-a-hand-to-an-arm), [35 robots](#work-with-robots) and [44 furnished environments](#place-a-furnished-layout). Fit a dexterous hand to an arm, inspect a 1 mm pin between tweezers or follow a bushing into the lathe. Every room has one robot except the delivery warehouse, which has a courier and a floor scrubber. [Install](#install)

[![Furnished interiors, mechanical assemblies, supermarket aisles, vehicles and freight facilities](docs/environments.jpg)](#place-a-furnished-layout)

**[140 laboratory models for RoboPhysics](docs/lab-models.md)** include the two-dog crate push, Panda reach, SCARA transfer, cooperative lifting, flexible grippers, electric drives, cloth, grains and water. Inspect the link geometry in Python or render a recorded frame with Blender.

## Browse in RoboAssets Studio

[![RoboAssets Studio gallery with models, categories and motion filters](docs/studio-library.png)](studio/README.md)

[Open the studio guide](studio/README.md) to explore models, sets and environments in a Next.js and Three.js app. Inspect joints, collision shapes and interaction points, switch compatible parts, share a selected object in a room, or download a saved collection. The app uses the release archives in this checkout and runs independently of Python.

With Node.js 22.13 or newer and npm, run `make run` here or `make roboassets/run` from the micro-repo root. The server runs in the background. Stop it with `make stop` here or `make roboassets/stop` from the micro-repo root. Open [127.0.0.1:3019](http://127.0.0.1:3019). Use `make run PORT=3020` for another port, or `make build` to export the static site to `studio/out/`.

Studio groups matching variants after filtering. A card can represent several sizes or products. Saving a preset preserves its exact ID. Try the [six toy castles](http://127.0.0.1:3019/?family=toy_castles). Choose **Nominal width** to switch between downloadable sizes. Choose **Use in Python** to [build any whole-millimetre width in the range](#create-variations-without-copying-models).

Studio and Python share detailed [road vehicles and upholstered furniture](studio/README.md#surface-detail). Use **Download GLB** on a Studio model or export it from Python to get the current visual geometry. The versioned 0.21.0 archives below retain the earlier meshes.

### Test the physics of one asset

Studio uses [mesh contacts](docs/grip.md#mesh-contacts) on 1,845 Active presets. Download **Surface GGG** or use `ra.surface_grasp("face_cleanser")` for those contacts.

Try **Grip test** on the [rubber mallet](http://127.0.0.1:3019/?id=rubber_mallet_280mm). Press **Lift** at 10 N per jaw, then at 1 N. The first trial lifts the mallet. In the second the pads lose contact. [Compare the available tests](docs/README.md#choose-a-test) or [run the lift in Python](#test-grip-force-and-slip).

Open the [500 mL lab bottle](http://127.0.0.1:3019/?id=nalgene_2104_0016) in Studio and choose **Drop test**. Compare an upright release with a 25° tilt at the same height. Pause and drag the timeline to inspect the first contact. The [Studio guide](studio/README.md#drop-an-object) covers the controls and limits.

The browser uses Rapier with the asset’s estimated mass, friction and primitive collision shape. The test is available on all 18,853 free-body presets, including road vehicles with their wheels held fixed.

Open the [laptop](http://127.0.0.1:3019/?id=laptop) and expand **Joint physics** under **Motion preview**. Set the lid halfway open and press **Release** to watch gravity pull it closed. Use **+ Pulse** to apply opening torque. The [joint test](studio/README.md#test-a-hinge-or-slide) supports 18,567 hinges and slides on 5,904 presets. Fixed models stay anchored. Articulated robot and hand rigs retain their kinematic previews.

### Assemble a custom room

[Describe objects and their relationships](docs/assembler.md) in Python, JSON or YAML.
The [dining room](examples/dining_room.yaml) places four independent chairs around a
rotated table and a cup on its surface. Install the `yaml` and `exchange` extras for this example.

```python
import roboassets as ra

scene = ra.assembler.build("examples/dining_room.yaml", strict=True)
scene.export("dining.glb")
```

### Carry physics into RoboScenario

Use `ra.simulation_asset(id)` to select a catalog model for simulation. It selects L2 for functional fixtures, L1 for free bodies with detailed collision geometry, and L0 otherwise. Mass, friction and collision geometry belong to the parts. Joints carry travel, resistance, damping and optional springs. Powered devices carry their drive ratings. RoboPhysics creates fresh state for each placement.

With the matching RoboScenario and RoboPhysics checkouts on your Python path, try two copies of a fan with different motor ratings.

```python
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

import roboassets as ra
from roboscenario.asset_room import from_environment, from_placements

fan = ra.simulation_asset("cooling_fan")
quiet = replace(fan, drive=replace(fan.drive, watts=fan.drive.watts / 2))
places = [ra.Place("left", fan), ra.Place("right", quiet, (1, 0, 0))]
room = from_placements("bench", places)

with TemporaryDirectory() as folder:
    path = Path(folder) / "bench.zip"
    ra.save_layout(path, room.name, room.places)
    restored = from_environment("bench", archive=path)

world = restored.world()
state = world.step({world.key("left.control", "effort"): 4}, steps=40)
assert state[world.key("left.load", "current")] > 0
assert state[world.key("right.load", "current")] == 0
```

`ra.save_layout` creates a new ZIP with placements and inline GGG definitions. Identical assets share a definition. Calibrated copies with the same catalog ID keep their separate values. The archive records the initial layout, excluding live velocities and switch state. Use `ra.bind_dynamics(model)` to embed defaults in an existing L2 model before saving it individually. Existing GGG records remain readable. Models with explicit drives or springs use `roboassets/6` JSON.

`ra.place_environment` now loads functional fixtures where available. Use `simulation=False, robot="preset"` to reproduce the original downloadable demonstrations. For a specific fidelity, pass an explicit `ra.load` result to `ra.Place`. Keep powered appliances as separate placements. L3 liquids and deformable materials use their dedicated solvers.

## Browse collections

Each preset belongs to one collection. The counts below include Extended Models in Studio. [All designs](http://127.0.0.1:3019/) shows the active library by default.

| Studio collection | Python key | Presets | Contents |
| --- | --- | ---: | --- |
| [Real Products](http://127.0.0.1:3019/?reuse=all&collection=products) | `products` | 6,176 | Direct examples with names and sources. The default [Active view](http://127.0.0.1:3019/?collection=products) groups shared constructions into 5,230 cards. [See how to select a variant](docs/reviews/real-products.md#using-a-model). |
| [Parametric Assets](http://127.0.0.1:3019/?reuse=all&collection=parametric) | `parametric` | 8,088 | Adjustable widths, interchangeable grips, storage cases and configurable trucks. |
| [Simulation Components](http://127.0.0.1:3019/?reuse=all&collection=simulation) | `simulation` | 15,595 | 11,170 base models including fixtures, robots and scene props, plus 2,400 [construction parts](docs/construction.md) and 2,025 [everyday props](docs/props.md). |

```python
import roboassets as ra

for entry in ra.search("Nalgene 500 mL", collection="products", scope="active"):
    print(entry.name, entry.product.name, entry.product.source)
print(ra.product_variants("ketchup"))
print(ra.quality("anvil_to_tower").collection)
```

Use `python -m roboassets list --collection products` for stocked IDs. The `designs` command and `ra.designs(collection=...)` classify designs by their default preset. Studio and `ra.search()` filter the individual presets. All widths of a design stay in Parametric Assets. Generic instruments and functional test fixtures belong to Simulation Components. Both collections retain individual product references and Q grades. Studio picks a matching width for the card. All sizes remain selectable from the detail page.

### Textured models

[Chef’s knife](http://127.0.0.1:3019/?id=classic_chef_knife) and [bread knife](http://127.0.0.1:3019/?id=classic_bread_knife) with a tapered grind, riveted grips and a brushed finish. The bread knife has 32 modeled scallops. The [references](docs/catalog.md#kitchen_essentials) give blade length, blade width and handle length. Other dimensions, tooth spacing, mass and materials are estimates. The etch is original. Both models are rigid. GGG uses simplified box shapes for the blade and grip. The grasp sites mark the sides of the handle. Cutting is outside the simulation.

[![Blender Cycles render of the two exported GLBs](docs/knives.jpg)](docs/knives.jpg)

Try the [speckled bowl](http://127.0.0.1:3019/?id=daggaster_bowl), [copper coupling](http://127.0.0.1:3019/?id=copper_stop_coupling) and [knitted pouf](http://127.0.0.1:3019/?id=sandared_pouf). Studio and exported GLBs use the same embedded base color, tangent-space normal and roughness maps. The [procedural materials](src/roboassets/surface_maps.py) follow the surface around each model and into open interiors. Use the `exchange` extra to export.

```python
import roboassets as ra

model = ra.simulation_asset("blanda_bamboo")
ra.export(model, "bamboo.glb")
print(ra.Place("bowl", model).interaction_points())
```

The [catalog](docs/catalog.md#fresh_produce) lists the product examples. Geometry and finishes are original approximations. GGG carries part colors, profiles and grasp sites. Native rendering uses simpler finishes. L1 adds open interiors to the bowls, vase and plant pot, and through-holes to six other models. Studio drop tests use solid envelopes. Threads are visual rings, the pot and saucer move together, and fabric stays rigid.

### Sort fresh produce

[Open the 16 models in Studio](http://127.0.0.1:3019/?collection=products&family=produce&action=sort) or [download their GLB and GGG files](docs/retail-0.21.0.zip). Compare the radish and shallot at a 32 mm grasp span, or the fig and chestnut mushroom at 48 mm. The fig’s widest point is 15 mm above the table and the mushroom’s is 21 mm.

```python
import numpy as np
import roboassets as ra

for entry in ra.search(family="produce", interaction="sort"):
    model = ra.simulation_asset(entry.name)
    points = ra.Place(entry.name, model).interaction_points()
    left, right = points["left_side"], points["right_side"]
    span_mm = 1000 * np.linalg.norm(right - left)
    print(entry.name, round(span_mm), round(1000 * left[2]))
```

Each model represents one item. The [catalog](docs/catalog.md#produce) links the retailer listings. Dimensions and masses are estimates. The two sites mark the widest ring of the visible skin or cap, or opposite cloves on the garlic bulb. Rigid cylindrical collision envelopes simplify contact around stems and narrow sections. The [tests](tests/test_ingredients.py) check site placement, settling and reset. Grasp success depends on the gripper and controller.

### Everyday products

Search Studio for [218 everyday products](http://127.0.0.1:3019/?reuse=all&collection=products&q=consumer218) or browse the [product catalog](docs/catalog.md#mobile_devices). Compare a pocket drive with a [tape roll](docs/catalog.md#adhesive_tapes), a [padlock](docs/catalog.md#padlocks) or a [kitchen utensil](docs/catalog.md#prep_utensils). Each has an individual source, a mass estimate and two grasp points. The [download](docs/retail-0.21.0.zip) includes GLB meshes, native GGG definitions and previews.

```python
import roboassets as ra

ids = ("exodia_usb_drive", "electrical_tape", "brass_padlock", "honey_dipper")
items = [
    ra.Place(name, ra.simulation_asset(name), (0, i * 0.12, 0))
    for i, name in enumerate(ids)
]
for item in items:
    print(item.asset.product.name, item.interaction_points()["grasp_left"])
```

Studio and the included GGG files use simple rigid collision envelopes. In Python, `simulation_asset` selects detailed contacts including the open cores of four tape rolls. The 12 pieces of table glassware and six plant pots also support `fidelity="L3"` for liquid scenes. Other products remain rigid, including caps, switches and blades. Shapes and finishes are approximate. The [simulation checks](tests/test_consumer.py) cover release, reset and openings. They do not establish successful robot grasps.

### Laboratory bottles

[Browse the 28 bottles](http://127.0.0.1:3019/?collection=products&family=lab_bottles) or look up a manufacturer number such as `2104-0016`. The [dimension records](src/roboassets/data/lab_bottles.json) use nominal capacity, body material, outside diameter, closed height, closure size and neck bore from Thermo Fisher’s [wide-mouth](https://documents.thermofisher.com/TFS-Assets/LCD/brochures/BTGH-Brochure-BRLSPBTGH-EN.pdf#page=5) and [narrow-mouth](https://documents.thermofisher.com/TFS-Assets/LCD/brochures/BTGH-Brochure-BRLSPBTGH-EN.pdf#page=6) tables. The mass model estimates an empty shell and lid. Shoulder profiles, opaque finishes, capacity markings and thread parameters are illustrative.

```python
import roboassets as ra

bottle = ra.ScrewCap("nalgene_2104_0016")
bottle.step(0.5, steps=2000)
container, lid = bottle.placements(lift=0.01)
```

The released neck shows the catalog bore. The rigid contact proxy stays closed. These models support grasping and uncapping and have no liquid simulation.

### Find a model by object type

Try [models with an 85 mm grip span or less, up to 500 g and 300 mm on each side](http://localhost:3019/?grip=85&mass=500&side=300). Open **Object types** to narrow the results. The same [stock measurements](docs/object-types.md#screen-models-by-size-mass-and-grip) are available in Python and the CLI. Add [Clear pad approach](http://localhost:3019/?grip=85&mass=500&side=300&feature=pad_path) to screen the mesh with two 12 mm pads. The card shows the checked opening. A lift still needs enough force and room around the selected model.

Try the [package selector](docs/object-types.md#packaged-groceries) across 200 existing groceries. Compare [soda cans](http://localhost:3019/?object=soda_can), [soda bottles](http://localhost:3019/?object=soda_bottle) or [mustard](http://localhost:3019/?object=mustard). Each package includes its shape, palette, size, estimated mass and grip points.

Compare the [two balloon whisks](docs/whisks.md) at the [same prep counter](http://localhost:3019/kitchens/?seed=294490&density=everyday&swap.pbr_balloon_whisk=pbr_koncis_whisk&focus=pbr_balloon_whisk). Open [OXO](http://localhost:3019/?id=pbr_balloon_whisk) or [KONCIS](http://localhost:3019/?id=pbr_koncis_whisk) and select **Whisk water** to follow the movement of 955 mL in a mixing bowl.

Use [VARDAGEN](http://localhost:3019/?id=pbr_vardagen_dough_whisk) for a [dough whisk](docs/dough-whisk.md). Choose **Mix batter** to follow the motion of a thicker liquid, or [place it on the counter](http://localhost:3019/kitchens/?seed=294490&density=everyday&swap.pbr_balloon_whisk=pbr_vardagen_dough_whisk&focus=pbr_balloon_whisk). The dough whisk has its own object type and stays out of balloon whisk samples.

[Compare two cheese planes](docs/cheese-planes.md) and watch a pre-cut strip pass through the blade opening on [Franmara](http://localhost:3019/?id=cheese_plane) and [KONCIS](http://localhost:3019/?id=pbr_koncis_cheese_plane).

Choose **Tongs test** on the [OXO](http://localhost:3019/?id=pbr_serving_tongs) or [IKEA TILLÄMPAD](http://localhost:3019/?id=pbr_tillampad_grill_tongs) tongs to switch between twelve tomatoes. The [guided transfers](docs/locking-tongs.md) use the same stock models as the kitchen. Change the variety to see how the jaws close around each shape.

Choose **Roll test** on the [OXO](http://localhost:3019/?id=pizza_wheel), [IKEA HAVSTULPAN](http://localhost:3019/?id=pbr_havstulpan_pizza_cutter) or [IKEA UPPFYLLD](http://localhost:3019/?id=ikea_20578260) pizza cutter. Compare [blade sizes, grip widths and measured rolling motion](docs/pizza-wheels.md) along a pre-cut seam. Download **Wheel GGG** to exercise the axle independently.

Choose **Press test** on either garlic press. [KONCIS](http://localhost:3019/?id=ikea_30578194) has a removable basket. Reverse the [OXO](http://localhost:3019/?id=pbr_garlic_press) handles to drive 44 cleaning teeth through the die. [Choose by grip or function and check the physical limits](docs/garlic-press.md).

Choose **Squeeze test** on the [IDEALISK tea infuser](http://localhost:3019/?id=ikea_46956800). Watch the spring-loaded baskets release 32 simulated tea clumps into a glass, or [pick a different glass in Python](docs/infuser.md).

[Change peelers on the same prep counter](http://localhost:3019/kitchens/?seed=6648&density=everyday&swap.pbr_swivel_peeler=ikea_00578322&focus=pbr_swivel_peeler). In Models, **Peel test** shows a pivoting blade drawing up a pre-cut strip. Try the two Y peelers on [cucumber](docs/y-peeler.md) and [Royal Chantenay carrot](docs/uppfylld-peeler.md). The straight tools use [potato](docs/peeler.md), [sweet potato](docs/vardefull-peeler.md) and [Bolero carrot](docs/swivel-peeler.md).

[Compare two ice cream scoops](docs/scoops.md) in the same drawer. Try the spring release on [IDEALISK](http://localhost:3019/?id=ikea_80584512) or grip the hollow handle on [UPPFYLLD](http://localhost:3019/?id=ikea_80620341).

[Choose a soup ladle](docs/ladles.md) by grip width or length. The three models share drawer positions and have hollow bowls for the [water transfer example](examples/serve_ladle.py).

Choose **Serve water** or **Pour water** in Models to [inspect nine guided transfers](docs/water.md) from the three soup ladles and six Picardie glasses. Drag to rotate the view and scrub to check where the water goes.

[Compare the dinner fork and butter spreader](docs/flatware.md) at one scale. Both have a shaped handle with paired contact points. The drawer example uses the fork's curved profile and open tine gaps.

Inspect the [Picardie drinking glasses](docs/glassware.md) at a common scale. Each size has an open collision shape, grip points and separate values for the rated and simulated capacity.

Open **Models → Object types** to search 2,699 types across 25,434 native IDs. [All Models](http://localhost:3019/?reuse=all) also includes the separate prop, construction and utensil packs for a total of 3,026 types. Choose a category first to narrow the thumbnails. For example, [Kitchen & dining](http://localhost:3019/?category=kitchen) → **Garlic press** finds both the removable-basket and reverse-cleaner tools. Add the **Clean** action in **Filters** to find the reverse cleaner. [See the counts by type](docs/reviews/object-types.csv) or [try ten examples](docs/object-types.md#ten-examples-in-studio).

Find [dish sponges](http://localhost:3019/?object=dish_sponge), [mugs](http://localhost:3019/?object=mug) or [computer mice](http://localhost:3019/?object=computer_mouse) across product families. In Python, use `ra.models_for("dish_sponge")` and `ra.model_info("sponge")`. [Choose variants for a specific scene](docs/object-types.md) while keeping the task and layout fixed.

Open [Tomato in Models](http://localhost:3019/?id=tomato) and switch between twelve varieties. For [bell peppers](docs/fresh-stock.md), choose a short green fruit or a tall yellow one. Try **Grip test**, compare their sizes, or download the selected [Roma tomato](http://localhost:3019/?id=tomato&variant=roma). The original [catalog model](http://localhost:3019/?id=tomato&variant=base) remains available. [Inspect all 108 varieties across 39 foods](docs/fresh.md) and compare [Roma](http://localhost:3019/kitchens/?seed=288208&stock=produce&density=cluttered&pick.tomato=roma&focus=tomato) and [vine](http://localhost:3019/kitchens/?seed=288208&stock=produce&density=cluttered&pick.tomato=vine&focus=tomato) on the same board.

Use `ra.variants_for("tomato")` to list all twelve varieties independently of any scene. `ra.load_variant("tomato", "roma")` builds one with its own geometry, mass and grasp points. [Filter or sample the same way for mugs, sponges and other object types](docs/object-types.md#choose-a-variant-without-a-scene).

When a model needs a particular function, [require an action](docs/object-types.md#require-an-action). For example, `ra.variants_for("ice_cream_scoop", interaction="eject")` returns only the lever scoop. [Kitchen shuffles](docs/kitchen-swaps.md#keep-a-tools-function) accept the same filter alongside size, grip and mass limits.

## Real product names

Every new preset needs a real product name and a direct manufacturer or retailer link in [product_names.json](src/roboassets/data/product_names.json). Verify the name, product type and packaging before adding a mapping. Keep the stable ID for scenes and code. Run `python -m pytest tests/test_retail.py` to check coverage against the original 0.21.0 release.

6,281 designs have direct product examples, including all 356 models from the retail supplement. Search by product name in Studio, `ra.search()` or `ra.designs()`. The [catalog](docs/catalog.md) links each name to its source. The names identify real examples of the modeled products. Shapes, dimensions and printed markings are approximate. A reference alone does not establish the identity of a photographed object. Older presets without a mapping return `None` for the product.

### Check the evidence for a model

The [catalog audit](docs/quality-0.21.0.zip) covers the 25,434 base presets across 20,794 designs and 607 families. Search Studio for [Q1](http://127.0.0.1:3019/?q=Q1) to see direct product examples or [Q0](http://127.0.0.1:3019/?q=Q0) to find presets without one. Grades apply to individual IDs. A width series may appear in both searches.

| Evidence | Designs at default width | Presets |
| --- | ---: | ---: |
| Q1 · Direct product example | 6,281 | 6,281 |
| Q0 · Related example only | 3,653 | 8,293 |
| Q0 · No external source | 10,860 | 10,860 |

A [comparison](src/roboassets/data/comparisons.json) can describe a family, component, specimen or default size. For example, the 90 mm mustard jar has a direct product example. Its four other widths only point back to that example. Each assembled truck lists the chassis and body separately. The custom adapters use project-specific pin layouts. A manufacturer selling a similar connector cannot validate those layouts.

```python
import roboassets as ra

print(ra.quality("cabover_drop_side"))
print(ra.configurations("mustard_jar_90mm"))
print(ra.reference("espresso_tamper").sites)
```

Run `python -m roboassets quality family_sedan` for a JSON record with evidence scope, source links and the recipe location. The 13,127 groups combine width series, IKEA and everyday product variants and assemblies with a common first component. Each ID keeps its geometry and behavior.

The audit distinguishes supplier dimensions from estimates. All moving masses are estimates. Q2 would require documented measurements and tolerances, Q3 would also require a comparison to reference photography, and Q4 would also require observed task performance against the real product. None of these higher grades have been awarded. The separate L0–L3 levels select simulation features.

Run `python examples/audit_catalog.py` to rebuild the archive or append `--check` to reproduce it in memory and check every file. Inspect `review.csv` for missing sources and the use of a single collision proxy. Use `similar.csv` to review 13,753 pairs of geometrically similar designs. Similarity ignores color, dimensions, markings and joint behavior. It does not establish that one ID can replace another.

For a render check, run `python examples/benchmark_catalog.py before.csv` and then `python examples/benchmark_catalog.py after.csv --baseline before.csv` under the same driver and load. The script checks for empty or clipped frames and compares the median and 90th percentile across all presets. Its default tolerance is 5%. It times RoboGraphics at 320 × 240, independently of Studio’s WebGL viewer.

## Match retail packaging

The [retail expansion](http://127.0.0.1:3019/?q=retail+expansion) includes 22 textured models, 17 earlier produce models, a loose egg, 218 everyday products, 28 lab bottles, 40 other bottles, 10 jars, 10 tins and 10 pantry boxes. Compare the [round mustard bottle](http://127.0.0.1:3019/?id=mustard_squeeze_bottle), [oval bottle](http://127.0.0.1:3019/?id=oval_mustard_squeeze_bottle) and [flip cap](http://127.0.0.1:3019/?id=mustard_flip_cap_bottle). The models have rigid collision geometry and opposing grasp sites. Masses are estimates. The lab bottle dimensions come from the manufacturer. Use `ra.ScrewCap` to remove a bottle cap or jar lid. The trigger stays rigid on the removable sprayer. These packages do not simulate liquid flow or deformation.

```python
import roboassets as ra

bottle = ra.load("mustard_squeeze_bottle")
print(bottle.product.name)  # French's Classic Yellow Mustard
print(ra.product(bottle.name).source)
by_brand = ra.search("French's mustard")
candidates = ra.search("mustard bottle", family="bottles")
```

To find gaps in a label list, run the following from a checkout with the local package installed.

```sh
python examples/audit_retail.py "mustard squeeze bottle" "mustard jar" "mustard pouch" "can of meat"
python examples/audit_retail.py --file labels.txt
```

The [audit](examples/audit_retail.py) checks product words and packaging separately in the bottle, pump bottle, jar, tin, pantry box and carton families. It accepts one label per line. A jar cannot satisfy a bottle request. Results are name-based candidates, so check geometry against the capture before using a match.

With RoboVision and the local YCB recordings available, run `python examples/check_retail_matches.py ../robovision/build/ycb14` against this checkout. The [recording check](examples/check_retail_matches.py) requests library matching for eight tracks and checks the returned IDs. The two bottle tracks receive a family hint only. It runs independently of RoboVision’s example gallery, which explicitly selects block reconstruction for those two tracks.

## Downloads

| Package | Contents |
| --- | --- |
| [Offline 3D browser](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/browser-0.21.0.zip) | Search, inspect and download models and layouts. Extract the ZIP and open `RoboAssets.html` in a WebGL 2 browser |
| [Robots, hands and docks](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/robots-0.21.0.zip) | 35 robots, nine hands, two charging stations and a cargo lid. Includes 16 additional arm and hand combinations, 47 URDFs with companion joint data, GLBs, native GGG files and reference notices |
| [Furnished layouts](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/environments.zip) | 44 GLB demonstrations with robots and cargo, totaling 2,467 placements of 627 distinct assets. Includes separate GLB and native GGG models and a JSON placement index |
| [Sets and product displays](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/everyday.zip) | 87 assembled GLB scenes, 925 individual GLBs, the same 925 objects as self-contained GGG files and a JSON layout index |
| [Catalog audit](docs/quality-0.21.0.zip) | Per-preset inventory and evidence, family totals, possible duplicates and review flags in CSV and JSON |
| [IKEA assortment](docs/ikea.md#downloads) | 12 archives of 190–200 SKUs each with textured GLBs, native GGG, previews, joint definitions and references. |
| [Access 200](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/access200-0.21.0.zip) | 200 interactive desks and storage systems, textured GLBs, native GGG files and previews. |
| [Motion 200](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/motion200-0.21.0.zip) | 200 interactive furniture and appliance models with 572 joints, textured GLBs, native GGG files and previews. |
| [Objects 200](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/objects200-0.21.0.zip) | 200 textured models of household objects and toys with GLB, GGG, previews and a numbered inventory. |
| [Spaces 200](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/spaces200-0.21.0.zip) | 200 textured models for rooms and patios with GLB, GGG, previews and a numbered inventory. |
| [Home 200](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/home200-0.21.0.zip) | 200 textured household designs with GLB, GGG, previews and a numbered inventory. |
| [Studio 200](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/studio200-0.21.0.zip) | 200 GLB and GGG pairs, WebP previews and an inventory. The two Classic knives also appear in Retail expansion. |
| [Retail expansion](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/retail-0.21.0.zip) | 356 products with individual GLB and native GGG files, WebP previews and a JSON index with dimensions in millimetres |
| [Base designs](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/visuals-0.21.0.zip) | One GLB per design. Includes 1,597 standalone models, 2,958 modular assemblies and 1,160 adjustable models at their default width |
| [Additional widths](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/sizes-0.21.0.zip) | The remaining 4,640 GLBs, four additional widths per adjustable design. Both archives include a CSV inventory with the design key, default ID and available width range |
| [Offline catalog](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/catalog-0.21.0.zip) | 25,434 preset recipes and 271 reference recipes with a searchable GGG index. Install RoboAssets from this checkout and open the extracted `catalog` directory with `ra.ggg.Catalog` |

Base designs, Additional widths and Retail expansion together cover every preset once. Extract them into separate directories to keep the inventories. The original offline browser and offline catalog cover the base release. Use Studio or this Python checkout for the expansion. The GLBs contain visual geometry at rest, in metres with Y up. Use the native models for contact geometry, joints and interaction points. The scene layouts use metres with Z up. [Attribution and licensing](LICENSING.md) · [Rebuild sets](examples/export_sets.py) · [Export GLBs by family](examples/export_glb.py) · [Build the offline catalog](examples/export_catalog.py)

## Browse offline

[![RoboAssets offline viewer showing the stocked neighborhood market](docs/browser.jpg)](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/browser-0.21.0.zip)

[Download the browser](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/browser-0.21.0.zip) and open the extracted HTML. Search across names, components, environments, actions, materials and product codes. Try `RA101` to find the corn flakes or `cabover` to compare truck configurations. Select an object in a layout to inspect it separately. Change the size or swap compatible components using the selectors on supported models. Sliders preview individual hinges and slides. Downloads keep the original rest pose. Use GLB for visual models, GGG for native models and JSON for layout coordinates.

The robot appears first in each room’s object list. Try the preview buttons in the room or open a robot to inspect its poses and download its URDF when available. The viewer works without a network connection or Python installation. [Build and test the browser](browser/README.md).

## Work with robots

Open [Robots](http://127.0.0.1:3019/?category=robots) in Studio. The [arm family](http://127.0.0.1:3019/?family=robot_arms) includes 11 manipulators, from a small teaching arm to an industrial palletizer. The Panda uses the RoboPhysics HOME pose and joint parameters. [See the source notice](src/roboassets/data/panda.NOTICE.txt). The [mobile manipulators](http://127.0.0.1:3019/?family=mobile_manipulators) include the [single-arm mobile Panda](http://127.0.0.1:3019/?id=mobile_panda), the wheeled RG Mobile Duo, a tomato harvester and a telescoping shelf picker.

| Explore | What to try |
| --- | --- |
| [Gripper lab](http://127.0.0.1:3019/?id=gripper_lab) | Transfer a 32 mm block between nests. Open the cylindrical arm to change its wrist tool. |
| [Turning cell](http://127.0.0.1:3019/?id=turning_cell) | Follow a bronze bushing through insertion, expansion, lifting and a quarter turn into the chuck. |
| [Music studio](http://127.0.0.1:3019/?id=music_studio) | See the wheeled humanoid play four notes. Open the 61-key piano to press keys independently. |
| [Espresso bar](http://127.0.0.1:3019/?id=espresso_bar) | Watch the Panda move a handled mug onto a coaster. |
| [Tomato greenhouse](http://127.0.0.1:3019/?id=tomato_greenhouse) | Check the harvester’s gripper alignment at the fruit and the receiving crate. |
| [Parts stockroom](http://127.0.0.1:3019/?id=parts_stockroom) | Pick, lift and retract the stock cartridge. Focus the picker or open its model to move individual axes. |
| [Terrain lab](http://127.0.0.1:3019/?id=terrain_lab) | Alternate tripod stances or put the hexapod’s front foot on a 64 mm step. |
| [Pump room](http://127.0.0.1:3019/?id=pump_room) | Aim the tracked crawler’s camera at the manifold gauge. |
| [ROV launch bay](http://127.0.0.1:3019/?id=rov_launch_bay) | Extend the sampler and close it around the 32 mm test weight grip. |
| [Rooftop inspection](http://127.0.0.1:3019/?id=rooftop_inspection) | Compare the drone’s landing, survey and inspection poses. |

Use `ra.robots.ROBOT_IDS` to list robots without accessories. Use `ra.robots.RIGS` for the 22 articulated robots and nine standalone hands. Each tree includes link masses, axis limits, poses and named interaction points. The remaining 13 wheeled robots support planar motion through `wheel_angles` and `drive`.

```python
from pathlib import Path
import roboassets as ra

picker = ra.robots.load_robot("shelf_picker_robot")
q = picker.poses["pick"]
print(picker.interaction_points(q)["left_contact"])
Path("picker.urdf").write_bytes(picker.urdf())

courier = ra.Place("unit", ra.load("parcel_delivery_robot"))
angles = ra.robots.wheel_angles(courier.asset, distance=0.6, yaw=0.2)
moved = ra.robots.drive(courier, *angles)
print(moved.center, moved.yaw)
```

The native room model and GLB preserve the starting assembly. Use the URDF for a joint tree with primitive geometry, or apply the companion rig file to the detailed meshes. Joint values use metres and radians relative to the neutral pose. The [Mobile Duo source](src/roboassets/data/mobile_dual_arm.NOTICE.txt) has its own joint origins. Use `source_positions` for its coordinates. The delta picker’s URDF opens the closed linkage. Use the supplied poses or `ra.robots.delta_positions(xyz)` to coordinate all 17 joints.

Mass, friction and joint limits are estimates unless a reference is credited. The examples describe kinematics. They omit whole-body controllers, track dynamics, flight dynamics and underwater forces. [Rebuild the robot pack](examples/export_robots.py) with `python examples/export_robots.py robots.zip`.

### Fit a hand to an arm

[![Two dexterous hands, precision tweezers, feed rolls, bore pins, parallel and radial jaws, suction cups and adaptive fins](docs/catalog/robot_hands.jpg)](http://127.0.0.1:3019/?category=hands)

In [Robot hands](http://127.0.0.1:3019/?category=hands), open a model, choose **Mount on arm** and select a **Wrist tool**. Choose an example pose and **Inspect grasp** to zoom in on the contact. Saving, sharing or exporting preserves the arm and tool combination. The [robot archive](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/robots-0.21.0.zip) lists all 18 combinations in `index.json` under `mounts`. Two are the standard assemblies. Find those in `models` and the other 16 in `configurations`.

| Hand | Example | Control |
| --- | --- | --- |
| [Left](http://127.0.0.1:3019/?id=dexterous_left_hand) and [right](http://127.0.0.1:3019/?id=dexterous_right_hand) dexterous hands | Pinch a 24 mm ball or curl each finger independently | 20 joints per hand |
| [Precision tweezers](http://127.0.0.1:3019/?id=precision_tweezers) | Pick up a wire, chip or bead | `tweezer_positions` for 0.5–32 mm gaps |
| [Roller feed](http://127.0.0.1:3019/?id=roller_feed_gripper) | Turn a can or feed a flat strip | `roller_positions` for 2–96 mm gaps |
| [Expanding pins](http://127.0.0.1:3019/?id=internal_bore_gripper) | Reach inside a pulley, bushing, race or ferrule | `bore_positions` for 32–80 mm bores |
| [Parallel jaws](http://127.0.0.1:3019/?id=servo_parallel_gripper) | Grip a block off center | `gripper_positions` for 4–112 mm gaps |
| [Three fingers](http://127.0.0.1:3019/?id=three_finger_gripper) | Center a drum, bottle or ball | `gripper_positions` for 38–120 mm diameters |
| [Vacuum array](http://127.0.0.1:3019/?id=vacuum_array_gripper) | Spread the cup rails to reach a wide plate | Two rails and four independent plungers |
| [Adaptive fins](http://127.0.0.1:3019/?id=adaptive_fin_gripper) | Wrap the fingers around fruit | `fin_positions` for 60–120 mm diameters |

Opening helpers in `ra.robots` take metres. Angles use radians. Each standalone hand’s `mount` site sits at the center of the wrist face. With a rigid wrist transform `wrist`, place the hand using `wrist @ numpy.linalg.inv(hand.site_frames()["mount"])`. The fingers extend along local +Z.

Use `ra.robots.HANDS` to list standalone hands and `ra.robots.MOUNTS` to see which arms accept each one. Pick a tool by ID to get a single joint tree with the tool mass, wrist, fingers and contact sites. The standard tool keeps its room poses. Alternate tools have reach and presentation poses plus the tool’s own presets.

```python
from pathlib import Path
import roboassets as ra

rig = ra.robots.load_robot("cylindrical_robot", hand="precision_tweezers")
q = rig.poses["wire"]
print(rig.interaction_points(q)["left_contact"])
print(ra.robots.grasp_samples(rig)["wire"])
Path(f"{rig.asset.name}.urdf").write_bytes(rig.urdf())
```

Use `ra.load(rig.asset.name)` for the assembled rest model. Grasp samples show where a part meets the fingers in each preset. The part stays separate. Holding, lifting and suction require a controller or contact model. The adaptive fin joints approximate bending with rigid segments.

## Furnish a room and choose a robot

All 212 environments open furnished and robot-free in Studio. The four external cameras and fixture controls work immediately. Use **Add robot** to select a compatible robot. **Remove robot** returns to the same layout, stock and finishes. Links and saved recipes include the robot only when selected.

The 150 kitchens and 18 residential plans accept `mobile_panda`, `tray_service_robot` or `vacuum_robot`. Compare a [furnished kitchen](http://localhost:3019/kitchens/?seed=276493) with the [same layout and Mobile Panda](http://localhost:3019/kitchens/?seed=276493&robot=mobile_panda) to inspect the head and wrist views and the approach to the mug. Each of the 44 fixed layouts offers its own robots. The offline viewer, full demonstration archive and recorded trials retain their original setups.

~~~python
import roboassets as ra

bedroom = ra.residential(2)
kitchen = ra.kitchen(276493, robot="mobile_panda")
room = ra.place_environment("home_kitchen")
print(ra.robot_setups("home_kitchen"))  # Robot IDs and the objects they carry
demo = ra.place_environment("home_kitchen", robot="preset")
poses = ra.room_poses("home_kitchen", robot="preset")
~~~

### Recorded examples

Open **Downloads → [Kitchen gripper replays](http://localhost:3019/kitchens/tasks/)** to watch nine recorded MuJoCo simulations or download the models and trajectories. Each example uses an isolated station with a Cartesian gripper. Your room and robot selections apply only to the designer.

### Generate a kitchen

Start from a model such as a [blue mug](http://localhost:3019/?id=pbr_gladelig_blue_mug) or a [dinner fork](http://localhost:3019/?id=dinner_fork). **View in kitchen** opens a room with that model selected. **View in Models** opens the exact object or produce variety from the kitchen. [How selection and fit work](docs/object-types.md#in-a-room).

[Compare kitchen camera geometry before and after enabling the detailed models](docs/kitchen-swaps.md#kitchen-cameras). The native cameras use the same authored surfaces as Studio for 123 kitchen collection models, including produce, cookware and groceries.

[Swap one item in a furnished kitchen](docs/kitchen-swaps.md). Search by shelf, drawer or object in Studio, or call `ra.kitchen_options(**recipe)` for the models and produce that fit each placement. The [saved townhouse](examples/townhouse-stock.json) combines a Roma tomato, a fridge plum, a lentil soup tin and a dinner fork. Across all plans, 365 existing catalog models can be selected individually. [Try 33 photographed products](docs/kitchen-swaps.md#photo-scans-in-a-kitchen) with `ra.sample_scans(recipe)` or **Add scans**. [See the updated cabinet and drawer choices](docs/kitchen-swaps.md#cabinet-and-drawer-choices). A replacement uses its original size and follows its supporting shelf or joint. Grasp spacing and height are available for the 235 models with paired grasp sites. [Try a different mug at the coffee station](docs/kitchen-swaps.md#mugs).

[Compare the three pans](docs/cookware.md). The front left burner accepts a cast iron skillet, frying pan or wok. Swapping one places the bowl over the burner and retains its handle clearance. See the L1 cooking depth, interior diameter, measured model bounds and reference sources in the [cookware review](docs/reviews/cookware.csv).

[Compare 108 whole produce options in 3D](http://localhost:3019/kitchens/produce/?specimen=vine) or [find a Roma tomato on the townhouse cutting board](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=tidy&household=87&placement=19&pick.tomato=roma). Tap a visible ingredient to switch varieties under the 3D view, or choose a placement under **Model variants** and use **Find in kitchen**. Use **Compare sizes in 3D** and **Use in this kitchen** to change just this placement. To vary only fruits and vegetables, select **Shuffle options → Fresh produce only** and then **Shuffle variants**. **Save recipe** keeps the chosen keys. [Compare 34 additional choices at kitchen scale](docs/market-produce.md) or load the [stocked townhouse recipe](examples/townhouse-market.json).

[Try room-wide variants](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=everyday&household=87&placement=19&slot=cortado_mug&maxGrip=85&maxMass=500). **Shuffle variants** changes models within the installed types. **Pin variant** keeps an exact choice. Use `ra.kitchen_variants(recipe, grasp_mm=(0, 85), max_mass_g=500)` to inspect the available choices, then [sample them with a separate seed](docs/object-types.md#check-the-fit-before-sampling).

Use `ra.kitchen(seed, produce=True)` to sample in Python. Filter by ingredient, size, mass or gripper opening with `ra.alternatives("tomato", grasp_mm=(38, 65))`. The [produce guide](docs/fresh.md) explains replay, contact geometry, estimated measurements and limitations. These are variants of whole ingredients. The catalog design count is unchanged.

Try the [four-burner range](http://localhost:3019/kitchens/?seed=276493). Turn a knob or use the sliders, lift the saucepan lid and choose **Reset stove** to return everything to rest. In Python, `ra.cooking_setup(room.places)` adds the [cooking controls and removable lid](docs/kitchen-design.md#stovetop-and-cookware) to a new set of placements. Existing kitchen recipes and default physics layouts keep their original equipment.

[Open 18 residential plans](http://localhost:3019/homes/) across dining rooms, living rooms, bedrooms, bathrooms, laundry rooms and garages. Choose a size and household, vary the finishes and save a recipe for `ra.residential`. In both designers, tap doors and drawers to toggle them or drag a handle to stop partway. See the [room guide and operating limits](docs/residential.md).

**VLA cameras** shows synchronized views side by side in rooms and kitchen trials. Choose **Demo** (960 × 600 by default) or **VLA** (320 × 200) for all cameras. Switch between RGB, depth and instance views. Inspect target visibility while moving doors and the robot, adjust the cameras and export a snapshot with calibration. The [camera guide and audit](docs/vla-cameras.md) include a [six-view example](docs/camera-views.png) and measurements for all 212 environments and nine recorded trials.

[Browse 150 kitchen plans in Environments](http://localhost:3019/?section=environments&q=kitchen+plans). The [Kitchen designer](http://localhost:3019/kitchens/?seed=276493) combines 30 US and Canadian residential templates with five sizes. Gallery plans have 119–281 objects. Use **Show cabinet and fridge contents** to inspect the groceries, dishes and cookware. Search for equipment such as a [stand mixer](http://localhost:3019/?section=environments&q=kitchen+plans+stand+mixer). Shuffle the layout, household inventory, activity, object positions or seven finishes independently. Choose a stock level from sparse to cluttered. Operate the fixtures or add Mobile Panda to inspect its route to the mug. [Download 10,000 reproducible furnished recipes](docs/kitchen-recipes.zip) or [generate GLB and native simulation layouts](docs/kitchen-design.md).

~~~python
import roboassets as ra

room = ra.kitchen(20, finishes={"fronts": "navy", "hardware": "brass"})
ra.save_layout("kitchen.zip", "kitchen", room.places)
~~~

## Place a furnished layout

Choose a room or assembly from `ra.ENVIRONMENTS`. Each placement keeps its own name and pose. Use the same prefix for a complete installation, or place another copy with a different prefix. The download stores locations in metres and yaw in radians, with Z up.

`ra.environment_info(name)` gives the room description, robot IDs and a [measured service route](docs/environments.md). Use `ra.service_route(name)` for the route alone. In Studio, add a robot and open **Floor plan** to trace the approach to the target.

`ra.room_poses(name)` returns named previews for the default layout. Its 4 × 4 matrices act on the left of the original placement transform for instance names, or on the left of the member transform within the object for `instance.member` names. Start from the original pose for each preview. Pass the same `robot` argument to both placement and pose functions. The 110 previews across the full demonstrations leave the physical world and exported layout unchanged.

```python
import roboassets as ra

room = ra.place_environment("guest_suite", prefix="west_",
                            widths_mm={"piano_bench_1100mm": 965})
lamp = next(p for p in room if p.name == "west_bedside_lamp_2")
print(lamp.asset.name, lamp.center)
world = ra.make_world(room, dt=0.002)  # requires RoboPhysics
world.step(steps=120)
```

`widths_mm` takes the local placement names from the original layout, before adding the prefix. The bench keeps its placement name `west_piano_bench_1100mm` and pose. Its new asset ID is `piano_bench_965mm`. To resize only the second wide case in the turning cell, use `ra.place_environment("turning_cell", widths_mm={"field_case_480mm_2": 391})`. Check clearances and support after resizing. Neighbouring objects stay at their original positions.

| Layout IDs | Included families and capabilities |
| --- | --- |
| `guest_suite`, `studio_lounge` | [Bed frames](docs/catalog.md#bed_frames), [separate mattresses, quilts and pillows](docs/catalog.md#bedding), [sliding drawers](docs/catalog.md#bedroom_storage), [sectional seats](docs/catalog.md#sofa_sections) |
| `home_kitchen`, `galley_kitchen`, `corner_kitchen` | [Three kitchen floor plans](docs/home-kitchen.md) with an optional [mobile Panda](docs/catalog.md#mobile_manipulators), round cookware, stocked refrigerators and a mug grasp sequence |
| `breakfast_buffet`, `restaurant_kitchen` | [Kitchen line](docs/catalog.md#kitchen_line), [removable pans and lids](docs/catalog.md#buffet_pans), [buffet accessories](docs/catalog.md#buffet_service), [countertop machines](docs/catalog.md#countertop_machines) |
| `inspection_line`, `machine_shop` | [Transfer decks](docs/catalog.md#transfer_line), [machine tools](docs/catalog.md#machine_tools), [work trays and pallets](docs/catalog.md#line_handling). The pusher, shuttle and tool feeds have independent linear joints |
| `slide_assembly`, `drive_assembly` | [Linear guides](docs/catalog.md#twin_way_slides), [shafts and arbors](docs/catalog.md#drive_shafts), [open square hubs](docs/catalog.md#square_drive_hubs) |
| `fixture_station`, `positioning_bench` | [Perforated plates](docs/catalog.md#fixture_plates), [studs](docs/catalog.md#fixture_studs), [hardware](docs/catalog.md#fixture_hardware) and [sliding stages](docs/catalog.md#positioning_stages) |
| `apartment_entry`, `reading_room`, `studio_apartment` | [Wall sections](docs/catalog.md#wall_sections), [window bays](docs/catalog.md#window_bays), [swing doors](docs/catalog.md#swing_doors) and [sliding doors](docs/catalog.md#sliding_doors) |
| `supermarket_aisle`, `chilled_aisle`, `market_checkout`, `neighborhood_market` | [Shelves and chillers](docs/catalog.md#store_bays), [shopping equipment](docs/catalog.md#shopping_equipment) and [counters](docs/catalog.md#retail_counters) |
| `loading_dock`, `bus_interchange`, `delivery_yard`, `freight_terminal` | [Passenger vehicles](docs/catalog.md#passenger_vehicles), [public transport and vans](docs/catalog.md#public_transport), [depot vehicles](docs/catalog.md#depot_vehicles) and interchangeable trucks |
| `robot_cafe`, `hybrid_meeting_room`, `hotel_robot_lobby`, `vacuum_apartment` | [Service robots](docs/catalog.md#service_robots), [cleaning robots](docs/catalog.md#cleaning_robots) and [matched docks](docs/catalog.md#robot_docks) |
| `parts_stockroom`, `tote_transfer`, `tug_dispatch`, `delivery_warehouse` | [Cartridges, racks and tow equipment](docs/catalog.md#stock_handling), [dock equipment](docs/catalog.md#dock_equipment) and [warehouse robots](docs/catalog.md#warehouse_robots) |
| `electronics_lab`, `palletizing_cell` | [Robot arms](docs/catalog.md#robot_arms), [workpieces](docs/catalog.md#automation_parts) and [cell equipment](docs/catalog.md#cell_equipment) |
| `clinic_ward`, `pump_room`, `rooftop_inspection` | [Adjustable care equipment](docs/catalog.md#ward_equipment), [plant equipment](docs/catalog.md#plant_equipment) and [roof fixtures](docs/catalog.md#rooftop_equipment) |
| `rov_launch_bay`, `terrain_lab` | [Cradle, davit and tether](docs/catalog.md#marine_equipment), [gait obstacles and cameras](docs/catalog.md#terrain_equipment) |

The apartment and market use open-sided cutaways for access. Wall sections are 2.7 m high. Doors in the new families swing or slide and the freezer has two independent sliding panels. Dimensions, friction and masses are estimates. Fabrics and cookware are rigid. Belts and cutters are stationary. The moving axes accept joint commands in the native models. The [layout tests](tests/test_environments.py) check placement, support and short-term stability at rest. Rebuild the scene pack with `python examples/export_sets.py environments.zip --environments`.

### Pick and scan groceries

The 167 objects in `neighborhood_market` include individually removable stock. The [dry groceries](docs/catalog.md#dry_groceries), [chilled goods](docs/catalog.md#chilled_groceries) and [beverage packs](docs/catalog.md#beverage_packs) have 34 distinct synthetic Code 128 labels. The scan site is on the back. Printed GLBs are ready to use. For native rendering, install `.[labels]` or pass `label_resolution=0` to omit printing.

```python
market = ra.place_environment("neighborhood_market")
box = next(p for p in market if p.name == "corn_flakes_2")
print(box.interaction_points()["pack"])
print([m.text for m in box.asset.markings if m.style == "barcode"])
```

### Mount a truck body

Choose one of four [chassis](docs/catalog.md#truck_chassis) and one of twelve [bodies](docs/catalog.md#truck_bodies). The deck stops keep the two longitudinal runners aligned. The parts can be lifted apart vertically. Use a combined preset when the body needs to stay attached.

```python
base, cargo = ra.place_truck("cabover_chassis", "flat_deck_module", yaw=0.5)
assembled = ra.load("cabover_flat_deck", fidelity="L1")
print(ra.search(component="flat_deck_module"))
```

All 48 combinations are checked against their assembled presets.

### Drive a car or truck

[Search for drivable vehicles in Studio](http://127.0.0.1:3019/?q=drivable) and choose **Drive** on a model. Hold **W/S** for forward and reverse, **A/D** to steer and **Space** to brake. The on-screen buttons also support simultaneous steering and throttle. Try a [sedan](http://127.0.0.1:3019/?id=family_sedan) and a [tandem tanker](http://127.0.0.1:3019/?id=tandem_water_body) to compare turning radii. The camera follows the vehicle over a metric grid. Exit Drive to restore the parked model.

`ra.ROAD_IDS` covers ten passenger vehicles and pickups, eight buses and vans, four bare chassis and all 48 assembled trucks. Use the assembled model to move a truck and body together. A separate cargo module, a miniature or a forklift has no road controls.

```python
import roboassets as ra

start = ra.Place("truck", ra.load("tandem_water_body"), yaw=0.5)
truck = ra.Vehicle(start)
truck.drive(4.0)                         # metres forward
turn = truck.drive(6.0, steering=0.35)   # radians, positive left
print(turn.center, turn.yaw)
print([(wheel.steering, wheel.roll) for wheel in truck.wheels])

# Optional RoboGraphics preview
view = ra.Visuals([start])
view.set_vehicle(truck)
truck.drive(-6.0, steering=0.35)         # retrace the turn
view.set_vehicle(truck)
```

Each call advances the vehicle and returns a new immutable placement. At zero yaw the nose points along −X. Signed travel follows the center of the rear axle group. The virtual front steering angle is limited to ±32°. The front wheels use different inner and outer angles, and each wheel rolls according to its radius and path. Tandems use a single effective rear axle with fixed parallel wheels.

This is a level-ground kinematic model. It omits tire forces, suspension, collision response and powered lifting. Use `vehicle.place` when creating a new world at the resulting pose. The physics body remains rigid and `Visuals.update(world)` restores its simulated pose. Downloads retain their rest geometry.

### Assemble a fixture

The 12 plates have 14 mm square openings on a 40 mm grid. A 12 mm stud leaves 1 mm clearance on each side. Use L1 for the actual openings. In `fixture_station` the grid plate rests on four posts and accepts individual washers and nuts. Sites named `hole_0`, `hole_1` and so on mark the left inner edge at the upper face. Threads and tightening torque are omitted.

### Fit a linear guide

Each of six rails carries twelve removable tools. Align the local X axes, set the carriage origin 12 mm above the rail origin and slide it along X. At this height the lands bear on the saddle with 1 mm of side clearance. These are contact fits with no captive joint. The [fit checks](tests/test_environments.py) cover centered, upright placements at −160, 0 and 160 mm. The six square arbors use 24 mm drives for the ten hubs with 26 mm openings.

```python
print(ra.search(component="twin_way", interaction="slide"))
rail = ra.Place("rail", ra.load("twin_way_rail", fidelity="L1"))
tool = ra.Place("tool", ra.load("twin_way_idler", fidelity="L1"), (0.08, 0, 0.012))
```

## Browse the product displays

[![A selection of product displays, from bakery goods to workcell hardware](docs/displays.jpg)](docs/catalog.md)

Each display preserves relative size within the family. Shorter items sit in front, with a clear gap between products. Use `ra.DISPLAYS` for these 76 groups and `ra.SETS` for all 87 arrangements.

| Area | Families | Objects |
| --- | --- | ---: |
| Logistics and service | [Order picking](docs/catalog.md#order_picking), [meal service](docs/catalog.md#meal_service), [plant propagation](docs/catalog.md#plant_propagation), [field cases](docs/catalog.md#field_cases), [freight platforms](docs/catalog.md#freight_platforms), [roll stock](docs/catalog.md#roll_stock) | 60 |
| Miniature transport | [Trucks](docs/catalog.md#model_trucks), [road vehicles](docs/catalog.md#model_road), [trailers](docs/catalog.md#model_trailers) | 34 |
| Equipment | [Networking](docs/catalog.md#network_hardware), [bench instruments](docs/catalog.md#bench_instruments), [studio audio](docs/catalog.md#studio_audio), [field meters](docs/catalog.md#field_meters), [patient monitors](docs/catalog.md#patient_monitors), [speakers](docs/catalog.md#sound_systems) | 60 |
| Home and hotel | [Seating](docs/catalog.md#seating), [shelving](docs/catalog.md#open_shelving), [lamps](docs/catalog.md#portable_lighting), [tabletop displays](docs/catalog.md#tabletop_displays), [cleaning heads](docs/catalog.md#cleaning_heads), [weights](docs/catalog.md#free_weights), [luggage](docs/catalog.md#travel_luggage) | 70 |
| Food and retail | [Bakery](docs/catalog.md#bakery_counter), [deli](docs/catalog.md#deli_counter), [cosmetics](docs/catalog.md#cosmetics), [packages](docs/catalog.md#counter_packages), [art tools](docs/catalog.md#artists_tools), [stationery](docs/catalog.md#stationery_shop) | 62 |
| Industrial and site equipment | [Motors](docs/catalog.md#electric_motors), [controller boards](docs/catalog.md#controller_boards), [terminal blocks](docs/catalog.md#terminal_blocks), [masonry](docs/catalog.md#masonry_units), [carts](docs/catalog.md#service_carts), [barriers](docs/catalog.md#site_barriers) | 60 |
| Home and hospitality | Bedding, sectional seating, buffet pans and accessories, countertop machines | 54 |
| Factory and assembly | Line handling, shafts, hubs, six linear guide systems | 110 |
| Mechanical fixtures | Plates, studs, collars, washers and knobs | 34 |
| Supermarket | Grocery packages, baskets and carts | 42 |
| Full-scale transport | Passenger vehicles, buses, vans, depot equipment, chassis, cargo bodies and assembled trucks | 90 |
| Workcell hardware | [12 socket profiles](docs/catalog.md#oblong_mounts), each with 15 attachments | 192 |

```python
import roboassets as ra

print(ra.search(environment="warehouse", interaction="store"))
shelves = ra.place_set("open_shelving")
chair = ra.load("spindle_chair", fidelity="L1")
print(ra.Place("chair", chair).interaction_points()["seat"])
```

The products in these displays are rigid bodies with estimated dimensions and masses. Use L1 for open spaces such as pallet channels, shelf bays and the cells in masonry blocks. Rounded parts use box contact envelopes. The three miniature transport families are roughly 1:32. The full-scale [road vehicles](#drive-a-car-or-truck) support kinematic driving. The miniature wheels and controls remain fixed. Motors and instruments are unpowered, and foods are rigid.

### Match a fitting to a socket

[![A girder socket and its fifteen fittings](docs/catalog/girder_mounts.jpg)](docs/catalog.md#girder_mounts)

Select a cross-section with `ra.search(component="profile_girder")` or all versions of one attachment with `ra.search(component="mount_cable_saddle")`. Each socket has a 39 mm deep opening with 1.5 mm clearance on each side. The profiles are original designs for simulation.

```python
import roboassets as ra

base = ra.Place("base", ra.load("girder_socket", fidelity="L1"))
tool = ra.Place("tool", ra.load("girder_locator", fidelity="L1"), (0, 0, 0.055))
world = ra.make_world([base, tool], dt=0.002)
world.step(steps=180)
print(tool.interaction_points(world)["shoulder"][2])  # 0.048 m
```

Change the base to `oblong_socket` and the shoulder stops at 0.087 m. The [fit tests](tests/test_mounts.py) compare all 2,160 centered, upright combinations geometrically. They also simulate one matching and one blocked locator drop per profile. Other orientations and off-center insertion require separate checks.

## Place a complete set

[![Nine everyday collections arranged with RoboAssets](docs/everyday.jpg)](docs/catalog.md#food_storage)

```python
import roboassets as ra

print(ra.SETS)
places = ra.place_set("entryway", center=(0.1, 0, 0), yaw=0.4)
wallet = next(p for p in places if p.name == "bifold_wallet")
print(wallet.interaction_points()["grip"])
```

Each set returns a tuple of independent L1 placements. The center sets the origin on the support surface and yaw rotates the whole arrangement in radians. Use `prefix="second_"` when placing another copy. Pass the placements to `ra.Visuals` or `ra.make_world` with the corresponding adapter installed.

| Set names | Objects to try |
| --- | --- |
| [`butter_service`, `bento`, `steamer`](docs/catalog.md#food_storage) | Lift off the covers, extract the lunch cup or stack a basket |
| [`entryway`](docs/catalog.md#entryway) | Return a wallet, badge, key fob and earbud case to a divided tray |
| [`home_media`](docs/catalog.md#home_media) | Sort three remotes or remove the tablet from its stand |
| [`oral_care`](docs/catalog.md#oral_care) | Place an electric toothbrush in its dock and a small brush in a tumbler |
| [`writing_supplies`](docs/catalog.md#writing_supplies) | Separate a marker, pencil, pen, eraser and sticky notes |
| [`cordless_tools`](docs/catalog.md#cordless_tools) | Seat the battery in the charger or grasp the drill by its handle |
| [`laundry_day`](docs/catalog.md#laundry_day) | Unpack folded clothes and sort detergent containers |
| [`wooden_railway`](docs/catalog.md#wooden_railway) | Place a load in a wagon and check clearance through a tunnel |
| [`pet_supplies`](docs/catalog.md#pet_supplies) | Arrange bowls on a mat and place the scoop in a bin |

The [layout tests](tests/test_sets.py) check that separate objects start without overlapping and stay in place under gravity. The objects are rigid. Clothing stays folded, train wheels stay fixed to their cars, and electrical products in these sets are unpowered. Grasp points are geometric targets. The tests do not establish robot grasp success.

## Catalog structure

`ra.designs()` returns **20,794** catalog rows, including separately listed IKEA SKUs. Each adjustable series occupies a single row. Each modular row identifies its reusable parts in `components`. Filter by component to hold a grip, storage insert or connector pattern constant across trials.

| Group | Construction | Designs | Preset IDs |
| --- | --- | ---: | ---: |
| Other entries | Stock objects, fixtures, task models, scans and product variants | 7,551 | 7,551 |
| Originals through Operate | 90 families × 10 × 10 choices | 9,000 | 9,000 |
| Product lines | Five catalog sizes per line | 1,160 | 5,800 |
| Hand tools | 160 working ends × 8 grips | 1,280 | 1,280 |
| Storage cases | 24 inserts × 8 supports × 5 access mechanisms | 960 | 960 |
| Keyed adapters | 20 input patterns × 20 output patterns | 400 | 400 |
| Truck assemblies | 4 chassis × 12 bodies | 48 | 48 |
| Linear guides | 6 profiles × (1 rail + 12 carriages) | 78 | 78 |
| Workcell hardware | 12 profiles × (1 socket + 15 attachments) | 192 | 192 |

### Fit removable lids and inserts

[![Butter dish, bento and stacking steamer with their removable pieces](docs/catalog/food_storage.jpg)](docs/catalog.md#food_storage)

Find all nine pieces with `ra.search(family="food_storage")`. Use L1 for the open interiors. Each piece moves independently. The butter hood fits around a raised fence, the bento cup drops beside a divider, and the slatted steamer basket and lid fit the same opening.

```python
import roboassets as ra

box = ra.Place("box", ra.load("divided_bento", fidelity="L1"))
x, y, z = box.interaction_points()["pocket"]
cup = ra.Place("cup", ra.load("bento_cup", fidelity="L1"), (x, y, z + 0.010))
lid = ra.Place("lid", ra.load("bento_lid", fidelity="L1"), (0, 0, 0.074))
world = ra.make_world([box, cup, lid], dt=0.002)
world.step(steps=200)
print(lid.interaction_points(world)["seat"])  # panel underside at 0.062 m
```

Give the lid a quarter turn with `yaw=1.57079632679` before building the world. Its locating rim rests on top of the box, leaving the panel 7 mm higher. The [fit tests](tests/test_food_storage.py) exercise all three sets under gravity. These are rigid objects with estimated masses. Sealing, cooking and butter deformation are outside the model.

## GGG/1 — the native .ggg format

A `.ggg` file can hold one object, many objects in a pack, or the index that tells you where to find them. A pinned `cooling_fan.ggg` takes **55 bytes** because it names an installed reference and checks its expanded definition. The same fan takes 13,643 bytes as expanded JSON. [Read the binary specification](docs/ggg.md#binary-layout).

| What you want to share | What to write | How to read it |
| --- | --- | --- |
| A catalog design with size, finish or other overrides | `ggg.recipe(design=...)` or `ggg.recipe(reference=...)` | `ra.import_asset(path)` with a compatible installed design |
| Custom geometry, including parts, joints and annotations | `ggg.dumps(model, inline=True)` | `ra.import_asset(path)` with a compatible native decoder |
| A collection addressed by stable IDs | `ggg.pack(path, rows)` | `ggg.Catalog(path)` |
| A searchable collection split across packs | `ggg.build_catalog(directory, rows)` | `ggg.Catalog(directory)` opens `index.ggg` and reads packs on demand |

### Save, inspect and reload one object

```python
from pathlib import Path
import roboassets as ra
from roboassets import ggg

path = Path("fan.ggg")
path.write_bytes(ggg.recipe(reference="cooling_fan", scale=1.1, color="#386A91"))
print(ggg.to_text(path.read_bytes()))  # Inspect the recipe as JSON
fan = ra.import_asset(path)
assert fan.fidelity == "L2"

# Embed the resolved model for a reader that lacks the original generator.
embedded = ggg.dumps(fan, inline=True)
assert ggg.loads(embedded) == fan
```

[**RoboVision**](https://github.com/RoboGoGoGo/RoboVision) writes both kinds of standalone file. Its `fit` command saves a `reference` recipe. Its `revolve` command saves an `inline` model built from a silhouette. Both load through the same RoboAssets API without installing RoboVision. Inline geometry still needs the corresponding runtime to simulate powered or deformable behavior. Live simulation state stays in the world.

### Use objects recovered from photos and videos

[**RoboVision**](https://github.com/RoboGoGoGo/RoboVision) can export a whole observation library. Keep the `library.json` file, `catalog/` and `skins/` together. A recording can contain two instances of the same model or different appearances of one collision shape. `ObservationLibrary` retains a row per source track while the GGG catalog stores each definition once.

```bash
# Run on the capture machine with RoboVision installed
robovision graph take -o events
robovision asset take --graph events -o observed
```

On another machine, copy just `observed/`. NumPy and RoboAssets are enough for search, native definitions, control sites, collision geometry and curation.

```python
import roboassets as ra

with ra.ObservationLibrary("observed") as library:
    for item in library:
        print(item.label, item.track, item.asset.fidelity)
    # Use a recording of a drawer opening for this selection.
    drawer = next(library.search(event="open", mechanism="slide"))
    print(drawer.data["events"])
    placement = drawer.place("drawer", center=(0.4, 0.5, 0))
    ra.build_collection("bench", [
        ("observed/drawer", drawer),
        ("devices/fan", ra.reference("cooling_fan")),
    ])

with ra.ObservationLibrary("bench") as bench:
    print(list(bench.catalog.keys()))
    model = bench.catalog["observed/drawer"]
```

`library.search(label="bottle")` filters the observed label. Free text and other filters such as `interaction="press"` use native GGG capabilities. `library.get(recording_id, track_name)` selects one occurrence. `item.record()` returns checksum-checked standalone GGG bytes. `item.visual()` returns the optional GLB bytes. With RoboGraphics installed, `item.skin()` loads a trusted GLB and verifies it fits the model. Pass `skins={placement.name: skin}` to `ra.Visuals([placement], ...)` when a skin exists. Native visuals need no override.

`build_collection` creates a fresh directory from selected observations, native models or GGG bytes. Access the mixed catalog through `bench.catalog` or `ra.ggg.Catalog("bench/catalog")`. Only entries with source observations appear in `bench.search`. Curation preserves selected track metadata and skins, leaving the installed presets and the source recording unchanged. Review estimated dimensions, contacts, texture rights and interaction evidence before reuse or redistribution. An observed movement alone does not establish calibrated forces or hidden structure.

### Find objects by what they can do

A catalog gives objects stable IDs and groups related objects into packs. Search the index for the task, the available controls or an observable state. Only the selected records need their asset packs. This example uses the NumPy-only install.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from roboassets import ggg

with TemporaryDirectory() as temp:
    path = Path(temp) / "workspace"
    ggg.build_catalog(path, [
        ("home/kitchen/hob", ggg.recipe(reference="gas_hob")),
        ("home/kitchen/oven", ggg.recipe(reference="microwave")),
        ("home/study/fan", ggg.recipe(reference="cooling_fan", tags=["desk"])),
        ("home/study/prop", ggg.recipe(design="cooling_fan")),
    ])
    with ggg.Catalog(path) as objects:
        print(objects.children("home"))                  # kitchen 2, study 2
        print(objects.clusters("heat food"))             # one cooking cluster
        key = next(objects.search("cool air", interaction="turn", tag="desk"))
        print(objects.describe(key)["state"]["air.flow"])  # m3/s
        fan = objects[key]                              # resolve a single model
```

`ggg.build_catalog(path)` builds the full installed collection in a new directory. Browse `core/design/<family>/<name>` and `core/reference/<name>`. A functional reference and a rigid preset can share a name and have different capabilities. For example, the prop in the example has no airflow. Search uses [curated vocabulary](src/roboassets/data/semantics.json), named actions, materials, behaviors and state variables. Query words and filters combine with AND. Clustering uses fidelity, motion and task role, effect or family. Changing a pack boundary leaves the IDs unchanged.

To run two environments, load an object once and pass it to two controllers. They share the immutable definition. Each controller allocates a world with its own motor, temperature, charge and other live state.

```python
import roboassets as ra

data = ra.ggg.recipe(reference="cooling_fan", color="#386A91")
model = ra.ggg.loads(data)
left, right = ra.Device(model), ra.Device(model)
left.press("power")
assert left.step(steps=75)["air.flow"] > 0
assert right.step(steps=75)["air.flow"] == 0
```

**One million records.** In a local [scale test](examples/ggg_scale.py), one million unpinned size variations across the original 5,513 presets and 261 references occupied about 13.4 MB including the semantic index. The build produced 206 packs. All 1,557 L2 matches for `heat food` occupied one pack. Consecutive groups of 10,000 placed them in four. A single flat pack took 9.6 MB and had faster random reads. These sizes exclude the installed catalog and runtime. They describe procedural variations, with no duplicated meshes, textures or simulation state.

[GGG/1 format, index and performance details](docs/ggg.md) · [Build a catalog](examples/ggg_scale.py) · [Binary codec](src/roboassets/ggg.py)

### Operate appliances and electronics

[![Live fan flow and target cooling, burner power and pan temperature, microwave timer and screw travel](docs/controls.webp)](examples/controls.py)

The [animation](examples/controls.py) runs four simulations. The fan spins down after power is cut. The hob needs power and an open valve. The microwave energizes its heater only after a time entry and a press of `GO` with the door closed. The screw press advances 10 mm per turn and retracts under spring force. Install [RoboPhysics](https://github.com/RoboGoGoGo/RoboPhysics) at `08ab4ba` or later for these controls.

```python
import roboassets as ra

fan = ra.Device("cooling_fan")
fan.press("power")
fan.turn(3, steps=200)               # dial torque in N·m
s = fan.step(steps=250)
print(s["air.flow"] * 1000, "L/s", s["target.temperature"] - 273.15, "°C")
fan.switch(False)

hob = ra.Device("gas_hob")
assert hob.press("power")["burner.watts"] == 0
assert hob.turn(2)["burner.watts"] > 0
print(hob.step(steps=250)["pan.temperature"])
hob.turn(-3, steps=200)

oven = ra.Device("microwave")
oven.press("1")
assert oven.press("GO")["load.current"] > 0
assert oven.step({"door": 4}, steps=100)["load.current"] == 0

press = ra.Device("bench_screw_press")
press.switch()
print(press.step(steps=120)["ram.q"] * 1000, "mm")
```

[![Sixteen appliances and twelve electronic devices with their controls engaged](docs/powered.jpg)](examples/powered.py)

Find these 28 designs with `ra.search(behavior="powered")`. Each has its own [dimensioned assembly and load parameters](src/roboassets/data/powered.json). Use `press("power")` for a forward push or `switch(False)` to return a maintained switch. `turn` applies a torque for the requested steps and releases it. For direct control, `step` accepts joint efforts in N or N·m and holds them until changed. Use `device.snapshot()` for the updated display and `view.update(device.world)` for joint positions.

```python
import roboassets as ra

machine = ra.Device("espresso_machine")
machine.switch()
state = machine.step(steps=100)
print(machine.screen, state["brew.flow"], state["load.current"])
machine.switch(False)

iron = ra.Device("waffle_iron")
iron.switch()
assert iron.step({"lid": 3}, steps=75)["load.current"] == 0
```

| Models | What the simulation tracks |
| --- | --- |
| Fan, range hood, air purifier | Motor torque, shaft drag, volume flow and cooling of a warm target. The fan and hood have speed dials |
| Gas hob | An electric enable circuit, rotary valve, finite fuel energy, visible flame height and pan temperature |
| Kettle, toaster, waffle iron, induction hob, griddle, sandwich press, soup warmer, solder station | Resistive heating, losses and thermostat cycling. The griddle and soup warmer have power dials |
| Blender, coffee grinder, stand mixer, milk frother, turntable, motorized slider, screw press | Shaft speed or displacement under load. Blender, grinder and waffle iron lids interlock with power |
| Espresso machine | Motor-driven pump, removable tank, cup interlock and 40 mL meter |
| Radio, lantern, beacon, dimmer, tester, bench supply, Morse key | Tuner frequency, lens color, loaded voltage or a spring-return contact. Hold the key with `device.step({"control": 5}, steps=25)` |

The circuits use estimated loads and finite battery supplies. Independent forward rotors wrap after each revolution. The screw uses an ideal transmission with end stops. The blower cools one assigned thermal mass. It does not solve a room air field or remove contaminants. Flame geometry follows burner output. The energy model omits combustion chemistry, smoke and fire spread. Heat goes into an internal thermal mass. Placing a separate food asset nearby will not cook it. Grinding, blending, broadcast reception, sound and illumination of the surrounding scene are outside these models. Use the faucet below for water in flight.

### Pull an espresso shot

`ra.Device("espresso_machine")` is the fast controller. Its `cup_present` input defaults to true. Set it from an external sensor, or use `ra.EspressoScene` for live rim detection and particle contacts. Both use the same native pump. The maintained switch stays latched across interruptions, so switch off before servicing the machine.

```python
import roboassets as ra

machine = ra.Device("espresso_machine")
machine.switch()
machine.step(steps=500)
machine.switch(False)
machine.step({"water_tank": 22}, steps=180)    # slide left with 22 N
machine.step({"water_tank": 0})
machine.refill()                               # top up to 1 L
machine.step({"water_tank": -22}, steps=180)
machine.step({"water_tank": 0})
machine.empty_cup()
```

The particle simulation runs slower than real time. A shelf or counter placement supplies the machine pose. Only the machine and the vessel appear in this scene.

```python
fixture = next(p for p in ra.kitchen(20).places if p.name == "espresso_machine")
scene = ra.EspressoScene(machine=fixture)
scene.step(control=4, steps=25)                # push the switch
shot = scene.step(steps=5500)                 # allow the final drops to land
print(shot["cup_present"], shot["vessels"]["cup"] * 1e6, "mL caught")
print(shot["delivered"] * 1e6, "mL metered", shot["outside"] * 1e6, "mL outside")
```

Use `cup=ra.Place(...)` to supply a different L3 receiver on the tray plane, 40 mm above the machine base. Both jets must clear the live rim of an upright cup. Grasp or move it using the same `grip`, `forces` and `torques` inputs as the sink. The meter includes liquid in flight. `pending` is the volume below one particle. Call `scene.reset()` to start a fresh trial. See the [physical approximations](docs/reviews/appliances.md#espresso-machine).

### Compress food and lift clothing

[![Two solver runs showing custard under a moving plate and a shirt lifted by its shoulders](docs/deformable.webp)](examples/softgoods.py)

Choose one of [12 foods](docs/catalog/soft_food.jpg) or [12 garments](docs/catalog/clothing.jpg). Use `ra.load` for fast rigid placement. For material behavior, pass the L3 reference to `ra.deformable`. It builds the simulation mesh in world coordinates. This example releases compressed custard and suspends a shirt from one point.

```python
import roboassets as ra

food = ra.deformable(ra.Place("dessert", ra.reference("custard_flan")))
food.x[:, 2] *= 0.85
for _ in range(12):
    food.step(food.max_dt / 2, floor=0)

shirt = ra.Place("shirt", ra.reference("striped_tee"), (0, 0, 0.5))
cloth, groups = ra.deformable(shirt, with_surfaces=True)
cloth.pinned[0] = True
cloth.step(0.002, floor=0)
print(len(cloth.x), sum(len(faces) for faces in groups.values()))
```

The [food profiles](src/roboassets/data/food.json) define layers in millimetres, mass in grams and shear modulus in pascals. Tetrahedra follow the profile, including the doughnut hole. Each item uses one elastic material with estimated properties. Colored layers stick together. Seeds and marbling are static visual details. Cutting, fracture, cooking and permanent changes to texture are outside this model.

The [garment patterns](src/roboassets/data/clothing.json) define fabric regions and gaps. Each dot is empty. Adjacent fabric cells share nodes across color boundaries. These are single flat panels with stretch and bending constraints. Pockets, cuffs and zippers are markings. The default sheet has no self-contact or sewn interior. Each increase of five in `resolution` adds a subdivision per fabric cell. For both solvers, `with_surfaces=True` returns triangles grouped by finish. Use the current `body.x` with those indices to [render motion](examples/softgoods.py). A rigid export preserves the rest appearance and a box collider. The native solver uses the installed design data and object ID.

### Fill and pour at the kitchen mixer

[![Kitchen mixer filling a cup, followed by a pour into a loose bowl](docs/sink-transfer.webp)](examples/sink_transfer.py)

In [Studio](http://127.0.0.1:3019/?id=sink), choose **Set out vessels**, **Run water**, then **Stop**. Choose **Pour into bowl** or **Pour into pot** to tip the cup. The [kitchen controls](docs/kitchen-design.md#oven-and-sink-controls) also let you fill the pot directly, mix the taps and drain spills. Studio estimates volumes from the flow and uses a guided pour.

Use `ra.SinkScene()` for the native two-handle kitchen sink. It places a cup under the outlet by default. Pass `sink=next(p for p in ra.kitchen(20).places if p.name == "sink")` for an installed fixture. The scene isolates the sink and the supplied L3 vessels. For cookware, `ra.open_saucepan()` adapts the existing HEMLAGAD pan to an open L3 receiver. Its origin is the centre of the pan bottom. The radial profile approximates the 4 mm shell and the two main grip segments have box contacts. The lid is removed.

```python
import roboassets as ra

sink = ra.SinkScene()
sink.step(hot=0.15, cold=0.15, steps=100)    # N m on each handle
sink.step(steps=170)                         # leave both open
sink.step(hot=-0.15, cold=-0.15, steps=100)
result = sink.step(steps=110)                # let the last drops fall
print(result["vessels"]["cup"] * 1e6, "mL", result["temperatures"]["cup"], "°C")
sink.step(spout=0.6, steps=200)              # swing clear of the cup
sink.step(cold=0.15, steps=150)
sink.step(cold=-0.15, steps=100)
print(sink.step(drain=1, steps=200)["drained"] * 1e6, "mL drained")
```

Run `python examples/sink_transfer.py` with RoboPhysics and its fast extra. Add `--preview docs/sink-transfer.webp` to render a slow-motion replay. With 12 mm grid spacing, the mixed jet delivered 62.45 mL, of which 62.42 mL settled in the cup. A prescribed grip lifted and tipped it, leaving 62.21 mL in a freely moving bowl. Transfer depends on the resolution, timestep and path. The grip supplies the cup trajectory and velocity. No robot arm or hand is simulated.

`volumes()` reports cubic metres. Add `vessels`, `outside` (including water in flight), `basin`, `drained`, `spilled` and `pending` (less than one particle) to recover `delivered`. The fixture circuit is the upstream meter for the same water. Particles carry nominal inlet temperatures of 15 and 55 °C. Vessel temperatures are volume-weighted readings without heat exchange. Misses reaching the floor enter a 16 L reservoir within the basin footprint or count as spills outside it. Overflow counts as spillage. The drain fraction controls an estimated 300 mL/s maximum. Pooled water has no buoyancy or splash-back. The rectangular grid does not model the sink walls or faucet as rigid collision shapes. Keep moving vessels inside the grid and clear of the fixture.

### Single-valve faucet

[![Water emitted by a simulated faucet, with live flow rate and water volumes](docs/faucet.webp)](examples/faucet.py)

Turn the valve using torque in N·m. The faucet meters water from a finite supply. The jet falls under gravity and exchanges impulses with the receiving vessel. When the valve closes, particles already in flight continue falling. [Render the animation](examples/faucet.py) using RoboGraphics and Pillow. Install [RoboPhysics](https://github.com/RoboGoGoGo/RoboPhysics) with CPU particle emission support (commit `7352957` or later). The `fast` extra is recommended.

```python
import roboassets as ra

tap = ra.FaucetScene()
tap.step(4, steps=60)       # open
tap.step(steps=280)         # remove torque
tap.step(-4, steps=80)      # close
balance = tap.step(steps=140)
print(balance["vessels"]["cup"] * 1e6, "mL")
```

The default run collects about 47 mL. `outside` includes water in flight and any water that misses. `pending` is the fraction too small to emit one particle. Their sum plus all vessel volumes equals `delivered` in m³. The upstream basin reading is a meter for this same water. `tap.visuals()` builds an optional reusable camera view. Call `view.update()` before rendering `view.scene`. Use `view.labels["water"]` for the water mask.

Supply a list of L3 vessel placements for other layouts. Keep the outlet and vessels inside the finite grid. `FaucetScene` runs the CPU liquid solver in substeps, with a prescribed nozzle speed, 5 kPa numerical tensile limit and 8% dilation cap for separated droplets. Inspect `tap.dilation_corrections` and `tap.liquid.corrections`. This is an approximate particle model. Only the vessels couple to the water. The tap geometry is separate. For fast metering alone use `ra.Device("faucet")`. For a custom inlet use `LiquidScene(places)` and `emit(points, velocity)` in world coordinates.

### Test grip force and slip

Studio offers a [guided lift](docs/grip.md) on 14,617 native presets. The grip span filter covers 13,617 of them and excludes 1,000 scans with box contact proxies. Run this example with the [base Python package](#install). The force is per jaw in newtons. Opening and lift are in metres.

```python
import roboassets as ra

tool = ra.load("rubber_mallet_280mm")
for force in (10, 1):
    jaws = ra.ParallelGrip(opening=0.085, force=force, pad_friction=0.8)
    trial = jaws.bind(tool)
    frames = trial.cycle(height=0.08)
    held = frames[280]  # Last frame before release at 1.4 s
    print(force, held.state, round(held.height * 1000), "mm")
```

Expect `10 holding 80 mm` and `1 lost 0 mm`. The last frame of the complete cycle shows the object back on the floor. The test assumes reachable contacts and keeps the object level. Check [grasp warnings](docs/reviews/real-products.md) before planning a robot lift.

### Twist a cap off a bottle or jar

[![A cap breaking free, turning and lifting off the neck](docs/screw-cap.jpg)](examples/screw_cap.py)

`ra.ScrewCap` works with all 198 bottle and jar presets in `ra.CLOSURES`. Nozzles, flip tops and trigger assemblies lift off with the collar. Offset sprayers turn about the neck axis. Thread torque and pitch are simulation parameters. Use a preset ID, an annotated water bottle or a compatible customized model. Normal catalog loads keep the cap attached and have no thread simulation cost. The final free-body steps in this example use [RoboPhysics](#install).

```python
import roboassets as ra

closure = ra.ScrewCap("mineral_water", pitch=0.003)
assert closure.step(0.1, steps=20) == 0
closure.step(0.45, steps=1000)  # Stops early when the cap releases
assert closure.released
container, cap = closure.placements(lift=0.03)
world = closure.world(lift=0.03)
world.step(steps=20)
print(cap.interaction_points(world))
```

For a force-limited turn, pass `grip=ra.ParallelGrip(force=30)` to `closure.step`. Torque and axial pull share the available friction at the rim. The [grip example](docs/grip.md#turning-a-cap-in-python) compares two jaw forces on the same cap. Omitting `grip` applies the requested loads directly.

The container is held upright during turning. Positive torque opens it counterclockwise viewed from above. The model couples axial rise to rotation using the pitch in metres per turn. Apply torque in N·m and optional `axial_force` in N. Reverse torque before release to tighten it. Use `reset()` to start over. The seal, dry resistance, damping and cap mass are estimates. Tune `breakaway`, `resistance`, `damping` and `cap_mass` for your experiment.

`placements()` gives the current visual poses. After release, `world()` starts both bodies at rest, with optional extra cap lift in metres. They use solid cylinder contacts. The modeled recesses and ridges are visual. Thread engagement is a separate one-axis model, so exporting individual bodies omits it. The optional grip limits transmitted force. The simulation omits finger geometry, re-threading and fluid transfer.

### Open a case and track its compartments

[![Ten open cases, with divided trays, spool pins, hinged lids and sliding covers](docs/storage-kits.jpg)](docs/catalog.md#kitchen_cases)

Try a rear hinge (`hatch`), twin side hinges (`wings`), twin front and rear hinges (`fold`), split sliding panels (`bypass`) or a moving tray (`pullout`). The floor target follows the moving tray. Its position is selected for clearance from the insert on a 5 mm grid. Check your payload and approach path separately.

```python
import roboassets as ra

case = ra.Place("storage", ra.load("pen_tray_arch_pullout"))
world = ra.make_world([case])
world.step({world.key("storage.drawer", "effort"): 18}, steps=160)
print(case.interaction_points(world)["floor"])
print(ra.search(component="spools", mechanism="hinge"))
```

For a preview without stepping physics, use `view.set_joint("storage", "drawer", 0.15)` on `ra.Visuals([case])`. The next world update restores simulation poses.

### Test whether two parts fit

[![Adapters sharing a bottom key and offering different upper sockets](docs/catalog/anvil_adapters.jpg)](docs/catalog.md#anvil_adapters)

Use `L1` for insertion. The lower pins and upper sockets on `anvil_to_tower` have different patterns. In the aligned drop below, the pins enter 16 mm. Changing the dock to `hook` blocks the same adapter. The [tests](tests/test_kits.py) compare all 400 aligned key pairings geometrically and simulate both of these drops. These are mechanical fixtures, with no electrical behavior.

```python
import roboassets as ra

dock = ra.Place("dock", ra.dock("anvil"))
item = ra.Place("adapter", ra.load("anvil_to_tower", fidelity="L1"), (0, 0, 0.031))
world = ra.make_world([dock, item])
world.step(steps=80)
print(item.interaction_points(world)["plug"])
```

### Swap a grip while keeping the same working end

[![Twenty tools with different working ends and grips](docs/modular-tools.jpg)](docs/catalog.md#cook_heads)

The [160 working ends](src/roboassets/data/heads.json) use [eight grip structures](src/roboassets/data/grips.json). The 1,280 assemblies share these components. A raised handle gives knuckle clearance, a loop accepts a hook and a T grip changes the moment arm. Use `component=` to select a head or grip across families.

```python
import roboassets as ra

for design in ra.designs(component="dough_scraper"):
    tool = ra.create(design.key, fidelity="L1")
    points = ra.Place("tool", tool).interaction_points()
    print(design.components, points["grip"], points["tip"])

print(ra.search(component="reach", interaction="sweep"))
```

Each assembled tool is a single rigid body. L0 uses one enclosing collider. L1 builds contact geometry and inertia from the individual members. The roller, bristles, joints between members and blades stay rigid. Mass estimates use bulk material densities and nominal member volumes. [Author a new head or grip](docs/authoring.md#tool-components).

### Read, touch and operate the reference objects

[![Twenty reference objects including a microwave, a keyboard, open cookware, tools and an entry door](docs/references.jpg)](src/roboassets/data/references.json)

[Browse all 271 annotated reference models](docs/references.md) including 151 objects with detailed contact geometry and 62 functional L2 mechanisms. The gallery above highlights the first 20. Reference configurations reuse the catalog and specialized generators and are counted separately from preset IDs.

[![Switches, workholding, kitchen tools, plugs and handling equipment](docs/task-objects.jpg)](docs/references.md)

```python
import roboassets as ra

print(ra.references(action="press", fidelity="L2", printed=True))
button = ra.Device("doorbell_button", texts={"label": "RING"})
assert button.step({"control": 24}, steps=60)["load.current"] > 0
assert button.step({"control": 0}, steps=120)["load.current"] == 0

fork = ra.Place("tool", ra.reference("dinner_fork"))
print(fork.interaction_points()["tines"])
```

Use `Device.step` for named efforts on any L2 reference. An action site describes where to interact. A blade site helps align a tool, but it cannot cut material by itself. Use the [reference table](docs/references.md) to check which behaviors run in the simulator.

| Try | Physical or interactive features | Scope |
| --- | --- | --- |
| `refrigerator`, `microwave`, `faucet` | Cooling, door sensor, 14 spring keys, timed heating and metered flow | Lumped thermal and hydraulic models |
| `mug`, `frying_pan`, `storage_box` | Hollow interiors, physical handles, mass distribution and a hinged lid | Use L3 for particle transfer in the mug or pan |
| `milk_carton`, `water_bottle` | Printable packaging, barcode, QR code and grasp points | Rigid sealed packages |
| `hammer`, `screwdriver`, `wrench`, `scissors` | Tool contact geometry, named working ends, pivoting upper blade | Scissors are bench-mounted. Material cutting and thread engagement require other models. |
| `keyboard`, `laptop`, `smartphone`, `power_plug` | 49 separately moving keyboard keys, hinged laptop lid, touch coordinates and plug pins | The phone menu is scripted. Laptop keys are visual. The plug has no electrical connection. |
| `door`, `drawer`, `towel`, `sponge` | Release and latch, sliding drawer, sheet and foam solvers | L3 materials use `ra.deformable` separately from the rigid world |

```python
import roboassets as ra

oven = ra.Device("microwave")
oven.press("2")
oven.press("0")
print(oven.press("GO")["load.current"])
print(oven.step({"door": 4}, steps=100)["load.current"])  # 0 A after opening
print(oven.place.interaction_points(oven.world)["handle"])
print(oven.place.asset.affordances())
```

`Device.press` applies and releases a force. An insufficient force leaves the key inactive. The microwave accepts seconds. `+30` adds time, `C` clears the timer, `GO` starts it and `STOP` pauses it. Opening the door cuts power and pauses the timer. Advance through `Device.step` to process each switch edge. `Device.snapshot()` returns a placement with the latest display text. Use `Visuals.update(device.world)` on its new scene to follow moving links. `Device("keyboard").text` records key events and `Device("smartphone").touch(x, y)` accepts normalized coordinates with the origin at the top left.

### Generate legible packaging and text masks

![Two renders of one carton with English and French printed labels](docs/packaging.jpg)

```python
import roboassets as ra

carton = ra.reference("milk_carton", language="fr", texts={
    "label": "LAIT ENTIER\n1 L   /   3,5 %\nLOT 718",
    "ingredients": "Ingrédients\nLait entier\nLot 718",
    "lot": "718", "code": "lait-718",
})
print(carton.markings[0].text)
print(ra.Place("item", carton).interaction_points())
```

Install `pip install '.[labels]'` from a checkout for optional printing support. Font coverage depends on the TrueType font. Set `font=` on `ra.Visuals` for additional scripts. Supply the translated strings along with the language tag.

```python
import roboassets as ra
import robographics as rg

p = ra.Place("item", ra.reference("milk_carton"))
view = ra.Visuals([p], label_resolution=1024, wear=0.15, seed=4)
frame = rg.Renderer(800, 800).render(view.scene, rg.Camera((0.2, -0.45, 0.2), (0, 0, 0.11)))
labels = view.annotations(frame)
mask = frame.instance == labels["item.print.label"]["instance"]
```

Each printed region has its own instance ID. `annotations` returns only visible regions with their full source text, parent link, visible pixel count and exclusive right/bottom bounds. The mask covers the printed panel. It does not indicate whether every character is legible. [Camera frame](docs/carton.png) · [Visible regions](docs/carton.json) · [Rear QR view](docs/qr.png) · [Rebuild the previews](examples/references.py)

Set `label_resolution` from 64 to 4096 pixels on the longest edge, or zero to omit printing. Wear applies seeded surface marks to the printed regions. Use `background=("far_item",)` to simplify meshes and skip text on selected placements without changing collision or inertia. Pick the physics fidelity when building a scene. Use `ra.reference("towel", fidelity="L0")` for a rigid proxy.

`roboassets/5` stores named action sites, print regions and extra collision boxes outside radial shells. Apply annotations after assembling components. Existing unannotated models retain their earlier schemas.

### Exchange models with other simulators

One asset can produce a textured GLB for a viewer, a physics model for a simulator and a native description with all its sites and markings. Use the report to check what a consumer can recover directly.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import roboassets as ra

with TemporaryDirectory() as directory:
    path = Path(directory) / "microwave.xml"
    appliance = ra.reference("microwave")
    report = ra.export(appliance, path)
    print(report.losses)
    assert ra.import_asset(path) == appliance
```

| Suffix | Direct contents | Verification and limitations |
| --- | --- | --- |
| `.ggg` | Binary recipe or compressed inline object | `ra.export(model, "fan.ggg")` and `ra.import_asset("fan.ggg")`. Recipes require compatible installed designs. |
| `.json` | Native geometry, mass, materials, joints, action sites and print data | Exact model round trip. Live simulation state is separate. |
| `.glb` | Static visual meshes in Y-up metres, PBR color, roughness, metalness and printed textures | Loaded through RoboGraphics. Procedural patterns and bevels are simplified. |
| `.xml`, `.mjcf` | MuJoCo bodies, joint limits, passive resistance, motor controls, named sites and convex collision components | Tested in MuJoCo, including coupled jaws and a ball settling inside the open mug. |
| `.urdf` | Links, primitive visuals and collision, inertia, joint axes and limits | Loaded in PyBullet, including a ball settling inside the mug and remaining inside after a lateral push. Use a fixed base for fixtures. Configure contact settings and real actuator limits separately. |
| `.sdf` | SDFormat model, world attachment, joints, friction and inertia | XML and mass checks only. Gazebo integration remains unverified. |
| `.usd`, `.usda`, `.usdc` | OpenUSD stage in Z-up metres with rigid bodies, collision, mass, materials and joint limits | Reopened with OpenUSD. Physics stepping in Isaac Sim remains unverified. |

Exports to GLB, XML, URDF, SDF and USD write a sibling `.robo.json` with a checksum, original model and conversion losses. Keep this file with the export for `ra.import_asset`. Use `strict=True` to reject reported losses before writing. A modified external file requires re-authoring or reconciliation. The checksum detects stale pairings and provides no proof of authorship. Controller code, circuit behavior, particles and deformable mechanics need separate runtime support. XML and USD use primitive visual approximations. URDF, SDF and USD keep detailed box assemblies and approximate hollow vessels with a cylindrical floor and tilted wall segments. The seams can overlap and tapered sections have approximate thickness. Use the native model or MJCF when the exact convex components matter. L0 keeps its simple proxies.

From a checkout, install `pip install '.[exchange,usd]'` for GLB and USD support. Detailed inertia and convex collision export require RoboPhysics. Build only the assets you want with `python examples/export_references.py my_pack --models mug microwave --formats glb xml urdf usda`. The [pack builder](examples/export_references.py) creates a new directory with an index and provenance. Omit both filters for all 271 references and five external formats.

For third-party meshes, `ra.import_mesh("object.glb", name="product", mass=0.45)` returns an imported visual skin with an enclosing box. The optional RoboGraphics mesh loader supports trusted local GLB, glTF, OBJ and STL files. Set `scale` in metres per source unit and choose `up="Z"` or `up="Y"` as needed. Omit mass for stationary geometry. The mesh importer has no way to infer real articulation or material properties.

```python
import roboassets as ra
import robographics as rg

# With an existing local file and the mesh extras installed
item = ra.import_mesh("object.glb", name="product", mass=0.45)
placement = ra.Place("sample", item.asset)
view = ra.Visuals([placement], skins={"sample": item})
world = ra.make_world([placement])
view.update(world, world.step(steps=2))
```

### See insertion and grasping

![A fork pin seats when aligned and stops when rotated. A pair of jaws closes on a dowel.](docs/contact.webp)

The same fork pin drops **52 mm** into its receiver when aligned and stops at the rim when turned 45°. The gripper closes around a **24 mm** dowel under force applied to one jaw. [Render these three simulations](examples/contact_video.py) or [run their contact tests](tests/test_interactions.py).

### Create variations without copying models

Browse one row per definition with `ra.designs()`. The catalog combines **1,160 adjustable product lines** with **1,913 standalone definitions** and modular assemblies. Filter on `template.components` to separate them. Some standalone designs have counterparts in a product line. Each preset ID still works with `ra.load` and `ra.search`. A generated instance lives in memory and never adds a catalog entry.

For example, the five downloadable widths of Sandstone Citadel share one design. Pick the width when building a scene, or sample it per episode with a seed.

```python
import roboassets as ra

design = ra.design_for("sandstone_citadel_203mm")
print(design.widths_mm)  # (134, 157, 180, 203, 226)
castle = ra.create(design.key, width_mm=191, fidelity="L1")
scene = [ra.Place("citadel", castle)]
episodes = ra.sample(design.key, count=8, seed=42, width_mm=(134, 226), fidelity="L1")
```

`ra.designs(width_mm=191)` finds every line that can be built at 191 mm. `ra.search(width_mm=191)` finds only published presets with exactly that width. Use `design.preset_ids` for the complete list of download IDs. You can also pass a preset directly to `ra.create("sandstone_citadel_203mm", width_mm=191)`. Without an override it keeps its original size. Use L1 for contact through the castle gate. L0 uses a simple box.

Customise the same design further or build furniture with independent dimensions.

```python
import roboassets as ra

print(ra.designs("salad bowl"))
bowl = ra.create("mixing_bowls/salad_bowl", width_mm=207, color="#395B8A", fidelity="L1")
print(round(bowl.radial.capacity * 1e6), "mL")
cold = ra.create("refrigerator", width=0.85, depth=0.72, height=1.90, shelves=4,
                 finish="steel", fidelity="L2")
batch = list(ra.sample("lift_lids/toy_chest", count=8, seed=42,
                       width_mm=(400, 490), colors=["#2B6451", "#995331"]))
```

`width_mm` accepts integer widths between the first and last presets. Product lines recalculate proportions and mass. Furniture lines preserve hardware dimensions. Cabinet and refrigerator dimensions use metres. Use `scale=1.1` to enlarge an entire model uniformly, including its colliders, joint locations, slide travel and radial sections. Moving mass scales with volume. Hinge angles and control parameters stay fixed. Recheck holding forces after resizing. A resized mass loses its measurement attribution.

`color` changes the dominant visible finish. Supply `part="base"` to change just one named part. `finish` accepts an `ra.Finish` or palette name and changes appearance independently of friction and density. Use `ra.apply_material` for physical overrides. An instance keeps its source ID, or a width suffix for interpolated products. Save `model.dumps()` to retain customizations.

Run `python -m roboassets designs --family mixing_bowls` or `python -m roboassets show mixing_bowls/salad_bowl --width-mm 207 --color '#395B8A' --fidelity L1`. Family paths distinguish `flow_controls/soap_pump` from `dispensers/soap_pump`. When a standalone entry and a product line share both family and name, the standalone path ends in `@stock`.

[Browse editable model data](src/roboassets/data) · [Read the authoring format](docs/authoring.md)

### Explore 300 new task objects

[![A selection of tools, mechanisms, furniture, vehicles and equipment](docs/interactions.jpg)](docs/catalog.md#alignment)

The task collection adds **204 portable objects, 39 fixed fixtures and 57 articulated models** across 26 settings. Each has its own assembly. The collection includes 30 models with optional functional behavior. Browse [workholding](docs/catalog.md#workholding), [access controls](docs/catalog.md#access), [flow controls](docs/catalog.md#flow_controls), [switches](docs/catalog.md#switches), [optics](docs/catalog.md#optics), [laboratory supplies](docs/catalog.md#lab_supplies), [mobility aids](docs/catalog.md#patient_care) and [street furniture](docs/catalog.md#streetscape).

```python
import roboassets as ra

print(ra.search(environment="assembly", interaction="grip", mechanism="slide"))
print(ra.search(behavior="latched"))
print(ra.search(material="brass", interaction="insert"))
```

The task collection and the new product lines include searchable action and material tags. An action describes the intended use. For example, `strike` identifies a striking tool. Sound, material damage and cutting require separate simulation. `mechanism` filters for slides and hinges. `behavior` selects an optional L2 system. The [catalog](docs/catalog.md) lists these tags alongside each new model.

### Choose the right size

[![Fifteen dimensioned products including tools, cameras, kitchenware and mechanisms](docs/collection.jpg)](docs/catalog.md)

The 1,160 adjustable lines account for 5,800 presets. Each line has five published widths and accepts any integer width in millimetres between the first and last preset. Finishes alone never count as new designs. [See each design with its published widths and default measurements](docs/catalog.md).

The 120 new families include 100 families of loose objects, ten of fixed fixtures and ten of single-joint mechanisms. Their six designs per family differ in profile, part arrangement or working features. The [product data](src/roboassets/data/products.json) and [fixture data](src/roboassets/data/modules.json) describe what varies in each family.

```python
import roboassets as ra

# Use the same width and pin count on both sides of the interface.
key = ra.create("quad_dowel_key", width_mm=93, fidelity="L1")
receiver = ra.create("quad_dowel_receiver", width_mm=93, fidelity="L1")
press = ra.create("date_imprinter", width_mm=157, fidelity="L2")
cup = ra.create("sencha_cup", width_mm=84, fidelity="L3")
```

Choose L1 for the dowel and keyway openings. The dowels have 0.5 mm clearance on each side. The first keyway is wider than the others to reject a reversed plug. At L2 a spring lifts the stamp when you release the applied force. The L3 cup uses its wall profile for containment. A named point such as `press_decimal` locates a surface on a rigid calculator key. It does not simulate the calculator electronics.

On the [assembly vise](http://127.0.0.1:3019/?id=assembly_vise_212mm), `bed` gives the rail height and `fixed_face` and `moving_face` mark opposing jaw pads. Measure the gap along local X. For this unrotated placement the open gap is 85.436 mm.

```python
vise = ra.Place("vise", ra.load("assembly_vise_212mm"))
points = vise.interaction_points()
gap = points["moving_face"][0] - points["fixed_face"][0]
print(f"{gap * 1000:.3f} mm")
```

Pass the simulated world to `vise.interaction_points(world)` to track closure. The [contact tests](tests/test_product_families.py) close every stock vise empty and around a 40 mm workpiece. One slide models jaw travel. The thread pattern is visual and the simulation does not resolve screw torque.

| Task | Example IDs | Browse related families |
| --- | --- | --- |
| Align and insert | `quad_dowel_key_96mm`, `quad_dowel_receiver_96mm` | [Pins](docs/catalog.md#dowel_arrays), [sockets](docs/catalog.md#dowel_sockets), [keyways](docs/catalog.md#keyway_beds), [plugs](docs/catalog.md#keyway_plugs) |
| Clamp, index and press | `assembly_vise_212mm`, `date_imprinter_164mm` | [Vises](docs/catalog.md#bench_vises), [selectors](docs/catalog.md#indexing_dials), [ticket presses](docs/catalog.md#ticket_presses) |
| Pick and sort tools | `rubber_mallet_280mm`, `paint_brush_200mm`, `joinery_clamp_280mm` | [Mallets](docs/catalog.md#mallets), [brushes](docs/catalog.md#brushes), [clamps](docs/catalog.md#bar_clamps), [pliers](docs/catalog.md#pliers) |
| Fill and transfer | `salad_bowl_220mm`, `measuring_beaker_68mm` | [Bowls](docs/catalog.md#mixing_bowls), [beakers](docs/catalog.md#beakers), [ramekins](docs/catalog.md#ramekins), [planters](docs/catalog.md#planters) |
| Arrange a workbench | `compact_camera_110mm`, `portrait_lens_64mm`, `coffee_scale_165mm` | [Cameras](docs/catalog.md#cameras), [lenses](docs/catalog.md#lenses), [scales](docs/catalog.md#scales), [keypads](docs/catalog.md#keypads) |
| Organize stock | `apple_crate_380mm`, `mechanic_box_360mm`, `picnic_basket_280mm` | [Crates](docs/catalog.md#crates), [toolboxes](docs/catalog.md#toolboxes), [baskets](docs/catalog.md#baskets) |
| Operate a mechanism | `start_button_70mm`, `toy_chest_420mm`, `media_console_660mm` | [Press](docs/catalog.md#press_buttons), [lift](docs/catalog.md#lift_lids), [slide](docs/catalog.md#sliding_panels), [pull](docs/catalog.md#pull_trays) |

Free tools, handheld electronics, packed food trays and tabletop vehicles are rigid props. For example, the wheelsets on a model tram stay fixed to its body. Choose an articulated family such as [hinged cases](docs/catalog.md#hinged_cases) for independent motion. GLBs preserve the detailed profiles, rounded corners and printed surfaces. The simulation uses simpler contact shapes. Dimensions, mass, friction and spring forces are design estimates.

### See the physics in action

![Slow-motion simulation of a cup pouring into a bowl with a live volume readout](docs/pour.webp)

A prescribed grip tips the cup over a freely moving bowl. Each blue marker follows one simulated water particle. The readouts count particle volume in each vessel and outside both, including the stream in flight. The animation slows down 0.7 seconds of simulated motion. [Run the simulation](examples/pour.py) or [render the animation](examples/pour_video.py) with RoboGraphics, Pillow and DejaVu Sans.

| Choose per object | Example | Use for |
|---|---|---|
| L0 | `ra.load("cup")` | Fast placement and routine rigid manipulation |
| [L1](#choose-collision-detail-per-object) | `ra.load("cup", fidelity="L1")` | Open containers and integrated inertia |
| [L2](#functional-appliances) | `ra.load("refrigerator", fidelity="L2")` | Electrical loads, heating, cooling and water flow |
| [L3](#pour-liquid-and-deform-objects) | `ra.load("cup", fidelity="L3")` | Dedicated liquid, sheet and foam solvers |

These options depend on the object. Choose the model that captures the interaction your task needs. [Fit mass and friction from measurements](#physical-materials-and-measurement-records) when the catalog estimates are insufficient.

### Find a model

Search by family, motion, name or exact size suffix. In the dimensioned series, `_220mm` means a width of 220 mm along local X, or a 220 mm diameter for a round object. `width_mm` matches only series IDs. A tool laid flat uses its end-to-end length. Other dimensions and free-body masses are estimates derived from the middle size of each product line.

```python
import roboassets as ra

print([entry.name for entry in ra.search(family="produce")])
print(ra.search("salad bowl", width_mm=220))
print(ra.search("desk", motion="articulated"))
bench = ra.Place("bench", ra.load("table"))
oil = bench.on("top", "oil", ra.load("olive_oil"))
print(oil.bounds)
```

```sh
python -m roboassets list --family mixing_bowls --width-mm 220
python -m roboassets list --interaction release --mechanism hinge --behavior latched
python -m roboassets show salad_bowl_220mm --fidelity L1 > bowl.json
python -m roboassets list --motion articulated
python -m roboassets show olive_oil > olive_oil.json
```

`search` matches words in names and families. Use `motion="free"`, `"fixed"` or `"articulated"` to filter results. `load` builds objects on demand and caches the last 128 immutable models. Geometry is created locally. No asset server or downloads are required. [Rebuild the preview sheets](examples/catalog.py) with RoboGraphics and Pillow 10.1 or newer.

[![A frame, shelf, sliding drawer and two hinged doors form one sideboard](docs/assembly.webp)](docs/assembly.jpg)

[Build an object from elements](#build-an-object-from-elements) · [Appliances](#appliances-and-plumbing) · [Workspace](#workspace-furniture-and-equipment) · [Movable objects](#movable-objects)

The exploded view shows the local parts coming together. The assembled sideboard then opens and closes under joint effort. [Run the example](examples/assembly.py).

[![Simulated oven, sink, dishwasher and microwave operated by joint effort](docs/appliances.webp)](docs/appliances.jpg)

[Open the appliance still](docs/appliances.jpg) · [Run the four-fixture demo](examples/appliances.py) · [Browse the models](src/roboassets/appliances.py)

[![Fruit drops into a divided organizer and three jars ride in a drawer](docs/stocked.webp)](docs/stocked.jpg)

[View the stocked rack](docs/stocked.jpg) · [Run the simulation](examples/stocked.py) · [Place objects on supports](#place-objects-on-supports)

The rack, trays and drawers share the same placement API. Fruit falls into individual cells. The jars are free bodies carried by friction as the drawer slides. The animation slows playback and pauses at the open and closed positions.

[![A hinged storage cabinet and a sliding drawer move under joint effort while an orange lands on the counter](docs/storage.webp)](docs/open.jpg)

[Open the still](docs/open.jpg) · [Reproduce the animation](examples/showcase.py) · [Inspect the generators](src/roboassets/catalog.py)

All models above are original procedural geometry. The animation applies torque to the hinge and force to the middle drawer, reverses those efforts and lets gravity settle the fruit. Playback is half speed with holds at the ends. No robot or grasp controller is used.

## Install

Use Python 3.10 or newer. Installation from the public repository needs only NumPy at runtime.

```sh
git clone https://github.com/RoboGoGoGo/RoboAssets.git
cd RoboAssets
python -m pip install .
```

For simulation or visualization install the matching adapters' dependencies separately. The graphics package builds a native extension with Rust and needs a graphics driver.

```sh
python -m pip install 'git+https://github.com/RoboGoGoGo/RoboPhysics.git'
python -m pip install 'robographics[demo] @ git+https://github.com/RoboGoGoGo/RoboGraphics.git'
python examples/stocked.py
python examples/showcase.py
```

## Choose furniture for a task

```python
import roboassets as ra

bench = ra.Place("station", ra.load("repair_bench"))
parts = bench.on("sorter_cell_0", "spool", ra.load("cotton_thread"))
parcel = bench.on("top", "parcel", ra.load("small_parcel"), offset=(0, -0.16))
world = ra.make_world([bench, parts, parcel])
state = world.step({world.key("station.slide", "effort"): 6.0}, steps=170)
print(state[world.key("station.slide", "q")])
```

| Family | Selection | Supports or joints |
| --- | --- | --- |
| [Lidded chests](docs/catalog.md#lift_lids) | Rear hinges with a physical grip | `base`, `open` |
| [Sliding consoles](docs/catalog.md#sliding_panels) | Moving left panel | `base`, `shelf_0`, `slide` |
| [Pull trays](docs/catalog.md#pull_trays) | Sliding carriers | `tray`, `pull` |
| [Push buttons](docs/catalog.md#press_buttons) | Horizontal plungers without automatic return or wiring | `press` |
| [Pedestals](docs/catalog.md#pedestals), [benches](docs/catalog.md#benches), [platforms](docs/catalog.md#platforms) and [tiered stands](docs/catalog.md#tiered_stands) | Stationary supports | `top` |
| [Workbenches](docs/catalog.md#workbenches) | Sorting, repairs, packing, assembly | `top`, `sorter_cell_0`, `slide` |
| [Lockers](docs/catalog.md#lockers) | One to six doors | `base`, `door_0` and up |
| [Cupboards](docs/catalog.md#cupboards) | Left and right hinges | `door`, `shelf_0` and up |
| [Drawer banks](docs/catalog.md#drawer_banks) | Filing, garment and parts storage | `drawer_0`, `drawer_0_bottom` and up |
| [Desks](docs/catalog.md#desks) | Worktops with drawer pedestals | `top`, `pedestal_drawer_0` and up |
| [Sorting](docs/catalog.md#sorting) | Open bins and dividers | `cell_0` and up |
| [Racks](docs/catalog.md#racks) and [cubbies](docs/catalog.md#cubbies) | Shelves and compartment grids | `shelf_0` and up |
| [Tables](docs/catalog.md#tables) and [pallets](docs/catalog.md#pallets) | Stationary load surfaces | `top` |

Use the individual part names on each object to select a support. Cubbies need an offset when the center falls on a divider. Pallets use a continuous collision deck across the visible boards. Test separation between moving fixtures with `Place.swept_bounds` before applying efforts.

## Build an object from elements

RoboAssets provides [reusable elements](src/roboassets/elements.py) and complete objects. A scene generator can choose the objects, place them in a room and attach tasks to their named joints. Room coordinates and goals stay outside the asset files.

```python
import roboassets as ra

frame = ra.elements.cabinet_frame(shelves=1)
front = ra.elements.door(side="right")
cabinet = ra.assemble("cabinet", [
    frame,
    ra.Place("door", front, (0, -0.29, 0.101)),
])
unit = ra.Place("pantry", cabinet, (1, 2, 0), yaw=0.6)
print(unit.handle("door", q=0.5))
print(unit.swept_bounds)
```

`elements.board()`, `cabinet_frame()`, `drawer()` and `door()` each return an ordinary `Asset`. Pass an asset directly to `assemble` to keep its local coordinates and names. Wrap it in `Place` to move it and prefix the part names. A single joint takes the placement name. Multiple joints get the same prefix as the parts. For example, `ra.sideboard()` exposes `left_door`, `right_door`, `drawer` and the support `shelf_top`.

```python
import roboassets as ra

frame, drawer, shelf, left, right = ra.elements.sideboard_parts()
open_unit = ra.assemble("open_unit", [frame, drawer, shelf])
closed_unit = ra.assemble("sideboard", [frame, drawer, shelf, left, right])
assert closed_unit == ra.sideboard()
```

Assembly flattens local geometry, joint axes, pivots and handles once. Local rotations are limited to multiples of 90 degrees to keep box colliders aligned. A completed object accepts any yaw. Keep free bodies as separate placements so they can move independently. `Place.swept_bounds` encloses the full travel of each joint, including intermediate positions. It gives a conservative clearance box for layout checks. It does not detect interference between parts of the same asset.

## Author and inspect an asset

```python
import roboassets as ra
from roboassets.catalog import OAK

bank = ra.storage(width=0.66, drawers=3, finish=OAK)
assert ra.Asset.loads(bank.dumps()) == bank
unit = ra.Place("unit", bank, center=(1, 0, 0), yaw=0)
print(unit.bounds)
print(unit.handle("drawer_1", q=0.20))
```

The frame is right handed with Z up, a support-level origin and fronts toward negative Y. `Place` accepts a translation in metres and a yaw in radians. `handle` gives the world-space interaction point at the requested slide distance or hinge angle. Drawers are numbered from the bottom.

| Generator | Model | Simulated motion |
| --- | --- | --- |
| `storage()` | Cabinet, shelf, framed panel, pull and hinges | One limited hinge |
| `storage(drawers=3)` | Separately named boxes with fronts, bottoms, sides, guides and pulls | One independent slide per drawer |
| `storage(appliance=True, height=2)` | Refrigerator shell with shelves | Hinged door only |
| `table()` | Top, four legs and trim | Fixed support |
| `rack(levels=4)` | Steel posts, clips, foot pads, wooden decks, front beams and rear guards | Fixed shelves |
| `organizer(cells=3)` | Open tray with dividers, label holders and individual cell floors | Fixed compartment walls and floors |
| `item(kind)` | [8,128 movable objects](#movable-objects) | One free rigid body each |

## Movable objects

[![Fifteen objects for pickup and sorting, from bowls to books](docs/goods.jpg)](examples/goods.py)

Use `ra.ITEM_KINDS` to enumerate the catalog. The gallery shows individual close-ups from the original 24 models. [View all 8,128 movable items](docs/catalog.md). The dimensions in the package are in metres.

| Group | Names for `ra.item` |
| --- | --- |
| Food and drink | `fruit`, `can`, `carton`, `bottle`, `cup`, `jar`, `plate` |
| Kitchen | `bowl`, `mill`, `thermos`, `carafe`, `tumbler`, `lunchbox`, `cutting_board` |
| Home | `soap`, `sponge`, `planter`, `vase` |
| Work and delivery | `book`, `remote`, `phone`, `parcel`, `keyboard`, `mouse` |

```python
import roboassets as ra
from roboassets.catalog import RED

desk = ra.Place("desk", ra.table())
book = desk.on("top", "book", ra.item("book", finish=RED), offset=(-0.2, 0))
vase = desk.on("top", "vase", ra.item("vase"), offset=(0.2, 0))
assert ra.Asset.loads(vase.asset.dumps()) == vase.asset
```

Curved objects use a surface of revolution with a cached 48-sided mesh and a 12-sided alternative for distant views. `Part.revolved` takes an ordered list of `(radius, height)` points in metres. Start at the bottom on the axis, follow the outer wall up, then return along the inner surface to the axis. Profiles require at least the `roboassets/2` JSON schema. The reader also accepts `roboassets/1` and the writer keeps it for primitive-only assets.

By default each free item uses one solid collision proxy. For containment use an organizer or an [open L1 vessel](#choose-collision-detail-per-object). [Rebuild the contact sheet](examples/goods.py) with RoboGraphics and Pillow 10.1 or newer.

## Workspace furniture and equipment

[![A sliding keyboard tray, laptop, desk lamp, monitor and storage chest move under joint effort](docs/workspace.webp)](docs/workspace.jpg)

[View the open workspace](docs/workspace.jpg) · [Reproduce the animation](examples/workspace.py) · [Inspect the individual assets](src/roboassets/workspace.py)

Each model is available separately. The demo combines them for one view. The keyboard and mouse ride on the tray through contact and friction. The chair and equipment bases are fixed. The screens and lamp are passive geometry.

| Generator | Joint | Support |
| --- | --- | --- |
| `desk(width=1.6, depth=0.76, height=0.75)` | `slide` moves the keyboard tray | `top` and `tray` |
| `chair()` | Fixed seat and back | `seat` |
| `laptop()` | `lid` tilts the display | — |
| `monitor()` | `swivel` turns the display | — |
| `lamp()` | `arm` swings the shade | — |
| `chest()` | `lid` opens the case | `bottom` |

```python
import roboassets as ra

desk = ra.Place("station", ra.desk())
keys = desk.on("tray", "keys", ra.item("keyboard"))
computer = desk.on("top", "computer", ra.laptop())
world = ra.make_world([desk, keys, computer])
world.step({world.key("station.slide", "effort"): 4.7}, steps=180)
```

## Appliances and plumbing

| Generator | Joint | Supports for `Place.on` |
| --- | --- | --- |
| `oven()` | `door` folds down 90 degrees | `tray_0`, `tray_1`, `cooktop` |
| `dishwasher()` | Drop door, `lower_rack`, `upper_rack`, `spray_arm` and 5 spring keys | `basket_0`, `basket_1`, `top` |
| `microwave()` | Left hinge, `turntable` and 14 spring keys | `floor`, `top` |
| `sink()` | `spout` swivels over the basin | `basin` |

```python
import roboassets as ra

washer = ra.Place("washer", ra.dishwasher())
micro = washer.on("top", "micro", ra.microwave())
cup = micro.on("floor", "cup", ra.item("cup"), offset=(-0.05, 0))
world = ra.make_world([washer, micro, cup])
state = world.step({world.key("micro.door", "effort"): 1.5}, steps=200)
print(state[world.key("micro.door", "q")])
```

Run `python examples/appliances.py` to reproduce the [door and rack animation](docs/appliances.webp). In Studio, click a pull or use Motion preview to open the door. Select a rack to extend it. Closing the dishwasher retracts the baskets first. Use Operate to press keys and Reset device to return to rest.

```python
unit = ra.Device("dishwasher", dt=0.005)
unit.step({"door": 24}, steps=200)
unit.step({"lower_rack": 14, "upper_rack": 14}, steps=120)
unit.wash.load("plate")
unit.wash.load("cup")
unit.step({"lower_rack": -14, "upper_rack": -14}, steps=120)
unit.step({"door": -24}, steps=200)
unit.step({"door": 0, "lower_rack": 0, "upper_rack": 0})
unit.press("Quick")
unit.press("Start")
print(unit.screen, len(unit.wash.jets()))  # Wash 8
unit.step(steps=6000)
print(unit.screen, unit.wash.dishes["plate"].clean)  # Clean True
```

In the [Studio dishwasher](http://127.0.0.1:3019/?id=dishwasher), extend each rack and load it. Choose **Close door**, **Quick** and **Run wash**. The cutaway shows the spray with the door physically closed. Opening the door pauses the timer. Extend the baskets after drying to unload. In [kitchen 20](http://127.0.0.1:3019/kitchens/?seed=20), choose **Inspect dishwasher** to use the same controls with the installed dishes.

[Appliance references and limitations](docs/reviews/appliances.md) describes the real products, joint travel, rack support proxies and accelerated cycle model. The [functional appliances](#functional-appliances) section covers electrical loads, heating and flow.

## Place objects on supports

Use `Place.on` to compute the starting pose from a named surface. This example runs with NumPy alone.

```python
import roboassets as ra

rack = ra.Place("pantry", ra.rack(), center=(1, 2, 0), yaw=0.4)
tray = rack.on("shelf_1", "tray", ra.organizer(cells=3), offset=(0.1, 0))
tea = tray.on("cell_0", "tea", ra.item("jar"))
orange = tray.on("cell_2", "orange", ra.item("fruit"), gap=0.08)
places = [rack, tray, tea, orange]
print(tea.center, orange.center)
```

Shelf indices start at the bottom. Cell indices start at the left when facing the front. Other useful surfaces include `"top"` on a table, `"cap"` on storage units, `"shelf_0"` in a cabinet and `"drawer_1_bottom"` inside a drawer bank. These are part names. Inspect `[p.name for p in rack.asset.parts]` for custom layouts.

Offsets are measured from the center of the support in its local X and Y directions. Yaw is relative to the parent. A positive `gap` releases a free body above the surface. Add each placement to the world separately. A jar on a drawer can slide or tip because it has no attachment.

The helper checks the child's bounding box against the flat support footprint and the parent's other parts, including the vertical drop path. It assumes closed joints. The check is conservative for rotated and rounded objects. Check other placements, ancestor shelves and joint travel separately. Fixed assets require a stationary support and zero gap.

## Apply force and render aligned observations

```python
import roboassets as ra
import robographics as rg

places = [
    ra.Place("unit", ra.storage(drawers=3)),
    ra.Place("fruit", ra.item("fruit"), (0, 0, 1.06)),
]
world = ra.make_world(places, dt=0.005)
visuals = ra.Visuals(places)
action = world.key("unit.drawer_1", "effort")
state = world.step({action: 9.0}, steps=90)
visuals.update(world, state)
print(state[world.key("unit.drawer_1", "q")])

camera = rg.Camera((1, -2, 1.3), (0, 0, 0.5), fovy=37)
frame = rg.Renderer(640, 400).render(visuals.scene, camera)
drawer_pixels = frame.instance == visuals.labels["unit.drawer_1"]
```

A placement name prefixes joint and body aliases. Controls persist until changed. `world.reset()` restores the initial state and `visuals.update(world)` brings the scene back into sync. The adapters load independently. Asset authoring and serialization require neither engine.

## Data and limits

### Functional appliances

Use `L2` to attach simulation components to a placement. The behavior travels with the JSON model. Each placement owns independent state. Use RoboPhysics commit `c10d4e3` or later.

```python
import roboassets as ra

unit = ra.Place("cold", ra.load("refrigerator", fidelity="L2"))
world = ra.make_world([unit])
temperature = world.key("cold.inside", "temperature")
print(world.observe()[temperature])  # kelvin
state = world.step(steps=100)
print(state[temperature], state[world.key("cold.cooler", "watts")])
```

| Model | Controls and observations relative to the placement | Behavior |
|---|---|---|
| `refrigerator` | `door.effort`, `inside.temperature`, `cooler.watts` | Thermostat switches cooling on at 279.15 K and off at 276.15 K. Opening the door increases heat exchange. |
| `oven` | `switch.closed`, `inside.temperature` | Electric heater with 463.15–473.15 K thermostat |
| `microwave` | `switch.closed`, `door.effort`, `load.current` | Series interlock cuts heating when the door opens |
| `dishwasher` | `switch.closed`, `door.effort`, `load.current` | Door cutoff and thermal load. Use `Device` for wash programs. |
| `lamp` | `switch.closed`, `load.current` | Switched resistive load, without automatic scene illumination |
| `sink` | `tap.opening`, `drain.opening`, `basin.volume`, `basin.spilled` | Finite supply and drain, valve openings from 0 to 1, volumes in m³ |
| `parallel_gripper`, `pcb_holder` and three other paired fixtures | Drive either joint with `effort` | An ideal transmission matches the fraction of travel on both joints |
| `key_safe`, `safety_gate` and five other latched fixtures | `release.effort`, `door.effort`, `latch.engaged` | Press the spring-loaded release to unlock the closed joint. It catches again on closing after release. |
| `footswitch`, `nurse_call` and ten other signal controls | `control.effort`, `sensor.active`, `load.current` | Spring return and a 12 V test circuit. The trigger switches on at 65% of travel and off at 25%. |
| `lever_faucet`, `soap_pump` and four more flow controls | `valve.effort`, `flow.flow`, `basin.volume` | Joint travel sets the valve opening. Pump and fountain controls have return springs. All six use the same water model. |

```python
import roboassets as ra

gate = ra.Place("gate", ra.load("safety_gate", fidelity="L2"))
world = ra.make_world([gate], dt=0.002)
push = world.key("gate.door", "effort")
release = world.key("gate.release", "effort")
angle = world.key("gate.door", "q")
assert world.step({push: 4}, steps=160)[angle] == 0
assert world.step({push: 4, release: 20}, steps=160)[angle] > 0.05
```

Use `world.key("cold.door", "effort")` to get an action key. The three appliance doors include a spring and damper. These are lumped models with an equivalent finite DC supply, one temperature per compartment and fixed coefficients. They do not resolve airflow or spatial heating. Keep functional placements separate from flattened assemblies.

Use `ra.make_world(places, fixture_contacts=True)` to solve contact between moving hinges and slides. This option adds work only when requested and requires scalar RoboPhysics. The refrigerator supports `WorldBatch` on CPU or CUDA. The oven and microwave use two switches in series and require the scalar solver.

Run `python examples/benchmark_fidelity.py` to compare a resting ball on a proxy with one inside a hollow cup and to measure independent refrigerators. Append `--cuda --size 8192` with the RoboPhysics CUDA dependencies for synchronized throughput and a CPU state comparison. Batch throughput counts every environment separately.

### Choose collision detail per object

`L0` is the default. Use `L1` for detailed contact. The cup, bowl, tumbler and all 200 sizes in `mixing_bowls`, `ramekins`, `beakers` and `planters` have an open rim, a solid base and tapered or straight walls. Castors and spools keep an open axle bore as the outer diameter changes. Many other cylinders have a closed contact envelope.

For box assemblies, `L1` builds a solid from the union of visible part envelopes. The solver integrates each occupied region once, preserving slots and cavities between parts. Cylindrical details such as wheels and handles use conservative boxes in these assemblies. Bevels remain visual. Check `model.supports_detail` before requesting L1. Build detailed solids selectively because each additional contact shape adds work.

**Try an insertion task.** Load the portable part at L1 and the fixed receiver at L0. Center both at the same X and Y. In the example below, only the pin is free. Change its yaw to `0.785398` to see the blocked orientation.

```python
import roboassets as ra

plate = ra.Place("plate", ra.load("fork_receiver"))
pin = ra.Place("pin", ra.load("fork_pin", fidelity="L1"), (0, 0, 0.103), yaw=0)
world = ra.make_world([plate, pin], dt=0.002)
print(world.step(steps=150)[world.key("pin.body", "position")])
```

| Part | Receiver | Insertion depth |
| --- | --- | --- |
| `square_dowel` | `mortise_block` | 67 mm |
| `stepped_punch` | `punch_die` | 35 mm |
| `tee_key` | `tee_socket` | 56 mm |
| `cross_key` | `cruciform_die` | 40 mm |
| `offset_key` | `offset_socket` | 51 mm |
| `fork_pin` | `fork_receiver` | 52 mm |
| `bridge_key` | `bridge_jig` | 30 mm |
| `sample_cuvette` | `cuvette_stand` | 25 mm |

```python
import roboassets as ra

cup = ra.load("cup", fidelity="L1")
print(round(cup.radial.capacity * 1e6), "mL")  # 442 mL to the rim
world = ra.make_world([
    ra.Place("target", cup),
    ra.Place("ball", ra.load("table_tennis_ball"), (0, 0, 0.17)),
], dt=0.0025)
state = world.step(steps=110)
print(state[world.key("ball.body", "position")])  # center 26 mm above ground
```

`Radial` stores a bottom radius and ordered (height, outer radius, inner radius) sections in metres. A single section with inner radius zero closes a solid. The adapter uses a polygonal base and disjoint convex wall segments. The six café vessels use 32 sides. The detailed mugs have three separate handle contacts, leaving the loop open. Use `ra.search(family="drinkware")` to find the set. RoboPhysics integrates the uniform-density volume, center of mass and principal inertia, scaled to the specified mass. Body observations use this principal frame. `Visuals.update` converts it back to the asset frame.

### Pour liquid and deform objects

Use `L3` for dedicated material solvers. These run separately from `make_world`. Install the RoboPhysics `fast` extra to compile the particle kernels. The [pour example](examples/pour.py) drives a cup over a freely moving bowl using a prescribed grip.

```python
import roboassets as ra

cup = ra.Place("cup", ra.load("cup", fidelity="L3"))
scene = ra.LiquidScene([cup], fill_height=0.07)
scene.step()
held, outside = scene.volumes()
print(held["cup"] * 1e6, "mL in the cup")
```

The first vessel starts filled. All 527 open vessel presets support `L3`. Add empty vessels as receivers. A detailed `L1` soup ladle can also dip into a filled vessel. `fill_height` is a target height above the local base in metres. Discrete sampling leaves clearance around the walls, so read the actual starting volume from `volumes()`. It reports particle reference volume in m³ by vessel and outside all vessels, including water in flight. A 0.7 s run of `python examples/pour.py` transferred about 142 mL of the initial 155 mL to the bowl, with 13 mL outside. This is a simulation example, without experimental validation.

The finite grid uses a 10 mm cell by default. Set `origin`, `cells` and `dx` to cover the full motion. Liquid sees the grid boundaries, while the rigid bodies see the floor and one another. The grid solver exchanges impulses with moving solids. A one-cell contact band, 100 Pa numerical cohesion limit and position corrections below the rim reduce leakage on coarse grids. `scene.corrections` counts corrected particle positions. Check sensitivity to resolution and timestep before using results quantitatively.

```python
import roboassets as ra

cloth = ra.deformable(ra.Place("cloth", ra.load("napkin", fidelity="L3"), (0, 0, 0.2)))
cloth.pinned[0] = True
cloth.step(0.001, floor=0)
foam = ra.deformable(ra.Place("foam", ra.load("sponge", fidelity="L3")))
foam.step(foam.max_dt / 2, floor=0)
```

`deformable` returns a RoboPhysics `Sheet` for towels, dishcloths, washcloths, tea cloths, napkins, pillowcases and bath mats. It represents the folded footprint as a single layer. The sponge uses a tetrahedral Blatz–Ko foam block. Both preserve catalog mass. Use `resolution=` to change subdivisions. Read simulated vertices from `.x`. The ordinary rigid visual adapter does not animate these vertices.

### Physical materials and measurement records

```python
import roboassets as ra

ceramic = ra.Material("ceramic", friction=ra.Reading(0.45), density=ra.Reading(2300))
cup = ra.apply_material(ra.load("cup", fidelity="L1"), ceramic, mass=ra.Reading(0.19))
assert ra.Asset.loads(cup.dumps()) == cup
```

Friction is dimensionless, density is in kg/m³ and mass is in kg. Density is descriptive. Explicit mass drives dynamics. Pass `part=` to select a fixture collider. A `Reading` defaults to `estimated`. For `manufacturer`, `measured` or `calibrated` records, provide a reference and optionally absolute uncertainty in the same units. `fit_slip(angles, support_friction=..., reference=...)` uses repeated onset angles in radians on a known support, accounting for the solver's geometric mean friction. Its uncertainty is the standard error of the fitted coefficients. Use sliding samples only, exclude tipping or rolling and reserve separate trials for validation. No real measurements ship with the presets.

To fit your own free object, record repeated masses and slip angles on a support with a known coefficient. Use a CSV header of `trial,split,mass_kg,slip_deg`. Assign unique trial IDs. Mark at least two rows `fit` and reserve at least one `check` row before fitting. Use the same support and contact orientation throughout. For example, for a support with friction coefficient 0.5 run

```sh
python examples/calibrate.py cup trials.csv fitted.json --fidelity L1 --support-friction 0.5 --reference bench-run-01
```

The [calibration script](examples/calibrate.py) writes a new asset and prints held-out root mean square errors in kg and degrees. The slip check evaluates the geometric-mean friction equation. It does not validate full trajectories or fit dynamic friction. Keep the raw data, support coefficient and report alongside the JSON. Reject fits with errors too large for the intended task.

Use `ra.calibrate(asset, rows, support_friction=..., reference=...)` for the same fit in Python. Pass `mass_rmse_kg` and `slip_rmse_deg` to `ra.verify_calibration` to enforce both tolerances. The report records SHA-256 digests of the fitted model and ordered trial values. Verification repeats the fit and rejects mismatched data or a changed asset, including a resized variant. It checks reproducibility. The experimenter must establish provenance and independence.

For a drawer or hinge, record steady signed speeds and the corresponding applied forces or torques. Compensate for gravity, springs and other loads. Exclude acceleration, end stops and sticking. Use m/s and N for slides, rad/s and N·m for hinges. The solver fits nonnegative damping and dry resistance at two or more distinct speed magnitudes. This example uses synthetic trials.

```python
import roboassets as ra

rows = [
    {"trial": "a", "split": "fit", "velocity": 0.05, "effort": 2},
    {"trial": "b", "split": "fit", "velocity": -0.20, "effort": -5},
    {"trial": "c", "split": "check", "velocity": 0.10, "effort": 3},
]
drawer, report = ra.calibrate_joint(ra.reference("drawer"), "drawer_0", rows, reference="synthetic")
assert ra.verify_calibration(drawer, rows, report, effort_rmse=0.05)
```

Radial shapes, functional behaviors and physical records start at `roboassets/3`. Compound contact and rounded box visuals use `roboassets/4`. The writer preserves earlier versions for models that use only earlier features.

The [versioned JSON representation](src/roboassets/model.py) stores a name, parts and joints. Each part references a fixed link, a moving joint or a free body. A part can be visual, physical or both. Moving collision parts provide mass in kilograms, friction and analytic dimensions. A joint has an axis, travel limit, handle point, damping, resistance and an optional pivot. Hinges take torque in N·m and slides take force in N. Moving assemblies use multiple colliders. By default free objects use one proxy, with enclosing boxes for cylinders and a sphere for the fruit. Handles have physical bars. Decorative trim and labels are visual.

The catalog uses estimated dimensions and physical parameters. Treat the names as simulation presets. Fabrics remain rigid in L0. Balls use spherical contacts. The [golf ball](http://127.0.0.1:3019/?id=golf_ball) has 356 modeled dimples in the GLB and high-detail native render. The default cup has a solid proxy. Cooling requires L2. Check layout clearances against fixed geometry even when moving fixture contacts are enabled. Scene generation, control policies and rendering are separate responsibilities.

## Local validation

```sh
python -m pip install '.[test]'
python -m pytest -q
```

For release geometry checks, install `python-fcl` together with the exchange extra. Run `python -m pytest -q tests/test_product_meshes.py` to check the shipped product GLBs for watertight solids, detached parts and exposed grasp points. These checks measure local clearance at each point. Test the approach path and finger span with your own gripper. [Build instructions](browser/README.md) cover both visual archives and the offline viewer.

Adapter tests run when the respective engine is installed. They cover JSON round trips, invalid handles, travel stops, rotated placements, shared geometry, visual alignment, blocked placements, nested trays, a falling object settling on a support and a free jar moving with a drawer.

## Licensing of original work

Original software is available under [Apache-2.0](LICENSE); original
documentation and media are available under [CC BY 4.0](LICENSE-CONTENT).
See [LICENSING.md](LICENSING.md) for scope, existing licenses and third-party
exceptions.

### Camera mounts for simulated robots

Use `roboassets.cameras.camera_mounts(asset)` to discover virtual RGB-D sensors.
The mobile Panda has a virtual chassis-mounted head camera and a wrist camera aimed between the finger pads. Use the robot's current joint positions when resolving the wrist. Both native cameras use 320 × 200 pixels, matching the Studio **VLA** preset. Run `python examples/export_panda_cameras.py` to regenerate the Studio profile after changing the mounts or arm geometry.

The relay SCARA has a wrist view, the tray service robot has a tray view,
and the shelf picker has front and wrist views. These profiles are simulation
choices, with no claim of measured hardware calibration. Other assets return
an empty tuple. Each CameraMount specifies a named site, local eye and target
in metres, up direction, vertical field of view and image dimensions.
Use `mount.site_frame(asset, robot=rig, positions=q)` for a moving site,
or `mount.site_frame(asset)` at rest. Multiply by the placement root once.
`Visuals.set_robot(placement_name, rig, q)` poses the same robot geometry.

Use `roboassets.sensors.sensor_mounts(asset)` for the combined inventory.
The telepresence robot, survey hexapod and robot dog also have front views.
A recognized laser housing adds a planar LiDAR independently of any RGB-D
view. Its origin is the housing center, with forward along local −Y at rest.
The synthetic 360-beam profile spans 0.05 to 20 m. Optical code readers
do not count as rangefinders. Assets without sensors return no mounts.

The parcel delivery, floor scrubber, street sweeper and tow robots carry
left and right views on their stereo bars. For these profiles `on_part`
selects the named part center as the local parent in place of an action site.
