# Furnished environments

Open [Environments in Studio](http://127.0.0.1:3019/?section=environments) and choose **Floor plan**. The room opens with its furnishings and four external cameras. **Add robot** places a robot and any cargo resting on it. **Remove robot** clears both. Studio’s individual GLB, layout and custom package downloads follow that selection.

With a robot selected, move **Trace approach** from the open edge to the orange work area. The green square shows the space reserved around the route centre. **Locate** focuses the destination in the 3D view. The drawing shows the starting layout even when the viewer shows a later task pose.

[Browse all 44 rooms](environments.jpg) or [download the scenes and placements](environments.zip). The full demonstration archive has 2,467 placements of 627 different assets. Thirty-one rooms have larger floors. The other thirteen use the same floor dimensions with revised equipment or furniture arrangements.

In Python, `ra.place_environment(name)` creates the furnished room. Use `ra.robot_setups(name)` to see which robots and payloads are available. Supply a robot ID or `robot="preset"` for the complete setup. In `delivery_warehouse` you can choose either robot or both. Pass the same choice to `ra.room_poses` for the corresponding poses. Regenerate Studio’s list with `python examples/export_room_setups.py` after changing robot assignments. Run `python examples/render_kitchen_previews.py --rooms` with Blender to refresh the fixed room thumbnails.

## Seating and storage

The domestic kitchens and studio apartment have separate groceries, cleaning supplies and utensils. In the restaurant kitchen, canned goods sit under the pass and sauces line the prep counter. The breakfast buffet has tea, coffee and spreads. The robot café has an espresso scale and tamper, and the espresso bar has stocked shelves and table settings. These objects use existing catalog IDs.

[Kitchen close-ups](home-kitchen.md#doors-and-storage) show the cookware, groceries and cabinet layouts. The [restaurant kitchen](http://127.0.0.1:3019/?id=restaurant_kitchen) has three pans on the range and a cast-iron skillet on the lower prep shelf. The seating checks trace a line from each dining chair, meeting chair and work stool to its table or work surface. The checks use the modeled backrest direction and the distance from the seat centre to the work edge. The boarding benches and shelter face the bus. These checks do not model a seated person.

## What the route measures

Each room has one example handoff for a separate service cart. In the full demonstration, a square of the listed width can follow the entire centre line, including the bends, with 2 m of headroom. The test uses the full horizontal bounds of every placed object extending below 2 m, including the parked robot and its payload. The last square stops within 200 mm of a face of the target object. The cart can retrace the path to leave.

These cutaway scenes have open front and right edges. The approach starts on one of those edges. It does not establish a route through a working door. Door motion is checked separately against the starting scene. A moving arm, open drawer, wider part or additional person can occupy the route. Check the actual vehicle, turning envelope, braking distance, tooling and load before using a route. The measurements describe virtual layouts only.

~~~python
import roboassets as ra

name = "drive_assembly"
route = ra.service_route(name)
print(route["task"], route["target"])
print(route["width"], route["path"])  # metres, local XY
places = {p.name: p for p in ra.place_environment(name)}
station = places[route["target"]]
print(station.bounds)
~~~

The same data is in `index.json` under `environments[name].access` and in Studio's individual layout JSON. When using `place_environment` with a custom origin, yaw or prefix, apply that transform to the path and the prefix to the instance name. Recheck after resizing or moving any object.

## Design references

- [MiR250 operating dimensions](https://mobile-industrial-robots.com/products/robots/mir250/specifications) give an 800 × 580 mm mobile base and a 1.45 m default operational corridor. We used that corridor as a comparison. Thirty-seven approaches meet or exceed it. The other seven are marked for compact carts. The width includes any clearance around the cart.
- The [U.S. Access Board guide to turning space](https://www.access-board.gov/ada/guides/chapter-3-clear-floor-or-ground-space-and-turning-space/) illustrates a 60 inch turning circle for a person using a mobility device. This informed the use of 1.6 m clear areas at shared stations. No building compliance evaluation is implied.
- The [food premises design guide](https://www.yassvalley.nsw.gov.au/files/assets/public/v/1/our-services/public-health/food-premises-design-construction-fit-out-guide.pdf#page=8) informed the division of preparation, cooking, serving and dish return. The restaurant has opposing prep and cooking runs with a separate pass. The galley puts the washing run opposite the cooking line.
- [OSHA's grocery warehousing guide](https://www.osha.gov/etools/grocery-warehousing) informed the separation of receiving, storage, picking and dispatch. The stockroom has replenishment shelves, a picking face and a packing bench. The loading dock route is for a cart beside a parked forklift. [Toyota's aisle sizing method](https://www.toyotaforklift.com/resource-library/blog/warehousing-operations/calculating-forklift-aisle-width-minimums) calls for vehicle and load dimensions when planning a stacking manoeuvre.

## Room measurements

Dimensions are full floor extents in metres. The previous column refers to the preceding layouts. The route width is a checked value for the indicated task, not the maximum possible width.

| Room | Previous floor | Current floor | Clear width | Example handoff |
| --- | --- | --- | --- | --- |
| [Apartment entry](http://127.0.0.1:3019/?id=apartment_entry) | 3.8 × 3 | 4.8 × 3.6 | 1.30 | Leave a small delivery beside the shoe bench. |
| [Breakfast buffet](http://127.0.0.1:3019/?id=breakfast_buffet) | 7.2 × 6 | 8.4 × 6 | 1.45 | Bring a fresh tray to the hot counter between services. |
| [Bus interchange](http://127.0.0.1:3019/?id=bus_interchange) | 14.4 × 10.8 | 14.4 × 10.8 | 1.60 | Deliver supplies to the passenger shelter. |
| [Chilled aisle](http://127.0.0.1:3019/?id=chilled_aisle) | 4.8 × 3.6 | 6 × 4.2 | 1.60 | Restock drinks from the aisle in front of the cold cases. |
| [Clinic ward](http://127.0.0.1:3019/?id=clinic_ward) | 6 × 4.8 | 6 × 4.8 | 1.30 | Leave a clean instrument tray on the entry console. |
| [Corner kitchen](http://127.0.0.1:3019/?id=corner_kitchen) | 6 × 4.8 | 7.6 × 5.6 | 1.60 | Deliver a dish rack to the sink. |
| [Delivery warehouse](http://127.0.0.1:3019/?id=delivery_warehouse) | 9.6 × 7.2 | 9.6 × 7.2 | 1.60 | Bring outgoing orders to the packing bench. |
| [Delivery yard](http://127.0.0.1:3019/?id=delivery_yard) | 14.4 × 12 | 14.4 × 12 | 2.40 | Transfer outbound parcels to the van. |
| [Drive assembly](http://127.0.0.1:3019/?id=drive_assembly) | 4.2 × 3.6 | 7.2 × 6 | 1.60 | Restock the spindle worktable from the cross aisle. |
| [Electronics lab](http://127.0.0.1:3019/?id=electronics_lab) | 4.2 × 3.6 | 7.2 × 6 | 1.60 | Supply circuit boards to the dual-arm station. |
| [Espresso bar](http://127.0.0.1:3019/?id=espresso_bar) | 6 × 4.2 | 7.2 × 6 | 1.60 | Collect drinks at the end of the coffee counter. |
| [Fixture station](http://127.0.0.1:3019/?id=fixture_station) | 4.2 × 3.6 | 7.2 × 6 | 1.60 | Exchange fixture trays at the cobot table. |
| [Freight terminal](http://127.0.0.1:3019/?id=freight_terminal) | 21.6 × 13.2 | 21.6 × 13.2 | 1.60 | Deliver empty cartons to the packing line. |
| [Galley kitchen](http://127.0.0.1:3019/?id=galley_kitchen) | 6 × 4.2 | 7.2 × 6 | 1.60 | Collect used cookware at the sink between the counters. |
| [Gripper lab](http://127.0.0.1:3019/?id=gripper_lab) | 4.2 × 3.6 | 7.2 × 6 | 1.60 | Bring inspection samples to the metrology island. |
| [Guest suite](http://127.0.0.1:3019/?id=guest_suite) | 6 × 4.8 | 7.6 × 5.6 | 1.30 | Deliver fresh linen to the bench at the foot of the bed. |
| [Home kitchen](http://127.0.0.1:3019/?id=home_kitchen) | 6 × 4.8 | 7.6 × 5.6 | 1.60 | Replenish supplies at the end of the cabinet run. |
| [Hotel robot lobby](http://127.0.0.1:3019/?id=hotel_robot_lobby) | 8.4 × 6 | 8.4 × 6 | 1.60 | Take a luggage delivery to reception. |
| [Hybrid meeting room](http://127.0.0.1:3019/?id=hybrid_meeting_room) | 6 × 4.8 | 6 × 4.8 | 1.10 | Collect meeting supplies from the credenza. |
| [Inspection line](http://127.0.0.1:3019/?id=inspection_line) | 7.2 × 6 | 7.2 × 6 | 1.60 | Collect a sample from the stopped inspection conveyor. |
| [Loading dock](http://127.0.0.1:3019/?id=loading_dock) | 9.6 × 7.2 | 9.6 × 7.2 | 1.60 | Check the pallet label with the forklift parked. |
| [Machine shop](http://127.0.0.1:3019/?id=machine_shop) | 7.2 × 6 | 9.6 × 7.2 | 1.55 | Deliver a batch of blanks to the grinder. |
| [Market checkout](http://127.0.0.1:3019/?id=market_checkout) | 6 × 4.2 | 7.2 × 6 | 1.60 | Supply bags and receipt rolls to the checkout. |
| [Music studio](http://127.0.0.1:3019/?id=music_studio) | 4.8 × 3.6 | 7.6 × 5.6 | 1.45 | Deliver a keyboard case to the piano. |
| [Neighborhood market](http://127.0.0.1:3019/?id=neighborhood_market) | 7.2 × 6 | 7.2 × 6 | 1.30 | Bring a beverage order to the chiller. |
| [Palletizing cell](http://127.0.0.1:3019/?id=palletizing_cell) | 7.2 × 6 | 9.6 × 7.2 | 1.80 | Deliver job paperwork to the operator station. |
| [Parts stockroom](http://127.0.0.1:3019/?id=parts_stockroom) | 4.2 × 3.6 | 9.6 × 7.2 | 2.40 | Take picked parts to the packing bench. |
| [Positioning bench](http://127.0.0.1:3019/?id=positioning_bench) | 4.2 × 3.6 | 7.2 × 6 | 1.60 | Bring a gauge to the teaching station. |
| [Pump room](http://127.0.0.1:3019/?id=pump_room) | 5.4 × 4.2 | 7.2 × 6 | 1.60 | Bring service tools to the pump skid. |
| [Reading room](http://127.0.0.1:3019/?id=reading_room) | 4.8 × 3 | 6 × 4.8 | 1.30 | Deliver books to the reading seat. |
| [Restaurant kitchen](http://127.0.0.1:3019/?id=restaurant_kitchen) | 6 × 4.2 | 7.2 × 6 | 1.60 | Deliver ingredients to the prep station from the side aisle. |
| [Robot cafe](http://127.0.0.1:3019/?id=robot_cafe) | 7.2 × 6 | 8.4 × 6 | 1.60 | Pick up a completed order at the serving pass. |
| [Rooftop inspection](http://127.0.0.1:3019/?id=rooftop_inspection) | 5.6 × 4.4 | 5.6 × 4.4 | 1.55 | Carry the flight kit to the roof access point. |
| [ROV launch bay](http://127.0.0.1:3019/?id=rov_launch_bay) | 5.4 × 4.2 | 7.2 × 6 | 1.60 | Deliver inspection tools to the vehicle cradle. |
| [Slide assembly](http://127.0.0.1:3019/?id=slide_assembly) | 4.2 × 3.6 | 7.2 × 6 | 1.60 | Bring assembled slides to the inspection bench. |
| [Studio apartment](http://127.0.0.1:3019/?id=studio_apartment) | 7.6 × 5.6 | 7.6 × 5.6 | 1.60 | Collect dishes from the lounge table. |
| [Studio lounge](http://127.0.0.1:3019/?id=studio_lounge) | 4.8 × 3.6 | 6 × 4.8 | 1.10 | Collect the remote control from the coffee table. |
| [Supermarket aisle](http://127.0.0.1:3019/?id=supermarket_aisle) | 4.8 × 3.6 | 7.2 × 6 | 1.45 | Replenish the second grocery bay from the end of the aisle. |
| [Terrain lab](http://127.0.0.1:3019/?id=terrain_lab) | 5.4 × 4.2 | 7.2 × 6 | 1.60 | Bring a calibration kit to the timing gate. |
| [Tomato greenhouse](http://127.0.0.1:3019/?id=tomato_greenhouse) | 6.8 × 5.6 | 6.8 × 5.6 | 1.60 | Take a harvest tray to the field table. |
| [Tote transfer](http://127.0.0.1:3019/?id=tote_transfer) | 4.2 × 3.6 | 7.2 × 6 | 1.60 | Supply empty totes to the roller infeed. |
| [Tug dispatch](http://127.0.0.1:3019/?id=tug_dispatch) | 7.2 × 6 | 9.6 × 7.2 | 2.00 | Collect a shipment at the pallet staging area. |
| [Turning cell](http://127.0.0.1:3019/?id=turning_cell) | 5.6 × 4.2 | 7.2 × 6 | 1.60 | Restock the carousel with the transfer arm parked. |
| [Vacuum apartment](http://127.0.0.1:3019/?id=vacuum_apartment) | 6 × 4.8 | 7.6 × 5.6 | 1.60 | Collect dishes from the table with the vacuum parked. |
