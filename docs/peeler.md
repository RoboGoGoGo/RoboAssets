# VARDAGEN potato peeler

[Inspect the free tool](http://localhost:3019/?id=ikea_00578322) or [swap the five peelers on a prep counter](http://localhost:3019/kitchens/?seed=6648&density=everyday&swap.pbr_swivel_peeler=ikea_00578322&focus=pbr_swivel_peeler). Choose **Peel test** and **Draw peeler**. Scrub the time slider to inspect how the skin passes through the slot. The orange control at the bottom is the timeline. The blade angle is measured relative to the handle.

![Earlier whisk-shaped model and new VARDAGEN peeler at the same scale, enlarged side profile and three frames of the peel test](reviews/peeler.webp)

Compare the [OXO swivel peeler on a carrot](swivel-peeler.md), the [side-facing VÄRDEFULL on a sweet potato](vardefull-peeler.md) or try the [transverse OXO Y peeler on a cucumber](y-peeler.md).

## Choose by object type

```python
import roboassets as ra

ids = ra.variants_for("peeler", max_mass_g=40, max_size_mm=(28, 180, 18))
assert ids == ("ikea_00578322",)
tool = ra.load_variant("peeler", ids[0], fidelity="L1")
info = ra.model_info(tool.name)
print(info["blade"], info["mechanism"])
rig = ra.load_variant("peeler", ids[0], fidelity="L2")
```

Each peeler fits 45 prep counters and two positions in each of 335 drawer units across the 150 kitchen plans. Household selections keep their previous order. The minimum margins from axis-aligned bounds in the local cabinet frame were 81.8 mm to a counter edge, 46 mm to other loose countertop objects, 32 mm to cabinet parts during drawer travel and 12.65 mm to adjacent drawer contents. These checks describe the supplied sizes.

## Construction and scale

[IKEA Canada](https://www.ikea.com/ca/en/p/vardagen-potato-peeler-00578322/) lists article 005.783.22 at 18 cm. The [US listing](https://www.ikea.com/us/en/p/vardagen-potato-peeler-00578322/) specifies stainless steel and a tip for removing eyes. The rounded US measurement of 178 mm remains in the historical listing field. The model uses 180 mm along +Y. Width, height, sheet thickness, mass and spindle travel are estimates.

- The earlier 685.1 mm whisk used the wrong recipe. This repair keeps the product ID and a decoder for the earlier geometry. The comparison shows both at one scale.
- Two tapered rails form one folded handle. A riveted spindle passes through two pierced ends. The dished blade has two opposed lips, an open 4.98 × 50 mm slot and a tapered point. The resting envelope is 27.32 × 180 × 16.9 mm. The three steel shells give about 26 g at 7.8 g/cm³.
- The two grip points span 22.84 mm across the handle, 75 mm from the butt. The `edge` and `tip` sites locate the working end. Two moving pads lifted the free tool 79.99 mm and returned it within 0.04 mm of its starting position. The native drop test releases from 10 mm.
- **GGG** gives a free tool with a fixed blade and 1,164 convex contact pieces at L1. **Swivel GGG** gives a fixed handle with one passive joint at L2. The pin and blade rotate together. The fixture tests one direction, from 0 to 25°. The smallest visible running gaps were 0.25 mm at the spindle and 0.72 mm at the blade over 51 poses. The simplified fixture contacts leave the slot open. A 4.7 × 47 mm gauge passes through both the free contact envelope and the visible slot.

The [three VARDAGEN reference views](reviews/peeler-photos.csv) cover the overall shape, handle and in-hand orientation. The fitted front silhouette overlaps the photo mask by 81.3% and its filled outline by 96.8%. White reflections obscure a blade lip and the inside of the handle. The [review record](reviews/peeler.csv) includes the file checksums. The six native camera views matched the corresponding GLB renders.

## Guided draw

The [example](../examples/guide_peel.py) loads the L2 tool. A level guide moves the handle along a 115 mm radius arc over a stationary [Russet Burbank potato](http://localhost:3019/?id=potato&variant=russet_burbank). The guide applies a torsional preload. Its force limit is 2 N. A 40 × 11 × 0.7 mm strip is pre-cut, held at one end and free to bend at 31 hinges. The contact mesh follows the cutting lips. MuJoCo solves lift and bending at 10 kHz. Studio loads the potato on demand and uses a separate copy of the skin for the strip. The rounded visible edges sit inside the rectangular contact sections.

The selected run drew 33 mm in 0.65 s. The blade turned from 20.9° to 4.9°. Peak tip rise was 8.69 mm and maximum contact penetration was 0.029 mm. The peak simulated guide force of 0.045 N applies only to this separated strip. All 20 combinations of five guide stiffnesses and four friction coefficients completed the draw. The fixture omits fracture, adhesion, eye removal and motion of the potato. Neither the extra spring nor the guide is part of the ordinary model.

Run `python examples/guide_peel.py` to regenerate all three 87-frame replays and their fixed-handle files. Use `python -m pytest tests/test_peeler.py` to check the slot, bearing clearance, native travel, reset and guided draw.
