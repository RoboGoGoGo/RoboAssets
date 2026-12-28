# Domestic kitchen environments

For generated layouts, see [Kitchen designer](kitchen-design.md). The three fixed rooms below offer an optional calibrated mobile Panda approach.

In Studio, open [Environments](http://127.0.0.1:3019/?section=environments&q=mobile+panda)
and search for `mobile panda`. The rooms open without a robot. Choose **Mobile Panda** under **Add robot** for the mug approach, grasp poses and onboard cameras.

| Environment | Floor plan | Working area |
| --- | --- | --- |
| [Home kitchen](http://127.0.0.1:3019/?id=home_kitchen) | 7.6 × 5.6 m | Two-sided prep island, breakfast bar and dining table |
| [Galley kitchen](http://127.0.0.1:3019/?id=galley_kitchen) | 7.2 × 6 m | Cooking and washing on opposite sides of the aisle |
| [Corner kitchen](http://127.0.0.1:3019/?id=corner_kitchen) | 7.6 × 5.6 m | L-shaped counter, side approach and four dining chairs |

## Cookware and prep

The home kitchen has 154 objects, including a toaster and tongs on the island. The galley has 126 objects, including a kettle by the tea supplies and a slotted spatula near the range. The corner kitchen has 127 objects, including measuring spoons, a timer and four place settings. All three have dry goods, coffee supplies and cleaning tools. Select an item in Studio’s object list to locate or isolate it.

The bowl of each pan sits over a large burner. The model origin includes the handle, so it sits off the burner centre. Handles point across the unused rings, clear of the front edge. Each kitchen has five separate pieces of cookware.

| Room | Front left | Rear right | Stored in cabinets |
| --- | --- | --- | --- |
| Home | Frying pan | Lidded saucepan | Skillet, Dutch oven, wok |
| Galley | Cast-iron skillet | Dutch oven | Frying pan, saucepan, wok |
| Corner | Lidded saucepan | Frying pan | Skillet, Dutch oven, wok |

The whisk, peeler and garlic press sit beside the work areas. The cutting boards and the mug approach remain clear. The pans have grasp sites and can be moved as rigid bodies. The lids stay attached. The layouts do not simulate heat, cooking or liquids.

## Doors and storage

Use **Open refrigerator**, **Open freezer** and **Open cabinets** to inspect the installed hardware. Reset to the starting pose before trying a robot approach. The views show independent end positions. They do not simulate a robot pulling the doors.

![Refrigerator, freezer, cabinet contents and cooktop in each kitchen](kitchen-hardware.jpg)

- The home kitchen has a 912 mm French-door refrigerator with a pull-out freezer and a pair of cabinet doors on each side of the island.
- The galley has a 705 mm top-freezer model. Its hinges sit at the right end of the counter, leaving the landing area on the left accessible.
- The corner kitchen has a 700 mm panel-front refrigerator. Its hinge sits at the outside end of the short run. Both the pull and the door pivot rotate with the case.

The room instance keeps the name `refrigerator` in all three kitchens. Look up `p.asset.name` for the specific model. Each refrigerator holds eggs, dairy, drinks and produce. Groceries and dishes are separate movable bodies on the shelves. The freezer compartments start empty. The island stools start pulled back for door travel.

### Reusing installed cabinets

The `hinge` option names the hinge side as seen from the front. The pull goes on the opposite side. `pull_height` sets the centre of the pull in metres above the case base. The generic refrigerator and hinged cabinet accept these options in Python and GGG recipes.

~~~python
import roboassets as ra

options = dict(hinge="right", pull_height=0.694)
unit = ra.create("cabinet", **options)
assert ra.ggg.loads(ra.ggg.recipe(design="cabinet", **options)) == unit
~~~

For the environment ZIP and Studio custom downloads, `row["asset"]` identifies the catalog design. When `row["object"]` is present, use that file stem for the installed GLB and GGG. For example, read `objects/cabinet_right_694mm.ggg`. The same configuration is available as `row["options"]`. Use the catalog ID as the stem when the object field is absent.

## Robot approach

Select the robot in any room to open its [model card](http://127.0.0.1:3019/?id=mobile_panda).
The same card appears under **Robots → Mobile manipulators**. The
[environment archive](environments.zip) contains the placements, native
objects and room GLBs. The [robot archive](robots-0.21.0.zip) includes the
standalone model, joint tree and URDF.

Run `make roboassets/run` from the parent repository, or `make run` from
RoboAssets. For a remote server, run `make roboassets/run REMOTE=user@host`
in a local checkout to forward port 3019 over SSH.

~~~python
import roboassets as ra

robot = ra.robots.load_robot("mobile_panda")
for name in ra.ENVIRONMENTS:
    if "mobile_panda" in ra.environment_info(name)["robots"]:
        room = {p.name: p for p in ra.place_environment(name, robot="mobile_panda")}
        print(name, len(room), room["cortado_mug"].interaction_points())
        poses = ra.room_poses(name, robot="mobile_panda")
~~~

The [RoboCasa365 setup](https://robocasa.ai/assets/robocasa365_iclr26.pdf#page=5)
inspired the choice of a Panda arm on a wheeled base. RoboAssets uses its
own differential-drive chassis with estimated mass and drive parameters.
The 700 × 500 mm chassis has a 396 mm wheel track. The arm mount starts
700 mm above the floor and has 340 mm of travel. Seven rotary joints and
two finger slides preserve the Panda reference frames, masses and limits.

The standard room poses show a 420 mm approach, a 188 mm column lift and
finger alignment with the two grasp sites on the mug. The mug stays on
the worktop. The native resting world treats the robot as a single body.
Use the rig or URDF for articulation. The checks cover support, fixture
clearance and approach geometry. Traction and grasp forces remain unverified.
