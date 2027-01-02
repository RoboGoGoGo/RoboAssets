# Parallel grip and lift

[Start Studio](../studio/README.md#run-locally) · [Install RoboAssets](../README.md#install) · [Python example](#python) · [Restored product results](#restored-product-check)

Open the [280 mm rubber mallet](http://127.0.0.1:3019/?id=rubber_mallet_280mm) in Studio. Select **Grip test** below the 3D view, then **Lift**. The dark surfaces are the two contact pads. The orange blocks show their backs. Pause or drag the timeline to inspect a contact. **Reset grip test** rewinds the motion and keeps your settings. Exit to restore the regular viewer.

| Open | 10 N per jaw | 1 N per jaw |
| --- | --- | --- |
| ![Pads on either side of the handle](grip/open.png) | ![Mallet lifted with the pads](grip/holding.png) | ![Pads above the mallet after slipping](grip/lost.png) |

These Blender views use the released mesh and the simulated Studio pad poses. At the stock mass of 449 g, gravity pulls down with about 4.40 N. With pad friction 0.8 and body friction 0.89, the two pads can supply about 16.88 N at the higher setting and 1.69 N at the lower one. At 1 N per jaw the mallet stays on the floor.

## What to vary

- **Opening** sets the gap between the inner faces before closing. On a screened model, Studio starts at the widest checked opening up to 85 mm. Otherwise it starts at 85 mm and can suggest a gap with 10 mm of extra room. Check your actual gripper's range before using it.
- **Per jaw** sets normal force at each pad. The static minimum balances gravity. The object can still slip under acceleration.
- **Pad friction** combines with the body collider's friction by geometric mean. Adjust collider friction in **Customize size & materials** before a trial. Visual finish changes leave friction alone.
- **Lift** sets upward travel. Changing object scale multiplies the span by that factor and mass by its cube, as in the edited GGG file.

The default gripper opens up to 85 mm and applies 10 N per jaw for an 80 mm lift. It closes over 250 ms, lifts over 750 ms, holds for 400 ms, then releases. The solver uses a 5 ms step and an inelastic floor. The contact force opposes relative vertical slip and is limited to twice the force per jaw times the combined coefficient. Once the marked point slides past the edge of the 12 mm pad, contact is lost for that attempt.

## Find an eligible model

[Screen by grip span, weight and longest side](http://localhost:3019/?grip=85&mass=500&side=300) before opening a model. Grip spans use the same pair as Studio, including reviewed surface contacts. The filter excludes 1,000 scans whose guided lift uses a box. These native counts include each stocked size. A single Studio card can offer several sizes and head choices.

| Studio scope | Free objects with Drop test | Also offer Grip test | Searchable grip span |
| --- | ---: | ---: | ---: |
| [Active](http://127.0.0.1:3019/) | 10,949 | 8,964 | 8,079 |
| [Extended Models](http://127.0.0.1:3019/?reuse=extended) | 7,904 | 5,653 | 5,538 |
| Total | 18,853 | 14,617 | 13,617 |

Python lists 18,873 free bodies. Studio treats 20 of those as articulated robot or hand rigs. The remaining free objects need a distinct, level pair of grasp sites for the grip control to appear. A warning about a stock site gives its distance from the released mesh in millimetres.

The [stock filters](object-types.md#screen-models-by-size-mass-and-grip) check dimensions, mass and span. The [free tool lift](flatware.md#lift-the-free-tools) also tests finger contacts, torque and release for 25 kitchen tools in MuJoCo.

## Check the pad approach

Choose **Filters → Feature → Clear pad approach (85 mm)** to [see active matches](http://localhost:3019/?feature=pad_path). The card shows the starting opening. Grip span is the distance between the marked points after closing. For example, the [165 mm berry strainer](http://localhost:3019/?id=berry_strainer_165mm) has a 5.115 mm grip span. An 85 mm opening hits the rim. **Grip test** starts at 8.8 mm to clear it.

The [inspection report](reviews/pad-clearance.csv) records the visual GLB digest, span, free height below the pads, starting gap and signed first-contact offsets. Positive offsets mean early contact. A numeric opening in the [lookup](../src/roboassets/data/pad_paths.json) means both sides passed. Stock IDs and specimen keys have independent entries.

| Pool with a measured span up to 85 mm | Screened | Clear approach | Required a narrower opening |
| --- | ---: | ---: | ---: |
| Active stock | 3,682 | 2,567 | 83 |
| Extended stock | 534 | 231 | 10 |
| Whole-food variants | 93 | 90 | 0 |

The [screen](../examples/screen_pad_clearance.py) places an isolated stock model on a plane at the bottom of its visual mesh. The pads are 12 mm square, with 4 mm of rubber and 6 mm of backing. They descend vertically with a common horizontal closing axis through the two marks. Clipping triangles to the swept volume catches edges even if every vertex lies outside the pad footprint. The search skips obstructed gaps on a 0.1 mm grid, reserves 0.5 mm per side on descent and checks the first contact while closing. Both pads must clear the plane and land within 1 mm of their marks along the closing axis. A single opening in the report applies only to that gap. An overhang can interrupt the path at larger **or** smaller gaps.

All three broccoli stems fit the gripper by span, but their crowns obstruct descent. A different approach may work. The screen excludes the [HAVSTULPAN wheel](http://localhost:3019/?id=pbr_havstulpan_pizza_cutter) because one pad touches slightly over 1 mm early, even though the [free lift](reviews/tool-lifts.csv) succeeded. This geometric check cannot predict tilt, slipping, crush, nearby obstacles or arm reach. Scaling an asset invalidates the result.

With Studio prepared and the exchange extra installed, run the following commands from the module root. Use `--publish` after reviewing intentional changes to the meshes or grip sites.

```sh
python examples/screen_pad_clearance.py pbr_camping_mug berry_strainer_165mm specimen/calabrese
python examples/screen_pad_clearance.py --check
```

## Mesh contacts

Studio automatically uses mesh contacts on [1,845 Active presets](reviews/surface-grasps.csv). Of those, 1,708 had at least one stock point more than 1 mm from the mesh, 49 lacked a usable pair and 86 packaged groceries gained a shorter grip across the front and back. The [camping mug](http://localhost:3019/?id=pbr_camping_mug) has a 64 mm grip across the body. The reviewed points turn the closing axis by 90° so the pad can descend beside the handle. The original pair also lies on the surface, but the handle obstructs a straight approach. The wrapped butter stick now has both sites on the outer faces, 34 mm apart. The grater, tamper, herb stripper, zester, pastry blender and three servers use rays through their grips. Choose **Surface GGG** for the stock model with corrected sites. **GGG** and `ra.load` preserve the original release. In Python, use `ra.ParallelGrip().bind(ra.surface_grasp("face_cleanser"))` after importing `roboassets as ra`. The [HJÄLTE and VARDAGEN ladles](ladles.md), [IDEALISK ice-cream scoop](scoops.md), [VARDAGEN potato peeler](peeler.md), [both locking tongs](locking-tongs.md) and both IKEA pizza cutters now have stock contacts on their handles. `surface_grasp` still accepts those eight IDs and provides the previous site names. Other unlisted IDs raise `KeyError`.

[Reproduce the check](../tools/construction/surface_grasps.py) with a prepared Studio catalog, NumPy, trimesh and Numba. It intersects horizontal rays with the released triangles, favors the narrow axis and verifies both resulting sites against the mesh in millimetres. All pairs are within 0.01 mm and 597 fit an 85 mm opening. Width alone cannot establish a stable hold. Mass, friction, the collision envelope and visual geometry are unchanged.

For a slip in **Grip test**, the force suggestion accounts for the acceleration of the selected lift. It rounds the peak per-jaw demand up to the next whole newton within the 80 N control range. Test it on the [40 oz rice box](http://localhost:3019/?id=pbr_zatarain_s_dirty_rice_mix_40_0_oz). At 10 N the pads slip slightly during the 80 mm lift. At 11 N the guided model holds. This rigid-body check ignores package crushing, tipping, reachability and obstacles.

## Python

The [base install](../README.md#install) is sufficient. Bind the jaws to a loaded asset, then run the default two-second cycle. The timeline includes the initial pose at frame 0. Read frame 280 at 1.4 seconds to check the hold before release.

```python
import roboassets as ra

jaws = ra.ParallelGrip(opening=0.085, force=10, pad_friction=0.8)
trial = jaws.bind(ra.load("rubber_mallet_280mm"))
frames = trial.cycle(height=0.08)
print(trial.span, trial.capacity)  # metres and newtons
print(frames[280].state, frames[280].height)  # holding, 0.08 m
assert frames[-1].height == 0

trial.reset()
trial.step(gap=trial.span, lift=0)
for i in range(1, 101):
    frame = trial.step(gap=trial.span, lift=0.0001 * i)
print(frame.height, frame.friction_force)
trial.step(gap=jaws.opening, lift=0.01, squeeze=False)
```

Each step takes an absolute gap and carriage height in metres. Frames report seconds, metres, metres per second and the signed total vertical force from the pads in newtons. A new cycle resets the trial. The original asset stays unchanged. To test calibrated values, bind the result of `ra.apply_material`.

### Read the result

| Frame field | Meaning |
| --- | --- |
| `time` | Seconds since reset |
| `gap` | Distance between the inner pad faces in metres |
| `lift` and `height` | Vertical displacement of the carriage and object respectively, in metres |
| `velocity` | Vertical object speed with positive values upward, in m/s |
| `friction_force` | Signed vertical force from both pads in newtons |
| `state` | `open`, `blocked`, `holding`, `slipping`, `lost` or `released` |

If `trial.fits` is false, compare `trial.span` with `jaws.opening`. If the sites fit but the object stays on the floor, compare `trial.capacity` with `trial.mass * 9.81`. A load close to that limit may slip during acceleration. The `slipping` state records a position difference even if relative motion has since stopped. Use `trial.reset()` before trying to clamp again after a release or lost contact.

## Turning a cap in Python

```python
import roboassets as ra

cap = ra.ScrewCap("olive_oil")
weak = ra.ParallelGrip(force=1)
assert cap.step(0.5, grip=weak, steps=50) == 0
strong = ra.ParallelGrip(force=30)
cap.step(0.5, grip=strong, steps=2000)
assert cap.released
cap.reset()
```

All 198 presets in `ra.CLOSURES` support this Python operation. It uses the rim and does not require the paired body sites used for lifting. The optional `grip` argument limits torque and axial pull together. The jaws need to span the threaded rim, including on off-centre sprayers. For rim radius r, torque T and pull F, the combined tangential demand is √((T/r)² + F²). Both loads scale down together if the rim and pad friction cannot sustain that demand. The rim uses its own part friction. The existing thread, seal and damping model then advances with the transmitted loads. Omitting `grip` preserves direct load control.

## Interpretation

The lift models a vertically guided object with a single massive collider and a level pair of named sites (`grasp_left` and `grasp_right`, or `left_side` and `right_side`). It assumes both contacts are reachable. It does not solve approach collisions, finger clearance, tipping moments, deformation or grip damage. A head-heavy mallet can rotate in a real grasp. The markers represent contact patches only. Check the model's [review findings](reviews/real-products.md) for gaps between sites and the visual mesh. A simulated hold alone cannot validate a robot grasp.

### Restored product check

Under the default test settings, 1,813 of the [1,829 restored products](reviews/real-products.md) had a usable pair. Of these, 1,097 exceeded the opening, 700 followed the pads, 15 lost contact and one slipped within the pads. Of the 700 that followed, 271 had a recorded gap over 1 mm between a site and the visible mesh. These are baseline results with stock annotations. The mesh update supplies 12 of the 16 missing pairs.

Try the [Dash hand blender](http://127.0.0.1:3019/?id=pbr_dash_chef_series_hand_blender). At the same 10 N per jaw, a 20 mm lift tracks the pads. At 80 mm it slips about 1.22 mm. At 160 mm it loses contact. All three motions take 750 ms, so the longer lifts require more acceleration.

## Repeat the checks

With the [Python test dependencies](../pyproject.toml) installed and the [Studio catalog prepared](../studio/README.md#run-locally), run these commands from the RoboAssets checkout.

```sh
python -m pytest -q tests/test_grip.py tests/test_closures.py
(cd studio && node --experimental-strip-types --test tests/grip.test.mjs)
```

The [Python tests](../tests/test_grip.py) exercise force limits, release, reset, material changes and cap turning. The [Studio tests](../studio/tests/grip.test.mjs) check pad positions and edited properties, and repeat the default lift screen for the restored products.
