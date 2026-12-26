# Craft 2000

[Browse the collection](http://localhost:3019/?sort=latest&origin=created&q=craft+2000) · [Inventory with dimensions, mass, motion and hashes](craft.csv)

RoboAssets created these 2,000 unbranded configurations in code. Each gallery pairs ten base assemblies in rows with ten options in columns. For example, citrus presses share frames but use different mechanisms and vessels. Related designs share parts. No imported mesh or commercial SKU is used in this collection.

## Working storage

The first 400 workstations have 1,050 hinges and 1,410 slides. Open a [sewing desk](http://localhost:3019/?id=sewing_light_tool_sewing_desk), [music production desk](http://localhost:3019/?id=twin_display_stock_music_desk), [florist counter](http://localhost:3019/?id=shelf_stand_book_floral_counter) or [coffee counter](http://localhost:3019/?id=twin_mills_double_coffee_counter). Move the sliders under **Motion preview** and choose **Reset** to return to the closed position. Music, florist and coffee equipment stays fixed to the worktop.

The remaining 1,600 objects move as rigid assemblies. Switches, tools, wheels, handles, swing seats and other details stay in the pose shown. A single box approximates contact for each rigid model, including the space inside open frames or hollow vessels. Dimensions, mass, friction and grasp locations are estimates. Mass in the inventory refers to moving links for the workstations and total mass for rigid objects.

## Sewing

[Open the Spool Tree supply sewing desk](http://localhost:3019/?id=spool_tree_supply_sewing_desk) and choose **Motion preview**. Slide the entire machine left, right or toward you. Try **One stitch** to watch the needle stroke and the feed advance, or use **Sew seam** to run to the end of the swatch. **Stop** holds the current pose. **Reload fabric** raises the foot and returns the sample. **Reset** restores the entire desk.

Use **Machine view** to see the full housing and **Needle view** to follow the cloth. Return to **Whole desk** for supplies and drawers.

| Spool Tree after repositioning | Stitch guide with a wide setting |
| --- | --- |
| ![Spool Tree machine](catalog/sewing_machine.png) | ![Needle, foot and fabric](catalog/sewing_stitches.png) |

All 100 desks retain their original IDs. Each has a handwheel, needle, presser foot, fabric feed, spool and three dials. The length dial changes feed per stitch from 2 to 5 mm. Width and tension adjust the visual stitch guide. The six supply spools on the Spool Tree slide forward individually. Other setups include movable hoops, notions drawers, a rotating fabric roll or an adjustable lamp shade. Fixed racks, boards, arms and supports stay in place. The display and controls do not model electronics, flexible fabric, winding or thread forces. The guide illustrates stitch spacing without creating a physical seam.

Machine placement is a setup adjustment. Each native model is anchored once placed. The inline GGG asset includes independent moving links. The coordinated sewing cycle and stitch guide are Studio features. To place a machine before simulation in Python, use millimetres relative to the rest pose.

```python
from roboassets.collection.craft_cases import sewing_setup

desk = sewing_setup("spool_tree_supply_sewing_desk", sideways_mm=100, forward_mm=80)
```

## Studio examples

The four views show the workstations with their storage open. Use the links in the download table to compare all 400 closed and open poses.

| Sewing desk with light | Music desk with two displays |
| --- | --- |
| ![Storage under the sewing machine](catalog/sewing_light_tool_sewing_desk.png) | ![Open storage beside the keyboard](catalog/twin_display_stock_music_desk.png) |
| **Florist counter with a raised shelf** | **Coffee counter with two mills** |
| ![Drawers beneath the flower stand](catalog/shelf_stand_book_floral_counter.png) | ![Cabinet storage beneath the espresso machine](catalog/twin_mills_double_coffee_counter.png) |

## Downloads and review

Each download contains 100 rest-pose GLBs with Y up, native GGG models with Z up and simulation parameters, previews and an inventory. Models by RoboGoGoGo and contributors are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The geometry checks cover triangle areas, closed surfaces and connectivity within each link. The [catalog audit](quality-0.21.0.zip) compares normalized layouts independently of color. These original designs have no manufacturer photos for comparison. Flowers, instrument controls and parts concealed inside housings are simplified. The checks cannot establish photorealism. See the [source recipes](../src/roboassets/collection/craft.py).

| Download | Previews | Assembly | Joints |
| --- | --- | --- | ---: |
| [Sewing desks](sewing100-0.21.0.zip) | [Closed](catalog/sewing_desks.jpg) · [Open](catalog/sewing_desks_open.jpg) | Sewing machines with spool racks, quilting arms and work lights | 1,460 |
| [Music production desks](musicians100-0.21.0.zip) | [Closed](catalog/production_desks.jpg) · [Open](catalog/production_desks_open.jpg) | Keyboards with mixing controls, displays and speaker pairs | 300 |
| [Florist counters](florists100-0.21.0.zip) | [Closed](catalog/floral_counters.jpg) · [Open](catalog/floral_counters_open.jpg) | Flower arrangements on raised tiers, shelves and stands | 300 |
| [Coffee counters](baristas100-0.21.0.zip) | [Closed](catalog/coffee_counters.jpg) · [Open](catalog/coffee_counters_open.jpg) | Espresso stations with mills, cup rails and menu boards | 400 |
| [Citrus presses](citrus100-0.21.0.zip) | [Gallery](catalog/citrus_presses.jpg) | Lever and wheel presses with pitchers, mugs and beakers | — |
| [Coffee mills](mills100-0.21.0.zip) | [Gallery](catalog/coffee_mills.jpg) | Drawer boxes and turned bodies with side wheels and cranks | — |
| [Knife stands](cutlery100-0.21.0.zip) | [Gallery](catalog/knife_stands.jpg) | Storage blocks with shears, steels and utensils | — |
| [Spice organizers](spices100-0.21.0.zip) | [Gallery](catalog/spice_organizers.jpg) | Jar sets with shaker caps, dispensers and guard rails | — |
| [Task lamps](tasklamps100-0.21.0.zip) | [Gallery](catalog/task_lamps.jpg) | Shade profiles with cantilevers, arches and twin pendants | — |
| [Instrument amplifiers](amps100-0.21.0.zip) | [Gallery](catalog/instrument_amplifiers.jpg) | Speaker arrays with pedals, carrying gear and control heads | — |
| [Portable stereos](stereos100-0.21.0.zip) | [Gallery](catalog/portable_stereos.jpg) | Receiver cabinets with cassette decks, tuners and equalizers | — |
| [Soldering stations](solder100-0.21.0.zip) | [Gallery](catalog/soldering_stations.jpg) | Control units with iron stands, magnifiers and spools | — |
| [Drill presses](pillar100-0.21.0.zip) | [Gallery](catalog/drill_presses.jpg) | Pillar assemblies with tables, guards and clamps | — |
| [Wheelbarrows](barrows100-0.21.0.zip) | [Gallery](catalog/wheelbarrows.jpg) | Tubs and undercarriages with side rails, racks and covers | — |
| [Lifting jacks](jacks100-0.21.0.zip) | [Gallery](catalog/lifting_jacks.jpg) | Hydraulic bodies with lifting pads, saddles and cradles | — |
| [Artist easels](easels100-0.21.0.zip) | [Gallery](catalog/artists_easels.jpg) | Floor and tabletop frames with panels, rollers and trays | — |
| [Camping lanterns](lanterns100-0.21.0.zip) | [Gallery](catalog/camp_lanterns.jpg) | Globes with wire cages, hooks, bails and shades | — |
| [Wooden rockets](rockets100-0.21.0.zip) | [Gallery](catalog/wooden_rockets.jpg) | Toy rockets with fins, side pods and launch stands | — |
| [Doghouses](kennels100-0.21.0.zip) | [Gallery](catalog/garden_kennels.jpg) | Timber kennels with porches, vents and feeding platforms | — |
| [Garden swings](swings100-0.21.0.zip) | [Gallery](catalog/garden_swings.jpg) | Braced frames with tire seats, benches, canopies and rings | — |
