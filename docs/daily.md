# 1,000 everyday products

[Full inventory](daily.csv) · [Browse in local Studio](http://127.0.0.1:3019/?q=daily+1000&sort=latest) · [Catalog](catalog.md#everyday-products)

Choose a category to enlarge its numbered gallery. Match the number to the CSV for the model ID, product link, estimated size and mass, file paths and GLB checksum. Each ZIP includes textured GLBs, native GGG files, 480 × 360 previews, a local inventory and attribution. GLB uses Y up and GGG uses Z up. Both use metres.

| Numbers | Gallery | Products | Distinct layouts | Download |
| --- | --- | ---: | ---: | --- |
| 1–160 | [Countertop appliances](catalog/countertop_appliances.jpg) | 160 | 160 | [appliances160.zip](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/appliances160-0.21.0.zip) |
| 161–320 | [Electronics](catalog/personal_electronics.jpg) | 160 | 159 | [electronics160.zip](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/electronics160-0.21.0.zip) |
| 321–520 | [Groceries](catalog/packaged_groceries.jpg) | 200 | 142 | [groceries200.zip](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/groceries200-0.21.0.zip) |
| 521–680 | [Tools](catalog/bench_tools.jpg) | 160 | 157 | [tools160.zip](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/tools160-0.21.0.zip) |
| 681–840 | [Bathroom products](catalog/bathroom_products.jpg) | 160 | 146 | [bath160.zip](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/bath160-0.21.0.zip) |
| 841–1000 | [Everyday household objects](catalog/household_goods.jpg) | 160 | 159 | [household160.zip](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/household160-0.21.0.zip) |

## What the counts mean

The six packs cover 1,000 separate product listings with 1,000 different GLB files. There are 923 distinct layouts comparing sizes, centers and profiles of visible parts. The CSV field `shared_layout_with` identifies the first match for each of the 77 repeats. For example, different flavors of the same packaged food can have the same shape. The 151 combinations of pack and form identify the procedural model families. Gallery items are scaled individually.

These are original approximations with estimated dimensions, colors, mass and simplified label artwork. The product references establish identity only. They do not establish dimensional accuracy or photographic fidelity. Each listing contributes one rigid object, including one representative item for a multipack. The `possible_set` flag identifies packaging clues in titles and may miss some sets. Each model has grasp and placement annotations and one simplified collision shape. Open containers can appear solid to the simulator. Switches, lids and drawers are fixed.

Load a model with `ra.load("pbr_dash_rapid_egg_cooker")`. To rebuild a pack from this checkout, run `python examples/export_retail.py --appliances160` followed by `npm --prefix studio run previews -- --appliances160`. Substitute the pack ID from the inventory for other categories.

## Countertop appliances

[Open in local Studio](http://127.0.0.1:3019/?q=appliances160&sort=latest) · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/appliances160-0.21.0.zip) · 32.5 MB

SHA-256 `87df2ec17ccda52c35855fc53a05acf39e8c8fd223517e9fdb5ec00488ea008b`

![Countertop appliances, items 1–160](catalog/countertop_appliances.jpg)

## Electronics

[Open in local Studio](http://127.0.0.1:3019/?q=electronics160&sort=latest) · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/electronics160-0.21.0.zip) · 33.9 MB

SHA-256 `2d3182c2355a8b6278ebc025afd9019688589e005f94edef79e93a1d1e63bb23`

![Electronics, items 161–320](catalog/personal_electronics.jpg)

## Groceries

[Open in local Studio](http://127.0.0.1:3019/?q=groceries200&sort=latest) · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/groceries200-0.21.0.zip) · 25.3 MB

SHA-256 `73e476bab6202e13ad00b12edc81570a3c736db66d255594f1615da0b0568d9b`

![Groceries, items 321–520](catalog/packaged_groceries.jpg)

## Tools

[Open in local Studio](http://127.0.0.1:3019/?q=tools160&sort=latest) · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/tools160-0.21.0.zip) · 31.6 MB

SHA-256 `7acd29ba2c71b7385064c625bf33995a4e8c47afbbe56415732f3d2b40953869`

![Tools, items 521–680](catalog/bench_tools.jpg)

## Bathroom products

[Open in local Studio](http://127.0.0.1:3019/?q=bath160&sort=latest) · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/bath160-0.21.0.zip) · 26.0 MB

SHA-256 `9393d33efe3e79481efbf78257399670d33818176b93290cff6723cb4a804f83`

![Bathroom products, items 681–840](catalog/bathroom_products.jpg)

## Everyday household objects

[Open in local Studio](http://127.0.0.1:3019/?q=household160&sort=latest) · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/household160-0.21.0.zip) · 31.3 MB

SHA-256 `776f37800ace223755e339b7d4aa561b470b8aec1b289407ca0c65a0322074d7`

![Everyday household objects, items 841–1000](catalog/household_goods.jpg)
