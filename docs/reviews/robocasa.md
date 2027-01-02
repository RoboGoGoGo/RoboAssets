# RoboCasa365 source and license review

[Per-file inventory](robocasa.csv) · [Twelve utensil previews](#utensil-previews) · [RoboCasa terms][terms] · [CC BY 4.0][by]

The [RoboCasa team][terms] publishes assets and datasets under **CC BY 4.0**
and software under MIT. Each CSV row records the collection license separately
from the checks still needed for the source item. Use **Source** on the [Studio homepage](http://127.0.0.1:3019/?source=robocasa)
to see RoboCasa365 or choose an upstream provider. A model can match both.
Its card shows the credit and license status. Open it for the source path,
modifications, limitations and original archive link.

## Catalog coverage

The [bundled download](../imported-0.21.0.zip) contains the 12 utensils
below. A complete local installation adds 3,772 models to the same catalog.
All imports are in Extended Models for review. Active counts are unchanged.

Use **Object types** after choosing the RoboCasa365 source. With the full conversion, [whole tomatoes](http://127.0.0.1:3019/?source=robocasa&object=tomato) have 17 IDs, [tomato slices](http://127.0.0.1:3019/?source=robocasa&object=tomato_slice) have 12 and the 25 [blenders](http://127.0.0.1:3019/?source=robocasa&object=blender) are separate from their 25 [lids](http://127.0.0.1:3019/?source=robocasa&object=blender_lid). In Python use `ra.search(source="robocasa", object_type="tomato_slice")`.

[Local type rules](../../src/roboassets/data/local_import_types.json) cover 213 families with 139 individual exceptions from a first visual pass over the thumbnails. Nine generated pizza cutters with unclear blade or handle geometry are listed under `pizza_cutter_prop`. The rules apply only to entries in the local index. They add no geometry to the release or candidates to kitchen sampling. Source labels, size estimates, reconstruction quality and mechanisms still need individual review.

| Inventory status | Files | What appears in Studio |
| --- | ---: | --- |
| Bundled | 12 | Lightwheel AI utensils in every build |
| Local import | 3,772 | The other 3,093 registered objects and 679 fixtures in local development |
| Procedural template | 2 | Counter templates require room dimensions and have no standalone visual mesh |
| Scene configuration | 120 | Layouts and styles are inputs to room generation and have no standalone model |

The CSV maps each model source to its stable `catalog_id`. The 3,784 IDs
appear as 3,755 cards after grouping identical ordered triangle coordinates
rounded to six decimal places. These counts do not establish distinct designs.
Select [articulated models](http://127.0.0.1:3019/?source=robocasa&motion=articulated)
to inspect the 500 fixtures with moving parts. The other 179 fixtures are fixed.

## Attribution and limits

| Source | Files | License evidence and outstanding checks |
| --- | ---: | --- |
| [Lightwheel AI objects][source] | 646 | RoboCasa and the [NVIDIA kitchen asset card][nvidia] list CC BY 4.0. Keep creator credits and check individual notices. |
| [RoboCasa fixture pack][fixtures] | 681 | CC BY 4.0 at collection level. Check component credits. Counts include parts such as handles. |
| [Objaverse 1.0][objaverse] | 870 | Individual licenses vary. Identify the original artist, source ID and license before redistribution. |
| [Luma AI text-to-3D via RoboCasa][objects] | 1,589 | RoboCasa lists CC BY 4.0. Check the generation terms before sharing. |
| [Kitchen layouts and styles][scenes] | 60 + 60 | RoboCasa lists CC BY 4.0. Review referenced textures and models separately. The inventory retains the train and test split. |

The [RoboCasa paper](https://arxiv.org/abs/2406.02523) describes generating
3D objects from text prompts with Luma AI and using text-to-image tools
for environment textures. The [Luma AI filter](http://127.0.0.1:3019/?source=luma)
uses the source registry's `aigen_objs` designation. We have no evidence
for labeling the other collections as text-to-3D or image-to-3D.

Counts use unique source paths. Of 3,105 registered object files, 29 appear
in two categories. The CSV preserves both categories separated by a vertical
bar. The fixture count includes every downloaded fixture `model.xml`,
regardless of whether the simulator selects it. The inventory excludes
unregistered objects, alternate poses, loose textures and demonstration episodes.

## Utensil previews

Lightwheel AI created these models, distributed by
the [RoboCasa team][terms] in the [Lightwheel object archive][source].
The source path for each ID is
`objects/lightwheel/wooden_spoon/<ID>/model.xml` under `robocasa/models/assets`.
The descriptive titles below were added by RoboAssets.

RoboAssets applied the registry scale of 0.95, converted Z-up OBJ meshes to
Y-up GLB, attached the source textures, approximated materials and rendered
the previews with RoboGraphics. On `WoodenSpoon011` we removed five zero-area
triangles and rebuilt normals. Sizes are X × Y × Z in the native Z-up frame.
The original preview study used fixed boxes. The bundled GGG models are
movable and include estimated grasp sites. Physical grasping and contact
with the original collision meshes remain unverified.

| Preview | Source ID and dimensions | Credit and license |
| --- | --- | --- |
| ![Notched serving spoon](robocasa/WoodenSpoon001.png) | **Notched serving spoon**<br>`WoodenSpoon001`<br>94.0 × 319.4 × 38.8 mm | Lightwheel AI via [RoboCasa365][source]<br>[CC BY 4.0][by] |
| ![Round serving spoon](robocasa/WoodenSpoon002.png) | **Round serving spoon**<br>`WoodenSpoon002`<br>92.8 × 317.0 × 38.9 mm | Lightwheel AI via [RoboCasa365][source]<br>[CC BY 4.0][by] |
| ![Small spoon with hanging hole](robocasa/WoodenSpoon003.png) | **Small spoon with hanging hole**<br>`WoodenSpoon003`<br>41.0 × 199.1 × 23.3 mm | Lightwheel AI via [RoboCasa365][source]<br>[CC BY 4.0][by] |
| ![Perforated mixing spoon](robocasa/WoodenSpoon004.png) | **Perforated mixing spoon**<br>`WoodenSpoon004`<br>47.8 × 244.9 × 17.7 mm | Lightwheel AI via [RoboCasa365][source]<br>[CC BY 4.0][by] |
| ![Solid mixing spoon](robocasa/WoodenSpoon005.png) | **Solid mixing spoon**<br>`WoodenSpoon005`<br>46.8 × 242.6 × 17.5 mm | Lightwheel AI via [RoboCasa365][source]<br>[CC BY 4.0][by] |
| ![Slotted spoon with pale head](robocasa/WoodenSpoon006.png) | **Slotted spoon with pale head**<br>`WoodenSpoon006`<br>50.4 × 219.5 × 19.3 mm | Lightwheel AI via [RoboCasa365][source]<br>[CC BY 4.0][by] |
| ![Pasta server](robocasa/WoodenSpoon007.png) | **Pasta server**<br>`WoodenSpoon007`<br>33.7 × 206.6 × 20.9 mm | Lightwheel AI via [RoboCasa365][source]<br>[CC BY 4.0][by] |
| ![Deep ladle](robocasa/WoodenSpoon008.png) | **Deep ladle**<br>`WoodenSpoon008`<br>51.9 × 203.0 × 40.2 mm | Lightwheel AI via [RoboCasa365][source]<br>[CC BY 4.0][by] |
| ![Flat paddle](robocasa/WoodenSpoon009.png) | **Flat paddle**<br>`WoodenSpoon009`<br>51.3 × 216.6 × 10.3 mm | Lightwheel AI via [RoboCasa365][source]<br>[CC BY 4.0][by] |
| ![Long slotted spoon](robocasa/WoodenSpoon010.png) | **Long slotted spoon**<br>`WoodenSpoon010`<br>61.8 × 336.4 × 9.8 mm | Lightwheel AI via [RoboCasa365][source]<br>[CC BY 4.0][by] |
| ![Three-tine server](robocasa/WoodenSpoon011.png) | **Three-tine server**<br>`WoodenSpoon011`<br>52.2 × 352.2 × 5.8 mm | Lightwheel AI via [RoboCasa365][source]<br>[CC BY 4.0][by] |
| ![Slotted turner](robocasa/WoodenSpoon012.png) | **Slotted turner**<br>`WoodenSpoon012`<br>37.8 × 241.8 × 4.2 mm | Lightwheel AI via [RoboCasa365][source]<br>[CC BY 4.0][by] |

When sharing a model or preview, retain the original ID, Lightwheel AI and RoboCasa
credits, [source link][source], [license link][by] and changes above.
Identify any further changes. Each PNG also carries these credits in its
metadata.

## Install the local models

Use RoboCasa [revision e1e5355][terms] with the object, fixture and scene
files installed. In the RoboCasa Python environment, run these commands
from the RoboAssets checkout.

```sh
mkdir -p build/casa
python tools/robocasa_inventory.py build/casa/files.csv --registry build/casa/registry.json
diff -u docs/reviews/robocasa.csv build/casa/files.csv
```

Check that the inventory matches. Switch to the RoboAssets Python
environment and set `ASSETS` to the path of `robocasa/models/assets`.
Allow about 5 GB for output in `build/casa`. Conversion reads local files.
Use `--resume` only for a retry with unchanged inputs and converter.

```sh
python -m pip install -e '.[exchange]' numba
OPENBLAS_NUM_THREADS=1 python tools/import_robocasa.py "$ASSETS" --workers 4
python tools/install_imports.py
```

The installer checks the conversion report, mesh nodes, sizes, attribution
and SHA-256 hashes before replacing the local index. The two counter
template messages are expected. Only `tools/install_imports.py --release`
rebuilds the shared utensil archive and ledger. Keep the remaining files
local pending individual source and interaction review.

Run Studio on localhost in development mode and reload the homepage.
Static builds exclude the local index and geometry. In a new Python session,
use the same IDs with the regular search, load and export functions.

A separate Python installation, including a simulator's virtual environment,
can use the same converted models. Set these paths from the RoboAssets
checkout before importing the package. The first points to the shared ZIPs.
The second points to the trusted local conversion directory containing
`index.json` and `models/`. Omit the second for the shared collection alone
when using a wheel.

```sh
export ROBOASSETS_PACKS="$PWD/docs"
export ROBOASSETS_ROBOCASA="$PWD/build/casa"
```

```python
import roboassets as ra

utensils = ra.search(source="robocasa", family="wooden_spoon")
model = ra.load(utensils[0].name)
print(ra.quality(model.name).origin)
ra.export(model, "utensil.glb")
fixtures = ra.search(source="robocasa", motion="articulated")
matches = ra.search("spoon", scope="installed")
```

Use `scope="installed"` to search the base Python presets and these imports
together. Unfiltered release counts retain their existing scope. An installed
wheel outside this checkout needs `ROBOASSETS_PACKS` pointing to the
directory containing the bundled ZIP.

## Conversion and validation

The importer uses the first registered configuration for each object,
applies registry scale, centers the base and converts the visual meshes to
metric GLB. It removes degenerate triangles, estimates materials, compresses
textures to at most 512 pixels per side and uses average colors on surfaces
without texture coordinates. Each GLB carries source and change notes.
Studio downloads and `ra.save_layout` ZIPs include credits for installed
imports in `object-sources.json` and the `origins` section of `index.json`.
Python layouts store inline physics definitions. Camera renders still
require the matching installed mesh and the RoboGraphics assets extra.
The catalog GGG checksum in the credits identifies the source definition
even when a layout contains modified copies. Keep the credits and describe
any further changes when sharing a layout.

GGG uses Z-up box proxies and estimated masses. A movable object uses one
box with contact sites estimated from the mesh when graspable. A fixture
uses a box per visual mesh. Openings can be blocked. The importer keeps
the first control per moving hierarchy and the longer side of travel from
rest. Continuous knobs preview one turn. It estimates handles and clamps
negative friction loss to zero. Check the retained joint count on the model.
Secondary and nested motion, appliance effects and simulator task logic
are incomplete or absent. Verify clearances and interactions before use.

[terms]: https://github.com/robocasa/robocasa/tree/e1e5355827e76b937255d252d053017e9a225bbd#license
[by]: https://creativecommons.org/licenses/by/4.0/
[source]: https://utexas.box.com/s/vckqvvkh1z8t69k8qcpcmee6k66stii4
[fixtures]: https://utexas.box.com/s/idbncsadpnaz1jfl4i6m8qejawk7p9pi
[nvidia]: https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Manipulation-Objects-Kitchen-MJCF
[objaverse]: https://huggingface.co/datasets/allenai/objaverse#license
[objects]: https://robocasa.ai/docs/build/html/assets/objects.html
[scenes]: https://github.com/robocasa/robocasa/tree/e1e5355827e76b937255d252d053017e9a225bbd/robocasa/models/assets/scenes
