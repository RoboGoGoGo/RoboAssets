# A home kitchen for a single mobile arm

[RoboCasa365](https://robocasa.ai/assets/robocasa365_iclr26.pdf#page=5)
uses a Panda on an Omron base for its demonstrations. This independent
RoboAssets scene pairs the existing Panda joint model with a new wheeled
platform. The chassis is an approximation with differential steering.
Its geometry, wheel and column ratings, and mass estimates have no
manufacturer calibration.

## Open Studio

Run `make kitchen` in RoboAssets, or `make roboassets/kitchen` in the parent
repository. Open [Home kitchen](http://127.0.0.1:3019/kitchen/). If the
server is remote, forward port 3019 through your editor or run
`make kitchen REMOTE=user@host` from a RoboAssets checkout on your computer.
Use your normal SSH destination and keep the tunnel open.

- **Kitchen** shows the 6 m × 4.8 m room, with an appliance wall, work island
  and dining area. Drag to orbit, scroll to zoom, or select **Plan**.
- **Robot** shows the working aisle. Scrub the approach to see the wheels
  turn, the column rise and the hand align with the cortado mug.
- **Mug** shows the pads at the two named grasp sites. The mug stays on the counter.
- **Inspect a fixture** parks the robot and lets you move one fixture
  joint at a time. Select the focus icon to frame its appliance or cabinet.

## Use the assets in Python

~~~python
import roboassets as ra

places = ra.home_kitchen()
room = {p.name: p for p in places}
robot = ra.robots.load_robot("mobile_panda")
base, q = ra.mug_approach()["Grasp pose"]
print(room["cortado_mug"].interaction_points())
print(robot.interaction_points(q))  # Local coordinates, before applying base.root
print(room["refrigerator"].asset.joints)
~~~

The room has 60 placements including the floor and wall modules, 7 narrow
worktop spacers and one mobile manipulator. The refrigerator, oven,
dishwasher, microwave, sink, drawers and cabinet doors retain their native
joints. Loose objects include a saucepan, mug, fruit, soap and a cutting
board. The 33 fixture joints include controls on the coffee grinder.

The wheel axle sits 86 mm above the floor. Its midpoint is offset from
the placement origin because RoboAssets centers free designs over their
neutral visual envelope. Use `ra.robots.drive` and `ra.robots.wheel_angles`
to rotate about the axle. The 700 × 500 mm chassis has a 396 mm wheel track.
The arm mount is 700 mm above the floor with 340 mm of vertical travel.
Seven rotary joints and two parallel finger slides preserve the reference
Panda frames, masses and limits. All joint values in the preview are
displacements from neutral. `robot.source_positions(q)` restores joint
references.

The [download](../studio/public/home_kitchen.zip) contains the following files.

| File | Purpose |
| --- | --- |
| `index.json`, `objects/*.ggg` | Native placements, dimensions, materials and independent object models |
| `sets/home_kitchen.glb` | Neutral room scene in glTF coordinates |
| `robot/mobile_panda.json` | Native joint tree, link ownership, sites and examples |
| `robot/mobile_panda.urdf` | Articulated robot with drive wheels, torso, arm and fingers |
| `preview.json` | Six inspection poses, fixture joints and surface patterns |

To regenerate the package with the exchange and labels extras installed,
run `python examples/export_home_kitchen.py`. To check it, run
`python -m pytest tests/test_home_kitchen.py` with RoboPhysics and MuJoCo installed.

## What the checks cover

The tests inspect support and initial intersections, step the resting room
for 120 ticks at 2 ms, and sample each fixture at 35 positions against
neighboring objects. The preview drives 420 mm and raises the column
188 mm. The tests sample arm clearances and verify the two pad centers
against the mug sites. MuJoCo also checks the exported robot for self-contact
along that approach and through the full column stroke.

The native resting world treats the robot as a single free body. Its
articulation lives in the companion joint tree and URDF. The preview uses
kinematic positions. The checks do not demonstrate wheel traction, grasp
forces, a stable lift or a successful task. No policy data is included.
