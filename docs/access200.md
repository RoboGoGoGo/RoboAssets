# Access 200

[Download all 200 designs](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/access200-0.21.0.zip) · [Numbered inventory](access200.csv) · [Browse in local Studio](http://127.0.0.1:3019/?q=access200&sort=latest)

Try the [sorting bins](http://127.0.0.1:3019/?id=pbr_trofast_sky), [adjustable desk](http://127.0.0.1:3019/?id=pbr_travsport_shelf) or [pantry](http://127.0.0.1:3019/?id=pbr_sektion_pantry_rack) in local Studio. Select a joint in **Motion preview** and use the slider or apply force in **Joint physics**.

![Pulled bins, open closet, raised desk, file drawers, cubbies, vanity, pantry and display case](access200.jpg)

These eight Blender renders show the actual links displaced from rest. The gallery below shows all 200 rest poses, with 25 models per group. The CSV links each numbered preview to a product page, dimensions, estimated moving mass and files in the ZIP.

## What moves

The 726 joints include 310 drawers, 242 hinged doors, 74 bins, 54 baskets, 28 sliding panels, 13 height-adjustable desktops, three lift-up fronts, one tilt bin and one pantry pullout. The fixed frames stay in place. The desk controls, shelves and upper legs travel with the desktop.

Use the native GGG files for interaction. Each includes its collision shapes, joint limits, handles and moving masses. The textured GLBs use metres and Y up and show the rest pose. To animate the GLB, use the member node names in `index.json`. Apply each joint transform to its members from rest. Native coordinates, axes and pivots are Z up. Convert a native point (x, y, z) to glTF (x, z, −y). A null pivot denotes a slide in metres. Hinges rotate in radians about the listed pivot. The index model size field uses millimetres.

## Raise a desktop in Python

```python
import roboassets as ra

desk = ra.Place("desk", ra.load("pbr_bollsidan_lift"))
world = ra.make_world([desk], dt=0.002)
joint = desk.asset.joints[0]
effort = world.key("desk." + joint.name, "effort")
position = world.key("desk." + joint.name, "q")
state = world.step({effort: 50}, steps=500)
print("Rise in metres", state[position])
world.reset()
```

The [motion tests](../tests/test_motion200.py) check the travel limits and reset behavior of every joint. Each link is checked for collisions at 15 positions with its neighbors at rest. The tests also track a ball as a bin or basket closes and reopens, and as a laptop desk rises and returns. The [surface tests](../tests/test_product_meshes.py) check the connectivity of each mesh assembly.

## Scope and estimates

These original procedural models approximate IKEA US products. The references guide dimensions, layouts and finishes. Some dimensions, hardware, bin arrangements, fittings and interiors are simplified. The CSV mass covers the moving parts only. Travel, resistance, damping and mass are estimates. Desktops use passive vertical slides with conservative travel and require upward force to support their weight. Motors, latches, caster motion and plumbing are omitted. Baskets use continuous contact panels behind the wires. Test clearance when moving several parts together.

Archive SHA-256 `6e946f7f1c943925c84c989561064ed9c527fc2a73db75280883bb5263d2770e`

## 1–25 · Sorting bins and basket racks

[Browse this group in Studio](http://127.0.0.1:3019/?q=access200&sort=latest&family=sorting_bins) · [Product references](catalog.md#sorting_bins)

![Sorting bins and basket racks](catalog/sorting_bins.jpg)

## 26–50 · Closet inserts and rail systems

[Browse this group in Studio](http://127.0.0.1:3019/?q=access200&sort=latest&family=closet_inserts) · [Product references](catalog.md#closet_inserts)

![Closet inserts and rail systems](catalog/closet_inserts.jpg)

## 51–75 · Adjustable desks and desks with storage

[Browse this group in Studio](http://127.0.0.1:3019/?q=access200&sort=latest&family=adjustable_and_storage_desks) · [Product references](catalog.md#adjustable_and_storage_desks)

![Adjustable desks and desks with storage](catalog/adjustable_and_storage_desks.jpg)

## 76–100 · Office pedestals and filing cabinets

[Browse this group in Studio](http://127.0.0.1:3019/?q=access200&sort=latest&family=office_pedestals) · [Product references](catalog.md#office_pedestals)

![Office pedestals and filing cabinets](catalog/office_pedestals.jpg)

## 101–125 · Modular and wall storage

[Browse this group in Studio](http://127.0.0.1:3019/?q=access200&sort=latest&family=modular_wall_storage) · [Product references](catalog.md#modular_wall_storage)

![Modular and wall storage](catalog/modular_wall_storage.jpg)

## 126–150 · Washroom storage

[Browse this group in Studio](http://127.0.0.1:3019/?q=access200&sort=latest&family=washroom_storage) · [Product references](catalog.md#washroom_storage)

![Washroom storage](catalog/washroom_storage.jpg)

## 151–175 · Pantry and utility cabinets

[Browse this group in Studio](http://127.0.0.1:3019/?q=access200&sort=latest&family=pantry_and_utility) · [Product references](catalog.md#pantry_and_utility)

![Pantry and utility cabinets](catalog/pantry_and_utility.jpg)

## 176–200 · Display systems and sideboards

[Browse this group in Studio](http://127.0.0.1:3019/?q=access200&sort=latest&family=display_systems) · [Product references](catalog.md#display_systems)

![Display systems and sideboards](catalog/display_systems.jpg)
