# Laboratory models for RoboPhysics

The 137 instruments form a separate library from the retail and robot catalogs.
The [model file](../src/roboassets/data/instruments.json) contains 33 world
models and 104 experimental rigs. Geometry is local to each link, in metres.
The rigs have 879 rigid parts sharing 301 unique meshes. At each step
RoboPhysics supplies the current vertices for the 83 deforming surfaces
and the positions of 34 particle groups.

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
Material colors, metal content and roughness come from the shared finishes
in RoboAssets. Studio uses a GPU approximation. The offline renderer uses
Cycles, procedural surface texture and area lights.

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
to the selected frame and adds a shadow-receiving floor. These images have
no calibration for policy training.

## Origin

Geometry and the original procedural fittings follow the
[RoboPhysics models at 0af39ef](https://github.com/RoboGoGoGo/RoboPhysics/tree/0af39eff3f1751a75a6c3a6f5aeb3356076730bf/robophysics)
by RoboGoGoGo contributors. This edition separates reusable geometry from
control, adds the cooperative lift, machined hardware and material definitions,
and renders the two images above. Code is Apache-2.0. Original model data and
images are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
