# Motion 200

[Download all 200 designs](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/motion200-0.21.0.zip) · [Numbered inventory](motion200.csv) · [Browse in local Studio](http://127.0.0.1:3019/?q=motion200&sort=latest)

Open a [wardrobe](http://127.0.0.1:3019/?id=pbr_brimnes_mirror_trio), [drawer unit](http://127.0.0.1:3019/?id=pbr_rast_compact) or [range](http://127.0.0.1:3019/?id=pbr_orminge_gas) in local Studio and use **Motion preview** to move a front. **Joint physics** lets you apply effort or release the selected link.

![Open wardrobe, dresser, vanity, media unit, wall cabinet, oven, shoe bin and workbench](motion200.jpg)

These eight Blender renders use the actual joint transforms. The numbered Studio previews below show the same designs at rest. Each of the eight groups has 25 models. The inventory links each model to its product reference, dimensions in millimetres, estimated moving mass in grams and three files.

## What moves

The 200 anchored fixtures have 572 independent joints. These include 304 drawers, 198 side-hinged doors, 28 sliding panels, 16 tilting bins, 14 drop-down doors, eight lift-up doors, two pantry pullouts and two bench lids. The cabinet boxes have separate walls and shelves. Drawer floors and handles travel with their fronts.

Use the native GGG files for interaction. Each includes its collision shapes, joint limits, handles and moving masses. The textured GLBs use metres and Y up and show the rest pose. To animate the GLB, use the member node names in `index.json`. Apply each joint transform to its members from rest. Native coordinates, axes and pivots are Z up. Convert a native point (x, y, z) to glTF (x, z, −y). A null pivot denotes a slide in metres. Hinges rotate in radians about the listed pivot. The index model size field uses millimetres.

## Try a drawer in Python

```python
import roboassets as ra

unit = ra.Place("chest", ra.load("pbr_rast_compact"))
drawer = unit.asset.joints[-1]
world = ra.make_world([unit], dt=0.002)
effort = world.key("chest." + drawer.name, "effort")
state = world.step({effort: 60}, steps=150)
q = state[world.key("chest." + drawer.name, "q")]
print(q, unit.handle(drawer.name, q))
world.reset()
```

The [motion tests](../tests/test_motion200.py) check opening, closing and reset, sample travel against neighboring collision boxes with the other fronts closed, and drop a ball into a drawer before closing and reopening it. The [surface tests](../tests/test_product_meshes.py) check each fixed or moving assembly separately.

## Scope and estimates

These are original procedural approximations of IKEA US products. Product references guide the proportions, finish and layout. They do not certify visual or physical accuracy. Mass in the CSV covers moving parts only. The fixed structure is anchored. Densities, damping, resistance, handle locations and joint travel are estimates. Panel details, fittings and internal organizers are simplified. Folding fronts use independent hinges. Locks and interlocks are omitted. The appliances model access to compartments. Heating, cooling, plumbing and electrical controls are inactive. Test clearances before using multiple openings at once.

Archive SHA-256 `b280ba085a4cebe2698d2de374a5a523c53d61aa67559ca4919ea5ee229129b1`

## 1–25 · Wardrobes

[Browse this group in Studio](http://127.0.0.1:3019/?q=motion200&sort=latest&family=wardrobe_systems) · [Product references](catalog.md#wardrobe_systems)

![Wardrobes](catalog/wardrobe_systems.jpg)

## 26–50 · Dressers and drawer units

[Browse this group in Studio](http://127.0.0.1:3019/?q=motion200&sort=latest&family=bedroom_drawers) · [Product references](catalog.md#bedroom_drawers)

![Dressers and drawer units](catalog/bedroom_drawers.jpg)

## 51–75 · Bathroom vanities and mirrors

[Browse this group in Studio](http://127.0.0.1:3019/?q=motion200&sort=latest&family=vanities_and_mirrors) · [Product references](catalog.md#vanities_and_mirrors)

![Bathroom vanities and mirrors](catalog/vanities_and_mirrors.jpg)

## 76–100 · Media consoles and sideboards

[Browse this group in Studio](http://127.0.0.1:3019/?q=motion200&sort=latest&family=media_consoles) · [Product references](catalog.md#media_consoles)

![Media consoles and sideboards](catalog/media_consoles.jpg)

## 101–125 · Kitchen cabinets and pantries

[Browse this group in Studio](http://127.0.0.1:3019/?q=motion200&sort=latest&family=fitted_cabinets) · [Product references](catalog.md#fitted_cabinets)

![Kitchen cabinets and pantries](catalog/fitted_cabinets.jpg)

## 126–150 · Kitchen appliances

[Browse this group in Studio](http://127.0.0.1:3019/?q=motion200&sort=latest&family=major_appliances) · [Product references](catalog.md#major_appliances)

![Kitchen appliances](catalog/major_appliances.jpg)

## 151–175 · Bedside and entryway storage

[Browse this group in Studio](http://127.0.0.1:3019/?q=motion200&sort=latest&family=bedside_and_entry) · [Product references](catalog.md#bedside_and_entry)

![Bedside and entryway storage](catalog/bedside_and_entry.jpg)

## 176–200 · Display cabinets and office storage

[Browse this group in Studio](http://127.0.0.1:3019/?q=motion200&sort=latest&family=display_and_office) · [Product references](catalog.md#display_and_office)

![Display cabinets and office storage](catalog/display_and_office.jpg)
