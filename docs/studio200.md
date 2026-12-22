# Studio 200

[Download all 200 designs](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/studio200-0.21.0.zip) · [Numbered inventory](studio200.csv) · [Open in local Studio](http://127.0.0.1:3019/?q=studio200&sort=latest)

[Compare 54 models before and after the revision](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/studio200-comparison.pdf) · [Read the original photorealism audit](studio200-audit.md)

## Visual revision

The revised pack keeps the original 200 IDs and inventory order. **54 models received targeted changes** including 53 updated native recipes and a revised soccer ball surface. The remaining 144 procedural models received shared shading, material or mapping changes. Both Classic knives are unchanged. All 198 changed GLBs have new Studio previews. The original audit describes the earlier files. Photographic fidelity remains unverified.

- **Kitchen and hardware** · The colander has 360 through-holes. The hinge has countersunk holes in each leaf. The combination wrench has shaped jaws and a clear twelve-point ring. The pipe elbow now has a continuous bore.
- **Food and soft goods** · Fifteen groceries have continuous skins with 1024 × 512 color and normal maps. The towel is a single folded strip. The upholstery uses curved, seamed covers.
- **Optics** · The French press, jug, coffee table, candle and sunglasses use `KHR_materials_transmission`. A viewer without support for that glTF extension can display opaque surfaces.
- **Controls and sports** · The laptop, keyboard, label maker and multimeter have printed legends. Screen contents are illustrative. The baseball has paired stitches, and basketball channels and the tennis ball seam follow the spherical surface.

The [comparison PDF](studio200-comparison.pdf) shows the original at left and the revised export at right. The [original download](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/202ac7d578340f78038260de1bb62d587940a3e4/docs/studio200-0.21.0.zip) remains available for reproducibility.

## Package and limitations

The 200 designs include the two Classic knives from the retail supplement and 198 additional models. Each design has an embedded-material GLB, a rigid GGG model and a WebP preview. The archive includes a CSV inventory and a JSON index. Extract it before opening individual files. The CSV lists file paths, estimated dimensions in millimetres, estimated mass in grams and product references. GLBs use metres and Y up. GGG uses metres and Z up.

The gallery shows the exported geometry in Studio. Each design is framed independently. These are original procedural approximations. Material detail and realism vary. Soft goods stay rigid and mechanisms are posed. Volume markings are estimates. The measuring spoons form one set and both earbuds move as one object. The native contact shapes simplify curves, openings and small parts. Interaction points are estimated. No physical grasp success or photographic match has been established.

The [local checks](../tests/test_studio200.py) verify counts, unique exports, scale, closed parts, material maps, native definitions, simulation steps and reset. Studio also compares the served geometry, native files and previews with the archive.

The SHA-256 digest of this archive is `e50699ce0cc93a814310782e4037fa3c618ac4680ab036fdc941928e1f950dd0`.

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
