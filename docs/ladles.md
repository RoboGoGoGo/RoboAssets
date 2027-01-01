# Choosing a soup ladle

[Compare all three models](http://localhost:3019/?object=soup_ladle) or [inspect the VARDAGEN in a drawer](http://localhost:3019/kitchens/?seed=304522&density=everyday&swap.drawers_2__drawer_1_bottom__m86_0=ikea_40581474&focus=drawers_2__drawer_1_bottom__m86_0). These are repairs to three existing IDs. The two IKEA products previously shared the same construction.

![Earlier model, revised pressing and side profile for each ladle at one scale](reviews/ladles.webp)

| Model and dimension source | Resting width × length × height | Mass estimate | Grip span | Level volume |
| --- | --- | --- | --- | --- |
| [IKEA 365+ HJÄLTE 40580974](https://www.ikea.com/ca/en/p/ikea-365-hjaelte-soup-ladle-stainless-steel-black-40580974/) | 94.8 × 340 × 75.5 mm | 155 g | 15.5 mm | 149.0 mL |
| [OXO Good Grips 11283400](https://www.kohls.com/product/prd-4130921/oxo-good-grips-stainless-steel-ladle.jsp) | 105.4 × 323.85 × 78.64 mm | 214 g | 20.9 mm | 177.7 mL |
| [IKEA VARDAGEN 40581474](https://www.ikea.com/ca/en/p/vardagen-ladle-stainless-steel-beech-40581474/) | 90.5 × 330 × 71.01 mm | 144 g | 20.3 mm | 115.2 mL |

The IKEA lengths use the Canadian metric listings. The other axes, handle sections, wall gauges and bend angles are fitted to photographs. The HJÄLTE has a tapered grip with a metal eyelet. The OXO has a wide, flat shank, a ribbed grip and two pouring lips. The VARDAGEN has a round bowl and a steel collar on a beech handle with two rivets.

Kohl's lists the OXO at 12.75 × 4.15 × 3.1 inches. [WebstaurantStore](https://www.webstaurantstore.com/oxo-good-grips-6-oz-one-piece-stainless-steel-ladle-with-two-pour-spouts-and-black-handle-11283400/29711283400.html) lists 12.25 inches long, 4.25 inches wide and 6 US fl oz for the same part number. The model uses the complete three-axis listing. Its level volume agrees with the nominal 177.44 mL within 0.2%. A scoop may transfer much less. The computed volume integrates the inside of the visible steel shell up to the lowest edge when held level.

## Select by reach or grip

```python
import roboassets as ra

key = ra.pick_variant("soup_ladle", seed=8, grasp_mm=(0, 20))
tool = ra.load_variant("soup_ladle", key)
info = ra.model_info(key)
print(key, info["interior_ml"], info["grip_points_mm"])
print(info["rim_center_mm"], info["rim_normal"])

slot = "drawers_2__drawer_1_bottom__m86_0"
room = ra.kitchen(304522, density="everyday", swaps={slot: key})
print(room.recipe())
```

All three fit the same 335 drawer positions with handles facing the user. The original seven choices retain their order in the household cycle. Explicit swaps and the variant sampler can use the other two ladles. The closest clearance to drawer or cabinet parts along the slide was 32 mm, excluding the supporting bottom. The nearest neighboring tool was about 39.8 mm away.

## Contact and water

Use the **Grip test** control in Models for a guided vertical lift. A separate free-body MuJoCo test lifted all three about 80 mm between opposing pads and released them. L1 and MuJoCo use 186 convex sections per ladle, including five courses around the bowl. The collision rim omits the rounded top of the steel edge, less than 0.12 mm in vertical height. A 6 mm peg fits through every hanging hole. A 34 mm ball fits inside each bowl. L0 and the Studio drop test use envelopes. Portable primitive exports approximate the sections with short boxes.

Choose **Serve water** in Models to watch a [recorded transfer](water.md). With the fast RoboPhysics kernels available, run the [serving example](../examples/serve_ladle.py) to dip each tool into water, lift, transfer and pour into a second free bowl.

```bash
python examples/serve_ladle.py all
```

The handle follows a prescribed path. Both vessels are L3. The ladle remains an L1 rigid tool with a hollow interior. `LiquidScene` counts the particles inside a submerged ladle once, then checks the two vessels. During the pour, some water in the air counts as outside. Each step corrects wall crossings below the lip after the grid solver applies impulses. The example models water with 10 mm grid spacing. Thick soup, chunks, surface tension, grip slip and a robot controller are outside the example.

## Review and replay

The [reference ledger](reviews/ladles-photos.csv) covers nine product photographs. The projected outlines overlap the frontal reference silhouettes by 94.9%, 91.9% and 95.2% respectively, measured by intersection over union after camera fitting. This measures outline agreement only. It is sensitive to the background threshold, reflections and orientation. The [model ledger](reviews/ladles.csv) records dimensions and hashes for the Studio GLB and inline L1 downloads.

[Automated checks](../tests/test_ladles.py) cover connected, closed parts, clear openings, stable landing, grip height, drawer travel, capacity, nested volumes and saved files. The [free lift test](../tests/test_flatware.py) uses the same two pads as the fork and spreader. Earlier inline ladles and checksum-pinned recipes retain their original shapes. An unpinned kitchen recipe uses the installed model definitions and drawer orientations. Use the [prior revision](https://github.com/RoboGoGoGo/RoboAssets/tree/8e5bc7d4df1693ca6b5c37d52393163ec112bdc2) for its complete packs.
