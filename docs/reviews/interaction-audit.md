# Where to start repairing RoboAssets

Audit of [e3ad8b6](https://github.com/RoboGoGoGo/RoboAssets/tree/e3ad8b60117c088b00a44ac3e3f0ba18090cb2a2), 26 December 2026. This is a baseline. All IDs, models and packs are unchanged.

**Start with [MOSSJÖN](http://127.0.0.1:3019/?id=ikea_30564333) and [DYRGRIP](http://127.0.0.1:3019/?id=ikea_80309302).** The cabinet exercises door selection and reach. The glass exercises contact placement on a curved surface. Both illustrate errors that pass file and motion checks.

## Repair queue

[133 photo comparisons](ikea-triage.csv) · [1,990 pairs of grasp sites](ikea-grasps.csv) · [601 earlier everyday product flags](../daily-review.csv)

The first CSV starts with the five examples below and groups the remaining rows by what to inspect. **54** concern mechanisms or moving parts, **65** concern shape, components or finish, and **14** need more evidence. These are review priorities. All remain open. Start Studio with `make run` in RoboAssets to use the ID links.

| Studio ID | Saved listing or image | Released model | First check after repair |
| --- | --- | --- | --- |
| [ikea_30564333](http://127.0.0.1:3019/?id=ikea_30564333) | MOSSJÖN, about 600 mm wide, two glass doors above open shelves | 350 mm wide, one tall door | Open each door separately, then reach into the lower shelves with both doors shut. |
| [ikea_s89392250](http://127.0.0.1:3019/?id=ikea_s89392250) | SMÅSTAD desk, about 800 mm deep, two drawers | 440.5 mm deep book bin, one slide | Check desk clearance and pull one drawer while the other stays closed. |
| [ikea_s19332373](http://127.0.0.1:3019/?id=ikea_s19332373) | BOAXEL, about 1,248 mm wide, two banks of three baskets | 619 mm wide, two slides in one bank | Test all six pulls and check adjacent basket clearance. |
| [ikea_s09560978](http://127.0.0.1:3019/?id=ikea_s09560978) | PAX / ÅHEIM, about 498 mm wide with a mirrored door | 1,499 mm open wardrobe, four drawers | Verify mirror placement, swing direction and rail access. |
| [ikea_70421342](http://127.0.0.1:3019/?id=ikea_70421342) | RASSLA, five hanging fabric compartments | Six sliding wire baskets | Verify suspension and access to each compartment. Disclose any rigid fabric approximation. |

Check the SKU and assembly drawing before changing each recipe. Recheck other users of the same base. The [IKEA variant table](../../src/roboassets/data/ikea.json) selects an existing base, dimensions and finish. [Fixture layout overrides](../../src/roboassets/collection/ikea.py) determine which fronts actually move. Resizing a glass tower alone would leave MOSSJÖN with the wrong door count.

## Grasp sites that miss the visible object

For each free-body model in the [2,390-item assortment](../ikea.csv), I measured both L1 grasp sites against every triangle of its packed GLB at rest. The CSV gives site spacing and unsigned nearest-surface distances in millimetres. In **700 of 1,990** models at least one site is over 1 mm from the surface. **330** exceed 10 mm. Nine of the 700 also appear in the photo queue. The 1 mm threshold is a review choice. A point can be inside or outside the mesh. A small distance alone cannot establish finger clearance, support under load or grasp success.

[Model.asset](../../src/roboassets/collection/parts.py) places sites on opposite faces of a selected part's bounding box. [Place.interaction_points](../../src/roboassets/scene.py) uses its center and half sizes. The midpoint of a box face can be in empty space on a stem, bent tube or open frame.

For example, [ikea_80309302](http://127.0.0.1:3019/?id=ikea_80309302) shares its GLB with `pbr_dyrgrip_flute`. The saved white wine glass image shows a wider bowl. Its two sites are 70 mm apart and **each misses the nearest triangle by 31.192 mm**. The 70 mm span describes the base width, but the sites sit at stem height. Correct the glass profile, choose a physically supported pair on the finished mesh and check the matching collision shape. Then test approach, lift, hold and release. Check other glasses made with that base.

As a starting filter, 429 models have site spacing at or below 80 mm, the largest opening exercised in the [Panda jaw test](../../tests/test_panda.py). Of those, 126 exceed the 1 mm distance threshold. This filter ignores object weight, approach direction and finger thickness.

Across the photo queue and the 1 mm grasp screen there are **824 distinct IDs** (133 + 700 − 9). The separate [template reuse audit](reuse.md) flags 740 for review and leaves 84 unflagged, including RASSLA. Filtering template reuse alone would miss these cases.

## How the photo queue was selected

- **Size screen.** Of 2,390 titles, 584 have three consecutive inch dimensions the script can read. Taking them in X, Y, Z order and comparing to model bounds at rest flagged **106** rows with at least one axis differing by 20% or more, including 61 articulated models. In 91 of the 106, at least one flagged axis lacks a recorded listing dimension in the original CSV. Check set dimensions, axis order, handles, mounting and accessories before accepting any inferred size. The other 1,806 titles were outside this screen.
- **Shared files.** Across all presets, 15 pairs have identical Studio previews. Seven of those pairs also share identical GLB bytes across packs. The seven IKEA rows have blank `same_glb_as` fields. The 2,390 GLBs are distinct *within* the IKEA expansion. Look across Home 200, Access 200 and Motion 200 as well. A lamp sold with a bulb and a standalone lamp can reasonably share the lamp body.
- **Visual review.** The 106 size flags and 30 IDs in repeated previews overlap on three IDs. I compared each of the 133 release previews side by side with its locally cached listing image. Two wardrobe IDs, `ikea_s79607425` and `ikea_s79607430`, share one photo. The queue records source links, image and artifact hashes, recipe, model bounds, joint names and the observation for each ID. The `listing_axes` and `possible_set` fields come from the IKEA inventory. Blank fields on earlier packs mean unavailable. Photo files stay outside the release. These single-view comparisons leave hidden surfaces and exact variant matches open.

## Physical checks on those 133 IDs

- All 133 packaged GGG models equaled their Python loads. Their Studio GLB and GGG payloads matched the pack hashes. The [mesh test](../../tests/test_product_meshes.py) found connected visible geometry within each of 373 links at 0.01 mm tolerance, with positive-area faces and closed solids.
- Using RoboPhysics `0e19970`, all 240 current joints on the 80 fixtures reached their positive stop, closed and reset individually. Each direction used 500 steps of 2 ms with signed effort of magnitude 100 in native units. This checks available travel under drive. It cannot establish that the right joints exist, that the effort is realistic or that a gripper can reach the handle.
- All 53 free bodies used L1 contacts, settled back down 5 mm after a 5 mm upright release over 150 steps of 2 ms, and restored their initial position on reset. These checks did not exercise a robot policy.

## Catalog baseline and limitations

The [quality archive](../quality-0.21.0.zip) reproduced from source. It contains 20,669 default entries across 607 families and 4,640 additional widths. Counts include configurations sharing parts. The geometry screen reports 15,629 close default pairs, including 13,318 matching normalized layouts. Scans add [65 occupancy comparisons](capture-pairs.csv) at 90% overlap or higher. Repeated source URLs include supplier tables and alternate representations. Neither shared references nor mesh hashes alone determine whether a product deserves a separate design.

All 144 versioned 0.21.0 ZIP files read without CRC errors. Every preset had a GLB with a valid header, nodes and meshes. Of the 25,309 local Studio model packets, 25,205 matched the archived GLB bytes. The other 104 IDs exactly match the [documented Studio surface updates](../../studio/README.md#surface-detail) for 70 vehicles and 34 upholstered designs.

Studio decoded one eligible drop proxy for each of its 18,853 free models (11 spheres, 1,324 cylinders and 17,518 boxes). The Python inventory has 18,873 free presets. Studio treats 20 of those as articulated rigs. The default collision envelope can cover an opening or omit a curved feature. Check the detailed native contact model before using an asset for insertion or containment.

The [archived preview report](after-operate.zip) reproduced byte for byte. All 25,309 previews had detectable foregrounds. Of 6,574 candidate reference images, 6,250 produced automated measurements, 324 were inconclusive and 14,095 default entries had no candidate. Many are original designs or scans. Only the 133 entries above received a new manual comparison.

Across 16 targeted Python test files, 569 tests passed and 15 failed. Both new audit tests passed separately. Keep these failures separate from product review.

| Failure | Interpretation |
| --- | --- |
| Ten refrigerator cases in `test_interactions.py::test_controls` | The generic fallback requests `u.flow.flow` for a thermal appliance. The dedicated refrigerator actuation tests passed. |
| Search, link connectivity and compound mass in `test_interactions.py` | The suffix assertion rejects worktop spacers. The bounding-box check connects only 66 of 184 visible parts on a mobile Panda link. Inspect rig geometry separately. The AirTag L1 model uses radial contacts where the test expects compound contacts. |
| `test_product_families.py::test_no_size_only_designs` | Peach and salad tomato share a normalized shape. Inspect the produce geometry and distinguish intended variants from substitutions. |
| `test_variants.py::test_designs_and_interpolation` | A fixed count formula expects 6,279 entries after the creation and interpolation checks. Reconcile the test with the current inventory. |

## Repeat locally

Use the [installation instructions](../../README.md#install), the exchange and test extras, and the sibling RoboPhysics checkout. Run from the RoboAssets root. The size check reads live Python bounds. The grasp check compares current native sites with released GLBs, so rebuild affected packs before evaluating a geometry change.

```bash
python examples/audit_catalog.py --check
python examples/audit_captures.py > /tmp/capture-pairs.csv
python examples/audit_ikea.py > /tmp/ikea-sizes.csv
python examples/audit_ikea_grasps.py > /tmp/ikea-grasps.csv
python -m pytest -q tests/test_ikea_audit.py
python -m pytest -q tests/test_{quality,visual_audit,captures,daily,ikea,collections,sewing,ggg,automation,handling,interactions,product_families,variants,refrigerators,panda,consumer}.py
```

For preview screening, follow the [local photo procedure](README.md#repeat-locally). The two new scripts do not make visual judgments or overwrite the manual queue.
