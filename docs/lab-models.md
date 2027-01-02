# Laboratory models for RoboPhysics

The 140 laboratory models include three rigs built from catalog robots.
The [model file](../src/roboassets/data/instruments.json) contains 33 world
models and 107 experimental rigs. Geometry is local to each link, in metres.
The rigs have 1,085 rigid parts sharing 427 unique meshes. At each step
RoboPhysics supplies the current vertices for the 83 deforming surfaces
and the positions of 34 particle groups.

![Split steel arm with a brass tip mass over a graduated dial](lab-servo.png)

The flexible servo arm at step 21 has a 159 mm lever. The yellow drive index
follows the motor angle. The split output arm follows the load angle. The
compliance is in the coupling between them. The engraved outer dial stays
fixed while the circular target marks the commanded angle.

| Two independently driven columns lift a shared crate | A wave transfers motion between two floats |
| --- | --- |
| ![Opposed pads lifting a wooden crate](lab-lift.png) | ![Two floats and a wave inside a tank](lab-relay.png) |

These path-traced views use frames 14 and 11 of the default cooperative lift and
water relay recordings. The solver supplies positions, rotations and surface
motion. The fitted housings and surface finishes are for visual inspection.
The task camera uses the simpler measurement geometry.

~~~python
from roboassets import lab_models

lift = lab_models.load("team_lift")
members = lift["model"]["team"]["members"]
pinch = lab_models.load("pinch")
for part in pinch["parts"]:
    print(part["name"], part.get("surface", "rigid"))
~~~

Each call returns a fresh copy. Sensor IDs follow part order. Keep the
names, link frames and ordering fixed when revising display geometry.
The [hardware definitions](../src/roboassets/data/instruments.js) use
millimetres for machine dimensions and attach to recorded link frames.
The [fitted assemblies](../src/roboassets/data/lab_hardware.js) add the
column drives and pad brackets on the lift, the winding and shaft fittings
on the motor, and the frame and clamps on the tank. The stirrer crank
rotates about the drive center. The plunge rod changes length as the probe
moves. These parts illustrate the mechanism and have no mass or contact
response. The cloth weave follows the deforming grid. Six small water
samples use a blue tint in the path-traced views to make their motion
visible through the tank.

Material colors, metal content and roughness come from the shared finishes
in RoboAssets. Studio uses a GPU approximation. The offline renderer uses
Cycles, procedural surface texture and area lights.

## Laboratory models in Studio

