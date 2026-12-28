# Residential rooms

Open [Residential rooms](http://localhost:3019/homes/) from Environments. Choose a thumbnail under the designer or select a template and size. A thumbnail loads its pictured recipe. The template and size controls preserve the other choices. Tap a door or drawer in the 3D view to toggle it, or drag its handle partway. The **Fixture** and **Travel** controls follow your selection. Drag elsewhere to orbit. **Reset fixture** returns it to rest. Select **Save recipe** to keep your changes.

Rooms open without a robot. Use **Add robot** to place a Mobile Panda, tray service robot or vacuum robot and show the entry route. Use **Remove robot** to keep the furnishings alone. The URL and saved recipe preserve this choice. In Python, pass `robot="mobile_panda"`, `robot="tray_service_robot"` or `robot="vacuum_robot"` to `ra.residential`.

The six layouts each have compact, standard and generous sizes. The following compact footprints are authored estimates in metres. Standard adds 0.48 m of width and 0.42 m of depth. Generous adds twice those amounts.

| Room | Width × depth | Stations and actions |
| --- | --- | --- |
| [Dining](http://localhost:3019/homes/?seed=0) | 4.80 × 3.90 | Four inward-facing place settings, pendant, serving dishes and a sideboard with a drawer and two doors |
| [Living](http://localhost:3019/homes/?seed=1) | 5.00 × 4.20 | Sectional, reading chair, TV stand, remote, coffee table and adjustable lamp |
| [Bedroom](http://localhost:3019/homes/?seed=2) | 4.60 × 4.20 | Double bed, two bedside drawer units, wardrobe rail, lamp and dresser |
| [Bathroom](http://localhost:3019/homes/?seed=3) | 4.20 × 3.10 | Tub with shower mixer, mirror, basin, toilet, towel tree and opening cabinet |
| [Laundry](http://localhost:3019/homes/?seed=4) | 4.60 × 3.30 | Washer, dryer, basket, shelving, storage and a fold-down ironing station |
| [Garage](http://localhost:3019/homes/?seed=5) | 5.60 × 6.10 | Open parking area, rolling cart, repair bench with sliding tray, vise, supply rack and split-lid tool chest |

![Washer and dryer with doors open and detergent tray extended](laundry-open.webp)

The laundry pair shares a front-loading chassis. The washer has a sliding three-compartment dispenser and a left hinge. The dryer has lower vents and a right hinge. Both include a rotary selector and an open drum with three vanes. The black door windows are opaque. Circular openings use stepped collision geometry. The preview above shows multiple joints open for inspection. Studio operates one joint at a time.

## Replay a room

The 6,912 seeds cover 18 footprints and 384 finish combinations. The floor, furniture, walls and metalwork each have a separate finish. Choose a household index from 0 to 11 in Python or 1 to 12 in Studio. Each supply position cycles through its own compatible items, so some choices repeat. Stock levels range from sparse to cluttered. The floor plans share the kitchen designer’s scene, materials and joint controls. The plans and embedded appliances add no fixed or Active catalog IDs.

~~~python
import json
import roboassets as ra

room = ra.residential(4, household=3, density="busy", finishes={"floor": "slate"})
ra.save_layout("laundry.zip", "laundry", room.places)
with open("residential_4.json") as stream:
    restored = ra.residential(**json.load(stream))
~~~

The JSON file in this example comes from **Save recipe**. Use `room.recipe()` for the same mapping in Python. Rebuild Studio with `python examples/export_residential_studio.py` and `python examples/render_kitchen_previews.py --homes` with Blender available.

## Verification and scope

The local tests compare native and Studio placements, check neighboring inventory choices for overlap, test fixture travel individually and check the stowed mobile Panda envelope along the straight entry route. The 1.22 m strip is reserved for approach. The cased opening is narrower. These tests do not establish arm reach everywhere or validate multi-joint operation. The [kitchen contact trials](kitchen-design.md#contact-trials) are separate experiments.

The front and part of the right wall are open for inspection. Lighting, screens, plumbing, mirror, wall art, toilet and clothes are visual or rigid geometry. The controls do not simulate water flow, heating, washing cycles, cloth deformation or electronic functions. The garage leaves a clear bay and omits a vehicle and overhead door. These scenes have no building-code certification.
