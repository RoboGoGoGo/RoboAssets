# Balloon whisks

Choose [OXO Good Grips](http://localhost:3019/?id=pbr_balloon_whisk) or [IKEA KONCIS](http://localhost:3019/?id=pbr_koncis_whisk) in Models. Use **Grip test** for a lift or **Whisk water** for a guided mixing motion. Swap the [OXO](http://localhost:3019/kitchens/?seed=294490&density=everyday&swap.pbr_balloon_whisk=pbr_balloon_whisk&focus=pbr_balloon_whisk) for the [KONCIS](http://localhost:3019/kitchens/?seed=294490&density=everyday&swap.pbr_balloon_whisk=pbr_koncis_whisk&focus=pbr_balloon_whisk) on the same prep counter.

![Earlier and updated whisks at a common scale, side views and three frames of the KONCIS replay](reviews/whisks.webp)

## Choose by fit

The two existing IDs share the object type `balloon_whisk`. The [VARDAGEN dough whisk](dough-whisk.md) has a separate type and a guided batter test. The length along the shaft differs slightly from the resting footprint because a whisk rests at an angle.

| Model | Shaft to tip | Resting bounds in mm | Estimated mass | Grip span | Grip center above counter |
| --- | ---: | --- | ---: | ---: | ---: |
| OXO 74291 | 279.4 mm | 66.15 × 278.49 × 66.49 | 94 g | 21.72 mm | 21.38 mm |
| KONCIS 505.781.93 | 304.8 mm | 76.78 × 303.98 × 75.38 | 78 g | 19.56 mm | 22.43 mm |

```python
import roboassets as ra

choices = ra.variants_for("balloon_whisk", max_size_mm=(80, 310, 80), grasp_mm=(0, 20))
assert choices == ("pbr_koncis_whisk",)
tool = ra.load_variant("balloon_whisk", choices[0], fidelity="L1")
info = ra.model_info(choices[0])
print(info["grip_points_mm"], info["wires"]["crown_mm"])
print(info["wires"]["axis"])  # Unit vector from the handle toward the whisk tip
```

- [OXO](https://www.oxo.com/11-in-balloon-whisk.html) lists 11 inches and shows a teardrop grip. The two transverse measurements on that page differ substantially. A [second listing for 74291](https://www.webstaurantstore.com/oxo-good-grips-11-1-2-balloon-whip-whisk-with-rubber-handle-74291/29774291.html) gives 11½ inches by 2½ inches. The model uses OXO's 11-inch length and an estimated width from [product photographs](https://www.oxouk.com/products/11-balloon-whisk-2/). The former model had a hanging loop and straight grip.
- [IKEA US](https://www.ikea.com/us/en/p/koncis-whisk-stainless-steel-50578193/) lists a 12-inch whisk. The revised tool has a narrow rolled handle, a long neck and seven round bows. The old version stood vertically on its handle. Both now rest on a handle and two wires. Widths, wire gauges, loop spacing, masses, rigidity and finishes are estimates. Package measurements only served as cross-checks.

The [photo register](reviews/whisks-photos.csv) identifies eleven reference views. Each front view has one fitted camera and one uniform pixels-per-millimetre scale. The filled outer contours overlap the reference masks by 96.4% and 95.8%, respectively. The handle and ferrule regions score 96.4% and 97.5%. Including every gap gives lower overlaps of 67.3% and 55.6%. Individual wire paths and reflections are approximate. The [model register](reviews/whisks.csv) includes the GLB and native L1 checksums. No reference photographs ship with the models.

## Contact and placement

The OXO uses ten 1.21 mm wire loops. The KONCIS uses seven 1.52 mm loops. Each bow runs from its socket over a staggered crown to the opposite socket. The narrowest measured wire clearances in the two collision cages are 0.688 and 0.328 mm. A 6 mm rod fits through opposite gaps and a 50 mm sphere fits inside each cage. Both the displayed shells and the L1 contact shapes pass these checks. The wires and grips stay rigid.

L1 uses 792 and 451 convex sections. The OXO uses an equivalent wall in its soft grip to approximate balance in the uniform-density solver. The two grip sites sit on the OXO's steel band near the balance point and on the lower KONCIS handle. With free payloads and 12 mm square friction pads, an 80 mm lift raised the two bodies by 79.98 and 79.85 mm respectively at about 7.9 N per pad. Both returned to the work surface. The separate `crown` action point belongs to the longest bow. It is available through `Place.interaction_points()`.

Both tools fit 90 prep positions, 80 shared utensil positions and 335 drawer positions across the 150 plans. The drawer grips face the front. During full drawer travel the tightest wall clearance is 32 mm. The nearest neighbor leaves 18.75 mm for OXO and 6.01 mm for KONCIS. Existing household cycles keep their original choices. Selecting the alternative changes the model at the same placement.

Use L1 for wire contacts. L0 and primitive-only exports give coarser contacts. Pinned earlier GGG recipes keep their original bodies. The original fit of products once derived from a whisk stays available for compatibility. These updates count as two repairs.

## Water motion

[Water replay controls and export instructions](water.md) cover the shared format. The [example](../examples/whisk_water.py) guides the tip through two 26 mm radius circles, inclines the handle 9° and alternates the axial rotation. The tool is guided. The mixing bowl can move. Each 2.6-second trial uses 13,000 solver steps and saves 131 frames.

| Trial | Initial fill | Final fill | Particles now on the opposite side | Share |
| --- | ---: | ---: | ---: | ---: |
| Free bowl, no whisk | 955 mL | 955 mL | 194 | 2.7% |
| OXO | 955 mL | 955 mL | 3,113 | 42.7% |
| KONCIS | 955 mL | 955 mL | 3,025 | 41.5% |

Of 7,640 particles, 344 start on the dividing plane. The readout follows the other 7,296 in the bowl's frame. It counts the ones currently on the opposite side and can decrease. The two colors identify the initial halves. The on-screen surface is smoothed. Readouts use the solver positions before the 0.25 mm replay rounding.

The contact margin is 1.2 mm. At 2.4 mm, the OXO picked up as much as 13 mL above the rim, with 6 mL still above it after 2.6 seconds. With more time that water drained back. The wider setting also changed the KONCIS result to 56.3% and the still bowl result to 7.1%. Particle spacing is 5 mm, larger than either wire diameter. This is a bulk-motion demonstration. It cannot rank whisk efficiency or predict foam, flexible-wire motion or the behavior of thick dough.

```sh
python examples/whisk_water.py pbr_balloon_whisk
python examples/whisk_water.py control
python -m pytest -q tests/test_whisks.py tests/test_ladles.py tests/test_flatware.py tests/test_water_replays.py
```
