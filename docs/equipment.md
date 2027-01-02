# Kitchen equipment

[Browse 21 mechanisms](http://localhost:3019/?reuse=extended&equipment=combined) · [Download all 21](../studio/public/prototypes/kitchen.zip) · [Review records and file hashes](reviews/equipment.csv)

[Extended Models → Equipment](http://localhost:3019/?reuse=extended&equipment=reviewed) contains 17 reviewed designs. [Extended Models → Equipment previews](http://localhost:3019/?reuse=extended&equipment=previews) lists the remaining four with a specific limitation on each detail page. The [Pippin bottle capper](http://localhost:3019/?reuse=extended&equipment=previews&id=pippin_bottle_capper) raises the bottle 52 mm into a fixed bell. Its captive cap limits it to alignment and seating exercises. Both lists have their own counts outside the base catalog. Old links follow the current review decision.

The first kitchen batch adds 20 original mechanisms alongside the updated Quince wire cutter. Each [drawing](../src/roboassets/equipment) defines an individual assembly. The 32 joints include sliding plates, hinged jaws, revolving shafts and folding arms. Size and finish adjustments stay with each model. The drawings use estimated dimensions and masses and have no manufacturer SKU.

Select **Working poses** to compare the gallery with the resting positions. Open a design and try the action buttons. In **Motion preview**, drag a joint to any intermediate position or test an applied force. **Reset equipment** returns every joint to its starting position. For the [fry cutter](http://localhost:3019/?reuse=extended&equipment=reviewed&id=lotte_fry_cutter), check how the 25 fingers pass through the grid. On the [drying fan](http://localhost:3019/?reuse=extended&equipment=reviewed&id=fettuccia_pasta_drying_fan), move each arm separately.

Eight designs display a live measurement. Try **Raise** on [Pippin](http://localhost:3019/?reuse=extended&equipment=previews&id=pippin_bottle_capper) and watch the gap drop from 52 mm to zero. On the [expanding trivet](http://localhost:3019/?reuse=extended&equipment=reviewed&id=cirque_expanding_trivet), spread one side for 192 mm or both for 218 mm. Quince displays slice thickness. The ricer, tofu press, tea wringer, cake leveler and cookbook stand show the working clearance, height or spacing. All readings follow the selected scale.

The fixtures have fixed bases. A movement test measures mechanism travel. It does not establish food processing, breakage, threaded contact, liquid flow or safe operating loads. Each entry describes its omissions. The downloadable ZIP contains the GLB mesh, native GGG model with joints, both views, notes, inventory and attribution.

The [Maris ricer](http://localhost:3019/?reuse=extended&equipment=reviewed&id=maris_potato_ricer) passed review after its brass sleeve and steel ram received separate contact surfaces. The native solver uses strips to approximate the ricer and capper bores, churn barrel and sifter walls. Tests verify the minimum opening and check for gaps at one-degree intervals around each wall. Each tool has its own grip, stroke and stop.

## Use the native models

~~~python
import roboassets as ra
from roboassets import equipment

cutter = equipment.load("lotte_fry_cutter")
bench = ra.make_world([ra.Place("press", cutter)], dt=0.002)
force = bench.key("press.feed", "effort")
position = bench.key("press.feed", "q")
state = bench.step({force: 35}, steps=450)
print(state[position])  # 0.178 m at the forward stop
bench.reset()
~~~

Install RoboPhysics for the world example. Use `equipment.names()` for the complete collection, `equipment.names("active")` or `equipment.names("extended")` for one list, and `equipment.assessment(name)` for a status and a reason. New drawings start in Extended Models. Record the [individual review](../src/roboassets/equipment/review.py) before promotion. The review records give the closest existing design considered for each mechanism and explain the differences. The kitchen inventory includes the original Quince ID once.

## Expansion plan

The goal is 500 distinct additions. The first 20 new IDs are in the [inventory](reviews/equipment.csv). Quince was already present. The existing design, review repairs, size settings and finish options contribute zero to that target.

| Category | Planned | New designs delivered | Remaining |
| --- | ---: | ---: | ---: |
| Kitchen | 120 | 20 | 100 |
| Workshop | 100 | 0 | 100 |
| Industrial | 100 | 0 | 100 |
| Laboratory | 80 | 0 | 80 |
| Warehouse and logistics | 60 | 0 | 60 |
| Gardening | 40 | 0 | 40 |
| Total | 500 | 20 | 480 |

The four previews count as delivered models in Extended Models. For activation, Pippin still needs a loose-cap loading check, Vireo needs threaded advance or a slip limit, Scripta needs page pressure, and Ribbon needs a sheet connecting its reel and cutter.

## Release checks

The first review compared the released mesh in two poses with two views of each reference. It led to changes to grip clearance, support geometry, loading space and drainage trays. The initial Quince comparison also covered a cheese board and a fixed-blade plane.

- Index the prepared Studio packets before adding equipment. The first screen included 27,834 model IDs. Each new design is compared with existing IDs, GLB and preview hashes and all previously checked siblings. The layout check independently sorts normalized center and span coordinates. It ignores names, finishes, part order and overall scale. A maximum difference of at most 1.5% for equal part counts flags a candidate for inspection. The check can miss different part decompositions or flag unrelated arrangements.
- For each fixture, compare moving contact boxes with the fixed parts and other moving links. Slides use their complete swept envelopes. Hinges use 181 angular positions, including both stops. These conservative boxes can flag near misses, and angular samples can miss contacts between steps. Contact boxes can simplify curved walls and internal features.
- Verify the native round trip, link membership, mesh triangles, motion endpoints, independent joint operation, return and reset. Inspect the gallery and downloads before changing visibility. File checks alone do not establish realism.

From the module root, with RoboAssets, NumPy, trimesh, RoboPhysics, Blender and Studio prepared, rebuild the review files with the commands below. Review the staged images in `build/kitchen` before publishing them. The `-ref` views are local comparisons.

~~~sh
python -m tools.equipment.index
drawings=$(python -c 'from roboassets.equipment import DRAWINGS; print(" ".join(d.__name__.split(".")[-1] for d in DRAWINGS))')
python -m tools.equipment.stage $drawings
blender --background --factory-startup --python-exit-code 1 --python tools/equipment/render.py -- $drawings
python -m tools.equipment.publish
python -m pytest -q tests/test_equipment.py tests/test_kitchen_travel.py tests/test_quince.py tests/test_inspection.py
(cd studio && node --experimental-strip-types tests/prototypes.test.mjs)
~~~
