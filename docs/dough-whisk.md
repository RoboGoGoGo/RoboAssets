# VARDAGEN dough whisk

[Open the model](http://localhost:3019/?id=pbr_vardagen_dough_whisk) and choose **Grip test** to lift the whisk or **Mix batter** to inspect it in use. You can place it on a [prep counter](http://localhost:3019/kitchens/?seed=294490&density=everyday&swap.pbr_balloon_whisk=pbr_vardagen_dough_whisk&focus=pbr_balloon_whisk) or [inside a drawer](http://localhost:3019/kitchens/?seed=320043&density=everyday&swap.drawers_2__drawer_1_bottom__82_m73=pbr_vardagen_dough_whisk&focus=drawers_2__drawer_1_bottom__82_m73).

![Previous and revised dough whisk at the same scale, side profile and three frames of the batter trial](reviews/dough-whisk.webp)

## Choose the right tool

This repair keeps the ID `pbr_vardagen_dough_whisk`. Its type is `dough_whisk`. There is currently one qualified model of this type. [Balloon whisks](whisks.md) form their own group. Both kinds of whisk fit the same prep station. A deliberate inventory change can exchange them. Sampling a variant keeps the type fixed.

```python
import roboassets as ra

tool_id = ra.pick_variant("dough_whisk", seed=17, grasp_mm=(0, 25), max_mass_g=100)
tool = ra.load_variant("dough_whisk", tool_id, fidelity="L1")
info = ra.model_info(tool_id)
print(info["wires"], info["grip_points_mm"])
print(ra.Place("tool", tool).interaction_points()["hoop"])
room = ra.kitchen_recipe(294490, density="everyday", swaps={"pbr_balloon_whisk": tool_id})
```

## Construction and fit

[IKEA Canada](https://www.ikea.com/ca/en/p/vardagen-dough-whisk-stainless-steel-beech-40601165/) lists article 406.011.65 at 26 cm long with a solid oiled beech handle and stainless steel. Its 100 g listing is a package weight. This model estimates 91 g. The 260 mm axial length gives resting bounds of 96.89 × 259.64 × 30.31 mm. Dimensions other than the listed length are estimates. See [model measurements and hashes](reviews/dough-whisk.csv) and [five reference photos](reviews/dough-whisk-photos.csv).

The earlier tool stood upright on a straight handle. The revised grip has two through rivets, a 9.9 mm hanging hole, a steel collar and a rounded shoulder. The two spiral eyes sit at different heights. A return strand hooks around the 2.78 mm wire hoop. The opening and wire checks use the actual parts and the 708 L1 convex pieces. A 6 mm peg passes through the wood, 22 mm pins pass through the two eyes and a 36 mm pin clears the large opening. The spiral clears the hoop by 0.4 mm. The contact model approximates the wood's lower density with a thin wall. L0 and primitive exports are coarser.

With the main product photo and an adjusted camera, the projected model overlaps 90.1% of the combined foreground area. Filling the openings raises the outline score to 97.8%. The handle and collar alone score 98.0%. These scores use one view. The precise section of the formed wire, concealed fasteners, wood grain and color remain estimates.

Two 12 mm square friction pads grip the collar across 20.08 mm. An independent MuJoCo test raised the free tool 79.97 mm at 7.83 N per pad and set it back down within 0.02 mm of the start. After a 10 mm drop in native physics, the largest site error was 0.020 mm across eight starting orientations. The handle faces the drawer front. All 335 middle drawer placements cleared nearby tools by at least 28.17 mm and walls by at least 32 mm through full travel. There are also 90 primary prep placements and 80 shared utensil placements. Existing household selections stay the same.

## What the batter trial represents

The [mixing example](../examples/whisk_water.py) guides the rigid handle through two 26 mm radius circles in a free 220 mm bowl. The lowest clearance to the bowl was 6.2 mm across 261 sampled poses. The grip is prescribed. The fluid and bowl respond in the solver. The [replay](water.md) saves 131 frames from 13,000 steps. Cream and brown mark the two starting halves of one fluid. **Changed sides** counts markers now in the other half of the moving bowl. A marker can return. The 344 markers on the initial dividing plane are omitted.

| Trial | Start | Finish | Across the center at finish | Share of 7,296 tracked markers |
| --- | ---: | ---: | ---: | ---: |
| Free bowl with no tool | 955 mL | 955 mL | 157 | 2.2% |
| Guided dough whisk | 955 mL | 955 mL | 1,062 | 14.6% |

Two runs with the final handle balance produced identical particle positions, poses and volume counts. In an earlier trial with the balance point 3 mm closer to the wire end, the final share was 15.4%. The results depend on the contact approximation and the model version.

The fluid uses a constant 3.47 Pa·s, based on one measurement of control cake batter at 54 s⁻¹ in [Foods, section 3.2.1](https://www.mdpi.com/2304-8158/10/5/951). At the assumed density of 1,000 kg/m³ this gives 0.00347 m²/s. Real batter changes viscosity with shear rate. The 5 mm particle spacing is larger than the wire. This test illustrates bulk displacement. It does not model gluten development, aeration, wire flex or kneading solid dough. The two colors and smoothed surface aid inspection. Measurements use the underlying markers.

```sh
python examples/whisk_water.py batter_control
python examples/export_water.py pbr_vardagen_dough_whisk
python -m pytest -q tests/test_whisks.py tests/test_ladles.py tests/test_flatware.py tests/test_water_replays.py
```
