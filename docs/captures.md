# Object library

These 20 packs contain 1,000 rigid models. Each download includes 50 textured GLBs, corresponding GGG proxies, previews, a source inventory and a notice. [Browse in Studio](http://localhost:3019/?sort=latest&q=object%20library) or [open the complete inventory](captures.csv).

- **850 scans** come from [Scanned Objects by Google Research](https://goo.gle/scanned-objects), © 2020 Google LLC, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The conversions preserve OBJ triangle geometry, normals and texture coordinates, change the coordinate frame and compress the texture atlas at up to 2,048 pixels.
- **150 artist models** come from [Poly Haven](https://polyhaven.com/), [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Each credit and source is listed in the inventory. We centered the glTF scenes on the support plane, embedded their mesh buffers and recompressed the 1K material maps.

The count describes separate 3D assets. Some products are related sizes, colors or packaging variants with separate scans. A boxed product is a scan of the package. A multi-piece set moves as one rigid object. Some scans have rough edges, baked lighting and gaps in fine details. Transparent materials can look dark in Studio.

## Evidence and limits

Each Studio preview was compared at contact-sheet scale with its source thumbnail for shape, color and labeling. Five suspect entries were replaced during review. The inventory pairs SHA-256 checksums of source geometry, source textures, source view, GLB and Studio view. For Poly Haven, the input hashes cover concatenated buffers or image files in glTF order. The source views are renders from the same assets. Independent product photo comparisons and physical measurements remain outstanding.

The GLB carries the detailed appearance. A GGG file alone describes a box fitted to the mesh bounds, with estimated mass, friction and opposing grasp sites. Its solid volume fills openings such as handles or bowls. These models have no moving internal parts. Validate contacts and inertia before using them for manipulation experiments.

## Use in Python

A checkout reads the versioned files from `docs/`. With a package installation, point `ROBOASSETS_PACKS` at the directory containing the downloaded ZIP files. For example, download objects02 for this mouse. Catalog lookup and proxy simulation work without the mesh downloads.

```python
import roboassets as ra

mouse = ra.load("scan_razer_naga_mmo_gaming_mouse")
ra.export(mouse, "mouse.glb")
```

`ra.Visuals` reads the same textured mesh for foreground objects. Preserve the source URL, credit, license and modification notice when sharing a scan or render. See [licensing](../LICENSING.md) and the [conversion notice](../src/roboassets/data/captures.NOTICE.txt).

## Packs

| Download | Contents | Triangles | MiB |
| --- | --- | ---: | ---: |

| [objects01](objects01-0.21.0.zip) | accessories, electronics, footwear, kitchen, office | 876,170 | 47.5 |
| [objects02](objects02-0.21.0.zip) | electronics, office | 629,052 | 36.5 |
| [objects03](objects03-0.21.0.zip) | electronics, footwear, kitchen | 1,471,366 | 49.8 |
| [objects04](objects04-0.21.0.zip) | footwear | 1,335,836 | 45.7 |
| [objects05](objects05-0.21.0.zip) | footwear, garden | 781,430 | 34.6 |
| [objects06](objects06-0.21.0.zip) | garden, housewares, kitchen, toys | 1,043,334 | 41.3 |
| [objects07](objects07-0.21.0.zip) | kitchen, pantry | 820,222 | 40.2 |
| [objects08](objects08-0.21.0.zip) | kitchen, media, office, pantry | 329,710 | 35.3 |
| [objects09](objects09-0.21.0.zip) | electronics, office, toys | 317,904 | 32.2 |
| [objects10](objects10-0.21.0.zip) | kitchen, office, pantry, toys | 420,076 | 36.3 |
| [objects11](objects11-0.21.0.zip) | kitchen, pantry, personal care, toys | 392,014 | 37.6 |
| [objects12](objects12-0.21.0.zip) | personal care | 284,252 | 32.4 |
| [objects13](objects13-0.21.0.zip) | footwear, housewares, kitchen, personal care, tools, toys | 505,568 | 32.4 |
| [objects14](objects14-0.21.0.zip) | toys | 863,934 | 49.7 |
| [objects15](objects15-0.21.0.zip) | footwear, toys | 814,770 | 56.8 |
| [objects16](objects16-0.21.0.zip) | toys | 763,818 | 46.4 |
| [objects17](objects17-0.21.0.zip) | toys | 1,010,130 | 51.9 |
| [objects18](objects18-0.21.0.zip) | decor, electronics, garden, housewares | 438,176 | 47.1 |
| [objects19](objects19-0.21.0.zip) | electronics, garden, housewares, kitchen, office, pantry, recreation, tools, toys | 433,972 | 48.4 |
| [objects20](objects20-0.21.0.zip) | accessories, electronics, garden, housewares, office, pantry, personal care, tools | 446,111 | 50.4 |
