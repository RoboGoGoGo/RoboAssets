# 1,000 everyday products

[Full inventory](daily.csv) · [Browse in local Studio](http://127.0.0.1:3019/?q=daily+1000&sort=latest) · [Catalog](catalog.md#everyday-products)

Choose a category to enlarge its numbered gallery. Match the number to the CSV for the model ID, product link, estimated size and mass, file paths and GLB checksum. Each ZIP includes textured GLBs, native GGG files, 480 × 360 previews, a local inventory and attribution. GLB uses Y up and GGG uses Z up. Both use metres.

| Numbers | Gallery | Products | Layouts counting size | Download |
| --- | --- | ---: | ---: | --- |
| 1–160 | [Countertop appliances](catalog/countertop_appliances.jpg) | 160 | 160 | [appliances160.zip](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/appliances160-0.21.0.zip) |
| 161–320 | [Electronics](catalog/personal_electronics.jpg) | 160 | 159 | [electronics160.zip](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/electronics160-0.21.0.zip) |
| 321–520 | [Groceries](catalog/packaged_groceries.jpg) | 200 | 142 | [groceries200.zip](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/groceries200-0.21.0.zip) |
| 521–680 | [Tools](catalog/bench_tools.jpg) | 160 | 157 | [tools160.zip](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/tools160-0.21.0.zip) |
| 681–840 | [Bathroom products](catalog/bathroom_products.jpg) | 160 | 146 | [bath160.zip](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/bath160-0.21.0.zip) |
| 841–1000 | [Everyday household objects](catalog/household_goods.jpg) | 160 | 159 | [household160.zip](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/household160-0.21.0.zip) |

## Charging products and stands

[Compare all 39 models before and after the rebuild](charging-review.jpg). Each pair shows the old preview on the left and the new one on the right. Look up its number in the [inventory](daily.csv) for the manufacturer's product page and the estimated dimensions. The gallery uses separate scales for each object.

| Product | Features to check in Studio |
| --- | --- |
| [Satechi Qi2 Trio](https://satechi.com/products/qi2-trio-wireless-charging-pad) | [244](http://localhost:3019/?sort=latest&id=pbr_satechi_qi2_trio_wireless_charging_pad) has a long dark base with two openings beneath the raised pads. |
| [Satechi Dock5](https://satechi.com/products/dock5-multi-device-charging-station) | [245](http://localhost:3019/?sort=latest&id=pbr_satechi_dock5_multi_device_charging_station) has five rounded dividers, four device slots and a separate charging area. |
| UGREEN MagFlow | Compare the pale blue panels on [170](http://localhost:3019/?sort=latest&id=pbr_ugreen_magflow_2_in_1_magnetic_wireless_charger_25w) and [171](http://localhost:3019/?sort=latest&id=pbr_ugreen_magflow_3_in_1_magnetic_wireless_charger_25w). Only the latter has a raised watch pad behind the phone. |
| Satechi ChargeView | The [240 W](http://localhost:3019/?sort=latest&id=pbr_satechi_chargeview_240w_desktop_charger) and [140 W](http://localhost:3019/?sort=latest&id=pbr_satechi_chargeview_140w_desktop_charger) versions have six and four USB-C sockets respectively. |

The review compared product photos with front and rear renders. Foldable products use a fixed open pose. Angles, dimensions in use, finishes and details hidden in the photos are estimates. Displays are static, and small markings, graphics and cables are simplified or omitted.

## Keypad comparison

The top row shows the original shared grid. The lower row shows the replacement models. From left to right, open the [Keychron B0 Max](http://localhost:3019/?sort=latest&id=pbr_keychron_b0_max_ultra_slim_wireless_number_pad_with), [Satechi Bluetooth Extended](http://localhost:3019/?sort=latest&id=pbr_satechi_bluetooth_extended_keypad) and [Satechi Slim Wireless](http://localhost:3019/?sort=latest&id=pbr_satechi_slim_wireless_keypad) in local Studio.

![Before and after rebuilding all three keypad layouts](keypad-comparison.jpg)

| Number | Product reference | Width × depth | Modeled controls |
| --- | --- | --- | --- |
| 163 | [Keychron B0 Max](https://www.keychron.com/products/keychron-b0-max-ultra-slim-wireless-number-pad-with-knob) | 106 × 128 mm | 26 keys including M1–M4, recessed key tops and a separate volume knob |
| 162 | [Satechi Bluetooth Extended](https://satechi.com/products/bluetooth-extended-keypad) | 147.3 × 114.3 mm | 34 keys with a separate navigation block, F13–F15 and inverted T arrows |
| 161 | [Satechi Slim Wireless](https://satechi.com/products/slim-wireless-keypad) | [79.4 × 114.3 mm](https://catalog.asbis.com/product/st-ksalkpm) | 18 keys with a wide zero, tall Enter and single-height plus |

The footprints use published sizes. The B0 Max body tapers from 11 mm to 5 mm above the feet. Its overall height including the knob is estimated. The three models approximate the key shapes, secondary markings and rear ports. The controls are fixed.

## What the counts mean

The six packs cover 1,000 product listings with 1,000 different GLB files. The [layout report](daily-layouts.csv) groups them into **255 layouts** after scaling each axis to unit length. For each visible part the audit compares its primitive type, profile, relative center and half extents to five decimal places. It ignores colors, label artwork and absolute dimensions. A match can reflect a common package, a scaled template or differences in surface detail that the part bounds cannot capture. Review the models against their source photos to tell these cases apart. Run `python examples/audit_daily.py` to rebuild the report.

Counting absolute sizes, centers and profiles gives 923 layouts. The CSV field `shared_layout_with` identifies the first match for each of the 77 repeats. For example, different flavors of the same packaged food can have the same shape. The 155 combinations of pack and form identify the procedural model families. Gallery items are scaled individually.

These are original approximations with estimated dimensions, colors, mass and simplified label artwork. The product references establish identity only. They do not establish dimensional accuracy or photographic fidelity. Each listing contributes one rigid object, including one representative item for a multipack. The `possible_set` flag identifies packaging clues in titles and may miss some sets. Each model has grasp and placement annotations and one simplified collision shape. Open containers can appear solid to the simulator. Switches, lids and drawers are fixed.

Load a model with `ra.load("pbr_dash_rapid_egg_cooker")`. To rebuild a pack from this checkout, run `python examples/export_retail.py --appliances160` followed by `npm --prefix studio run previews -- --appliances160`. Substitute the pack ID from the inventory for other categories.

## Countertop appliances

[Open in local Studio](http://127.0.0.1:3019/?q=appliances160&sort=latest) · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/appliances160-0.21.0.zip) · 32.5 MB

SHA-256 `87df2ec17ccda52c35855fc53a05acf39e8c8fd223517e9fdb5ec00488ea008b`

![Countertop appliances, items 1–160](catalog/countertop_appliances.jpg)

## Electronics

[Open in local Studio](http://127.0.0.1:3019/?q=electronics160&sort=latest) · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/electronics160-0.21.0.zip) · 38.8 MB

SHA-256 `15e5db03de81e77b57495775974891226224766b30ad2c69cd22a242676d8ca8`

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
