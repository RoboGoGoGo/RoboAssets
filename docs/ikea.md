# IKEA assortment

[Full SKU inventory](ikea.csv) · [Local Studio](http://127.0.0.1:3019/?q=ikea+assortment&sort=latest)

All 2,390 remaining product IDs in the saved IKEA US listings have a model, native file and preview. The saved listings span 251 categories and 3,390 unique SKUs. Earlier releases cover 1,000 of these SKUs. Each number below identifies one additional SKU. These are original procedural approximations. The source links refer to the US listings at collection time. They do not establish current availability or coverage of the worldwide range.

## 386 revised models

The [revision report](ikea-review.csv) covers the 146 products that previously repeated another GLB and the 275 without recorded dimensions. The two groups overlap by 35 products. All 386 GLBs changed. Of those, 338 now use a different base recipe. The other 2,004 GLBs retained their original bytes.

Each pair below shows the previous model on the left and the revision on the right. Each preview is framed separately. See the report for measurements in millimetres, finishes, source links and SHA-256 hashes of both GLBs.

![Sixteen comparisons including floor lamps, an adjustable desk frame, a corkscrew and an apple toy](ikea/revisions.jpg)

The report identifies which model axes use listing measurements or measurement drawings. It links 32 drawings. Of the revised products, 115 have evidence for all three axes, 76 have evidence for one or two axes and 195 still rely entirely on estimated dimensions. A drawing or measurement may describe the representative piece of a set. The revision includes simplified assemblies and static details, including the carousel inside the SEKTION corner cabinet.

## What varies

The batch uses 867 base recipes, including 537 from earlier models. Counting sizes, part positions and profiles gives 2,206 layouts within this release. Of these, 2,139 have a layout absent from the earlier textured collection. All 2,390 GLBs are byte-distinct. A size change can produce another layout from the same base recipe, and finish variants can share one layout.

The [inventory](ikea.csv) identifies the base recipe, earlier matching layout and identical GLB where applicable. Layout comparison uses the sizes, centers and profiles of visible parts at rest. The finish column records the target finish. Some parts retain the original material, including transparent walls, mirror faces and screens. The possible set flag marks 781 listings and uses the combination SKU prefix and listing wording. A set can be represented by one piece or a simplified assembly. Check the reference link before relying on component count, appearance or configuration.

Listing dimensions in the CSV are rounded millimetres inferred from published dimensions used in fitting. Empty axes are estimated. The inventory uses three listing dimensions for 1,228 entries, two for 649, one for 318 and estimates all three for 195. Model dimensions include protrusions at rest. Some listings describe a whole set or a different orientation, so a product can differ from its modeled measurements. Colors and material maps are approximations. Masses are estimates based on the family, moving parts or shipping weight. The models have direct source links (Q1). Photographic fidelity and task performance have not been independently verified.

## Interaction

The 400 articulated fixtures have 1,227 joints, including 636 drawers, 406 hinged doors, 72 sliding panels, 45 baskets and 25 lift desktops. In Studio select **Motion preview** or use the native GGG model for robot simulation. Movable items have simplified collision envelopes. Fixtures report mass for moving links only. Joint limits, handles, resistance and damping are estimates.

GLBs show the rest pose in metres with Y up. The ZIP index gives the joint definitions and node names. Native GGG uses metres with Z up. Open `inventory.csv` inside a ZIP for the local file paths. Gallery numbers span all twelve archives.

## Downloads

| Gallery | Contents | Archive |
| --- | --- | --- |
| [1–200](#ikea01) | Lighting, seating, tables and cups | [ZIP · 32.0 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea01-0.21.0.zip) |
| [201–400](#ikea02) | Glassware, cookware and planters | [ZIP · 25.9 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea02-0.21.0.zip) |
| [401–600](#ikea03) | Bath, organizers and racks | [ZIP · 25.2 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea03-0.21.0.zip) |
| [601–800](#ikea04) | Decor, candles and workstations | [ZIP · 45.8 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea04-0.21.0.zip) |
| [801–1000](#ikea05) | Shelves, cabinets and beds | [ZIP · 42.7 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea05-0.21.0.zip) |
| [1001–1200](#ikea06) | Outdoor furniture and kitchen equipment | [ZIP · 33.4 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea06-0.21.0.zip) |
| [1201–1400](#ikea07) | Electronics, fittings and containers | [ZIP · 39.7 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea07-0.21.0.zip) |
| [1401–1600](#ikea08) | Food storage, dishes and baking | [ZIP · 25.7 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea08-0.21.0.zip) |
| [1601–1800](#ikea09) | Utensils, laundry and toys | [ZIP · 33.1 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea09-0.21.0.zip) |
| [1801–2000](#ikea10) | Children’s furniture, wardrobes and sinks | [ZIP · 37.8 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea10-0.21.0.zip) |
| [2001–2200](#ikea11) | Vanities, media units and cabinetry | [ZIP · 41.2 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea11-0.21.0.zip) |
| [2201–2390](#ikea12) | Appliances, storage systems and desks | [ZIP · 26.9 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea12-0.21.0.zip) |

## ikea01

**1–200 · Lighting, seating, tables and cups** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea01-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea01)

![Lighting, seating, tables and cups](ikea/ikea01.jpg)

SHA-256 `ebd5deb1f2b6dcb299dfd85748867a77d4c158cf3a4dbd891fdb2335a97e61bd`

## ikea02

**201–400 · Glassware, cookware and planters** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea02-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea02)

![Glassware, cookware and planters](ikea/ikea02.jpg)

SHA-256 `b6f69e47f04765fc90e254ca5e237be61918cf4279d867963cddd79aa5c5e93a`

## ikea03

**401–600 · Bath, organizers and racks** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea03-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea03)

![Bath, organizers and racks](ikea/ikea03.jpg)

SHA-256 `ee3b09810d4af33c4263f2bb62d80a4f3e52f8935dfa629b4eba781abd696e4c`

## ikea04

**601–800 · Decor, candles and workstations** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea04-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea04)

![Decor, candles and workstations](ikea/ikea04.jpg)

SHA-256 `13cad6a6bd165b6dbc387d5789c383a1991c606005d33b39b600935be5c19afe`

## ikea05

**801–1000 · Shelves, cabinets and beds** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea05-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea05)

![Shelves, cabinets and beds](ikea/ikea05.jpg)

SHA-256 `8490c32eed12619456b694ccdea23fbea1e9126fe80a31cd97a0c34274a22d7c`

## ikea06

**1001–1200 · Outdoor furniture and kitchen equipment** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea06-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea06)

![Outdoor furniture and kitchen equipment](ikea/ikea06.jpg)

SHA-256 `ea1b0d785beddf2d79a9bdafe9284bff819b2db8411b7e7f5372f9354358abc4`

## ikea07

**1201–1400 · Electronics, fittings and containers** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea07-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea07)

![Electronics, fittings and containers](ikea/ikea07.jpg)

SHA-256 `425be15ca2934cb16a522d9c87ce87de034c8e9fc57583cc285d889ecc068181`

## ikea08

**1401–1600 · Food storage, dishes and baking** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea08-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea08)

![Food storage, dishes and baking](ikea/ikea08.jpg)

SHA-256 `21f481494f294df0e0c6a2a97c6f3ee66e8438221e0ba2100151e4af592f5d8c`

## ikea09

**1601–1800 · Utensils, laundry and toys** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea09-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea09)

![Utensils, laundry and toys](ikea/ikea09.jpg)

SHA-256 `3496006ee9bf7aa70acf173327eb2f22f3072acfbc50ecd0d9c6c34f22d35a9c`

## ikea10

**1801–2000 · Children’s furniture, wardrobes and sinks** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea10-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea10)

![Children’s furniture, wardrobes and sinks](ikea/ikea10.jpg)

SHA-256 `ae5f7c9b4f61d78c74321514f024420127cd34b4d94e3e2bd366a9e7413c196d`

## ikea11

**2001–2200 · Vanities, media units and cabinetry** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea11-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea11)

![Vanities, media units and cabinetry](ikea/ikea11.jpg)

SHA-256 `7da4f88f320c5f2b3d1095adf7a4e324fc6fe6a53aeb3c637a88b9702a2b5506`

## ikea12

**2201–2390 · Appliances, storage systems and desks** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea12-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea12)

![Appliances, storage systems and desks](ikea/ikea12.jpg)

SHA-256 `73baee1372eff2d347ffa517019d513df18f861bc7769adfc38136426da791c2`
