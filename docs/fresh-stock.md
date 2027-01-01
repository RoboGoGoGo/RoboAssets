# Market produce in Models

[Browse whole produce](fresh.md) · [Model and release records](reviews/fresh-stock.csv) · [Reference photographs and checksums](reviews/fresh-stock-photos.csv)

Each ingredient has a stable name, a catalog model and a choice of whole specimens. The first model in the [object index](../src/roboassets/data/object_types.json) supplies the default catalog ID. Choosing a specimen replaces its geometry, contacts, mass and appearance. Existing recipes with explicit selections keep their keys. Use `ra.load` or **Original model** in Studio to inspect the unmodified catalog version.

```python
import roboassets as ra

food = "bell_pepper"
key = ra.pick_variant(food, seed=8, slot="sink", grasp_mm=(40, 80))
asset = ra.load_variant(food, key)
assert asset.name == "pbr_bell_pepper"
assert asset.specimen == key
info = ra.model_info(food, variant=key)
print(info["size_mm"], info["mass_g"], info["grip_points_mm"])

room = ra.kitchen_recipe(404750, stock="produce", density="cluttered")
edited = ra.swap_specimen(room, key, slot="wash_sink_1")
placed = next(p for p in ra.kitchen(**edited).places if p.name == "wash_sink_1")
assert placed.asset == asset
```

Measurements below describe the authored models in millimetres in their resting pose. Dimensions, mass, friction and surface appearance are estimates. The photographs show the fruit types and remain with their publishers. The rigid models support placement and parallel gripping. They have no deformable flesh, internal seeds, cutting or spoilage.

## Bell peppers

[Inspect four bell peppers](http://localhost:3019/?id=pbr_bell_pepper) · [Compare sizes](http://localhost:3019/kitchens/produce/?specimen=red_bell) · [Swap the pepper in the sink](http://localhost:3019/kitchens/?seed=404750&stock=produce&density=cluttered&pick.wash_sink_1=red_bell&focus=wash_sink_1)

![Four whole peppers in the same metric camera frame](reviews/bell_pepper.webp)

| Key | Body width × depth × total height | Mass | Reference and construction |
| --- | --- | --- | --- |
| `red_bell` | 80 × 80 × 101 | 195 g | [Red](https://thegreengrocer.co.uk/product/red-pepper/) with thick shoulders, four deep channels and an arched stalk |
| `green_bell` | 82 × 82 × 89 | 171 g | [Green](https://thegreengrocer.co.uk/product/green-pepper/) with a broad base, low crown and recurved cut stem |
| `yellow_bell` | 73 × 73 × 110 | 191 g | [Yellow](https://thegreengrocer.co.uk/product/yellow-pepper/) with long, gently tapering sides and shallow flutes |
| `orange_bell` | 76 × 76 × 92 | 163 g | [Orange](https://thegreengrocer.co.uk/product/orange-pepper/) with two fused quarters forming one wide cheek |

The [mixed pack](https://thegreengrocer.co.uk/product/mixed-pepper-pack/) shows variation across lobes and shoulders. [Table 1 of the physical property study](https://fagr.stafpu.bu.edu.eg/Agricultural%20Engineering/1232/publications/Mohamed%20Tohamey%20Afify_Research%20No.7.pdf#page=5) informed the estimated masses. Dividing the model mass by the volume enclosed by the outer skin gives 0.66–0.73 g/cm³ for these hollow fruits. The convex collision shape bridges the valleys and omits the stem. The gripper contacts lie on the widest cheeks. All four completed a guided 80 mm lift and release with 85 mm jaws at 10 N per jaw.
