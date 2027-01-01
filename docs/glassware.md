# Picardie drinking glasses

Open the [200 ml tumbler](http://localhost:3019/?id=picardie_675) or the [500 ml highball](http://localhost:3019/?id=picardie_highball). Try **Collision shapes**, rotate above the rim and look down into the glass. **View in kitchen** places that exact size on a shelf. Both pages give the nominal rating and the calculated volume to the rim. Resizing the glass changes the modeled volume with the cube of the scale.

![Six Picardie size and tint presets at a common scale, with individually enlarged views into the glasses below](reviews/glassware.webp)

These are six revisions of one existing design. The upper row uses a common scale. The lower views show each interior separately. The WebGL and RGB-D views use a continuous pressed shell, nine flutes with rounded shoulders, a rolled lip, a thick heel and a recessed foot. The [manufacturer's catalog, pages 12 and 18](https://theactiongroup.net/wp-content/uploads/2024/07/Duralex-2024-Catalog-compressed.pdf#page=7) and [product photographs](reviews/glassware.csv) informed the dimensions and shape. The 130 ml reference measures 69 mm across. This model keeps its earlier 70 mm diameter for placement compatibility.

## Which numbers to use

```python
import roboassets as ra

name = "picardie_675"
info = ra.model_info(name)
print(info["nominal_ml"], info["interior_ml"])  # 200, 204.4
print(info["grip_width_mm"], info["grip_height_mm"])  # 66.906, 52.06
glass = ra.load(name, fidelity="L1")
lift = ra.ParallelGrip(opening=0.085).bind(glass)
assert lift.cycle()[280].state == "holding"
lift.reset()
```

- The nominal rating identifies the reference size. The simulated interior integrates the polygonal cross sections from floor to lip. Leave headroom for motion.
- L0 retains a coarse external cylinder. Use L1 for the open rigid body and L3 for the matching vessel in `LiquidScene`. Studio's GGG download includes the L1 profile.
- Grip widths, dimensions, masses and IDs are unchanged. The grip heights follow the new tapered walls. Resolve the named sites again if you use an earlier hand pose.
- The [retail download](retail-0.21.0.zip) contains the current visual meshes and L0 native files. Studio uses the same meshes with L1 native downloads. For older recorded poses, the [earlier retail archive](https://github.com/RoboGoGoGo/RoboAssets/blob/4cc2660d31d612663e9b94908d4810bef1a12590/docs/retail-0.21.0.zip) retains the former shape and contacts.
- The 24-sided contact hull follows the walls and floor. It omits the fine fluting and shallow underside recess. Mass, thickness and profiles are estimates. Transparency uses a coverage map, with no optical refraction. Stacking tolerances, impact damage and heat resistance have not been validated.

## Check the motion

The [inspection table](reviews/glassware.csv) records the source, measurements, contact heights and SHA-256 digests for each model. The model tests check guided lifting, release, a free probe settling on the inner floor, and a short hold and tip with particles.

Choose **Pour water** in Models to [inspect each recorded pour](water.md). With the fast RoboPhysics kernels installed, the [pour example](../examples/pour_glass.py) checks all sizes against a free receiving bowl. An ideal hand holds the source for a second, lifts it and tips it over the bowl. Only the glass follows a prescribed path. The script checks particle counts after complete steps and reports how much reached the bowl. Its contact margin and pressure bound apply to this demonstration only.

The fill height sets a particle grid with a clearance at each wall. The starting particle volume can be much smaller than the nominal rating. Transfer amounts depend on grid spacing and motion. Abrupt torque on a free glass after a long hold can exceed the solver's stability limits.

```sh
python -m pytest -q tests/test_glassware.py tests/test_consumer.py -k 'glass or picardie'
python examples/pour_glass.py all
```
