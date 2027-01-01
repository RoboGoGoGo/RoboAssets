# OXO Good Grips Swivel Peeler

[Open the model](http://localhost:3019/?id=pbr_swivel_peeler) and choose **Peel test**. Scrub the draw to see a strip of [Bolero carrot](http://localhost:3019/?id=carrot&variant=bolero) ride over a pivoting blade. Exit the test to pick up the free tool or [compare peelers at the same prep counter](http://localhost:3019/kitchens/?seed=6648&density=everyday&swap.pbr_swivel_peeler=pbr_swivel_peeler&focus=pbr_swivel_peeler).

![Old and revised OXO models at the same scale, an enlarged side profile and three stages of the carrot draw](reviews/swivel-peeler.webp)

The [VÄRDEFULL](vardefull-peeler.md) also has a rear rail, but its cutting face sits on the side of the handle.

## Select and place

```python
import roboassets as ra

key = "pbr_swivel_peeler"
assert key in ra.variants_for("peeler", grasp_mm=(30, 33), max_size_mm=(32, 190, 26))
tool = ra.load_variant("peeler", key, fidelity="L1")
rig = ra.load_variant("peeler", key, fidelity="L2")
info = ra.model_info(key)
print(info["grip_points_mm"], info["blade"], info["mechanism"])
```

X runs across the handle, Y from the heel toward the potato eyer, and Z up from the counter. The model rests with the cutting face up. Its local pull axis is +X. Turn the tool over to draw it across produce. Compare the shorter [VARDAGEN](peeler.md) and the transverse [OXO Y peeler](y-peeler.md) before reusing a grip pose.

The stock size fits 45 counter and 670 drawer positions in the 150 kitchen plans. Its minimum clearances were 104 mm to a counter edge, 68.2 mm to a cutting board, 32 mm to a drawer panel and 36.25 mm to a neighboring utensil. Older checked GGG recipes for the original straight peeler still load the 220.5 mm body and 28 mm grip.

## Dimensions and evidence

Sources disagree on SKU 20081. [OXO US](https://www.oxo.com/swivel-peeler-349.html) gives 7 × 1 × 1 inches and [OXO UK](https://www.oxouk.com/products/kitchenware/tools-and-gadgets/peelers-choppers/swivel-peeler/) lists 18 × 2.5 × 2.5 cm. We used the 19 cm length in the [manufacturer's dimension image](https://www.oxouk.com/wp-content/uploads/GG_20081_Swivel-Peeler_Carousel_Dims_02_EN-e1754577921993.jpg). At that length the front photo gives a grip width of about 31.6 mm. The estimated 25.4 mm thickness follows the [East Bay listing](https://eastbayrestaurantsupply.com/products/oxo20081), which gives about 7.5 × 1.25 × 1 inches overall. The 82 g bare mass, grip texture, internal clearances, friction and pivot range are estimates.

The grip has 13 flexible-looking ribs on either side, a recessed hanging hole and an integral backing rail. Blind seats hold two short pins on a curved, double-edged steel blade. The split between the cutting edges is 4.98 × 52.08 mm. A cupped eyer terminates the rail. The [six reference images](reviews/peeler-photos.csv) cover the grip, blade, dimensions, overall shape and use. Front silhouette overlap was 92.1% for the foreground and 97.2% after filling each horizontal span. Both scores describe a single fitted view. The six native and GLB views had identical foreground masks. The [review record](reviews/peeler.csv) includes download checksums.

## Handling and use

- **GGG** gives the complete rigid tool with 646 convex contact pieces at L1. A 10 mm peg fits the hanging hole. A 47 × 4.71 × 5.6 mm gauge clears the blade slot and a 7 mm ball enters the eyer. In a free lift, two 12 mm pads raised the handle 79.93 mm and set it down within 0.03 mm of its starting location. There was no welded grip. The contact mesh keeps the flat underside continuous under the pads. Across 13 starting angles, the largest position error on any site after a 10 mm drop was under 0.001 mm.
- **Swivel GGG** fixes the handle and gives the blade a passive 25° joint at L2. Across 51 poses, the blade and pins stayed at least 0.286 mm from the frame. Grip ribs are rigid and the eyer has a contact point. The fixture omits eye removal.

**Peel test** guides the inverted handle through a 33 mm stroke. MuJoCo solves the passive joint and 31 bends in a pre-cut 11 × 40 × 0.7 mm skin strip at 10 kHz. The blade moved from 16.1° to 8.3° from its first stop, the tip of the strip rose 6.46 mm, and maximum simulated overlap was 0.030 mm. [All 20 friction and stiffness trials](reviews/swivel-peeler-trials.csv) completed the stroke.

Studio loads the carrot on demand, verifies its mesh digest and fits a copy of the surface to the fixture's 234 mm radius. Across all 87 frames the backing rail cleared the fitted carrot by at least 13.38 mm and the blade by 0.034 mm. A separate strip moves over the edge. The draw omits fracture, adhesion, free motion of the carrot and hand forces. It cannot predict the force needed to cut intact skin.

Run `python examples/guide_peel.py` to regenerate the recordings and `python -m pytest tests/test_peeler.py` to check the tooling, motion and earlier recipes.
