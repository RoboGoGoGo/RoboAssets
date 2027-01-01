# Cheese planes

[Compare both tools](http://localhost:3019/?object=cheese_plane) or open [the same drawer](http://localhost:3019/kitchens/?seed=334964&density=busy&swap.drawers_2__drawer_2_bottom__125_m80=cheese_plane&focus=drawers_2__drawer_2_bottom__125_m80) to change just the plane. Both use existing catalog IDs.

![Two earlier planes, their revised shapes at the same scale and a strip passing through the Franmara slot](reviews/cheese-planes.webp)

| Model | Width × length × height | Mass | Grip | Opening | Cutting edge | Drop |
| --- | --- | --- | --- | --- | --- | --- |
| [Franmara 1066 BU](https://www.webstaurantstore.com/franmara-1066-8-1-2-stainless-steel-cheese-plane/2081066.html) | 78.7 × 215.9 × 18.51 mm | 71 g | 15.36 mm | 53.2 × 3.4 mm | 45.6 mm | 2.12 mm |
| [IKEA KONCIS 50596494](https://www.ikea.com/ca/en/p/koncis-cheese-slicer-stainless-steel-50596494/) | 76.64 × 230 × 30.93 mm | 54 g | 20.64 mm | 56.8 × 5.7 mm | 47.8 mm | 2.32 mm |

The listings give overall length and material. The other dimensions, wall thicknesses and masses are estimates. Drop is the height of the flat sole above the cutting edge. The [photo ledger](reviews/cheese-planes-photos.csv) records six reference images. Projected outlines overlap a fitted product view by 97.4% for Franmara and 98.2% for KONCIS. These scores only describe the visible silhouette.

[Franmara](http://localhost:3019/?id=cheese_plane) has an oval handle narrowing into the neck, a short cutting slot and two picking points. [KONCIS](http://localhost:3019/?id=pbr_koncis_cheese_plane) has a round raised handle, a longer slot and a broad rounded nose. Both are fixed steel assemblies. Select **Grip test** to lift either by its handle.

## Select by fit

```python
import roboassets as ra

kind = "cheese_plane"
print(ra.variants_for(kind, grasp_mm=(0, 18)))  # ('cheese_plane',)
print(ra.variants_for(kind, max_mass_g=60))     # ('pbr_koncis_cheese_plane',)
for key in ra.variants_for(kind):
    info = ra.model_info(key)
    print(key, info["grip_points_mm"], info["blade"])

slot = "drawers_2__drawer_2_bottom__125_m80"
base = ra.kitchen_recipe(seed=334964, density="busy")
for seed in (0, 1):
    recipe = ra.sample_variants(base, seed=seed, slots=slot)
    room = ra.kitchen(**recipe)
    print(room.recipe()["swaps"])
```

The originals keep their place in the household sequence. In all 335 drawer placements the handles face the front. Both planes clear the drawer walls by at least 16.2 mm and the other utensils by at least 12.6 mm. Previously saved native models still reconstruct their earlier shapes.

The [model ledger](reviews/cheese-planes.csv) includes the Studio GLB and native L1 checksums. The L1 models and MJCF exports retain the opening with 626 and 434 convex sections respectively. A 36 × 2.6 mm gauge clears both slots. L0 and some interchange formats use bounding boxes.

## Try the slide test

Select **Slide test**, then **Pull plane**. The close-up follows a pre-cut strip passing through the opening. Pause or scrub to inspect the edge, reset for another pull or exit to return to the movable tool. Playback runs at quarter speed. The readout shows displacement and signed drive force. Negative values indicate braking.

The [MuJoCo example](../examples/guide_slice.py) guides the plane 32 mm toward the handle. A 36 × 48 × 1.48 mm strip rests on a support with its trailing end fixed. There are 24 pieces joined by 23 hinges and a 0.28 mm rise at the free tip. The guide holds the edge at the support height. Only the tool is driven. Contact and gravity determine the bend. The simulation steps at 5 kHz and saves 87 samples at 100 Hz.

| Trial | Peak drive | Peak tip center above support | Maximum contact penetration |
| --- | --- | --- | --- |
| Franmara | 0.233 N | 2.745 mm | 0.020 mm |
| KONCIS | 0.126 N | 2.091 mm | 0.032 mm |

Both finish the draw with a 2 N drive limit. With a 0.001 N limit, each stalls within 2 mm. The example rejects strips that would start inside the sole. Friction, hinge stiffness and density are simulation assumptions. The test covers passage of a flexible strip. It does not model cutting force, fracture, sticking or a robot grip during the stroke. The guide and strip belong to the test fixture only.

To regenerate both replays with MuJoCo installed and check the meshes, drawer placement and saved recipes, run these commands from the repository root.

```sh
python examples/guide_slice.py
python -m pytest -q tests/test_cheese_planes.py tests/test_flatware.py tests/test_ladles.py
(cd studio && node --experimental-strip-types --test tests/geometry.test.mjs tests/kitchenItems.test.mjs)
```
