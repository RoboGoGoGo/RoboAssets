# Geometry & product

[Extended Models](http://localhost:3019/?reuse=review) · [Per-preset findings](geometry-product.csv)

Of the initial 1,252 entries, **123 remain in Extended Models**. The [Real Products inspection](real-products.md) moved 1,119 product records into Active with their original findings. Ten repaired head configurations share [one Active tool](http://127.0.0.1:3019/?family=mallets). The starting revision was `fa56fc2`. The 483 remaining presets include 360 alternative widths. Group by `default_id` when counting extended entries. The evidence column preserves the original pair, recipe or product finding. Specific product concerns remain available in Studio. All physical estimates need confirmation.

## Reviewing variants together

Studio shows **40 review cards** for the 123 entries. There are 23 groups with 106 entries between them, plus 17 entries shown individually. The groups help review shared constructions. They still require visual and functional assessment before deciding how many distinct designs to publish.

The [grouping rules](../../examples/geometry_groups.py) follow the existing builders and named shape arguments. They also group the two GP16 finishes and three Twinlab whey flavours. A similar bounding box alone is insufficient. The external drive and lavender fabric cube remain separate despite their scan overlap. The [variant list](../../studio/data/geometry-groups.json) records the exact membership.

Open a card and use **Model variant** to switch configurations. When two variants support the same saved length, switching keeps that length. The Extended Models filters run first, so a search can bring any matching variant to the front. Saved, direct links, review notes and downloads retain individual IDs. For activation, count one adjustable construction once. Preserve material, size and outline choices as parameters. Check each retained reference against the actual product before attaching its name.

## Released models

| Check | Result |
| --- | --- |
| GLBs and recorded Studio previews | 483 of each across two packs, unique hashes within the queue |
| Native files bundled beside GLBs | The two legacy visual packs lack adjacent GGG files |
| Largest difference between a mesh bound and native envelope | 0 mm at reported precision |
| Scans with collapsed triangles | 0 |
| Free objects with a measured pair | 252, including zero with at least one gap above 1 mm |
| Free objects without a recognized pair | 227 presets across 63 designs |
| Fixed objects | 4 |

The audit measures the distance from each declared site to the nearest triangle in the entire resting GLB. It recognizes both left/right naming conventions. Distances are unsigned. Interior surfaces can be near a site. Collapsed triangles are counted and omitted from distance calculations. Empty cells mean no measurement. Neither close bounds nor small gaps establish finger access, stable contact, visual quality or correct operation.

Before promotion, compare all widths with siblings and appropriate product evidence. Inspect working and resting views, verify contact and primary use, then rebuild the affected downloads and repeat the catalog screens. A commercial name requires evidence for that product and variant. Record generic designs separately. The CSV is a record of the released geometry and has no authority to change visibility.

## One adjustable striking tool

[Before and after](../../studio/public/reviews/striking-tools.jpg) · [Size comparisons](../../studio/public/reviews/striking-widths.jpg) · [GLB and GGG pack](../../studio/public/reviews/striking-studies.zip)

The ten existing tool IDs previously shared a rectangular head and the same rubber mallet family reference. They now map to **one adjustable design** with ten head configurations. Each includes a grip, a neck or ferrule and two named striking sites. Saved lengths are examples. Choose **Head** and **Tool length** in Studio. **Strike front** and **Strike back** run a fresh zero-gravity Rapier impact against a 60 g block with a 10 mm gap. Scrub the first 60 ms to read travel and speed. Reset clears the result. This test uses stock parameters. Studio and the native catalog use the rebuilt geometry. The legacy visual ZIPs preserve the original models.

```python
from roboassets.stock.striking import striking_tool

tool = striking_tool(head="panel_hammer", width_mm=273, grip_material="walnut")
```

Choose any whole length from 200 to 360 mm. The original line recalculates proportions and estimated mass. A grip cover of ash, walnut, rubber or leather changes the finish on the grip. The default uses the head configuration's original grip. Contact uses a single bulk friction estimate, and changing the cover leaves the total mass unchanged.

| Head option | Construction |
| --- | --- |
| rubber_mallet | Waisted rubber drum, raised edges and eye plug |
| carving_mallet | Axial turned bell, brass ferrule and circular striking section. At 280 mm the head is 84 mm in diameter, replacing the 104 × 63 mm cross section |
| dead_blow_mallet | Gusseted housing, recessed bands in the grip and two end pads |
| soft_face_hammer | Steel haft with opposing nylon and rubber inserts |
| joiners_mallet | Flared block, squared grip and wedged through-tenon |
| brass_hammer | Relieved brass billet, end grain and ring wedge |
| panel_hammer | Narrow necks, one round and one square dressing face |
| hide_mallet | Nested leather end layers and two flush rivets |
| bench_mallet | Short metal socket with leather and brass tips |
| paving_mallet | Overstrike guard, broad rubber block and two contrasting pads |

We inspected all 50 exported sizes in Blender and compared all ten middle sizes with their previous models from the same viewpoint. Reverse and plan views check silhouettes. Tests cover dimensions and grip profiles at all 161 whole lengths per head. Each saved size has closed, connected parts, four surface sites, local grasp clearance, a 5 mm drop with reset, and two simulated impacts against a 60 g target. The layout check against 25,434 presets found no other design within the 1.5% threshold. The 50 GLBs differ from every released GLB checked.

These are generic tools with estimated mass and dimensions. No exact supplier photo comparison was made. Grasping with a robot remains unverified. The rigid model uses a union of box envelopes. It omits material deformation, loose shot and replacement of the tips.

## Reproduce locally

Prepare the Studio catalog, then run these commands with the exchange extras installed.

```sh
npm --prefix studio run prepare:catalog
python examples/audit_geometry_archive.py --studio > /tmp/geometry-product.csv
cmp /tmp/geometry-product.csv docs/reviews/geometry-product.csv
python examples/geometry_groups.py
python -m pytest -q tests/test_geometry_archive.py
```


To regenerate the study pack, stage the GLBs with `python examples/export_striking_studies.py`. Render them with `python examples/review_glb.py build/geometry/*mm.glb --output build/geometry/renders --size 480` in a Blender Python environment. Inspect the views, then run `python examples/export_striking_studies.py --pack`. Run `python -m pytest -q tests/test_striking_studies.py` with RoboPhysics and python-fcl available.
