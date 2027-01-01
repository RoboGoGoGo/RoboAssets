# Ice cream scoops

[Compare both models](http://localhost:3019/?object=ice_cream_scoop) or open [the same drawer](http://localhost:3019/kitchens/?seed=320043&density=everyday&swap.drawers_2__drawer_1_bottom__82_m73=ikea_80584512&focus=drawers_2__drawer_1_bottom__82_m73) and switch between them. Both use existing IDs. Their former shapes came from a scaled ladle and a cooking spoon.

![Earlier and revised scoops at the same scale, with the IDEALISK lever at three angles](reviews/scoops.webp)

| Model and dimension source | Width × length × height | Estimated mass | Grip span | Grip height | Hanging hole |
| --- | --- | ---: | ---: | ---: | ---: |
| [IKEA IDEALISK 80584512](https://www.ikea.com/ca/en/p/idealisk-ice-cream-scoop-stainless-steel-80584512/) | 48 × 210 × 36.19 mm | 96 g | 18.70 mm | 13.62 mm | 9 mm |
| [IKEA UPPFYLLD 80620341](https://www.ikea.com/ca/en/p/uppfylld-ice-cream-scoop-light-turquoise-80620341/) | 48.6 × 180 × 32.30 mm | 48 g | 25.53 mm | 14.34 mm | 9.72 mm |

Lengths come from IKEA Canada. The original US inch listings remain in the [inventory](ikea.csv), rounded to 203 mm and 178 mm. The other dimensions, wall thicknesses, masses and mechanical properties are estimates. Packaging measurements describe a packaged product. The [photo ledger](reviews/scoops-photos.csv) lists nine reference views. Frontal silhouette overlap after camera fitting was 96.2% for IDEALISK and 98.4% for UPPFYLLD. This measures their outlines only.

## Choose a tool

```python
import roboassets as ra

key = ra.pick_variant("ice_cream_scoop", seed=2, grasp_mm=(0, 20))
tool = ra.load_variant("ice_cream_scoop", key, fidelity="L1")
info = ra.model_info(key)
print(key, info["grip_points_mm"], info.get("mechanism"))

slot = "drawers_2__drawer_1_bottom__82_m73"
room = ra.kitchen(320043, density="everyday", swaps={slot: key})
print(room.recipe()["swaps"])
```

The 20 mm gripper selects IDEALISK. A 60 g mass limit alone selects UPPFYLLD. The kitchen offers both at 335 drawer positions, handles facing the front. The original four household choices keep their order. Swept bounding boxes cleared drawer walls by at least 32 mm and other utensils by at least 53 mm. The older pinned native recipes still load their own shapes.

[IDEALISK](http://localhost:3019/?id=ikea_80584512) has a rolled steel lip, tubular handle, wire hanging loop and pivoted release plate. [UPPFYLLD](http://localhost:3019/?id=ikea_80620341) has a molded ABS cup with a scalloped surface, a tapered hollow handle and a hole through both walls. Its cup and handle form one fixed tool.

Choose **Grip test** to try a guided lift. Both models are movable in L0 and L1. L0 uses a simple box. L1 preserves the openings with 371 and 433 convex sections respectively. The L1 MJCF export includes these contact shapes. Some interchange formats approximate them with boxes. The [model ledger](reviews/scoops.csv) includes the Studio GLB and L1 GGG checksums.

## Press and release

Select **Lever test** on IDEALISK. Press **Press & release** or scrub to inspect the thumb pad, pivot and plate. The 0.8 s recording runs at quarter speed. The spring returns the lever after 0.52 s of applied torque. Reset returns to the first frame. Exit restores the movable model.

Download **Lever GGG · Fixed handle** for the same L2 fixture, or load it directly.

```python
rig = ra.load("ikea_80584512", fidelity="L2")
tool = ra.Place("tool", rig)
world = ra.make_world([tool], dt=0.001)
effort = world.key("tool.eject", "effort")
position = world.key("tool.eject", "q")
for torque in (0.0, 0.041, 0.0):
    state = world.step({effort: torque}, steps=300)
    print(state[position])
world.reset()
```

The handle stays fixed during the press. A 0.306 rad stroke lowers the thumb contact by 6.52 mm and raises the plate center by 9.62 mm. The smallest measured gap between moving and fixed surfaces exceeded 0.2 mm over 41 poses. The collision model uses simplified regions for the cup, plate and thumb pad. Spring preload, damping and force are uncalibrated. The recording shows an empty stroke. [Rebuild it locally](../examples/export_tool_test.py) with RoboPhysics.

## Verification

- A 6 mm peg passes through each hanging hole. A 34 mm ball fits inside each cup. The paired grip points are within 0.01 mm of the visual and L1 contact surfaces.
- A 10 mm drop settled both L1 tools within 0.04 mm of the expected grasp positions. The collision model includes the flat spot under the steel cup. Both 12 mm pads clear the steel shoulders by more than 2.4 mm.
- Free-body MuJoCo checks lifted each tool about 80 mm between opposing pads and released it. The lever stayed at rest during those lifts.
- RoboPhysics and MuJoCo separately raised a 21 g, 36 mm rigid ball about 9 mm under a 0.048 N·m effort. Releasing the effort returned the spring to rest. The test leaves scooping, adhesion, melting and deformation of real ice cream unverified.

See the [scoop tests](../tests/test_scoops.py), [drawer and previous recipe checks](../tests/test_ladles.py) and [free lift checks](../tests/test_flatware.py).