Choose **Extended Models → [Laboratory models](http://127.0.0.1:3019/?reuse=extended&lab=all)**.
Search 14 categories by task, title or Python ID. Studio groups 137 trials
into 131 cards by shared geometry. Old Extended Models links still work.
Each trial has a task ID, its own controls and sensor readings. These IDs
are separate from the catalog counts, Saved and GGG export.

Start local Studio with `make roboassets/run` in the parent repository.
The local server uses the sibling RoboPhysics checkout and its
`.venv/bin/python`, falling back to `python3`. Set `ROBOASSETS_PYTHON`
to an interpreter with the RoboPhysics dependencies before starting Studio
to override that choice. Open Studio on HTTP using localhost or 127.0.0.1.

1. Open the [servo](http://127.0.0.1:3019/?reuse=extended&lab=servo). Under **Controls**,
   set the initial angle to 35° and choose **Run simulation**. The CPU
   solver starts at the packaged seed and computes a fresh trajectory.
2. Compare the angle traces under **Signals**. Scrub the timeline or play
   the motion. Try a second input partway through the run or import a JSON
   sequence with one bounded action vector per step.
3. Choose **Reset experiment** to restore the original controls and frame
   zero. During a run, **Cancel and reset** discards the pending result.

Try the [cooperative lift](http://127.0.0.1:3019/?reuse=extended&lab=team_lift) with
one pad open. Inspect **Collisions** or **Mesh** for the simulated geometry.
Fitted hardware is for display. The solver accepts only indexed tasks from
verified ZIPs and numeric input sequences within each task's limits.

The static site and standalone ZIP play two recordings. To change inputs
outside local Studio, extract the ZIP and use the task in Python.

~~~python
import json
from pathlib import Path
import robophysics

task = json.loads(Path("task.json").read_bytes())
env = robophysics.make(task, seed=42)
state, info = env.reset()
print(env.spec["action_names"])
~~~

Each ZIP includes `model.json` from `lab_models.load`, the native
`task.json`, a self-contained `replay.html`, attribution and license texts.
The task contains the simulation definition. Moving surfaces and particles
require the recorded frames or the solver. In particular, the gallery
previews are illustrations of recorded poses and may show extra fittings.
The [index](../studio/data/laboratory.json) lists SHA-256 hashes for the
packages and previews.

### Selection and release checks

Start with a functioning model, its task and two control sequences. Check the
resting geometry and motion against the solver and inspect the preview beside
similar models. Keep shared setups together, retain the individual trial IDs
and verify the control editor before promotion. Studio excludes the three catalog
robots below. Five groups share cards, giving 131 cards for 137 trials.
The counts describe experiments and browsing groups. All the hardware comes from the existing lab library.

| Card | Trials | What varies |
| --- | --- | --- |
| Vacuum pickup | vacuum_pick, curved_pick | Parcel and sphere contact |
| Fabric folding | fold, napkin | Pulling an edge or a corner |
| Paired compression | squeeze, stiffening | Boundary conditions and material response |
| Indentation and rebound | indent, recovery, strike | Probe loading, release and impact |
| Sphere in water | entry, plunge | Free entry and driven immersion |

The exporter reads the sibling [RoboPhysics checkout at 0e19970](https://github.com/RoboGoGoGo/RoboPhysics/tree/0e19970fcd273fde89a565c6ebd7c138f69bc42a)
for task definitions, viewer code and preview images. It records both runs
again on CPU with seed 42. Regenerate in an empty folder and compare before
replacing the release.

The [trial report](reviews/laboratory.csv) covers three solver runs per
task plus one request per task to the local Studio server. Together they
exercised 548 runs and 17,328 control steps. Verification checks the initial
state, frame counts, finite output and sensor response to an independent
input edit. It also checks both reference runs at every step for matching
actions, states, rewards and goal outcomes (relative tolerance 1e-6,
absolute tolerance 1e-8).

For the server check, each input combines 40% of the primary command
with 60% of the comparison command at that step, rounding whole doses.
The CSV gives an example signal and its largest absolute change from the
primary recording in the signal's own units. These checks cover solver
behavior. The display hardware remains illustrative.

~~~sh
export PYTHONPATH=src:../robophysics
python tools/export_laboratory.py --output build/laboratory
diff -r build/laboratory/public/laboratory studio/public/laboratory
diff build/laboratory/data/laboratory.json studio/data/laboratory.json
../robophysics/.venv/bin/python tools/verify_laboratory.py
python -m pytest tests/test_lab_models.py tests/test_laboratory_packages.py
(cd studio && node --experimental-strip-types --test tests/laboratory.test.mjs)
~~~

## Catalog robots

The [robot lab builder](../src/roboassets/robot_labs.py) exports the moving links and dynamics from the robot catalog. The rendering surfaces are grouped by link and finish. A link can carry several colors. Arm trials use joint dynamics without external contacts.

| Rig | Catalog model | What moves |
| --- | --- | --- |
| team_push | robot_dog, twice | Two free bases and 24 actuated joints push one 3 kg box. Three spheres guard each robot's front. |
| panda_reach | panda_arm | The unloaded seven-axis arm moves from the lift pose toward carry. |
| scara_transfer | scara_pick_robot | The empty quill retracts before the arm swings from pick toward transfer. |

The [push equipment](../src/roboassets/data/push_equipment.json) includes the crate casing, brass bands, direction marks, bumper locations and marked test lane. The stripes are visual only. The dynamics use a single rectangular box. Rebuild both JSON resources with `PYTHONPATH=src python tools/export_robot_labs.py`. Run the RoboPhysics sync script below and copy push_equipment.json to python/robographics/data in RoboGraphics.

## Export and render

In a RoboPhysics checkout with RoboAssets importable, run
`python scripts/sync_assets.py` to update its offline copy. Use
`python scripts/sync_assets.py --check` to detect drift. World models
must also agree with the standalone task JSON files. Rebuild the offline
pages with `python -m scripts.studio_replays`.

With sibling checkouts, Node.js and Blender 4.5, run from RoboPhysics in a
fresh output directory. Only the selected frame and its mesh data are exported.

~~~sh
mkdir -p build/lab
python -m zipfile -e docs/replays.zip build/lab
node scripts/export_frame.cjs build/lab/team_lift.html 14 build/lab/lift.json
blender -b --factory-startup --python-exit-code 1 \
  -P ../roboassets/tools/render_lab.py -- build/lab/lift.json build/lab/lift.png
~~~

Append `comparison` to the Node command to select the paired control.
Export a fresh path for every frame. The renderer fits a presentation camera
to the selected frame and adds a brushed optical table. Pass
`--gallery` with a .jpg target for a 640 × 400 library card, or use the
default 1440 × 960 PNG for a close view. The acrylic panels in the water
experiments transmit light in Cycles. Studio draws them after the water
surface with angle-dependent transparency. These images have
no calibration for policy training.

## Origin

Geometry and the original procedural fittings follow the
[RoboPhysics models at 0af39ef](https://github.com/RoboGoGoGo/RoboPhysics/tree/0af39eff3f1751a75a6c3a6f5aeb3356076730bf/robophysics)
by RoboGoGoGo contributors. This edition separates reusable geometry from
control, adds the cooperative lift, machined hardware and material definitions,
and renders the two images above. Code is Apache-2.0. Original model data and
images are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
