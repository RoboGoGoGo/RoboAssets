# Locking kitchen tongs

Open [OXO](http://localhost:3019/?id=pbr_serving_tongs) or [IKEA TILLÄMPAD](http://localhost:3019/?id=pbr_tillampad_grill_tongs), choose **Tongs test**, select a tomato and press **Lift & place**. Pause or scrub to inspect each contact. Changing the tomato resets the test. **Exit tongs test** returns to the locked pair for a grip or drop test.

| Pair | Overall length | Estimated mass | Handle span for pickup | Closed to open jaw gap | Swing per arm |
| --- | ---: | ---: | ---: | ---: | ---: |
| OXO 28481 | 279.31 mm | 142 g | 37.88 mm | 5.38 to 103.19 mm | 16.2° |
| TILLÄMPAD 905.782.09 | 180.17 mm | 25 g | 20.30 mm | 1.69 to 85.29 mm | 18.12° |

The handle span controls pickup eligibility. The jaw gap measures the narrowest opening past the handles. The space between the flared tips can be wider. For example, the 93 mm beefsteak rests near the tips on the short pair.

![Locked and open IKEA TILLÄMPAD with a profile and three guided lifts](reviews/tillampad.webp)

![Locked and open OXO 28481 with a profile and three guided lifts](reviews/locking-tongs.webp)

## Switch pairs in a kitchen

[Start with OXO](http://localhost:3019/kitchens/?seed=17237&density=everyday&swap.slotted_spatula=pbr_serving_tongs&focus=slotted_spatula&slot=slotted_spatula&interaction=pinch) or [start with IKEA](http://localhost:3019/kitchens/?seed=17237&density=everyday&swap.slotted_spatula=pbr_tillampad_grill_tongs&focus=slotted_spatula&slot=slotted_spatula&interaction=pinch). The slot keeps its original name. Both clear 80 counter positions and 335 drawer positions. The shorter tool fits an additional 40 counter and 335 drawer positions. These extra choices leave the original household cycle intact.

```python
import roboassets as ra

slot = "slotted_spatula"
room = ra.kitchen_recipe(17237, density="everyday", swaps={slot: "pbr_serving_tongs"})
print(ra.kitchen_variants(room, interaction="pinch")[slot])
updated = ra.sample_variants(room, slots=slot, seed=3, interaction="pinch", max_mass_g=50)
key = updated["swaps"][slot]
info = ra.model_info(key)
print(info["grip_width_mm"], info["mechanism"]["open_gap_mm"])
free = ra.load_variant("tongs", key)
rig = ra.load_variant("tongs", key, fidelity="L2")
fruit = ra.load_variant("tomato", "roma")
```

## Use the lock

The standard GLB and GGG describe the free tool. **Tongs GGG** fixes the pivot and gives each arm an independent hinge and return spring.

* On OXO, push the eye 13.8 mm towards the jaws to release the arms. Squeeze both handles and pull the eye back to lock.
* On TILLÄMPAD, slide the wire collar 82.89 mm towards the pivot. To close, squeeze the handles and move the wire towards the jaws. Clear the wire's path before sliding it past the fingers.

For a checked symmetric pose, call `tool.coordinates(slide, angle)` in metres and radians. Import `locking_tongs` or `serving_tongs` as `tool` from `roboassets.collection`. Use `ra.make_world` for independent efforts on `release`, `left` and `right`. The [tests](../tests/test_locking_tongs.py) exercise arm travel, grip sites, relocking, reset and interchange.

The native world uses two latches and a shared release threshold. Close both arms before relocking. An early pull can pass through an open arm in the native world. In MJCF the lock engages by contact. URDF, SDF and USD preserve the joint layout with simpler collision geometry and omit the latch logic.

## Reproduce a transfer

```python
from examples.guide_tongs import LARGE, SMALL, check, simulate

for pair in (LARGE, SMALL):
    for tomato in ("cherry", "roma", "beefsteak"):
        result, poses = simulate(tomato, friction=0.61, direction=-1, pair=pair)
        check(result, poses, pair)
        print(pair.name, tomato, result["lift_mm"], result["set_down_mm"])
```

Run `python examples/guide_tongs.py` with MuJoCo to rebuild the 24 Studio recordings. The [guide](../examples/guide_tongs.py) translates the pivot and presses two pads against the handles. It moves an 8.4 mm peg through the OXO eye or a pair of small shoes around the IKEA wire. The lock and arms move by contact. No joint connects the tomato to the guide or the tongs. A preliminary contact search estimates the pad spacing. The fruit dimensions and board clearance determine the approach height.

The [96 transfers](reviews/locking-tongs-trials.csv) cover both pairs, all 12 tomatoes, three friction coefficients and a reverse carry at the middle setting. [96 additional runs](reviews/locking-tongs-offsets.csv) shift the approach along the jaws by ±0.5 and ±1 mm at a friction coefficient of 0.61. Both jaws touched the fruit at all 7,901 checked time steps per trial. The guide lifted 65 mm and moved 105 mm across the board. Final placement errors were under 0.185 mm in the first set and 0.464 mm in the offset set.

The CSV gives the minimum and maximum visible jaw clearance during each displayed carry. A negative value measures the outward shift needed to clear a small intersection. Across both tools the range was −0.322 to 0.365 mm. The [tomato contact hulls](fresh.md) have 32 sides. Curved skins, scallops and bent sheet are approximated by convex pieces.

These are guided rigid-body simulations. Spring rates, contact compliance, friction and resistance to rolling and twisting are estimates. The small tool reached the 7 N pad limit with the heaviest tomato. Tests omit bruising, deformation, motor control errors and the task of finding a grasp from camera images.

## Product evidence

[IKEA](https://www.ikea.com/us/en/p/tillaempad-tongs-stainless-steel-90578209/) lists a 7-inch pair with stainless steel handles and polyamide tips, sold two per pack. The asset represents one pair. The model follows the photos of the folded rails, overlapping hinge plates, sliding wire and recessed scalloped tips. Length is consistent with the rounded product dimension. Mass is an estimate for one pair. The previously reported finger gaps were 10.04 mm on each side. Both new points land on the rails.

[OXO](https://www.oxo.com/shop/kitchenware/utensils/forks-tongs-serving/9-tongs-1276.html) lists 11 × 1 × 2 inches overall for the 9-inch model. The long axis sets the scale. The closed width, height, lock travel and jaw shape follow the [top and oblique views](https://thebbqstorepr.com/products/9-tongs-stainless-steel). The two shorter listed dimensions do not agree closely with the photographed proportions. [KnifeCenter](https://www.knifecenter.com/item/OXO28481/oxo-good-grips-9-inch-tongs) lists 5 oz for 28481. The spring is represented by torque. The concealed spring winding and small stamped lettering are omitted.

The [measurement record](reviews/locking-tongs.csv) and [photo log](reviews/locking-tongs-photos.csv) cover two repaired catalog IDs. The open and locked silhouettes were compared at uniform scale. Outer spans overlap by 98.2% and 96.9% for TILLÄMPAD and 97.7% and 95.1% for OXO. Full masks, including gaps, reflections and shadows, overlap by 85.6% and 85.5% for TILLÄMPAD and 85.1% and 86.7% for OXO. The [earlier OXO finding](reviews/replaced-grasps.csv) stays linked to the original model.
