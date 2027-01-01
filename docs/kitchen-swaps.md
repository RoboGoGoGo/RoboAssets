# Swap one kitchen object

To keep the object type, use [variants](object-types.md) or select **Next dish sponge variant** on the [dishwasher counter](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=everyday&household=87&placement=19&swap.sponge=scan_big_o_sponges_assorted_cellulose_12_pack&focus=sponge). Other objects that fit the same space appear separately.

[Open the townhouse with a Roma tomato, a plum, a lentil soup tin and a dinner fork](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=tidy&household=87&placement=19&fronts=white_oak&uppers=white_oak&counter=quartz&floor=limestone&tile=mist&hardware=black&appliances=graphite&swap.apple=plum&pick.apple=ruby_plum&pick.tomato=roma&swap.soup_tin=lentil_soup_tin&swap.drawers__drawer_2_bottom__m124_m80=dinner_fork). Start Studio with `make run` from the repository root.

* To try a different **tomato**, use **Model variants**. Choose the tomato, select a variety and use **Find in kitchen**. This board has room for 11 of the 12 tomatoes. [Compare all 12 at the same scale](http://localhost:3019/kitchens/produce/?specimen=roma).
* To change a **different kind of object**, expand **Swap an object**. Search by location or item, such as `fridge`, `top drawer` or `lentil`. Choose a placement, then the replacement. **Find item** opens the moving carrier or reveals the interior. **Restore item** returns that placement to the household selection.
* To change the **front pan**, search for `burner` under **Swap an object**. A skillet, a frying pan and a wok fit the same burner. The [pan measurements](cookware.md) distinguish full size including the handle from usable cooking depth.
* Use **Save recipe** for a reusable JSON file. The URL also records explicit choices. A placement has a stable ID even when the object changes. In this example the slot called `apple` on the bottom fridge shelf normally contains a Conference pear. It now holds a ruby plum.

**Pin item** keeps a household model in its placement while you shuffle inventory. Selecting any model from **Fits this placement** pins it, even if it matches the household choice. **Restore item** clears just that pin. **Restore household choices** clears model overrides, pins and produce choices.

## Shuffle within each type

[Inspect the coffee counter with an 85 mm grip and a 500 g limit](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=everyday&household=87&placement=19&focus=cortado_mug&maxGrip=85&maxMass=500). In **Model variants**, the dropdown offers eight mugs at this placement. Under **Shuffle options**, enter variant seed `17` and use **Apply seed**. This places the red SKUGGSTUBB mug at the counter and a Roma tomato on the first cutting board.

* Choose **Kitchen object** to inspect a placement. **Fits this space** matches its current object type and physical limits. A new design may need its own origin, setback or handle angle. Other placements keep their positions.
* Tap a visible item with variants in the 3D room. The selector below the view shows the same choices. Use the arrow to cycle, the target to frame the item or the cross to dismiss the selector. **Find in kitchen** opens the same controls. Drag across an object to orbit. A door or drawer still moves when you drag its handle.
* **Shuffle variants** varies unpinned objects. Under **Shuffle options** choose all, fresh produce, other objects or just the selection. Type and location stay fixed. **Shuffle inventory** can change both the kind of object and the model. **Pin variant** keeps a specific choice through both operations where the placement still accepts it.
* Blank limits are unrestricted. Size uses millimetres along the model's local axes. Grip limits require two opposing contacts. Masses are generally estimates. A selected object outside a new limit stays visible until replaced. Unmatched and pinned placements stay unchanged. Check the actual reach, pad clearance and forces for a robot.
* The independent variant seed cycles through qualified choices in a repeatable order. Changing it leaves the room seed alone. A shared link retains the scope, physical limits, seed and pins. **Save recipe** writes the actual placement IDs and choices, so [Python replay](object-types.md#check-the-fit-before-sampling) needs no editor settings.

## Keep a tool's function

Under **Model variants → Shuffle options → Required action**, choose an action to narrow the available variants. Try [a peeler with a potato eyer](http://localhost:3019/kitchens/?seed=6648&density=everyday&slot=pbr_swivel_peeler&interaction=core). All five peelers can peel and four can remove eyes.

Try [a scoop in a utensil drawer](http://localhost:3019/kitchens/?seed=320043&density=everyday&swap.drawers_2__drawer_1_bottom__82_m73=ikea_80620341&slot=drawers_2__drawer_1_bottom__82_m73&interaction=eject). The molded UPPFYLLD is marked **outside limits**. Choose IDEALISK manually or unpin the scoop and shuffle. The filter never discards a pinned object automatically. Shared links remember the filter. A saved recipe contains the resulting models and placements.

```python
import roboassets as ra

drawer = "drawers_2__drawer_1_bottom__82_m73"
room = ra.kitchen_recipe(320043, density="everyday", swaps={drawer: "ikea_80620341"})
assert ra.kitchen_variants(room, interaction="eject") == {drawer: ("ikea_80584512",)}
shot = ra.sample_variants(room, seed=8, slots=drawer, interaction="eject")
assert shot["swaps"][drawer] == "ikea_80584512"
```

For an explicit slot, an unsupported action raises `ValueError`. In a whole-room shuffle, a placement without a match keeps its current object. See the [action and fidelity notes](object-types.md#require-an-action) for the differences between free pickup and mechanism tests.

## How Studio loads a choice

The kitchen library keeps the placements, controls and small meshes together. Large loose models that exactly match a released product load by catalog ID when selected. The current library shares 57 meshes across Models and Kitchens, in addition to the 33 optional scans. This reduced `kitchens.zip` from 74.2 to 32.7 MB. Each visible instance still has its own geometry and materials, so replacing one mug leaves the other intact.

Studio checks the catalog mesh against the kitchen digest during preparation. Browsers with Web Crypto, including localhost, verify the selected mesh again when it loads. A failed swap keeps the displayed objects, URL and saved recipe at the previous selection. Use **Retry** or choose another model.

To inspect the same surfaces offline, use `model_files()` in [the exporter](../examples/export_kitchen_studio.py) with the matching release archives in `docs/`. The standalone Python recipe and its model choices are unchanged. The Studio ZIP is an internal library with catalog references.

## Inspect available objects

From [Models](http://localhost:3019/), **View in kitchen** places the model in an example room. From **Swap an object** or **Model variants**, **View in Models** opens the current selection. **Find item** locates it after opening its drawer, rack or door. The inspection camera tries several lines of sight, fits the complete model and widens the view on narrow screens. This affects the interactive preview only. The camera settings for robot observations stay unchanged.

The chocolate bars now face out from the refrigerator door liner so a person can read the wrapper when the door opens. Rebuilding a recipe from an earlier version turns these packets 180° in place. For the previous orientation, use the earlier asset revision or a scene with saved poses.

```python
import json
from pathlib import Path
import roboassets as ra

recipe = json.loads(Path("examples/townhouse-stock.json").read_text())
options = ra.kitchen_options(**recipe)
board = options["tomato"]
print(board["support"], board["specimen"])
print([s["key"] for s in board["specimens"] if s["mass_g"] <= 100])

shelf = options["apple"]
print(shelf["installed"], shelf["support"])
print([m["model"] for m in shelf["choices"] if m["size_mm"][2] <= 90])
```

`choices` describes models that fit this particular position. An empty list means the placement keeps its catalog model. `specimens` lists the whole produce that fits the installed model, with physical and appearance metadata for each fruit. A choice of model can change the list of specimens. `support` gives the supporting object and surface. `carrier` identifies a movable joint where applicable. The closed layout uses metres for `origin_m` and radians for `yaw_rad`.

The [stock index](../studio/data/kitchen-items.json) covers 380 selectable catalog models and six more retained for replay. The 150 kitchen plans have 16,870 positions with catalog alternatives at the highest stock level. Of these, 4,965 move with a door, drawer or dishwasher rack. The tidy townhouse example has 76 positions with alternatives and 11 produce placements. Seven of those produce placements support both kinds of change. Counts describe the current layouts and include repeated placements across rooms.

A choice includes its own `origin_m` and `yaw_rad` because installed positions can change with handle length or utensil orientation. The 275 models with a pair of opposing grasp sites supply the two site names in `grip_sites`, their coordinates in `grip_points_mm` in model-local axes, their separation `grip_width_mm` and the midpoint height `grip_height_mm`. Other models omit these fields. Fresh specimens carry their own grasp widths and heights. A width check helps screen candidates, but a robot still needs clearance, reach and enough force to hold the load.

```python
# Keep only declared handholds within this gripper's span and payload limits.
candidates = {
    slot: [m for m in spec["choices"]
           if 15 <= m.get("grip_width_mm", 0) <= 70 and m["mass_g"] <= 400]
    for slot, spec in options.items()
}
```

## Pin or sample

```python
# Change the board tomato and retain the five other pins in the saved recipe.
changed = {**recipe, "produce": {**recipe["produce"], "tomato": "vine"}}
room = ra.kitchen(**changed)
assert room.recipe() == changed

# Start with the same room and sample fresh varieties after choosing the stock.
sampled = ra.kitchen_recipe(**{
    **recipe,
    "swaps": {**recipe["swaps"], "apple": "apple"},
    "produce": True,
})
assert ra.kitchen(**sampled).recipe() == sampled
```

For an exact change of food, set both fields together. For example, select `apple` in `swaps` and `green_apple` in `produce` for that slot. A saved plum variety would be incompatible. Python rejects missing, empty, coupled and incompatible slots. Studio drops a stale URL choice when you switch layouts. An interrupted model download leaves the previous room and saved choices in place.

From the repository root, generate another recipe or materialize a saved room.

```sh
python examples/generate_kitchens.py runs/stock --seed 706812 --template townhouse_bar \
  --size standard --stock breakfast --density tidy --household 87 --placement 19 \
  --swap apple=plum --swap soup_tin=lentil_soup_tin --produce
python examples/generate_kitchens.py runs/native --recipe examples/townhouse-stock.json --format zip
python examples/generate_kitchens.py runs/visual --recipe examples/townhouse-stock.json --format glb
```

RoboScenario accepts this saved recipe with `--kitchen`. For example, run `./roboscenario task lift tomato --seed 45000 --specimen fluted --kitchen ../roboassets/examples/townhouse-stock.json` from a sibling RoboScenario checkout. The robot lifts the selected workpiece while the board holds the Roma. A requested stock replacement must survive task setup.

## Mugs

[Inspect the blue GLADELIG mug on the counter](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=tidy&household=87&placement=19&swap.cortado_mug=pbr_gladelig_blue_mug&focus=cortado_mug). **Next mug variant** changes just this cup. The counter and table can take all 15 mugs. Shelves have individual clearance limits. The menu includes 11 modeled cups and four [photographed mugs](#photo-scans-in-a-kitchen). Each mug keeps its full dimensions. Handles point toward the diner's right at the table. The original household choices stay in their previous order.

```python
import roboassets as ra

base = ra.kitchen_recipe(706812, template="townhouse_bar", size="standard")
slot = "cortado_mug"
fits = ra.variants_for("mug", grasp_mm=(0, 85), max_mass_g=400)
options = ra.kitchen_options(**base)[slot]["choices"]
key = next(m["model"] for m in options if m["model"] in fits and m["model"] != slot)
room = ra.kitchen(**base, swaps={slot: key})
cup = next(p for p in room.places if p.name == slot)
assert cup.asset == ra.load_variant("mug", key, fidelity="L1")
```

Eight modeled cups fit the nominal 85 mm jaw opening. The other three need a wider opening. Scans use box contact, so grip filtering omits them. The saved Panda approach expects the original cup and contact points. Replacing the counter mug parks the robot and hides the approach. **Restore Cortado mug** brings it back. The rigid model does not simulate liquid or optical refraction.

## Photo scans in a kitchen

[Inspect two table settings](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=tidy&household=87&placement=19&fronts=white_oak&uppers=white_oak&counter=quartz&floor=limestone&tile=mist&hardware=black&appliances=graphite&swap.apple=kiwi&pick.apple=gold_kiwi&pick.tomato=roma&swap.soup_tin=lentil_soup_tin&swap.drawers__drawer_2_bottom__m124_m80=dinner_fork&swap.pbr_frying_pan=pbr_steel_wok&swap.pbr_steel_wok=pbr_klippfisk_saucepan&swap.pbr_cast_iron_skillet=pbr_vardagen_casserole&swap.drawers__drawer_1_bottom__m86_0=pbr_silicone_spatula&swap.shallot=chestnut_mushroom&pick.shallot=brown_cap&pick.apple_2=ueno&pick.shallot_2=white_tip&swap.tea_cup_4=scan_ace_coffee_mug_kristen_16_oz_cup&swap.tea_cup_5=scan_cole_hardware_mug_classic_blue&swap.plate_3=scan_threshold_salad_plate_square_rim_porcelain&swap.plate_4=scan_room_essentials_salad_plate_turquoise&focus=tea_cup_4). In **Swap an object**, search for `scan` or the product name, choose a placement and use **Find item**. **Add scans** pins up to four different products in one click. The number on the button reflects availability. Restore one item or all household choices to clear pins.

![Same dining nook with the usual dishes above and two scanned mugs and two scanned plates below](kitchen-scans.webp)

The handles face each diner's right. Both images use the same positions, camera and lighting. The lower image uses [these scans](captures.csv) from Scanned Objects by Google Research, © 2020 Google LLC, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The RoboAssets conversions change coordinates and compress textures. The comparison crops the room to the table. The [render script](../examples/render_kitchen_scans.py) uses the first four choices from the [eight-scan recipe](../examples/townhouse-scans.json).

```python
import json
from pathlib import Path
import roboassets as ra

base = json.loads(Path("examples/townhouse-market.json").read_text())
recipe = ra.sample_scans(base, count=8)
assert recipe == json.loads(Path("examples/townhouse-scans.json").read_text())
available = ra.kitchen_options(**recipe)
for name, key in recipe["swaps"].items():
    row = next(q for q in available[name]["choices"] if q["model"] == key)
    if "scan" in row:
        print(name, row["size_mm"], row["scan"]["pack"], row["scan"]["source"])
```

The sampler prefers visible table settings, preserves existing pins and writes ordinary `swaps`. A household shuffle alone never requires scan files. These 33 existing catalog items fit 4,335 positions across the 150 layouts. Each mesh uses its original scale. The placement stores the yaw needed for a label or mug handle.

Studio fetches only selected scans from the local catalog. For Python rendering, use the matching [object-library packs](captures.md) in `ROBOASSETS_PACKS` or the release checkout's `docs` folder. The 33 choices use packs 06, 07, 08, 10, 11 and 13. The metadata supplies the credit, license, source, pack and mesh digest. Retain attribution with exported renders.

Scans are rigid visual stock. Their contact boxes fill openings and include handles. Their masses are estimates. Captured lighting, uneven edges and seams may be visible. Keep a functional workpiece for grasping, filling, opening or stacking tasks. A missing scan pack causes a rendering error.

## Cabinet and drawer choices

[Open the stocked townhouse](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=cluttered&household=87&placement=19&fronts=white_oak&uppers=white_oak&counter=quartz&floor=limestone&tile=mist&hardware=black&appliances=graphite&swap.apple=plum&pick.apple=ruby_plum&pick.tomato=roma&swap.soup_tin=lentil_soup_tin&swap.drawers__drawer_2_bottom__m124_m80=dinner_fork&swap.pbr_frying_pan=pbr_steel_wok&swap.pbr_steel_wok=pbr_klippfisk_saucepan&swap.pbr_cast_iron_skillet=pbr_vardagen_casserole&swap.drawers__drawer_1_bottom__m86_0=pbr_silicone_spatula). Expand **Swap an object**, select an item and choose **Find item**. Try searching for `klippfisk`, `vardagen` or `silicone spatula`.

![Same cabinets and open drawer with the earlier choices above their detailed replacements](kitchen-storage.webp)

Left to right, the bottom row shows a KLIPPFISK saucepan, a VARDAGEN casserole and a silicone spatula. The upper row shows earlier selections at the same three placements. Both rows use the same local camera poses, opened doors, drawer position and lighting. The cabinet views omit the ceiling and distant furniture to admit the inspection light.

Try [a pair of tongs on the island](http://localhost:3019/kitchens/?seed=17237&density=everyday&swap.slotted_spatula=pbr_serving_tongs&focus=slotted_spatula&slot=slotted_spatula&interaction=pinch). Choose **Next variant** to exchange the 279 mm OXO and 180 mm TILLÄMPAD models. Both use stock grip sites on the handles. Only the shorter pair fits the toast-tongs position. Both retain the [pinch and lock actions](locking-tongs.md).

The [three soup ladles](ladles.md) share 335 drawer positions. Any of the three can replace another while keeping the handle towards the drawer front.

Thirteen existing detailed models now fit storage positions. Their handles and lids are part of the fit check. The position named `pbr_steel_wok` can hold a saucepan in a cabinet. The front burner in this kitchen is a separate position named `pbr_frying_pan`. A second swap can put the wok there.

* The [slot tests](../tests/test_stock_clearance.py) check 124,935 selectable placement rows, including stock and offset cases, across 150 plans. They check collisions at rest, swept bounds for straight drawer and rack travel and 41 angles per hinge. These checks use the model collision envelopes. They do not certify arbitrary robot paths or simultaneous motion of adjacent mechanisms.
* A saved model ID restores the earlier choice and transform at its original placement. New samples omit some simpler pots and utensils. Six IDs in the index are only available on earlier pins. Other tools, including the cheese plane, remain available elsewhere.
* An unpinned placement follows the current release's household choices. Keep the original asset revision with the saved recipe for exact reproduction. A recording stores the instantiated objects and camera layout.

## What fit means

The room uses each model at its authored size and pose. A longer utensil may turn around in its drawer. Equipment and its matching tools remain together. The stock index lists local bounding dimensions in millimetres, estimated mass in grams, materials, interaction tags and product examples where available. Product examples guide appearance. A listing alone cannot certify dimensions or performance. See the [fruit measurements and limitations](fresh.md) for specimen choices.

The kitchen preview uses a soft contact shadow under loose objects on solid surfaces. The shadow stays out of camera labels, picking and collision geometry. It does not change the exported geometry or the robot renderer. Placement checks cover storage and individual fixture travel. Grasp width, mass, reach, clearance through the motion and the controller's ability to handle the object require separate task checks.

## Kitchen cameras

![The earlier camera geometry above the matching detailed models for a pepper, cucumber, carrot, soda can and skillet](kitchen-cameras.webp)

The two renders use the same camera, scale, light and placements. The upper view shows the earlier camera shapes. The lower view shows the meshes and material maps from the kitchen GLBs. The openings in the skillet handles, the pepper lobes and the printed sleeve now appear in the native camera. RGB, depth and visible object boundaries follow the detailed geometry. Physical contacts still use the original simulation shapes. A visible hole alone does not establish a new grasp or passage for a tool.

Use [RoboGraphics with mesh and placement support](https://github.com/RoboGoGoGo/RoboGraphics/tree/ba0237c5afe82da71cb5bf94c960acb0a330a03a) and its `assets` extra. The default camera uses the detailed surfaces when available. Pass `kitchen_detail=True` to require the camera dependencies. Explicit background proxies, unrecognized custom shapes and older camera installations keep the simpler geometry. `kitchen_detail=False` restores the previous mesh grouping for historical trajectories.

```python
view = ra.Visuals(ra.kitchen(**recipe).places, kitchen_detail=True)
print(view.kitchen_detail, view.placement_signature)
```

Save the signature at setup and check it before applying recorded poses to a rebuilt scene. A different mesh grouping can change the order of the pose matrices even when the part count and labels match. Retain the package revisions for exact rendering.

Run `python examples/check_kitchen_surfaces.py` to regenerate the comparison and check 130 models from `studio/public/kitchens.zip` in two views at their actual scale. The check compares bounds, visible masks, color and depth. It verifies agreement between the two rendering paths. It cannot validate an individual product against physical measurements or guarantee photorealism.
