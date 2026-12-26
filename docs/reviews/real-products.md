# Real Products inspection

[Active products](http://127.0.0.1:3019/?collection=products) · [Per-ID measurements and hashes](real-products.csv) · [Device and mesh checks](functionality.csv) · [Variant groups](../../studio/data/product-groups.json)

All 6,177 Real Products IDs are visible in Active. This restores 1,829 existing records. Each retains its original review reason, including 1,119 geometry or product findings, 685 grasp findings and 25 preview comparisons. These reasons describe the primary finding. Several issues can occur together.

## Using a model

- Search by ID for a specific item. Open **Product variant** to change products that share a construction. The 123 groups cover 1,067 restored IDs. The selector keeps separate references, measured sizes and files for each choice. Saved preserves explicit IDs. The Real Products filter also combines different packages of the same product.
- Check the review on the detail page before choosing a robot task. Products without device controls can be repositioned as rigid bodies. Scanned boxes represent packaging. A picture of a device on a box provides no device actions.
- Treat grasp distances as diagnostics. A small distance alone gives no assurance that gripper fingers can reach or lift an object.

### Testing a product grip

[Grip test](../grip.md#restored-product-check) is available on 1,813 restored products. Twelve lack a recognized pair of grasp sites and four more lack a distinct level pair. Under the default settings, 700 products follow the pads. Of those, 271 have a recorded site gap over 1 mm. Check the [per-ID distances](real-products.csv) before relying on the result. The 94 products with simulated device controls are counted independently.

## Inspection of the 1,829 restored products

| Check | Result |
| --- | --- |
| Native placement | All passed a 10 mm drop and reset. All are free rigid objects. |
| Studio packets | Each inline GGG matched the installed default. GLB, GGG and preview hashes were individually unique within the batch. |
| Mesh extent | Maximum difference from the native envelope was 0.12 mm. |
| Mesh integrity | 62 models contain collapsed triangles. The distance check omits these triangles. |
| Grasp placement | 1,817 had paired sites. On 836, at least one point was over 1 mm from the surface. This includes 145 geometry reviews and six preview reviews. The other 12 models lack a recognized pair. |
| Studio operation | 94 have simulated controls. 40 have controls bound to mesh parts and 54 use panel inputs only. The remaining 1,735 have no simulated device controls. |
| Customization | Every model passed scaling, appearance, contact friction and edited GGG round trips. |

We reviewed all 1,829 resting previews in contact sheets. Repeated constructions include kettles, air fryers, hand tools, bottles and cartons. Many scans show the retail box or a multi-piece set as a single rigid body. The review did not include new supplier photo comparisons, physical grasp trials, or functional testing of unmodeled mechanisms. Existing shape concerns such as the oven used for a pizza maker remain open. Visibility does not certify product accuracy.

Rebuild the measurements from a prepared Studio catalog with the exchange and simulation dependencies available.

```sh
python examples/inspect_products.py --studio > build/real-products.csv
cmp build/real-products.csv docs/reviews/real-products.csv
python examples/screen_catalog.py
python examples/archive_evidence.py
python examples/geometry_groups.py
```
