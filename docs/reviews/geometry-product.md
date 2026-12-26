# Geometry & product

[Studio archive](http://localhost:3019/?reuse=review) · [Per-preset findings](geometry-product.csv)

All **1,252 designs** remain archived. The starting revision was `fa56fc2`. The 1,652 presets include 400 alternative widths. Group by `default_id` when counting designs. The evidence column preserves the original pair, recipe or product finding. The 601 specific product concerns still need individual review. All physical estimates need confirmation.

## Released models

| Check | Result |
| --- | --- |
| GLBs and recorded Studio previews | 1,652 of each across 19 packs, unique hashes within the queue |
| Native files bundled beside GLBs | 1,098 match the Python models. The two legacy visual packs lack adjacent GGG files |
| Largest difference between a mesh bound and native envelope | 0.12 mm |
| Scans with collapsed triangles | 5 |
| Free objects with a measured pair | 1,361, including 145 with at least one gap above 1 mm |
| Free objects without a recognized pair | 287 presets across 83 designs |
| Fixed objects | 4 |

The audit measures the distance from each declared site to the nearest triangle in the entire resting GLB. It recognizes both left/right naming conventions. Distances are unsigned. Interior surfaces can be near a site. Collapsed triangles are counted and omitted from distance calculations. Empty cells mean no measurement. Neither close bounds nor small gaps establish finger access, stable contact, visual quality or correct operation.

Before promotion, compare all widths with siblings and appropriate product evidence. Inspect working and resting views, verify contact and primary use, then rebuild the affected downloads and repeat the catalog screens. A commercial name requires evidence for that product and variant. Record generic designs separately. The CSV is a record of the released geometry and has no authority to change visibility.

## Reproduce locally

Prepare the Studio catalog, then run these commands with the exchange extras installed.

```sh
npm --prefix studio run prepare:catalog
python examples/audit_geometry_archive.py > /tmp/geometry-product.csv
cmp /tmp/geometry-product.csv docs/reviews/geometry-product.csv
python -m pytest -q tests/test_geometry_archive.py
```
