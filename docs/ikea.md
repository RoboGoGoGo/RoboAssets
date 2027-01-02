# IKEA assortment

[Full SKU inventory](ikea.csv) · [Interaction audit and repair queue](reviews/interaction-audit.md) · [Local Studio](http://127.0.0.1:3019/?q=ikea+assortment&sort=latest)

All 2,390 remaining product IDs in the saved IKEA US listings have a model, native file and preview. The saved listings span 251 categories and 3,390 unique SKUs. Earlier releases cover 1,000 of these SKUs. Each number below identifies one additional SKU. These are original procedural approximations. The source links refer to the US listings at collection time. They do not establish current availability or coverage of the worldwide range.

The [IDEALISK tea infuser](infuser.md), [VARDAGEN potato peeler](peeler.md), [VÄRDEFULL potato peeler](vardefull-peeler.md), [UPPFYLLD peeler](uppfylld-peeler.md) and [UPPFYLLD pizza cutter](pizza-wheels.md) have dedicated parts, named grips and working joints. Each keeps its original product ID.

## Photo review of 149 revised models

[Compare the revisions](reviews/README.md) · [Measurements, recipes, joints and hashes](reviews/ikea-149.csv)

The [catalog-wide audit](reviews/cc843ff.zip) exposed product substitutions and missed measurements. We compared 149 revised renders against product images. Of these models, 118 changed base recipe, 134 changed dimensions and 15 changed joint lists. These counts overlap. The SKATGÅS kit now includes a charging tray, the BILRESA controls and KLIPPBOK sensor have distinct housings and the long LAGKAPTEN / ALEX desk has two moving drawer banks. The BILRESA scroll wheel also appeared in the earlier review. A separate correction assigns the white BESTÅ unit S79047429 to the same product family as its oak finish.

Some approximations remain. Sink models omit drain traps. The VEVELSTAD frame shows slats without a mattress. The EKET leg shows one piece from the pack. Fabric, glass, printed patterns and finishes require further review. The comparisons document changes without certifying a photographic match.

## Earlier review of 386 models

The [revision report](ikea-review.csv) covers the 146 products that previously repeated another GLB and the 275 without recorded dimensions. The two groups overlap by 35 products. All 386 GLBs changed. Of those, 338 now use a different base recipe. The other 2,004 GLBs retained their original bytes in that pass.

Each pair below shows the previous model on the left and the revision on the right. Each preview is framed separately. See the report for measurements in millimetres, finishes, source links and SHA-256 hashes of both GLBs.

![Sixteen comparisons including floor lamps, an adjustable desk frame, a corkscrew and an apple toy](ikea/revisions.jpg)

The report identifies which model axes use listing measurements or measurement drawings. It links 32 drawings. Of the revised products, 115 have evidence for all three axes, 76 have evidence for one or two axes and 195 still rely entirely on estimated dimensions. A drawing or measurement may describe the representative piece of a set. The revision includes simplified assemblies and static details, including the carousel inside the SEKTION corner cabinet.

## What varies

The batch uses 947 base recipes, including 516 from earlier models. Counting sizes, part positions and profiles gives 2,212 layouts within this release. Of these, 2,150 have a layout absent from the earlier textured collection. All 2,390 GLBs are byte-distinct. A size change can produce another layout from the same base recipe, and finish variants can share one layout.

The [inventory](ikea.csv) identifies the base recipe, earlier matching layout and identical GLB where applicable. Layout comparison uses the sizes, centers and profiles of visible parts at rest. The finish column records the target finish. Some parts retain the original material, including transparent walls, mirror faces and screens. The possible set flag marks 781 listings and uses the combination SKU prefix and listing wording. A set can be represented by one piece or a simplified assembly. Check the reference link before relying on component count, appearance or configuration.

Listing dimensions in the CSV are rounded millimetres inferred from published dimensions used in fitting. Empty axes are estimated. The inventory uses three listing dimensions for 1,345 entries, two for 560, one for 290 and estimates all three for 195. Model dimensions include protrusions at rest. Some listings describe a whole set or a different orientation, so a product can differ from its modeled measurements. Colors and material maps are approximations. Masses are estimates based on the family, moving parts or shipping weight. The models have direct source links (Q1). Photographic fidelity and task performance have not been independently verified.

## Interaction

The [VARDAGEN potato peeler](peeler.md) keeps its free grip and adds a separate blade fixture. Choose **Peel test** to follow a guided draw under a pre-cut strip of potato skin.

The 400 articulated fixtures have 1,235 joints, including 635 drawers, 412 hinged doors, 72 sliding panels, 48 baskets and 25 lift desktops. In Studio select **Motion preview** or use the native GGG model for robot simulation. Movable items have simplified collision envelopes. Fixtures report mass for moving links only. Joint limits, handles, resistance and damping are estimates.

GLBs show the rest pose in metres with Y up. The ZIP index gives the joint definitions and node names. Native GGG uses metres with Z up. Open `inventory.csv` inside a ZIP for the local file paths. Gallery numbers span all twelve archives.

## Downloads

| Gallery | Contents | Archive |
| --- | --- | --- |
| [1–200](#ikea01) | Lighting, seating, tables and cups | [ZIP · 32.7 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea01-0.21.0.zip) |
| [201–400](#ikea02) | Glassware, cookware and planters | [ZIP · 31.6 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea02-0.21.0.zip) |
| [401–600](#ikea03) | Bath, organizers and racks | [ZIP · 25.9 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea03-0.21.0.zip) |
| [601–800](#ikea04) | Decor, candles and workstations | [ZIP · 45.0 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea04-0.21.0.zip) |
| [801–1000](#ikea05) | Shelves, cabinets and beds | [ZIP · 42.0 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea05-0.21.0.zip) |
| [1001–1200](#ikea06) | Outdoor furniture and kitchen equipment | [ZIP · 33.4 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea06-0.21.0.zip) |
| [1201–1400](#ikea07) | Electronics, fittings and containers | [ZIP · 38.2 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea07-0.21.0.zip) |
| [1401–1600](#ikea08) | Food storage, dishes and baking | [ZIP · 26.1 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea08-0.21.0.zip) |
| [1601–1800](#ikea09) | Utensils, laundry and toys | [ZIP · 34.1 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea09-0.21.0.zip) |
| [1801–2000](#ikea10) | Children’s furniture, wardrobes and sinks | [ZIP · 38.0 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea10-0.21.0.zip) |
| [2001–2200](#ikea11) | Vanities, media units and cabinetry | [ZIP · 41.2 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea11-0.21.0.zip) |
| [2201–2390](#ikea12) | Appliances, storage systems and desks | [ZIP · 26.9 MB](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea12-0.21.0.zip) |

## ikea01

**1–200 · Lighting, seating, tables and cups** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea01-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea01)

![Lighting, seating, tables and cups](ikea/ikea01.jpg)

SHA-256 `9eab08f1bbe13f9ca5208e90e2c20caa1510574750a7281884f0c4b3869331d2`

## ikea02

**201–400 · Glassware, cookware and planters** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea02-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea02)

![Glassware, cookware and planters](ikea/ikea02.jpg)

SHA-256 `9fd0b333bf8ceed58c11d82fc023947740b38a0a2451300e686c12ff42a84cce`

## ikea03

**401–600 · Bath, organizers and racks** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea03-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea03)

![Bath, organizers and racks](ikea/ikea03.jpg)

SHA-256 `675996e3b856237b5359275bf894e7bf2cdc13343576d08c0ee9179ffc569374`

## ikea04

**601–800 · Decor, candles and workstations** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea04-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea04)

![Decor, candles and workstations](ikea/ikea04.jpg)

SHA-256 `cc0b2718679c8a50686d1521eadb57cc3fbf9cc487d75e6df1421c0035d43f72`

## ikea05

**801–1000 · Shelves, cabinets and beds** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea05-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea05)

![Shelves, cabinets and beds](ikea/ikea05.jpg)

SHA-256 `88f36e144865eab1d0a0b84f3d2c373a4d2e7c1c19102ea7c2adcb00550e6e1d`

## ikea06

**1001–1200 · Outdoor furniture and kitchen equipment** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea06-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea06)

![Outdoor furniture and kitchen equipment](ikea/ikea06.jpg)

SHA-256 `272b8bb7f088c5ccb83ba49af2736aa2d3284f5e3a9c4d4f3fa656e2dfac6863`

## ikea07

**1201–1400 · Electronics, fittings and containers** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea07-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea07)

![Electronics, fittings and containers](ikea/ikea07.jpg)

SHA-256 `b232e683a67e0fd9d5a10b2a9f7620f674503d900424ae4caccb1fe114bbad10`

## ikea08

**1401–1600 · Food storage, dishes and baking** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea08-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea08)

![Food storage, dishes and baking](ikea/ikea08.jpg)

SHA-256 `54c46dc5718f34daaacb57f04002aff40643176aaf481d90cac66393f1093ebb`

## ikea09

**1601–1800 · Utensils, laundry and toys** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea09-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea09)

![Utensils, laundry and toys](ikea/ikea09.jpg)

SHA-256 `72f5a51d8233c78069dbeed71689e5e4469fb2d099d13a92dcb9e06f4593a3e4`

## ikea10

**1801–2000 · Children’s furniture, wardrobes and sinks** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea10-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea10)

![Children’s furniture, wardrobes and sinks](ikea/ikea10.jpg)

SHA-256 `7efd9579779f5b96e2b4e3e276e5ea250f44246bb6b4271b460f1cbbb548f202`

## ikea11

**2001–2200 · Vanities, media units and cabinetry** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea11-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea11)

![Vanities, media units and cabinetry](ikea/ikea11.jpg)

SHA-256 `dcaff0d3476fcc80c3fefa28bcda649e1d112b9b3189a9a0d6e6eccd4ce1705b`

## ikea12

**2201–2390 · Appliances, storage systems and desks** · [Download ZIP](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/ikea12-0.21.0.zip) · [Local Studio](http://127.0.0.1:3019/?q=ikea12)

![Appliances, storage systems and desks](ikea/ikea12.jpg)

SHA-256 `2ad77cb83989d5c8d5e9dc7c1e5514921ce9952992585782a8162c243e96116c`
