# Editing active models

[Try the TONSTAD dresser](http://localhost:3019/?id=dresser) · [Check any preset by ID](customization.csv)

Open **Customize size & materials** on a model page. Set **Uniform size** between 50% and 150%. Pick **All visible parts** or select individual parts to apply a base color and matte, satin, gloss or metal finish. Part settings take priority over whole-model settings. **Contact friction** changes a specific collision shape, which can be distinct from the visible part. Use **Reset edits** to return to catalog values.

The [Grip test](../grip.md) uses the edited span, mass and collision friction. At 125% size a preset has 1.25 times the original span and about 1.95 times the mass. Changing color or finish alone leaves traction unchanged. Exit the grip test before editing. Reset physical edits to use the original **Drop test** or **Drive** controls.

Save edits before navigating to another model or preset.

| Output | What it contains |
| --- | --- |
| Save edited GGG | Editable GGG/1 JSON with the native geometry, colors, finishes, contact properties and joints at rest. Read with `ra.ggg.loads(path.read_bytes())`. |
| Scene capture → Save posed GLB | The visible model at its current pose, scale and appearance, including textures. |
| Scene capture → Save image and state | PNG, camera matrices, action state, joint fractions and edit settings. The model matrix already includes the size change relative to the original model. |
| Original file downloads | The released files. Separate URDFs, rig controllers, packs and layouts keep their original dimensions. |

## Coverage

The [audit](customization.csv) covers **9,458 active designs and 13,655 presets**. Each row represents a preset. Group by `design` for historical lines. The ten mallet lines share one Active card.

- All 13,655 passed the Python and Studio export checks at 125% scale with a color, finish and contact friction change. Python read each Studio export, saved a binary inline GGG and reopened it. The audit checks mass scaling, joint travel and handles. The source models remain unchanged.
- All 310,268 visible part records resolve to glTF meshes with metallic-roughness materials, including meshes nested within scan nodes. 6,557 presets have base-color textures. A base-color factor tints the image and preserves baked detail. A scan may have a single editable surface. Use the posed GLB for the edited visual. Native GGG models of scans store a physical proxy, and Python's stock scan loader retrieves the original textured skin.
- 1,037 historical size lines have five published width presets each. Use **Configure** for available presets or `ra.create(..., width_mm=...)` for intermediate sizes within the series. Python also provides independent dimensions on `cabinet`, `drawers` and `refrigerator`. Uniform scaling preserves proportions on all designs.
- Surface settings change appearance. Friction overrides are estimates. At constant density, mass scales with the cube of size. Angular limits stay fixed and linear travel scales with size. Motors, damping and sensor calibration are unchanged. Recheck physical behavior and clearances before using resized models in data collection.
- These tests cover file structure and numeric edits across the active catalog. Interactive browser checks include a drawer and a textured scan. They do not establish photorealism, manufacturer color accuracy or task success for every variation.

## Repeat the checks

From the module root with the Studio catalog prepared and RoboAssets installed, run

```sh
mkdir -p build
(cd studio && ROBOASSETS_EDIT_RECORDS=../build/edits.jsonl node --experimental-strip-types tests/edits.test.mjs)
python examples/audit_customization.py --studio build/edits.jsonl > build/customization.csv
```

With Studio running, use `node studio/tests/capture.mjs` for the browser checks.
