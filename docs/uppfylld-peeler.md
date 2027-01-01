# IKEA UPPFYLLD peeler

[Open the green peeler](http://localhost:3019/?id=ikea_40578259) and choose **Peel test** to watch the transverse blade follow a short [Royal Chantenay carrot](http://localhost:3019/?id=carrot&variant=royal_chantenay). Pause near 20 mm to see the strip at its highest point. The tip settles back onto the carrot at the end of the draw.

![Earlier tube and corrected Y-shaped tool at the same scale, enlarged side profile, and three frames of the guided carrot draw](reviews/uppfylld-peeler.webp)

## Choose by size and function

```python
import roboassets as ra

choices = ra.variants_for("peeler", max_size_mm=(60, 115, 15))
assert choices == ("ikea_40578259",)
key = choices[0]
free = ra.load_variant("peeler", key, fidelity="L1")
test = ra.load_variant("peeler", key, fidelity="L2")
info = ra.model_info(key)
print(info["interactions"], info["grip_points_mm"], info["blade"])
```

The green tool has a tapered grip with a through hole near the heel. It has no potato eye remover. For a Y-shaped peeler with that feature, use the [OXO Y peeler](y-peeler.md). Both pull toward the handle in local −Y. The green tool takes a 22.64 mm grip. The wider OXO takes 35.94 mm.

[Compare them at the same prep counter](http://localhost:3019/kitchens/?seed=6648&density=everyday&swap.pbr_swivel_peeler=ikea_40578259&focus=pbr_swivel_peeler). UPPFYLLD fits 45 counter and 670 drawer positions in the 150 kitchen plans. Its bounding box cleared counter edges by at least 89.99 mm, cutting boards by 54.19 mm, drawer walls by 32 mm and neighboring drawer items by 20.84 mm. These clearances apply to the original sizes and placements.

## Reference and scale

[IKEA Canada](https://www.ikea.com/ca/en/p/uppfylld-peeler-bright-green-40578259/) gives a length of 11.4 cm. The [US listing](https://www.ikea.com/us/en/p/uppfylld-peeler-bright-green-40578259/) rounds it to 4 inches. The previous model used the latter size and shared a straight peeler design. The rebuilt model is 114 mm long. Width of 59.62 mm and height of 14.2 mm are estimates from the product views and packaging envelope. The estimated 30 g mass is consistent with the modeled plastic and steel volumes. The listing reports packaged weight only.

The handle and yoke form one closed surface. It includes the rounded hanging eye, a shallow molded stamp, the parting line and two recessed sockets. A curved stainless pressing and two short pins move together. The frontal silhouette overlaps the reference by 97.7% including the openings, and 99.0% filling the outline row by row. See [seven reference views and hashes](reviews/peeler-photos.csv) and [the measured models](reviews/peeler.csv).

This corrects article 405.782.59 under its existing ID. Earlier L0 and L1 recipes pinned by checksum still load their original tube geometry.

## Physical checks

- **Grip**. Two 12 mm pads lifted the free tool 79.77 mm by friction, reaching 9.54 N per pad. The tool landed within 0.13 mm of its starting position on release. The two grip points are 44 mm from the heel and 7.1 mm above the worktop.
- **Openings**. The 469 convex contact pieces preserve the openings. On both collision and visible surfaces a 10.5 mm peg clears the hanging hole, a 39 × 4.12 mm gauge fits the blade slot and a 40 × 5.8 mm gauge passes under the yoke.
- **Swivel**. L2 clamps the handle. Both pins rotate with the blade about −X. The modeled travel is 25° between stops with no return spring. Across 51 positions the moving surfaces stayed at least 0.32 mm clear of the molded body.
- **Guided draw**. A fixture pulls the peeler 33 mm and loads the swivel. MuJoCo solves the pivot and 31 bends in a pre-cut 11 × 40 × 0.7 mm strip at 10 kHz. The blade moved from 17.5° to 7.7° from its first stop. Strip rise peaked at 5.72 mm, with a final tip height of 0.08 mm. The largest contact overlap across [20 trials](reviews/uppfylld-trials.csv) was 0.037 mm.

Studio verifies the GLB digest and fits a copy of the carrot to the 179 mm guide radius. Across 87 frames the fixed handle and yoke stayed at least 2.14 mm from the carrot surface and 1.40 mm from the skin strip. The strip is anchored at one end. The fixture models motion and contact. It omits skin fracture, cutting force and removal of a detached peel.

Run `python examples/guide_peel.py` to regenerate the five replays. Run `python -m pytest tests/test_peeler.py tests/test_flatware.py` to check travel, contact and release.
