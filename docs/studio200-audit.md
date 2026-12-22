# Studio 200 photorealism audit

This audit applies to the [original archive](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/202ac7d578340f78038260de1bb62d587940a3e4/docs/studio200-0.21.0.zip). See the [revised gallery](studio200.md) and [198 visual comparisons](studio200-comparison.pdf) for the subsequent changes.

**195 of 200 models need visible changes.** Five are ready for comparison with photographs. I would approve none of the 200 as photorealistic on the available evidence.

[Download the illustrated audit · 41 pages](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/main/docs/studio200-audit.pdf) · [Filter the findings and fixes by model](studio200-audit.csv) · [View the original gallery](https://github.com/RoboGoGoGo/RoboAssets/blob/202ac7d578340f78038260de1bb62d587940a3e4/docs/studio200.md)

Each row of the PDF shows the published Studio preview and two additional views of the exported GLB. The numbers match the [original inventory](https://github.com/RoboGoGoGo/RoboAssets/blob/202ac7d578340f78038260de1bb62d587940a3e4/docs/studio200.csv). The audit covers the 0.21.0 archive as released on 22 December 2026. It changes no models.

## Decisions

- **Rebuild** the main shape or a defining feature. The object would still look wrong with perfect textures.
- **Refine** the existing shape. Correct local geometry, surface finish, seams, markings or small parts.
- **Compare** the strongest candidates with matched photographs before deciding how much more work they need. These are the **chef’s knife (1), bread knife (2), round dining table (107), soccer ball (152) and camping mug (171)**.

| Inventory | Category | Rebuild | Refine | Compare | PDF pages |
| --- | --- | ---: | ---: | ---: | ---: |
| 1–25 | Kitchenware | 13 | 10 | 2 | 2–6 |
| 26–50 | Food and groceries | 16 | 9 | 0 | 7–11 |
| 51–75 | Hand and power tools | 16 | 9 | 0 | 12–16 |
| 76–100 | Mechanical parts and hardware | 13 | 12 | 0 | 17–21 |
| 101–125 | Furniture | 10 | 14 | 1 | 22–26 |
| 126–150 | Household and personal items | 12 | 13 | 0 | 27–31 |
| 151–175 | Sports and outdoor equipment | 11 | 12 | 2 | 32–36 |
| 176–200 | Electronics and office equipment | 12 | 13 | 0 | 37–41 |
| **1–200** | **All models** | **103** | **92** | **5** | **2–41** |

## What to fix first

1. **Openings and contact surfaces.** The colander (21) has dots over solid metal, the combination wrench (54) has a handle crossing the ring, and the hinge (96) has screw marks over solid plates. Verify each opening from both sides and at an oblique angle.
2. **Material behavior.** The French press (17), measuring jug (24) and glass coffee table (106) obscure the objects behind them. Model the glass edges and thickness, then check transmission against a patterned background in both Studio and a separate renderer.
3. **Organic shapes and fabric.** Break up the repeated lobes of the broccoli (31), build rolled layers into the croissant (41) and connect the folds of the towel (138). Check their silhouettes under flat light before adding fine texture.
4. **Controls and markings.** The multimeter (75), laptop (176) and label maker (199) need recognizable controls, legible markings and recessed interfaces. Review a close view at the intended display size.

## Evidence and limits

The visual judgments cover silhouette, visible construction, material response and object-specific detail. I inspected the 200 archived previews and 400 additional renders. The [Blender review script](../examples/review_glb.py) rendered each exported GLB under three area lights using Cycles, orthographic projection, 512 × 512 pixels, seven samples and denoising. Camera directions from the object center were `(-0.38, 1, 0.42)` and `(0.08, -0.45, 1)` in Blender coordinates. The PDF uses JPEG copies. Framing is independent per object. Small defects can be hidden at this resolution.

The material inspection found **17 distinct base-color images** across the pack. **196 models** use only images that occur in other models. **197 models** have a largest base-color image of 256 × 256. The two knives and soccer ball use larger images. **All 200** use only opaque materials without the glTF transmission extension.

For the CSV, image identity is the SHA-256 digest of decoded RGB pixels before material tinting. `max_base_map_use_count` counts distinct models, including the current one, using its most widely shared base-color image. The most common image appears in 124 models. Shared maps can work well for uniform materials. The [procedural material code](https://github.com/RoboGoGoGo/RoboAssets/blob/202ac7d578340f78038260de1bb62d587940a3e4/src/roboassets/collection/visual.py) also varies tint and surface treatment. Image counts and dimensions alone do not determine any decision.

The [package tests](../tests/test_studio200.py) cover technical properties. This review makes no claim about physical interaction or exact product fidelity. The CSV carries forward the inventory’s product references. A subsequent review should match camera angle, scale and lighting to photographs of the intended object, compare front, rear and close views, and check the actual exported file under a second lighting setup.

[Reviewed archive at commit 202ac7d](https://raw.githubusercontent.com/RoboGoGoGo/RoboAssets/202ac7d578340f78038260de1bb62d587940a3e4/docs/studio200-0.21.0.zip) · SHA-256 `7cbc889d97575ae0cde4b211e2d6e3adb3460975b87d7735cec2c1c1e1b9920a`
