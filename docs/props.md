# Everyday props in Extended Models

[Browse the 2,025 props](http://localhost:3019/?reuse=props) · [Frying pan](http://localhost:3019/?reuse=props&id=prop_frying_pan_11931f4d) · [Wrench](http://localhost:3019/?reuse=props&id=prop_wrench_0a727310) · [Source and file inventory](../src/roboassets/data/props.json)

These 45 packs each contain 45 adapted meshes, full-size previews, GGG definitions and an attribution index. The 26 families include 184 seating models, 134 hand tools, 101 tableware models and 287 small animal figures. The figures represent rigid toys or ornaments. Some objects are stylized, some are scans, and some are deliberately low polygon. Use these models to vary recognition, clutter, placement and guided grip trials. The original creators designed the meshes.

## Try a model

Open the [cookware family](http://localhost:3019/?reuse=props&family=props_cookware) and select the pan. In **Grip test**, set the opening above the span of the contacts and try different forces. Use **Reset grip test** to rewind. **Drop test** uses the same rigid proxy. **Download this pack of 45 props** provides the matching archive. For Python, keep it under `docs/` in this checkout or set `ROBOASSETS_PACKS` to the directory containing the ZIP.

```python
from roboassets import ParallelGrip, props

name = "prop_frying_pan_11931f4d"
assert name in props.names("frying pan", family="props_cookware")
row = props.info(name)
print(row["creator"], row["source"], row["size"], row["mass"])
model = props.load(name)
trial = ParallelGrip().bind(model)
print(trial.span, trial.fits)
mesh = props.visual(name)
```

The longest dimension is an estimate for the object class. Other dimensions follow the source aspect ratio. The origin is at the bottom center of the bounding box. The mesh is Y-up and the native physics definition is Z-up. The ledger gives native dimensions in metres and mass in kilograms. Mass, material and friction are estimates. The free rigid box fills gaps, hollows and undersides. Details, contents and controls are fixed. A lifted pot cannot pour and a rigid electronics prop has no simulated controls. A contact on a triangle does not establish a stable grasp, a stable resting pose or collision-free reachability. Check task-specific clearances and scale before training.

## Selection and evidence

The [screening ledger](reviews/props-screen.csv) records 6,652 source candidates. Conversion excluded 397. Of 6,255 previews, 2,724 advanced from the first visual screen. Source and similarity checks removed another 347. Of the remaining 2,377 comparisons, 26 failed the source render check and 326 were set aside during visual or source review. The release contains 2,025. Counts exclude Active repairs, presets and repacks.

- Each retained source has its original Sketchfab title, creator, source URL, Objaverse path, source digest, modifications and license in the [inventory](../src/roboassets/data/props.json). All retained entries carry [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Preserve the credits and note further changes. GLB extras, pack indexes and Studio project downloads carry attribution.
- The review used contact sheets with a source render, converted preview, reverse angle, a shortlisted peer and a prior catalog neighbor. These are small render comparisons. They do not establish an exact match to a commercial product or source photograph. Lighting and material response can differ in Studio. The conversion flattens transforms, removes degenerate triangles and limits base color textures to 384 pixels on their long side. Other texture channels and transparent effects can be lost.
- The prior-neighbor search compared normalized preview masks against 27,834 existing presets. Peer screening compared three axis-sorted projections with independent scale and reflections. The inventory records the closest peer in the shortlist, which can include a candidate subsequently excluded. Scores are screening signals. Alternating mask samples can change with reflection. [Seven reverse comparisons](reviews/props-pairs.csv) above 0.95 were inspected at larger scale. The [shape ledger](reviews/props-shapes.csv) reports the width and depth as percentages of the bounding box at five elevations, plus a normalized vertex digest. No two retained meshes share a digest. These checks can still miss duplicates in different poses or tessellations.
- The exporter checked both contacts against mesh triangles, native loads and dimensions on all models. [Python checks](../tests/test_props.py) and [Studio checks](../studio/tests/props.test.mjs) cover pack integrity, direct access, mesh parsing, credits, drop, grip and release. Node substitutes a bitmap loader for the browser. Pillow decodes the texture images in the conversion pipeline.

## Rebuild

Use the original GLBs distributed through [Objaverse](https://huggingface.co/datasets/allenai/objaverse) at the recorded `path` values. Stage each in `build/extended-next/sources/<uid>.glb`. Use a source checkout with RoboAssets installed and NumPy, Numba, Pillow, OpenCV and trimesh available. The converter verifies the source SHA-256 before loading. Keep the reviewed inventory as input. Run from the module root.

```sh
python tools/props/convert.py
python tools/props/release.py
python tools/props/audit.py
python -m pytest -q tests/test_props.py
cd studio
node scripts/prepare.mjs --if-needed
node --experimental-strip-types --test tests/props.test.mjs
```

Recheck any changed source or preview against the other designs before updating the review records. The base library, original quality release and construction supplement remain independently addressable.
