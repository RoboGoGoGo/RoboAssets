# Choose the object first

A task can ask for a tomato. The exact variety, model ID, size and contacts belong to the resolved example. Two objects can fit the same shelf and have different meanings. A placement named `apple` may currently hold a plum. When varying that placement, choose another plum.

## In Models

Start with a category or collection, then open **Object types** next to the search box. Enter a few letters, choose a thumbnail or press Enter for the first match. Try `lamp table` to find [table lamps](http://localhost:3019/?object=table_lamp). The results respect the current category, scope, source, action, width, longest side, mass and grip span. **Filters → Object type** uses the same selection.

Use the picker to find [dish sponges](http://localhost:3019/?object=dish_sponge), [mugs](http://localhost:3019/?object=mug) or [computer mice](http://localhost:3019/?object=computer_mouse). Open the [Cortado mug](http://localhost:3019/?id=cortado_mug) and choose another thumbnail under the dimensions. Swipe or use the arrows to see more. Each selection opens that model's own ID, controls and downloads. The thumbnails show rounded width, depth and height in millimetres. The size panel shows the selected model at higher precision.

The group link opens the associated IDs. A product line has one thumbnail, with its presets under the width control. The strip marks models under review as **Extended**. **Catalog only** means the model shares a name with an established selection pool and remains outside that pool. Select **Compare sizes** in the strip for a drawing at the same scale. Groups of two to four open together. In larger groups the current model stays selected and the picker lists other models of that type. Add or replace models to compare up to four, or clear the type checkbox to search the wider catalog. [Try mugs](http://localhost:3019/?id=cortado_mug&object=mug&reuse=all&compare=cortado_mug).

The drawing lists grip span when a reviewed pair is available. A dash means no pair is published. Search, the saved-model filter and the type checkbox work together. Shared comparisons retain the selected IDs, type, catalog scope and projection. A shared object type does not establish that the same grasp or placement will work.

Select a [balloon whisk](whisks.md) by size or grip width. Its `wires` metadata describes the loop count, wire diameter, length, shaft direction and crown position. Use `dough_whisk` for the [VARDAGEN spiral whisk](dough-whisk.md). Its `mix` site is on the outer hoop.

Use `tongs` with `interaction="unlock"` for the [OXO and IKEA locking pairs](locking-tongs.md). Add `max_mass_g=50` to select the shorter TILLÄMPAD pair. The width across the handles controls pickup eligibility. The open jaw clearance measures the space available for food. Try all twelve tomatoes with the same tool in **Tongs test**.

Use `tea_infuser` for the [IDEALISK spring infuser](infuser.md). The free model fits two utensil drawers. The L2 model adds two moving baskets, a sliding spring eye and paired handles. The example uses a full-size `drinking_glass` variant to catch the load.

Use `peeler` for five tools that share counter and drawer positions. The [green UPPFYLLD](uppfylld-peeler.md), [OXO Y peeler](y-peeler.md), [OXO swivel peeler](swivel-peeler.md), [VÄRDEFULL](vardefull-peeler.md) and [VARDAGEN](peeler.md) include the pull direction, slot dimensions, spindle position and estimated travel. Each has its own guided draw. Only the four with a scoop or pointed tip have the `core` interaction.

Use `ra.variants_for("pizza_wheel", interaction="roll")` for [three pizza cutters](pizza-wheels.md). Check the blade diameter and grip span before choosing one. **Roll test** shows the wheel turn as it crosses the board.

The [cheese planes](cheese-planes.md) share a drawer slot. Compare their blade openings, handle widths and contact with a pre-cut strip.

Try the [ice cream scoops](scoops.md) to select a one-piece tool or a spring-loaded release by model ID. Use the optional `mechanism` entry in `model_info` to find the L2 lever fixture.

Try the [three soup ladles](ladles.md) to compare grip width, rim normal, capacity and a shared kitchen placement across different brands.

## Ten examples in Studio

![Ten RoboAssets objects and their tool tests rendered in Studio](reviews/object-examples.jpg)

| Model | What to inspect |
| --- | --- |
| [Tomato](http://localhost:3019/?id=tomato) | Switch among twelve whole fruits and compare size, color and grip. |
| [Cortado mug](http://localhost:3019/?id=cortado_mug) | Compare handle clearance across the 15 models in its selection pool. |
| [Soup ladles](http://localhost:3019/?object=soup_ladle) | Compare three bowl shapes and pour from the rim. |
| [Ice cream scoop](http://localhost:3019/?id=ikea_80584512) | Move the spring-loaded release lever. |
| [Cheese plane](http://localhost:3019/?id=cheese_plane) | Inspect the open blade gap and run the pre-cut strip test. |
| [Tea infuser](http://localhost:3019/?id=ikea_46956800) | Open the two baskets and release dry tea. |
| [Peelers](http://localhost:3019/?object=peeler) | Inspect edge, grip and swivel clearance across tools. |
| [OXO tongs](http://localhost:3019/?id=pbr_serving_tongs) | Unlock the arms and watch a tomato transfer. |
| [KONCIS garlic press](http://localhost:3019/?id=ikea_30578194) | Withdraw the piston and remove the 52-hole basket. |
| [OXO garlic press](http://localhost:3019/?id=pbr_garlic_press) | Reverse the handles and watch 44 cleaning teeth pass through the die. |

## Screen models by size, mass and grip

In **Filters**, set **Max. grip span (mm)** to the largest opening you want to consider. Add a mass limit in grams or a limit on the longest side in millimetres. All three limits are inclusive. Select **Object types** to see only types with a match. For example, [28 mm and 100 g](http://localhost:3019/?object=pizza_wheel&grip=28&mass=100) leaves the UPPFYLLD pizza wheel. The card shows its 25.44 mm grip and 48 g estimated mass.

[An 85 mm span, 500 g mass and 300 mm side limit](http://localhost:3019/?grip=85&mass=500&side=300) returns 2,826 active stock IDs in 488 types. Studio groups stocked widths and some variants into a single card. Python can limit each local axis separately.

```python
import roboassets as ra

limits = {"grasp_mm": (0, 85), "max_mass_g": 500, "max_size_mm": (300, 300, 300)}
types = ra.list_object_types(scope="active", **limits)
models = ra.search(scope="active", object_type="pizza wheel", **limits)
choices = ra.variants_for("pizza_wheel", **limits)
assert {m.name for m in models} == set(choices)
```

```sh
python -m roboassets list --scope active --object-type "pizza wheel" --grasp-mm 0 28 --max-mass-g 100 --max-size-mm 300 300 300
```

The [stock index](../src/roboassets/data/model_fit.json) stores local X, Y and Z in millimetres, movable mass in grams and distance between opposing grip sites in millimetres. Search reads it on the first physical query without building meshes. A missing measurement excludes that model only when the corresponding limit is set. Fixed assemblies have no lift mass. Unmeasured imports and custom widths have no stock record. The filters leave size, orientation and contact geometry unchanged.

Use `ra.variants_for("tomato", grasp_mm=(0, 45))` to check individual whole foods. The stock tomato and each [specimen](market-produce.md) have their own measurements. Finding a possible grip still leaves finger clearance, friction and balance to check.

For a finer pass, select **Filters → Feature → Clear pad approach (85 mm)**. [The same limits plus pad clearance](http://localhost:3019/?grip=85&mass=500&side=300&feature=pad_path) leave 1,959 active IDs in 384 types. The checked starting opening can differ from the grip span. The [pad guide](grip.md#check-the-pad-approach) explains the approach, tolerances and limitations.

```python
import roboassets as ra

models = ra.search(scope="active", clear_pad_path=True, max_mass_g=500)
fruit = ra.variants_for("tomato", clear_pad_path=True)
assert ra.pad_opening_mm("pbr_camping_mug") == 85
assert ra.pad_opening_mm("cherry", specimen=True) == 85
assert ra.pad_opening_mm("calabrese", specimen=True) is None
```

Use `python -m roboassets list --scope active --clear-pad-path` for the same screen. Only exact measured models qualify. The lookup returns `None` for other models and failed checks.

After changing a stock model, run `python examples/index_model_fit.py --only pizza_wheel` with the affected IDs. Omit `--only` when adding or removing IDs. Run `python examples/index_model_fit.py --check` to compare the full table with fresh measurements from `ra.model_info`.

## Catalog coverage

All 25,434 native IDs have a searchable type. The [coverage table](reviews/object-types.csv) lists 2,699 types across 13,660 active IDs and 11,774 extended IDs. Of these types, 2,364 occur in Active and 508 occur in Extended. Some occur in both. The table groups stocked widths into one catalog line. 1,272 types span multiple lines. Lines can share components or geometry.

[All Models](http://localhost:3019/?reuse=all) in Studio covers 29,871 bundled IDs across 3,026 types. This includes 2,025 everyday props, 2,400 construction parts and 12 imported utensils. These three collections are **Catalog only**. Miniature utensils and construction parts have separate types. The complete [local RoboCasa365 import](reviews/robocasa.md#catalog-coverage) brings the total to 33,643 IDs across 3,108 types. Studio counts a shared mesh once per type in grouped views. Its source IDs remain available.

The [prop display names](../src/roboassets/data/prop_titles.json) correct 183 labels after a first pass through the thumbnails and a closer look at ambiguous cases. For instance, [this apple](http://localhost:3019/?id=prop_tomato_c8e19be6&reuse=extended) still has its historical ID. A search for [tomatoes](http://localhost:3019/?reuse=extended&object=tomato) omits it. Pack records, attribution and downloads are unchanged. This pass checks object identity. Dimensions, contacts and visual fidelity still need individual review.

```python
import roboassets as ra
from roboassets import construction_parts, props

assert len(props.names(object_type="tomato")) == 2
assert ra.object_type("prop_tomato_c8e19be6") == "apple"
assert construction_parts.names(object_type="construction wheel")
assert ra.search(source="lightwheel", object_type="pasta server")
```

[Selection pools](../src/roboassets/data/object_types.json) cover 629 detailed IDs in 200 types. Their order controls existing seeds. This includes 39 whole foods with 108 [specimens](market-produce.md). The [discovery index](../src/roboassets/data/catalog_types.json) assigns the remaining IDs. It groups models by the object they represent. It keeps the carton of soda separate from a single bottle and the lid of a food container separate from a pot lid.

Use `models_for(..., catalog=True)` for all native IDs of a type. By default `models_for` returns the established pool when one exists, otherwise it returns the catalog group. For instance, search finds 28 mugs while the selection pool has 15. Catalog membership alone says nothing about grip, physical fidelity or whether a particular kitchen placement works.

```python
import roboassets as ra

# Narrow the search using metadata before measuring individual models.
kinds = ra.list_object_types(scope="active", interaction="clean")
assert "garlic_press" in kinds
tools = ra.search(object_type="garlic press", interaction="clean", scope="active")
assert [tool.name for tool in tools] == ["pbr_garlic_press"]
assert tools[0].object_type == "garlic_press"
assert len(ra.designs(object_type="spice_mill")) == 20
assert len(ra.search(object_type="spice_mill")) == 44
assert len(ra.models_for("mug", catalog=True)) > len(ra.models_for("mug"))
```

```sh
python -m roboassets designs --object-type "garlic press"
python -m roboassets list --object-type "garlic press" --interaction clean
python examples/audit_object_types.py --csv docs/reviews/object-types.csv
```

Every movable model in the 150 kitchen inventories has an object type. That covers 418 IDs, including 30 used outside the swap menus and six kept for replay. A single model can have a type. For example, `dinner_fork` has one member and no alternatives. A second design must serve the same purpose before it joins the group. See the [substitution review](reviews/kitchen-substitutions.csv) for candidates inspected against product photos. A repaired [garlic press](garlic-press.md) can now be selected by its removable basket.

Try the [bare butter stick and the stick on paper](http://localhost:3019/kitchens/?seed=317174&density=everyday&swap.butter_stick=butter_stick&focus=butter_stick&slot=butter_stick). Both weigh an estimated 113 g. The paper increases the footprint of the second model, but its 34 mm grip is narrower than the bare stick's 36 mm grip.

```python
import roboassets as ra

assert ra.variants_for("butter_stick", grasp_mm=(0, 35)) == ("pbr_butter_stick",)
assert ra.variants_for("dinner_fork") == ("dinner_fork",)
assert ra.model_alternatives("dinner_fork") == ()
```

The [refrigerator shelf](http://localhost:3019/kitchens/?seed=6816&density=everyday&swap.kefir=heavy_cream&focus=kefir&slot=kefir) can hold either cream carton. Its saved placement key is `kefir`. The selected carton gives the position its current type, `dairy_cream`. Legacy kitchen inventories include some extended items. To see both cartons outside the kitchen, use `ra.variants_for("dairy_cream", include_extended=True)`.

A food name can differ from its catalog ID. For example, `ra.load_variant("bell_pepper", "red_bell")` builds [a red bell pepper](fresh-stock.md#bell-peppers) with `name="pbr_bell_pepper"` and `specimen="red_bell"`. The key and catalog ID together identify the exact asset.

[Tomato](http://localhost:3019/?object=tomato) has two catalog IDs and twelve selectable whole varieties. Search for [Roma tomato](http://localhost:3019/?q=roma+tomato), open the card and select a thumbnail. The three-dimensional view, estimated dimensions, mass, contact hull and downloads all follow that choice. **Compare sizes** shows the family at one scale. **Share** copies a link with the exact key. **View in kitchen** appears only when an example placement fits.

Generic produce pages open a representative variety. **Original model** returns to the unmodified catalog entry, where size and material edits are available. The address `?id=tomato&variant=base` always selects the catalog tomato. The two downloads for [the red vine variety](http://localhost:3019/?id=tomato&variant=vine) carry the key `vine`. GGG is the native model and GLB is the textured visual. The guided grip test uses declared sites and nominal friction. The vertical drop test uses the rigid proxy.

```python
import roboassets as ra

for model in ra.models_for("dish_sponge"):
    info = ra.model_info(model)
    print(model, info["size_mm"], info["mass_g"], info["interactions"])
assert ra.object_type("salad_tomato") == "tomato"
assert ra.model_alternatives("tomato") == ("salad_tomato",)
```

## Packaged groceries

The 200 [packaged grocery models](daily.csv) belong to named groups. For instance, [mustard](http://localhost:3019/?object=mustard) includes jars and squeeze bottles, while [soda cans](http://localhost:3019/?object=soda_can) and [soda bottles](http://localhost:3019/?object=soda_bottle) have separate groups. To inspect just the capsule boxes, [filter coffee pods by shape](http://localhost:3019/?object=coffee_pods&q=capsule+box).

Each selection models one package. Retail titles can refer to cases or bundles. The shape describes the container in the model. The two sRGB hex colors describe the body and accent in its material recipe. The printed label may be abbreviated. Size and mass are estimates. Models have rigid containers, simplified artwork and fixed closures.

```python
import roboassets as ra

key = ra.pick_variant("coffee_pods", seed=0, slot="pantry", grasp_mm=(5, 85))
info = ra.model_info("coffee_pods", variant=key)
print(info["shape"], info["color"], info["size_mm"], info["grip_width_mm"])
asset = ra.load_variant("coffee_pods", key)
trial = ra.ParallelGrip().bind(asset)
print(trial.cycle()[280].state)
trial.reset()
```

[86 packages](reviews/surface-grasps.csv) have an extra front-to-back grip through the center of the two broad faces. Use **Surface GGG** to download these contacts. The ordinary GGG keeps the original sites. Across the 200 packages, 168 fit the 85 mm opening, including 91 at or below 500 g. During the guided 80 mm lift, 164 held at 10 N per jaw, four 1,249 g rice mixes slipped slightly and 32 were too wide. At 11 N all 168 held. [Grip test assumptions](grip.md#mesh-contacts) matter when choosing a model.

The [stock index](../studio/data/kitchen-items.json) contains the models used in kitchens. The [catalog supplement](../studio/data/catalog-items.json) adds all other grouped IDs. Together they cover the named variants without counting a shelf placement as a new model. Regenerate both with `python examples/export_kitchen_items.py`.

## Choose a variant without a scene

For [Picardie glasses](glassware.md), `ra.model_info("picardie_675")` also gives the shape, tint, nominal rating and calculated interior volume. Each size keeps its own grasp height.

`variants_for` accepts an object type or a member ID. A whole food resolves to specimen keys. Other types resolve to catalog IDs, with Extended models available through `include_extended=True`. Explicit IDs remain loadable. An unrecognized group returns no choices. Asking for a specific cultivar, such as `granny_smith`, keeps that restriction.

```python
import roboassets as ra

print(ra.variants_for("tomato"))  # All 12, including the 93 mm beefsteak
key = ra.pick_variant("tomato", seed=17, slot="board",
                      max_size_mm=(75, 75, 70), grasp_mm=(38, 65), max_mass_g=110)
fruit = ra.load_variant("tomato", key)
assert fruit.name == "tomato" and fruit.specimen == key
print(ra.model_info("tomato", variant=key)["grip_points_mm"])

for key in ra.variants_for("mug", grasp_mm=(5, 85)):
    mug = ra.load_variant("mug", key)
    print(mug.name, ra.model_info("mug", variant=key)["size_mm"])
```

Size limits apply in local width, depth and height order in millimetres. The inclusive grip interval tests the distance between two declared contacts, which may be on a handle. Objects lacking a pair and scans with only a box proxy are excluded when filtering on grip. A payload limit in grams requires a positive mass. These checks alone cannot establish reach, grasp stability or collision clearance.

Save the requested name, chosen key and asset revision to reproduce the result. A seed and ASCII placement ID select deterministically from the qualifying list, which may grow. An exact key for another type raises an error. Whole specimens default to L1 with their own contact hull. Catalog variants use the native model default for fidelity. For reviewed models, `ra.load_variant`, `ra.model_info`, the kitchen and Studio prefer [mesh contacts](grip.md#mesh-contacts). The `grip_sites` pair names the sites that determine the grip width. Use **Surface GGG** or `ra.surface_grasp` to load the same pair. Plain **GGG** and `ra.load` preserve the original asset. `ra.load("tomato")` continues to load the original catalog model.

## Require an action

Use the same action names as `ra.search(interaction=...)`. The filter tests each model's own `interactions`. A missing tag leaves that model out. Whole produce currently advertises `grasp`. A tool with `peel` can have a blade without a potato eyer. Require `core` to select one of the four peelers with an eyer.

```python
assert ra.variants_for("peeler", interaction="core", grasp_mm=(30, 33)) == (
    "pbr_swivel_peeler",
)
scoop = ra.pick_variant("ice_cream_scoop", seed=8, interaction="eject")
assert scoop == "ikea_80584512"
lever = ra.load_variant("ice_cream_scoop", scoop, fidelity="L2")
assert lever.joints[0].name == "eject"
```

Both [scoops](scoops.md) support `scoop`. Only the stock-size IDEALISK has a working ejector. L1 gives the movable tool for pickup. L2 gives the fixed-handle mechanism for pressing and releasing. Action tags describe a model's available uses across fidelities. They do not check reachability or guarantee a successful motion.

## In a room

Use **View in kitchen** on a stock model such as the [blue mug](http://localhost:3019/?id=pbr_gladelig_blue_mug) or the [fork](http://localhost:3019/?id=dinner_fork). Studio opens a furnished room and pins that exact ID at a compatible placement. **View in Models** opens the selected item in another tab, keeping the kitchen untouched. A fresh item opens on its selected variety.

The [example index](../studio/data/model-kitchens.json) contains 341 selectable catalog models that the kitchen uses directly. The [produce examples](../studio/data/produce-kitchens.json) use whole specimens instead. The catalog offers no shortcut for an edited model or one without a matching placement. Run `python examples/sync_model_index.py` to refresh the public catalog dimensions, masses and task tags for named models. Regenerate the stock links with `python examples/export_model_kitchens.py` after changing inventory. The generator prefers exposed surfaces and locations shared by related models.

[Focus on a sponge in Studio](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=everyday&household=87&placement=19&swap.sponge=scan_big_o_sponges_assorted_cellulose_12_pack&focus=sponge). Expand **Swap an object** and use **Next dish sponge variant**. Kitchen Designer offers the full-size models that fit at this placement. **Restore item** returns to the household model. [**Model variants**](kitchen-swaps.md#shuffle-within-each-type) switches varieties, including tomatoes on the cutting board. **Save recipe** preserves the exact choices.

```python
base = ra.kitchen_recipe(706812, template="townhouse_bar", size="standard", density="everyday")
for seed in range(3):
    shot = ra.sample_variants(base, seed=seed, slots=["sponge", "tomato"])
    print(shot["swaps"]["sponge"], shot["produce"]["tomato"])
    assert ra.kitchen(**shot).recipe() == shot
```

Start each sample from the same base. The variant seed leaves the kitchen seed unchanged. The returned recipe stores exact choices in `swaps` and `produce`. Use the recipe and matching asset revision for replay.

### Check the fit before sampling

Use `kitchen_variants` to inspect the choices in each occupied space, including pinned placements. A tomato on this board has 11 choices. The larger beefsteak is available in Models. At the coffee counter, an 85 mm grip and 500 g mass limit allow eight of the 15 mugs.

```python
import roboassets as ra

base = ra.kitchen_recipe(
    706812, template="townhouse_bar", size="standard", stock="breakfast",
    density="everyday", household=87, placement=19,
)
limits = {"grasp_mm": (0, 85), "max_mass_g": 500}
fits = ra.kitchen_variants(base, **limits)
print(fits["tomato"], fits["cortado_mug"])
shot = ra.sample_variants(base, seed=17, slots=["tomato", "cortado_mug"], **limits)
assert shot["swaps"]["cortado_mug"] in fits["cortado_mug"]
assert ra.kitchen(**shot).recipe() == shot
```

Add `clear_pad_path=True` to `kitchen_variants` and `sample_variants` to require a clear approach to each new choice. In Studio, set **Pad approach** to **Clear from above (85 mm)**. [Try this kitchen](http://localhost:3019/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=everyday&household=87&placement=19&slot=cortado_mug&maxGrip=85&maxMass=500&padPath=1). The additional check leaves three mugs, including the camping mug. The recipe still stores exact IDs.

Optional `max_size_mm=(x, y, z)` checks local dimensions. Grip limits require a pair of opposing sites, which excludes scans with box proxies. The checks apply to newly chosen objects. Confirm pad clearance, force and reach for the actual robot.

Omit `slots` to vary unpinned placements with at least one match. Unmatched items stay as they are. Name specific placements to vary them even if pinned. A named placement with no match raises `ValueError`. A fully resolved kitchen loaded from Studio already has explicit produce keys, so pass the placement names to vary those again.

See [mug placement and grip limits](kitchen-swaps.md#mugs) for the same selection in a kitchen.

## First review of a shared object type

The three dish sponges come from the household, cleaning equipment and captured housewares families. The existing scrub sponge is 106 × 70 × 36 mm. IKEA SVAMPIG is 111 × 70 × 20.5 mm. The [Big O scan](https://app.gazebosim.org/GoogleResearch/fuel/models/Big_O_Sponges_Assorted_Cellulose_12_pack) shows one loose cellulose sponge from a multipack, 70.15 × 125.75 × 18.75 mm in its own axes. These are model bounds. Masses are estimates.

The source mesh, texture and preview hashes are in [captures.csv](captures.csv). The adapted scan is © 2020 Google LLC, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), converted to local axes with a compressed texture and rigid contact box. It does not simulate absorption or squeezing. Compare the three products in [front, side or top view](http://localhost:3019/?object=dish_sponge&compare=sponge,pbr_svampig_sponge,scan_big_o_sponges_assorted_cellulose_12_pack).

When adding a type, review the actual objects and record their IDs once in the discovery index. Keep all widths of a design together. For a detailed selection pool, move the approved IDs to the selection file, check the seeded results and refresh the coverage table. Keep accessories, unrelated homonyms and different food states separate. Qualify each placement independently against its clearance, moving parts and support. A new association adds no designs to the catalog.
