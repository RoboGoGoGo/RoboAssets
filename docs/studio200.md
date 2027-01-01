# Studio 200

[Download all 200 designs](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/studio200-0.21.0.zip) · [Numbered inventory](studio200.csv) · [Open in local Studio](http://127.0.0.1:3019/?q=studio200&sort=latest)

[Compare all 198 revised models](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/studio200-comparison.pdf) · [Read the original photorealism audit](studio200-audit.md)

## Current cookware and utensils

The [OXO garlic press](garlic-press.md#oxo-good-grips-11107400) now has two formed grips, a pivot, a pierced chamber and a red cleaning comb. The regular download is closed. [Download the fixed-handle mechanism](../studio/public/tools/pbr_garlic_press.ggg) to drive the lever. The 44 rigid test pieces belong to the Studio recording. [Measurements and file hashes](reviews/oxo-press.csv) track this revision of item 5.

The [OXO locking tongs](locking-tongs.md) have folded steel channels, a sliding eye and a matched L2 linkage. The [measurements](reviews/locking-tongs.csv) cover the revised stock model. The standard supplement contains the closed pair. Studio provides the movable version separately.

The [skillet, frying pan and wok](cookware.md) have revised measurements, finishes, handles and L1 interiors. Their [current geometry checks](reviews/cookware.csv) and [photographic references](reviews/cookware-references.csv) supplement the historical audit below. Catalog IDs and order are unchanged.

## Visual revisions

Both revisions preserve all 200 IDs and the inventory order. **198 models received individual visual changes** across eight categories. The two Classic knives remain unchanged. The [35-page comparison](studio200-comparison.pdf) pairs the original preview on the left with the latest Studio render on the right. Pages 34 and 35 add Blender renders from behind or below for twelve models. These renders show differences between revisions. Photographic fidelity remains unverified.

The [first revision](https://github.com/RoboGoGoGo/RoboAssets/blob/b427f9d4795e1ee5995aa76ea97d472ffd025e9b/docs/studio200.md) targeted 54 models and updated shared shading. The second changed both the GLB and the native GGG definition for **147 models**, including 144 more designs and further work on the adjustable wrench, flash and printer.

| Category | Changed in the second revision | Selected changes |
| --- | ---: | --- |
| Kitchenware | 15 | Overlapping shear blades, formed utensils, fluted reamer and fitted cookware handles |
| Groceries | 10 | Coconut fibres, layered fruit bracts, rolled dough, tapered fish body and fins |
| Tools | 23 | Shaped plier jaws, toothed blades, chuck jaws and a recessed driver socket |
| Machine elements | 20 | Profiled threads, open bearing cages, split collars and gear teeth |
| Furniture | 14 | Contoured fabric seat, tabletop bevels, cabinet pulls and caster forks |
| Household items | 22 | Pleated paper, a hollow cap, laced running shoe and shaped iron soleplate |
| Sports and outdoor gear | 21 | Racket string beds, open helmet, curved glove cuff, skate and boot |
| Office and electronics | 22 | Lens contacts, rear controls, watch strap holes, fan blades and paper path |

The [original archive](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/202ac7d578340f78038260de1bb62d587940a3e4/docs/studio200-0.21.0.zip) and [first comparison PDF](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/b427f9d4795e1ee5995aa76ea97d472ffd025e9b/docs/studio200-comparison.pdf) remain available. The original audit grades apply only to the first release.

Glass and tinted lenses on the French press, jug, coffee table, candle, sunglasses and swimming goggles use `KHR_materials_transmission`. Viewers without this glTF extension can show opaque surfaces. Printed labels, measurements, weights and display readings are illustrative.

## Package and limitations

The 200 designs include the two Classic knives from the retail supplement and 198 additional models. Each design has an embedded-material GLB, a rigid GGG model and a WebP preview. The archive includes a CSV inventory and a JSON index. Extract it before opening individual files. The CSV lists file paths, estimated dimensions in millimetres, estimated mass in grams and product references. GLBs use metres and Y up. GGG uses metres and Z up.

The gallery shows the exported geometry in Studio. Each design is framed independently. These are original procedural approximations. Material detail and realism vary. Soft goods stay rigid and mechanisms are posed. Volume markings are estimates. The measuring spoons form one set and both earbuds move as one object. The native contact shapes simplify curves, openings and small parts. Interaction points are estimated. No physical grasp success or photographic match has been established.

The [local checks](../tests/test_studio200.py) verify counts, unique exports, scale, closed parts, material maps, native definitions, simulation steps and reset. Studio also compares the served geometry, native files and previews with the archive.

The SHA-256 digest of this archive is `cf754d8bedb884b3aaa59154dab777470f8f878db2ea04591e81154a7140b9a8`.

## 1–25 · Kitchenware

[Browse this group in Studio](http://127.0.0.1:3019/?q=studio200&family=kitchen_essentials&sort=latest) · [Product references](catalog.md#kitchen_essentials)

![Kitchenware](./studio200-kitchen.jpg)

## 26–50 · Food and groceries

[Browse this group in Studio](http://127.0.0.1:3019/?q=studio200&family=market_food&sort=latest) · [Product references](catalog.md#market_food)

![Food and groceries](./catalog/market_food.jpg)

## 51–75 · Hand and power tools

[Browse this group in Studio](http://127.0.0.1:3019/?q=studio200&family=workshop_tools&sort=latest) · [Product references](catalog.md#workshop_tools)

![Hand and power tools](./catalog/workshop_tools.jpg)

## 76–100 · Mechanical parts and hardware

[Browse this group in Studio](http://127.0.0.1:3019/?q=studio200&family=mechanical_hardware&sort=latest) · [Product references](catalog.md#mechanical_hardware)

![Mechanical parts and hardware](./catalog/mechanical_hardware.jpg)

## 101–125 · Furniture

[Browse this group in Studio](http://127.0.0.1:3019/?q=studio200&family=interior_furniture&sort=latest) · [Product references](catalog.md#interior_furniture)

![Furniture](./catalog/interior_furniture.jpg)

## 126–150 · Household and personal items

[Browse this group in Studio](http://127.0.0.1:3019/?q=studio200&family=home_accessories&sort=latest) · [Product references](catalog.md#home_accessories)

![Household and personal items](./catalog/home_accessories.jpg)

## 151–175 · Sports and outdoor equipment

[Browse this group in Studio](http://127.0.0.1:3019/?q=studio200&family=sports_outdoors&sort=latest) · [Product references](catalog.md#sports_outdoors)

![Sports and outdoor equipment](./catalog/sports_outdoors.jpg)

## 176–200 · Electronics and office equipment

[Browse this group in Studio](http://127.0.0.1:3019/?q=studio200&family=office_devices&sort=latest) · [Product references](catalog.md#office_devices)

![Electronics and office equipment](./catalog/office_devices.jpg)
