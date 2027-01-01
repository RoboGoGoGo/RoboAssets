# Cookware that fits the burner

[Open a furnished townhouse with the wok and a Roma tomato](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=tidy&household=87&placement=19&fronts=white_oak&uppers=white_oak&counter=quartz&floor=limestone&tile=mist&hardware=black&appliances=graphite&swap.apple=plum&pick.apple=ruby_plum&pick.tomato=roma&swap.soup_tin=lentil_soup_tin&swap.drawers__drawer_2_bottom__m124_m80=dinner_fork&swap.pbr_frying_pan=pbr_steel_wok). In **Swap an object**, search for `burner`, choose a pan, then use **Find item** to look into it. The rear pot stays in place. Save the recipe to retain the pan alongside the produce and other household choices.

![Three earlier meshes on the left and the revised cast iron skillet, frying pan and wok on the right, with dimensions in millimetres](cookware.webp)

The six views use the same orthographic scale, camera, floor and lights. Blender rendered the GLBs directly from the [earlier package](https://github.com/RoboGoGoGo/RoboAssets/blob/fa371fc135fba14b276a27d3a9aacd5e7961cbce/docs/studio200-0.21.0.zip) and [current package](studio200-0.21.0.zip). Studio and the [native camera comparison](kitchen-cameras.webp) use their own lighting.

## Match an object to a task

Full size includes both handles. Rim height starts at the supporting surface. Depth starts at the interior cooking floor. The flat diameter is a conservative area for placing food. The volume runs to the rim of the 24-sided physics model. It does not include extra clearance for stirring, motion or splashing.

| Model | Full size in mm | Opening in mm | Flat diameter in mm | Depth in mm | Model volume to rim | Mass used |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `pbr_cast_iron_skillet` | 409.4 × 271.3 × 50.8 | 250.8 | 192 | 45.6 | 1,860 ml | 2,427 g |
| `pbr_frying_pan` | 560 × 320 × 78.1 | 312 | 222 | 55 | 3,257 ml | 1,320 g estimated |
| `pbr_steel_wok` | 580 × 320 × 119.7 | 312 | 132 | 105 | 5,920 ml | 1,140 g estimated |

The frying pan and the wok have the same rim diameter. The wok is almost twice as deep and has a smaller flat floor. A kitchen sampler can ask for either property without renaming a placement or rescaling the model.

```python
import json
from pathlib import Path
import roboassets as ra

recipe = json.loads(Path("examples/townhouse-stock.json").read_text())
options = ra.kitchen_options(**recipe)
name, slot = next(
    (name, slot) for name, slot in options.items()
    if slot["support"] == ["oven", "zone_0"]
)
pan = next(
    row for row in slot["choices"]
    if row["cookware"]["depth_mm"] >= 80 and row["grip_width_mm"] <= 32
)
recipe["swaps"] = {**recipe.get("swaps", {}), name: pan["model"]}
kitchen = ra.kitchen(**recipe)
assert pan["model"] == "pbr_steel_wok"
assert ra.pans_on_hob(kitchen.places)["front_left"] == name
assert kitchen.recipe() == recipe
```

Keep the placement ID returned for the selected plan. It names the position across swaps. `installed` identifies the model in that position. The assembly origin moves when the handle length changes. Each model's `cookware.burner_x_m` is the signed displacement along its local X axis from the assembly origin to the bowl centre. Apply the supplied position and yaw once. The simulator and Studio use that same displacement for burner detection.

## Sources and limits

* **Lodge L8SK3**. The [product sheet](https://res.katom.com/products/261/261-L8SK3/261-L8SK3.pdf) lists the skillet’s dimensions and weight of 5.35 lb. [Two product views](https://lodge-cooking.com/product/detail/19240005000010/) show the low casting, paired pouring lips, short helper loop and tapered hanger. The modeled body measures 260 mm at the rim and 271.3 mm across the lips.
* **IKEA 365+ 605.807.08**. The [32 cm frying pan](https://www.ikea.com/ca/en/p/ikea-365-frying-pan-stainless-steel-non-stick-coating-60580708/) is 560 mm long with handles and 60 mm high at the rim. The model uses a bright outer wall, a dark cooking surface, a flat induction foot, two rivets at the helper and three on the long handle.
* **IKEA 365+ 705.807.17**. The [32 cm wok](https://www.ikea.com/ca/en/p/ikea-365-wok-stainless-steel-non-stick-coating-70580717/) is 580 mm long with handles and 110 mm high at the rim. A rounded wall narrows to a small flat foot. The handle points diagonally into deep storage to clear the cabinet walls.

These are original procedural approximations. Wall profiles, grip angles, openings, coatings, steel pan masses and details such as rivet locations are estimates. Highlights depend on lighting. Cast and bent metal sections meet as separate closed meshes, and close views can show their seams. The [source list](reviews/cookware-references.csv) records the nine reference views by URL and hash. No source photographs are packed into the models.

## Contact and camera checks

Use `ra.simulation_asset(name)` or `ra.load(name, fidelity="L1")` to obtain the open vessel, with a radial wall, floor and outer handle contacts on one rigid body. The L0 article remains a coarse solid for placement. Both levels have the same visible geometry. Small spouts, rivets, holes and rounded edges are visual details. A pair of grasp sites describes a possible finger span. Reach, payload, torque and collision clearance need separate checks for each robot. These meshes do not simulate liquid flow or cooking transformations.

[Per-model results](reviews/cookware.csv) include the contact-site distances to the released mesh, number of closed parts and file hashes. [Cookware tests](../tests/test_pans.py) check all 450 front burner choices across 150 plans, the saved placement after a swap, a drop of a whole tomato into each pan and a reset. [Kitchen camera checks](../examples/check_kitchen_surfaces.py) compare native and Studio views at the same pose. Run the physics checks with RoboPhysics installed.

Saved camera trajectories also carry native part definitions. An exact match with the earlier pan parts selects the matching curves for replay. New rooms use the current shapes. Custom definitions with different measurements keep their own geometry. Studio recipes contain placement and product choices, so keep the recorded dependency revision to reproduce an older kitchen exactly.

```sh
python -m pytest tests/test_pans.py tests/test_kitchen_swaps.py tests/test_cooking.py
python examples/check_kitchen_surfaces.py
```

When rebuilding the offline browser from the prepared model packs and viewer bundle, install `zopfli` in the release environment and run `python examples/export_browser.py --compact 4 --zopfli`. This compresses the shared mesh and texture data using four workers and preserves the original decoded bytes. Without `--zopfli` the exporter only tries the standard library codecs. The archive may be larger. Regenerate the Studio preview index against the resulting archive so its source digest matches.
