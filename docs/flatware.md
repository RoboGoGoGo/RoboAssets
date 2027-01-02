# Table cutlery

Open the [dinner fork](http://localhost:3019/?id=dinner_fork) or [butter spreader](http://localhost:3019/?id=butter_spreader). In **Collision shapes**, turn the model sideways to inspect the space under the handle. In **Grip test**, scrub through the lift and release. **View in kitchen** puts the selected utensil in an open drawer.

![Earlier and revised utensils at one scale with side views and a 50 mm scale bar](reviews/flatware.webp)

Both revisions keep their original IDs. Kitchen recipes can pin either item in a compatible drawer. A fork and a spreader have different working ends and remain separate tools.

| Model | Listed length | Modeled overall width × height | Estimated mass | Grip width | Grip height |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Choice Dominion 267020005](https://www.webstaurantstore.com/choice-dominion-7-18-0-stainless-steel-dinner-fork-case/267020005.html) | 177.8 mm | 23.60 × 17.92 mm | 20.7 g | 6.96 mm | 6.17 mm |
| [Acopa Edgewood 267320009](https://www.webstaurantstore.com/acopa-edgewood-6-1-2-18-0-stainless-steel-heavy-weight-butter-spreader-case/267320009.html) | 165.1 mm | 20.37 × 8.39 mm | 27.8 g | 5.96 mm | 6.60 mm |

The lengths come from the two product listings. The other axes, bend, gauge and polish are estimates based on the photographs. The mass estimates use the volume of the model and an assumed steel density of 7.75 g/cm³. The small overlaps at the internal seams are included. Case shipping weights include packaging.

The fork has a flared heel with two pressed grooves, a dipped shoulder and four separate tapered tines. The spreader has a recessed teardrop border and a rounded blade. Its original product link described a commercial roller pan. The replacement example matches the handheld use of the existing ID. The listed 5/8 inch handle width and 3 5/8 inch handle length guided its proportions. A local blade width of 1/2 inch gives a wider overall footprint once the offset and rounded tip are included.

## Using the contact points

```python
import roboassets as ra

tool = ra.reference("dinner_fork")
points = ra.Place("fork", tool).interaction_points()
print(points["tines"], points["grasp_left"], points["grasp_right"])

trial = ra.ParallelGrip().bind(tool)
frames = trial.cycle()
assert frames[280].state == "holding"
assert frames[-1].state == "released"
trial.reset()

slot = "drawers_2__drawer_2_bottom__m124_m80"
room = ra.kitchen(304573, density="everyday", swaps={slot: "butter_spreader"})
print(room.recipe())
```

[Inspect this drawer](http://localhost:3019/kitchens/?seed=304573&density=everyday&swap.drawers_2__drawer_2_bottom__m124_m80=butter_spreader&focus=drawers_2__drawer_2_bottom__m124_m80). The grip sites sit along the parallel edges of a 12 mm length near balance. A 12 mm tall pad centered on each point clears the resting surface by about 0.17 mm on the fork and 0.60 mm on the spreader. Check actual finger geometry, pose error and clearance before using a different gripper.

The Studio grip test estimates vertical holding force along a guide. The separate MuJoCo check uses a free payload and two servo-driven pads, with friction carrying the load. Both tools rose about 80 mm and landed after release. In the [drawer transport](../examples/run_kitchen_tasks.py), the fork rose 427 mm from its initial height, maintained contact with both jaws for 2.6 s above the starting surface and settled within 0.1 mm of its target. Repeating the path with open jaws left the fork in place.

## Lift the free tools

Use [check_tool_lift.py](../examples/check_tool_lift.py) with MuJoCo to check 25 tools. Both 12 × 12 mm pad faces have a nominal sliding friction coefficient of 0.8. Each closing actuator is limited to 10 N, including on tapered handles. The solver uses an elliptic friction cone, a 0.5 ms step and a friction impedance ratio of 100 to limit drift under torque.

```sh
python examples/check_tool_lift.py dinner_fork butter_spreader
python examples/check_tool_lift.py pizza_wheel --force 0.1
python examples/check_tool_lift.py
```

The [results](reviews/tool-lifts.csv) give the two closing actuator loads at the top, the change in orientation and the largest position error on any axis after lifting or returning. All 25 models reached the 80 mm target within 0.31 mm and landed within 0.18 mm. At 0.1 N per jaw the OXO wheel stayed on the table. These are simulation results for the stated settings. A different gripper, surface or pose can change the outcome.

## What each format preserves

- The visual GLB and the native renderer use curved steel surfaces. Studio and the offline browser include inline L1 native files. The default `ra.load` uses a faster L0 box. Use `ra.simulation_asset`, `ra.reference` or `ra.load(name, fidelity="L1")` for detailed contact.
- L1 and MuJoCo use the same tapered sections. They follow the bend and the open spaces between tines. Each section flattens the small grooves across its width. Studio displays their outer surfaces. **Drop test** still uses the simple envelope.
- Primitive exports for URDF, SDF and USD approximate these sections with short boxes. Neither model simulates elastic bending, piercing food or transferring a spread.
- The [model checksums](reviews/flatware.csv) identify the two revised downloads. The [photo ledger](reviews/flatware-photos.csv) records the exact image URLs, hashes and comparison scope. Reference photographs stay outside the asset packs.

## Verification and replay

The silhouette check used a brightness threshold on the white backgrounds of the supplier photographs. After fitting the camera to each pose, the score measures intersection over union of the projected outlines. The fork scored 94.1% in the upper view and 91.0% from the side. The spreader scored 94.9% after mirroring to match the table orientation. Camera fitting and threshold choice affect these scores. They measure outline agreement only.

The placement review covered 1,340 drawer choices, 400 table placements and 65 counter placements across 150 kitchen plans. All fit within the supporting parts. The smallest edge margin was 44.8 mm. The [automated tests](../tests/test_flatware.py) check the marker distance to the mesh, balance and support, the two simulation paths, contact geometry and the published Studio sections.

Saved inline models with the earlier rectangular parts still render with their original shapes. Recipes that only identify catalog IDs use the installed definitions. For the exact earlier packs and kitchen playback use the [previous RoboAssets revision](https://github.com/RoboGoGoGo/RoboAssets/tree/4cb6162b2565eac256950b481d9aad088380d261) together with its assets.
