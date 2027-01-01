# OXO Good Grips 9-inch tongs

Open [the model](http://localhost:3019/?id=pbr_serving_tongs), choose **Tongs test**, select a tomato and press **Lift & place**. The same jaws carry a 6 g cherry and a 286 g beefsteak. Pause or scrub to see the actual lift and lateral displacement. Changing the variety resets the test. **Exit tongs test** returns to the locked tool for grip, drop and material checks.

![Original, locked, side and open views at one scale. Three close views compare a cherry, Roma and beefsteak at the same lift.](reviews/locking-tongs.webp)

[View the locked pair on a counter](http://localhost:3019/kitchens/?seed=17237&density=everyday&swap.slotted_spatula=pbr_serving_tongs&focus=slotted_spatula). The placement keeps the original slot name. The stock tool clears its neighbors and fits the upper utensil tray in all 335 drawer locations.

## Choose a tool and a tomato

```python
import roboassets as ra

key = ra.pick_variant("tongs", seed=17, interaction="unlock", grasp_mm=(20, 40))
info = ra.model_info(key)
print(info["grip_width_mm"], info["mechanism"]["open_gap_mm"])
free = ra.load_variant("tongs", key)
rig = ra.load_variant("tongs", key, fidelity="L2")
fruit = ra.load_variant("tomato", "roma")
```

The free pair weighs an estimated 142 g. Its 37.88 mm pickup span measures the outside of the locked rubber pads. The aperture between the scalloped lips is a different dimension. It goes from 5.38 mm to 103.19 mm. The travel of one arm is 16.2 degrees. These are model measurements, with no allowance for stems, bruising or finger access.

The standard GLB and GGG downloads describe the free tool. **Tongs GGG** holds the central pin fixed and gives each channel its own hinge and return spring. Push the ring in 13.8 mm to release both arms. Squeeze both handles before pulling the ring out. The native world uses two latches and a shared release threshold. Use this sequence in the native world, where an early pull can move the slide through an open arm. The exported MJCF uses contact between the heels and the slide to resist an early pull. URDF, SDF and USD carry the joint layout with simpler collision shapes. They omit the latch logic.

Use `tool.coordinates(slide, angle)` from `roboassets.collection.locking_tongs` for a checked symmetric pose in metres and radians. Use `ra.make_world` for independent efforts on `release`, `left` and `right`. The [tests](../tests/test_locking_tongs.py) exercise both arms, relocking, reset and interchange.

## Reproduce a transfer

```python
from examples.guide_tongs import check, simulate

for tomato in ("cherry", "roma", "beefsteak"):
    result, poses = simulate(tomato, friction=0.61, direction=-1)
    check(result, poses)
    print(tomato, result["lift_mm"], result["set_down_mm"])
```

Run `python examples/guide_tongs.py` with MuJoCo to rebuild the recordings. The [guide](../examples/guide_tongs.py) translates the hinge, presses two 12 mm pads against the handles and drives an 8.4 mm peg inside the eye. The tool has no driven joints during this test. Each independently simulated tomato uses its stock L1 collision geometry, size and inertia. A preliminary contact search sets the pad command. The guide height comes from the grip height, fruit height and board clearance. A free body carries the fruit pose throughout the transfer.

The [48 trials](reviews/locking-tongs-trials.csv) cover 12 tomatoes, three friction coefficients and a reverse carry at the middle setting. Both jaws touched the fruit at every one of 7,901 checked time steps per trial. The guide rose 65 mm and moved 105 mm across the board. The final error was below 0.064 mm in these idealized, centered trials. Studio uses 100 Hz samples from a 5 kHz solve. The 16 columns are hinge XYZ, slide, two arm angles, two pad displacements, peg displacement, fruit XYZ and fruit quaternion WXYZ. Distances are in metres and angles in radians.

The CSV gives the smallest and largest visible jaw clearance in the twelve displayed runs. A negative value measures the outward shift needed to clear a small intersection. The range was −0.036 to 0.365 mm. The convex contact panels approximate the curved skins and stampings. Friction, contact compliance and spring rates are estimates. The guided test omits damage, deformation, a hand and robot planning.

## Reference and limits

[OXO](https://www.oxo.com/shop/kitchenware/utensils/forks-tongs-serving/9-tongs-1276.html) lists 11 × 1 × 2 inches overall for the 9-inch model. The long axis sets the scale. The closed width, height, lock travel and jaw shape follow the [top and oblique views](https://thebbqstorepr.com/products/9-tongs-stainless-steel). The two shorter listed dimensions do not agree closely with the photographed proportions. [KnifeCenter](https://www.knifecenter.com/item/OXO28481/oxo-good-grips-9-inch-tongs) lists 5 oz for 28481. The spring is represented by torque. The concealed spring winding and small stamped lettering are omitted.

The [measurement record](reviews/locking-tongs.csv) and [photo log](reviews/locking-tongs-photos.csv) cover one repaired ID. The open and locked comparisons fit a camera at uniform scale and compare the silhouettes. Outer spans overlap by 97.7% and 95.1%. Full masks overlap by 85.1% and 86.7%, including the gaps, reflections and shadows. The historical [grasp finding](reviews/replaced-grasps.csv) stays linked to the original model. The revised GGG has both points on the grip surfaces.
