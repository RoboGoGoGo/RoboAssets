# Swap one kitchen object

[Open the townhouse with a Roma tomato, a plum, a lentil soup tin and a dinner fork](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=tidy&household=87&placement=19&fronts=white_oak&uppers=white_oak&counter=quartz&floor=limestone&tile=mist&hardware=black&appliances=graphite&swap.apple=plum&pick.apple=ruby_plum&pick.tomato=roma&swap.soup_tin=lentil_soup_tin&swap.drawers__drawer_2_bottom__m124_m80=dinner_fork). Start Studio with `make run` from the repository root.

* To try a different **tomato**, expand **Fresh produce**. Choose the tomato, select a variety and use **Find in kitchen**. This board has room for 11 of the 12 tomatoes. [Compare all 12 at the same scale](http://localhost:3019/kitchens/produce/?specimen=roma).
* To change a **different kind of object**, expand **Swap an object**. Search by location or item, such as `fridge`, `top drawer` or `lentil`. Choose a placement, then the replacement. **Find item** opens the moving carrier or reveals the interior. **Restore item** returns that placement to the household selection.
* Use **Save recipe** for a reusable JSON file. The URL also records explicit choices. A placement has a stable ID even when the object changes. In this example the slot called `apple` on the bottom fridge shelf normally contains a Conference pear. It now holds a ruby plum.

## Inspect available objects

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

The [stock index](../studio/data/kitchen-items.json) covers 311 existing models. The 150 kitchen plans have 15,695 positions with catalog alternatives at the highest stock level. Of these, 4,965 move with a door, drawer or dishwasher rack. The tidy townhouse example has 69 positions with alternatives and six produce placements. Two of those produce placements support both kinds of change. Counts describe the current layouts and include repeated placements across rooms.

## Pin or sample

```python
# Change only the board tomato and retain the other five choices.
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

## What fit means

The room uses each model at its authored size and pose. A longer utensil may turn around in its drawer. Equipment and its matching tools remain together. The stock index lists local bounding dimensions in millimetres, estimated mass in grams, materials, interaction tags and product examples where available. Product examples guide appearance. A listing alone cannot certify dimensions or performance. See the [fruit measurements and limitations](fresh.md) for specimen choices.

The kitchen preview uses a soft contact shadow under loose objects on solid surfaces. The shadow stays out of camera labels, picking and collision geometry. It does not change the exported geometry or the robot renderer. Placement compatibility covers storage at reset. Grasp width, mass, reach, clearance through the motion and the controller's ability to handle the object require separate task checks.

## Kitchen cameras

![The earlier camera geometry above the matching detailed models for a pepper, cucumber, carrot, soda can and skillet](kitchen-cameras.webp)

The two renders use the same camera, scale, light and placements. The upper view shows the earlier camera shapes. The lower view shows the meshes and material maps from the kitchen GLBs. The openings in the skillet handles, the pepper lobes and the printed sleeve now appear in the native camera. RGB, depth and visible object boundaries follow the detailed geometry. Physical contacts still use the original simulation shapes. A visible hole alone does not establish a new grasp or passage for a tool.

Use [RoboGraphics with mesh and placement support](https://github.com/RoboGoGoGo/RoboGraphics/tree/ba0237c5afe82da71cb5bf94c960acb0a330a03a) and its `assets` extra. The default camera uses the detailed surfaces when available. Pass `kitchen_detail=True` to require the camera dependencies. Explicit background proxies, unrecognized custom shapes and older camera installations keep the simpler geometry. `kitchen_detail=False` restores the previous mesh grouping for historical trajectories.

```python
view = ra.Visuals(ra.kitchen(**recipe).places, kitchen_detail=True)
print(view.kitchen_detail, view.placement_signature)
```

Save the signature at setup and check it before applying recorded poses to a rebuilt scene. A different mesh grouping can change the order of the pose matrices even when the part count and labels match. Retain the package revisions for exact rendering.

Run `python examples/check_kitchen_surfaces.py` to regenerate the comparison and check 98 models from `studio/public/kitchens.zip` in two views at their actual scale. The check compares bounds, visible masks, color and depth. It verifies agreement between the two rendering paths. It cannot validate an individual product against physical measurements or guarantee photorealism.
