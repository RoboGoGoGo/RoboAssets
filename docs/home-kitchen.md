# Domestic kitchen environments

In Studio, open [Environments](http://127.0.0.1:3019/?section=environments&q=mobile+panda)
and search for `mobile panda`. Each room uses the same robot and coffee station.

| Environment | Floor plan | Working area |
| --- | --- | --- |
| [Home kitchen](http://127.0.0.1:3019/?id=home_kitchen) | 7.6 × 5.6 m | Two-sided prep island, breakfast bar and dining table |
| [Galley kitchen](http://127.0.0.1:3019/?id=galley_kitchen) | 7.2 × 6 m | Cooking and washing on opposite sides of the aisle |
| [Corner kitchen](http://127.0.0.1:3019/?id=corner_kitchen) | 7.6 × 5.6 m | L-shaped counter, side approach and four dining chairs |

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
        room = {p.name: p for p in ra.place_environment(name)}
        print(name, len(room), room["cortado_mug"].interaction_points())
        poses = ra.room_poses(name)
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
