# Catalog-wide visual audit

[Real Products](real-products.md) records the inspection of 1,829 restored IDs. [Grip test results](../grip.md#restored-product-check) explain which of those products can enter a guided lift. [Functionality](functionality.md) covers mechanical checks and device actions.

[Geometry & product](geometry-product.md) tracks every held preset and its existing evidence.

[Active library and Extended Models](active.md) lists the current totals and review criteria.

[Template reuse audit and exclusion lists](reuse.md) identify 9,000 entries from 10 × 10 templates, 2,940 earlier modular combinations and 3,709 other rows that need inspection. The earlier layout and file comparisons below missed most of the template reuse.

[Coverage after Operate 2000](after-operate.zip) includes 25,309 presets across 20,669 designs. [Operate 2000](../operate.md) adds 20 families of equipment. The [100 existing sewing desks](../craft.md#sewing) retain their IDs, with working machine controls and updated exports. All 2,100 affected models are original configurations without commercial reference photos. Their dimensions and material choices are estimates.

We reviewed thumbnail pairs for all 2,100 models at rest and in a working pose. We checked exported surfaces for connectivity within each link, tested clearance and powered travel with reset, and compared normalized layouts across the catalog. The initial comparison flagged 198 pairs. Revisions included drum fasteners, a carafe handle and distinct support and pinwheel fittings. We also corrected inspection frame and roller connections. The final comparison found no new pair within the 1.5% normalized tolerance. Siblings share frames, particularly presses with different dies and gauges with different contact tips.

The [Operate inventory](../operate.csv) and [Craft inventory](../craft.csv) list dimensions, moving mass, authorship, joint counts and digests. We verified all 2,100 served model packets and preview files. In Studio we exercised a complete cycle in one example per new family and tested the Spool Tree desk at desktop and phone widths. These checks cover the mechanisms and presentation. They do not certify photorealism or a real manufacturing process.

## Before Operate 2000

[Previous coverage](after-craft.zip) includes 23,309 presets across 18,669 designs. All [2,000 Craft configurations](../craft.md) have detectable foregrounds. Comparing the new GLBs and previews against the entire release found no repeated file hashes involving these designs. The comparison of normalized part layouts found no new pairs within the 1.5% coordinate tolerance. Models with a common base can still look similar, especially when the difference is a small attachment.

The [inventory](../craft.csv) records dimensions, recipe paths, origin, joint counts and file hashes. We reviewed the 2,000 previews and all 400 open views of [sewing desks](../catalog/sewing_desks_open.jpg), [music production desks](../catalog/production_desks_open.jpg), [florist counters](../catalog/floral_counters_open.jpg) and [coffee counters](../catalog/coffee_counters_open.jpg). We tested clearance, powered motion and reset on every workstation. In Studio we opened one example per family and operated the storage sliders on the four workstation examples.

These unbranded models have no independent product photos. The comparison column reads `no photo` for all 2,000. The audit cannot establish photorealism. The 601 flags from the earlier everyday product review remain open.

## Before Craft 2000

[Previous coverage](after-habitat.zip) includes 21,309 presets across 16,669 designs. All [2,000 Habitat configurations](../habitat.md) have detectable foregrounds. Comparing the new GLBs and previews against the full release found no repeated file hashes involving these designs. The normalized layout comparison found no new pairs within the 1.5% coordinate tolerance. Related configurations can still look alike, particularly when the attachment is partly hidden.

The [inventory](../habitat.csv) records each model’s origin, dimensions, recipe, joint counts and hashes. The review covered all 2,000 gallery previews and a second view with all joints at full travel for every [hall bench](../catalog/entryway_benches_open.jpg), [screen console](../catalog/screen_consoles_open.jpg), [potting station](../catalog/garden_stations_open.jpg) and [laundry unit](../catalog/laundry_stations_open.jpg). Clearance and powered travel tests covered all 400 units. In Studio we opened one model per family, checked the four storage examples at full travel and reset them. The [download table](../habitat.md#downloads-and-review) links to both poses for each storage family.

The new entries are unbranded designs. The comparison column reads `no photo` for all 2,000. This review cannot establish a match to a commercial product or certify photorealism. The earlier everyday product review still has 601 flags.

## Before Habitat 2000

[Previous coverage](after-living.zip) spans 19,309 presets and 14,669 designs. Each of the [2,000 new configurations](../living.md) has a detectable foreground. None of the new GLBs or previews repeats an earlier file or another member of this batch. The normalized layout screen found no new pairs within the 1.5% coordinate tolerance. Models can still look alike because each family shares structural components.

The [inventory](../living.csv) records dimensions, geometry checks and hashes. We reviewed gallery previews for all 2,000 models and opened one example per family in Studio. We also tested clearance and powered travel for all 400 fixtures. The new designs are unbranded, so the independent comparison column reads `no photo`. The 601 flags from the earlier everyday product review remain separate.

## Before Living 2000

[Previous coverage](after-originals.zip) spans 17,309 presets and 12,669 designs. All [1,000 new designs](../originals.md) have detectable foregrounds and unique preview hashes across the full catalog. The [inventory](../originals.csv) records the GLB, GGG and preview checksums. These are unbranded RoboAssets designs, so the comparison column reads `no photo`. The preview checks do not measure photorealism.

The geometry screen flagged 23 pairs of pottery designs and one pair of carving mallets. See `similar.csv` in the [quality archive](../quality-0.21.0.zip). The [pottery gallery](../catalog/studio_pottery.jpg) shows changes in the necks, wall profiles and rims. The [mallets](../catalog/craft_tools.jpg) share a head and differ in their fluted and faceted grips. The 601 manual flags from the older everyday product review are unchanged.

## Before the original designs

[Previous coverage](after-captures.zip) spans 16,309 presets and 11,669 design IDs. The [object library](../captures.md) contributes 1,000 new meshes, texture sets and previews, each with a distinct source and checksum. None of the new preview hashes repeats an older preview. The source views are renders, so all 1,000 are marked `no photo` in the independent comparison column. The 601 manual flags from the everyday product review remain separate.

[65 close shape pairs](capture-pairs.csv) overlap by at least 90% of occupied cells after normalizing each mesh to a 12 × 12 × 12 grid. The comparisons include cylindrical supplement bottles, boxes, pots and planters, including differently labeled versions of the same packaging. Check the source, size, texture and GTIN columns in the [inventory](../captures.csv) before treating similar geometry as a duplicate. Run `python examples/audit_captures.py` to regenerate the list.

## Historical baseline

[Download the cc843ff baseline](cc843ff.zip) for the full inventory before repairs. Extract `coverage.csv` and `summary.json`. Every preset has a preview hash, foreground check, source scope, exact preview repetition count and count of similar pairs from the geometry audit. An empty manual flag means there is no open finding recorded in the [everyday review](../daily-review.csv). It says nothing about the correctness of other designs.

| Collection | Designs | Previews including variants | Local photo candidates | Measurable pairs |
| --- | ---: | ---: | ---: | ---: |
| Products | 5,432 | 5,432 | 4,958 | 4,789 |
| Parametric | 3,408 | 8,048 | 1,559 | 1,409 |
| Simulation | 1,829 | 1,829 | 57 | 52 |
| Total | 10,669 | 15,309 | 6,574 | 6,250 |

All previews decoded and had a detectable foreground. Nineteen pairs had identical preview bytes. Some sets share a single-item preview. Inspect the listing before deciding whether models can share geometry.

Local candidates came from saved product images matched by SKU or catalog ID and images on linked source pages. A source can depict a related family or component. Some generic designs have no exact commercial counterpart. Of the designs, 4,095 lack a local match and 324 have ambiguous backgrounds or masks. The 4,640 additional widths have independent preview checks and share their default design's reference.

For measured pairs, lower mask overlap, larger aspect factors and larger median color distances help prioritize inspection. The script crops the foreground, normalizes each mask to 48 × 48 pixels and compares median foreground colors in RGB units. Viewpoint, lighting, transparent surfaces and pale materials can skew these values. They cannot certify fidelity. Check the product, variant, scale, silhouette, component count, finish and details against the source before closing a finding.

## Repeat locally

Install the project, NumPy and Pillow and prepare Studio. Supply a private JSON object mapping default IDs to image paths relative to the working directory. Omit the photo argument for a preview-only check. The archive contains no source images.

```sh
npm --prefix studio run prepare:catalog
python examples/audit_visuals.py --photos photos.json --output visual-coverage.zip
```

## IKEA revisions

[Download the follow-up audit](after-ikea-149.zip) · [Inspect all 149 revisions](ikea-149.csv) · [See limitations](../ikea.md)

The sheets show the previous render on the left and the replacement on the right. Each preview has its own framing. Use the CSV for scale, source links and before and after GLB hashes. All 149 revised designs were compared to their product images. The merchant photographs stay outside the release.

[1–24](ikea-149-1.jpg) · [25–48](ikea-149-2.jpg) · [49–72](ikea-149-3.jpg) · [73–96](ikea-149-4.jpg) · [97–120](ikea-149-5.jpg) · [121–144](ikea-149-6.jpg) · [145–149](ikea-149-7.jpg)

The rebuild changed 149 GLBs and 149 native models. Four more previews changed during rendering without a model change. The new scan finds 15 pairs of identical previews, down from 19. Distinct previews alone do not resolve the outstanding visual review. The 601 findings in the everyday collection remain open.

![First 24 IKEA render comparisons](ikea-149-1.jpg)
