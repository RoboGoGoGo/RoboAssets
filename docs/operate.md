# Operate 2000

[Latest in Studio](http://localhost:3019/?sort=latest&origin=created&q=operate+2000) · [Inventory and hashes](operate.csv) · [Recipes](../src/roboassets/collection/operate.py)

Choose **Run cycle** under **Motion preview** to turn the spindle, close the jaws, move a tool along its guides or lower a press. Each slider controls a native joint. Presses return the sliding bed under the ram before contact. The drawers remain where you leave them. **Stop** holds a pose and **Reset** restores the initial state. **Joint physics** tests a single link with an applied force or torque.

Each of the 20 families pairs ten working assemblies with ten storage bases. Read a gallery across a row to compare tools or down a column to compare bases. The [2,000 configurations](operate.csv) have 1,000 rotary joints, 1,600 tool slides and 4,200 drawers. The [100 upgraded sewing desks](craft.md#sewing) retain their existing IDs and publication order.

## Scope

These original designs by RoboAssets use embedded material textures and estimated dimensions and masses. They have no matching commercial SKUs or photographic ground truth. The galleries show the exported GLBs at rest and a second pose driven by their joint definitions. Geometry checks cover closed surfaces, connectivity within links, clearance against simplified colliders, powered travel and reset. These checks do not establish photorealism or engineering tolerances.

Frames are anchored. Workpieces and loads such as cord, yarn, pottery and pads are part of the moving assembly. The guide rods pass through simplified bearings. The controls demonstrate motion and contact limits. They do not simulate material removal, printing, sensing, changing readouts, flexible thread, fluid flow or powered motors. In particular the spinning pads and trimming heads move without deforming a sample.

## Downloads

Each pack includes 100 GLBs at rest, matching native GGG assets, previews, an inventory, and joint definitions in `index.json`. GLBs use Y up and GGG uses Z up. Dimensions in the inventory use millimetres. Mass covers the moving links. Content by RoboGoGoGo and contributors is available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

| Download | Previews | Operation | Joints |
| --- | --- | --- | ---: |
| [Pottery wheels](throwing100-0.21.0.zip) | [Rest](catalog/pottery_wheels.jpg) · [Working](catalog/pottery_wheels_open.jpg) | Turn hollow vessels from shallow bowls to handled carafes | 310 |
| [Parts carousels](turnbins100-0.21.0.zip) | [Rest](catalog/parts_carousels.jpg) · [Working](catalog/parts_carousels_open.jpg) | Rotate one or two tiers of open parts cups | 310 |
| [Yarn swifts](winders100-0.21.0.zip) | [Rest](catalog/yarn_swifts.jpg) · [Working](catalog/yarn_swifts_open.jpg) | Turn skeins on radial arms and pegs | 310 |
| [Orbit mobiles](rotors100-0.21.0.zip) | [Rest](catalog/orbital_sculptures.jpg) · [Working](catalog/orbital_sculptures_open.jpg) | Spin weighted arms on single and twin hubs | 310 |
| [Cord reels](winches100-0.21.0.zip) | [Rest](catalog/cord_reels.jpg) · [Working](catalog/cord_reels_open.jpg) | Crank bare or loaded spindles with dividing flanges | 310 |
| [Tumbling drums](tumblers100-0.21.0.zip) | [Rest](catalog/tumbling_drums.jpg) · [Working](catalog/tumbling_drums_open.jpg) | Rotate polygonal barrels on a hand crank | 310 |
| [Buffing arbors](polishers100-0.21.0.zip) | [Rest](catalog/buffing_arbors.jpg) · [Working](catalog/buffing_arbors_open.jpg) | Spin single pads, cones and abrasive stacks | 310 |
| [Flywheel stands](flywheels100-0.21.0.zip) | [Rest](catalog/flywheel_stands.jpg) · [Working](catalog/flywheel_stands_open.jpg) | Turn single or paired spoked rims | 310 |
| [Paddle wheels](paddles100-0.21.0.zip) | [Rest](catalog/paddle_drums.jpg) · [Working](catalog/paddle_drums_open.jpg) | Crank one or two banks of paddles | 310 |
| [Pinwheel stands](pinwheels100-0.21.0.zip) | [Rest](catalog/pinwheel_stands.jpg) · [Working](catalog/pinwheel_stands_open.jpg) | Spin solid vanes and open rings | 310 |
| [Block printers](stamps100-0.21.0.zip) | [Rest](catalog/block_printers.jpg) · [Working](catalog/block_printers_open.jpg) | Slide out the bed and lower single or grouped blocks | 410 |
| [Binding presses](presses100-0.21.0.zip) | [Rest](catalog/binding_presses.jpg) · [Working](catalog/binding_presses_open.jpg) | Compress the bed with leather-faced platens | 410 |
| [Hole punches](punches100-0.21.0.zip) | [Rest](catalog/hole_punches.jpg) · [Working](catalog/hole_punches_open.jpg) | Lower single or paired rows of hollow punches | 410 |
| [Pleating presses](crimps100-0.21.0.zip) | [Rest](catalog/pleating_presses.jpg) · [Working](catalog/pleating_presses_open.jpg) | Bring longitudinal or transverse ribs down to the bed | 410 |
| [Coffee tampers](tampers100-0.21.0.zip) | [Rest](catalog/tamping_stations.jpg) · [Working](catalog/tamping_stations_open.jpg) | Lower one or more tamping heads on a loading bed | 410 |
| [Bench clamps](fences100-0.21.0.zip) | [Rest](catalog/sliding_clamps.jpg) · [Working](catalog/sliding_clamps_open.jpg) | Close a traveling jaw against pads or pins | 310 |
| [Inspection carriages](sliders100-0.21.0.zip) | [Rest](catalog/inspection_slides.jpg) · [Working](catalog/inspection_slides_open.jpg) | Slide a camera array or sensor bar along a bridge | 310 |
| [Book supports](bookstops100-0.21.0.zip) | [Rest](catalog/book_clamps.jpg) · [Working](catalog/book_clamps_open.jpg) | Set both stops with independent slides | 410 |
| [Height gauges](gauges100-0.21.0.zip) | [Rest](catalog/height_gauges.jpg) · [Working](catalog/height_gauges_open.jpg) | Lower a gauge with rollers, feet or a pointed probe | 310 |
| [Paper trimmers](cutters100-0.21.0.zip) | [Rest](catalog/paper_trimmers.jpg) · [Working](catalog/paper_trimmers_open.jpg) | Slide the cutting head on parallel guides | 310 |
