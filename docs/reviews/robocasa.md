# RoboCasa365 source and license review

[Per-file inventory](robocasa.csv) · [Twelve utensil previews](#utensil-previews) · [RoboCasa terms][terms] · [CC BY 4.0][by]

The [RoboCasa team][terms] publishes assets and datasets under **CC BY 4.0**
and software under MIT. Each CSV row records the collection license separately
from the checks still needed for the source item. The inventory describes
files in a local installation. None of these records adds a design to Active
or Extended Models.

| Source | Files | License evidence and outstanding checks |
| --- | ---: | --- |
| [Lightwheel AI objects][source] | 646 | RoboCasa and the [NVIDIA kitchen asset card][nvidia] list CC BY 4.0. Keep creator credits and check individual notices. |
| [RoboCasa fixture pack][fixtures] | 681 | CC BY 4.0 at collection level. Check component credits. Counts include parts such as handles. |
| [Objaverse 1.0][objaverse] | 870 | Individual licenses vary. Identify the original artist, source ID and license before redistribution. |
| [Luma AI generation via RoboCasa][objects] | 1,589 | RoboCasa lists CC BY 4.0. Generation provenance remains to be checked. |
| [Kitchen layouts and styles][scenes] | 60 + 60 | RoboCasa lists CC BY 4.0. Review referenced textures and models separately. The inventory retains the train and test split. |

Counts use unique source paths. Of 3,105 registered object files, 29 appear
in two categories. The CSV preserves both categories separated by a vertical
bar. The fixture count includes every downloaded fixture `model.xml`,
regardless of whether the simulator selects it. The inventory excludes
unregistered objects, alternate poses, loose textures and demonstration episodes.

## Utensil previews

**Visual pilot only.** Lightwheel AI created these models, distributed by
the [RoboCasa team][terms] in the [Lightwheel object archive][source].
The source path for each ID is
`objects/lightwheel/wooden_spoon/<ID>/model.xml` under `robocasa/models/assets`.
The descriptive titles below were added by RoboAssets.

RoboAssets applied the registry scale of 0.95, converted Z-up OBJ meshes to
Y-up GLB, attached the source textures, approximated materials and rendered
the previews with RoboGraphics. On `WoodenSpoon011` we removed five zero-area
triangles and rebuilt normals. Sizes are X × Y × Z in the native Z-up frame.
The local GGG tests used fixed boxes. Grasping and contact with the original
collision meshes remain unverified.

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

When sharing a preview, retain the original ID, Lightwheel AI and RoboCasa
credits, [source link][source], [license link][by] and changes above.
Identify any further changes. Each PNG also carries these credits in its
metadata.

## Reproduce the inventory

Use RoboCasa [revision e1e5355][terms] with its object, fixture and scene
files installed. Run this from the RoboAssets checkout with the RoboCasa
Python environment. The script reads local files and the object registry.

```sh
mkdir -p build
python tools/robocasa_inventory.py build/robocasa.csv
diff -u docs/reviews/robocasa.csv build/robocasa.csv
```

[terms]: https://github.com/robocasa/robocasa/tree/e1e5355827e76b937255d252d053017e9a225bbd#license
[by]: https://creativecommons.org/licenses/by/4.0/
[source]: https://utexas.box.com/s/vckqvvkh1z8t69k8qcpcmee6k66stii4
[fixtures]: https://utexas.box.com/s/idbncsadpnaz1jfl4i6m8qejawk7p9pi
[nvidia]: https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Manipulation-Objects-Kitchen-MJCF
[objaverse]: https://huggingface.co/datasets/allenai/objaverse#license
[objects]: https://robocasa.ai/docs/build/html/assets/objects.html
[scenes]: https://github.com/robocasa/robocasa/tree/e1e5355827e76b937255d252d053017e9a225bbd/robocasa/models/assets/scenes
