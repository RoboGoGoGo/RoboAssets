# Pizza cutters

Open the [OXO](http://localhost:3019/?id=pizza_wheel), [HAVSTULPAN](http://localhost:3019/?id=pbr_havstulpan_pizza_cutter) or [UPPFYLLD](http://localhost:3019/?id=ikea_20578260) in Models. Choose **Roll test**, then **Roll wheel**. Pause and drag the time slider to inspect the guard at the crust. Orbit to see the other side of the fork. Reset returns the wheel to the beginning. Exit restores the free tool.

![Three frames from Studio showing the offset OXO cutter approaching a seam, HAVSTULPAN in the middle and UPPFYLLD leaving it](reviews/pizza-wheels.webp)

## Choose a tool

These are repairs to three existing IDs. Each has its own grip surface, hanging hole, bearing, guard and ground bevel. Dimensions are in millimetres. The model rests flat with the handle at the negative Y end.

| Reference and scale | Width × length × height | Wheel diameter | Grip span | Eye diameter | Estimated mass |
| --- | --- | ---: | ---: | ---: | ---: |
| [OXO 26681](https://www.oxo.com/4-in-pizza-wheel.html), 4 in blade | 112.3 × 239.5 × 34 | 101.6 | 36.14 | 9.38 | 207 g |
| [IKEA HAVSTULPAN 306.190.19](https://www.ikea.com/us/en/p/havstulpan-pizza-cutter-stainless-steel-beech-30619019/), 8¾ in long | 96.52 × 222 × 20.14 | 96 | 27.24 | 7.22 | 130 g |
| [IKEA UPPFYLLD 205.782.60](https://www.ikea.com/us/en/p/uppfylld-pizza-cutter-off-white-20578260/), 7 in long | 72 × 178 × 12.7 | 72 | 25.44 | 12.24 | 48 g |

The OXO wheel sits off the grip axis. A flared guard separates the user's thumb from the wheel. The handle has raised lettering, thirteen lateral fins and a countersunk eye. HAVSTULPAN uses a curved beech grip, two pins and a rolled guard. Its right contact sits on the exposed steel tang. UPPFYLLD has a molded collar, a split fork and a tapered handle. The earlier UPPFYLLD model used the listed length for its blade diameter and stood nearly 400 mm tall. The revised model lies flat.

Use the model registry to choose by grip opening or mass. This example allows a maximum span of 28 mm and a mass below 100 g.

```python
import roboassets as ra

kind = "pizza_wheel"
keys = ra.variants_for(kind, interaction="roll", grasp_mm=(0, 28), max_mass_g=100)
assert keys == ("ikea_20578260",)
info = ra.model_info(kind, variant=keys[0])
assert info["blade"]["diameter_mm"] == 72
tool = ra.load_variant(kind, keys[0], fidelity="L1")
fixture = ra.load_variant(kind, keys[0], fidelity="L2")
grip = ra.ParallelGrip().bind(tool)
assert round(grip.span * 1000, 2) == 25.44
```

- **L1** carries the whole tool as one rigid body, with separate convex contact pieces around the eye and along the grip. Each model passed 335 drawer placement and travel screens across the 150 kitchen plans. The smallest screened clearance was 32 mm. The screen checks support and box clearance. A robot still needs a feasible approach and grasp.
- **L2** holds the handle and pins fixed and places the blade on a passive revolute joint called `wheel`. Use **Wheel GGG · Fixed handle** in Studio. The rig allows two turns from its initial stop. To reverse it, first move it off that stop. The `rim` site follows a point on the blade. Both levels use the same visible geometry. Scaling the handheld tool updates the dimensions in metadata and disables the stock roll test.
- **Clearances** were checked at 241 poses per wheel across both turns. Each visual blade remained at least 0.16 mm from the fixed parts. A peg 0.5 mm smaller in diameter than the eye cleared both the surface and the collision geometry. The native runtime uses a 72-sided rim with the axial inertia of a disk. The maximum radial difference from a true circle is below 0.05 mm. The MJCF fixture uses a cylinder.

## How the roll test works

[The test](../examples/guide_wheel.py) places the cutter on a 480 × 360 mm board. A horizontal guide pushes the handle and allows vertical settling under gravity. Contact supplies the torque on the unpowered blade. Two rigid halves, each 12 mm thick, can slide apart across a 0.24 mm pre-cut seam. The crust texture and toppings are visual details. The test measures rolling, side clearance and separation. It does not model dough fracture, sharpness, hand force or robot control.

| Cutter | Pizza diameter | Handle angle above board | Travel | Wheel rotation | Peak slip |
| --- | ---: | ---: | ---: | ---: | ---: |
| OXO | 290 mm | 29° | 371.58 mm | 419° | 0.149 mm |
| HAVSTULPAN | 260 mm | 34° | 339.50 mm | 405° | 0.161 mm |
| UPPFYLLD | 210 mm | 41° | 279.67 mm | 445° | 0.175 mm |

Studio plays the recorded 100 Hz samples at half speed. The solver runs at 4 kHz. Slip is the maximum absolute difference between handle travel and wheel radius times angle in radians. Across five board friction coefficients per product (0.16 to 0.98), peak slip stayed below 0.18 mm, peak solver overlap below 0.015 mm and guide error below 0.13 mm. With the handle lifted 22 mm, each blade stayed still and both halves remained in place. The coefficients, masses, bearing losses and clearances are estimates. There is no physical validation.

## Picking up a cutter

The [free tool test](flatware.md#lift-the-free-tools) uses two pads on the handle. At 10 N per closing actuator, the OXO, HAVSTULPAN and UPPFYLLD cutters reached 79.86, 79.85 and 79.70 mm respectively on an 80 mm lift. Each landed within 0.18 mm of the starting position on all three axes. The wheel's offset matters. A pair of pads can fit across the handle and still allow the tool to turn under its own weight.

A cutter on the counter can rest at a slight angle. UPPFYLLD rests on the grip and its raised stop. HAVSTULPAN rests on the beech handle, a pin and the steel guard. The [landing check](../tests/test_ladles.py) uses those contact points to predict the pose after a 10 mm drop. The OXO rests flat. All three landed within 0.03 mm of the predicted interaction points along each axis.

## Evidence and reproduction

The [photo log](reviews/pizza-wheels-photos.csv) records nine reference views. For one near-frontal image per tool, the projection fit varied camera rotation, translation, uniform scale and perspective while preserving model proportions. On an 800-pixel square canvas, the foreground masks overlapped the projected triangles by 95.7% for OXO, 98.3% for HAVSTULPAN and 98.5% for UPPFYLLD, measured by intersection over union. These views also informed the designs. The fit is sensitive to glare, shadows and segmentation. It does not establish hidden dimensions, optical material properties or physical accuracy.

See the [dimensions and file hashes](reviews/pizza-wheels.csv), [18 contact trials](reviews/pizza-wheels-trials.csv) and [regression tests](../tests/test_pizza_wheels.py). The previous L0 and L1 checksums still resolve to the original geometry. The native replay uses the asset package, without a scenario or robot dependency.

```sh
python examples/inspect_models.py pizza_wheel pbr_havstulpan_pizza_cutter ikea_20578260 --kitchens
python examples/guide_wheel.py
python -m pytest -q tests/test_pizza_wheels.py
```

The inspection command renders six views per model. The guide command uses MuJoCo and regenerates the three Studio recordings and fixed-handle downloads. Install the Studio dependencies for the renderer. The mesh clearance tests also use trimesh, python-fcl and rtree.
