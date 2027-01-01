# Active library and Extended Models

[Open Studio](http://127.0.0.1:3019/) · [Active model IDs](active-ids.txt) · [Status of every preset](../../src/roboassets/data/catalog_status.json) · [Extended Models](http://127.0.0.1:3019/?reuse=extended)

The default model library contains **9,463 entries in 465 families**. Studio groups shared constructions after filtering. All five published widths of an adjustable line share the same status. Studio shows 13,722 Extended entries including 2,400 [construction parts](../construction.md). The release audit below covers the 11,322 original extended entries. All remain accessible by ID. One [adjustable striking tool](geometry-product.md) replaces ten historical head entries on the Active page. All 50 size and head presets retain their IDs. The full release below counts the original lines separately.

**Models** also includes a [Laboratory models](http://127.0.0.1:3019/?lab=all) tab. Its [131 groups and 137 trials](../lab-models.md#laboratory-models-in-studio) use separate task IDs, outside both entry counts. Local Studio can simulate edited controls. Existing Extended Models bookmarks open the same trials under Models.

Studio also counts [17 active kitchen mechanisms](http://localhost:3019/?equipment=all) and [4 equipment previews](http://localhost:3019/?reuse=extended&equipment=all) separately. Each [review record](equipment.csv) identifies the closest comparison and the reason for activation or continued review.

All 6,176 [Real Products](http://127.0.0.1:3019/?collection=products) IDs are Active. The [inspection of the 1,829 restored products](real-products.md) covers preview comparisons, native reset, grasp measurements and device controls. Individual issues remain visible.

All [3,500 IKEA references](http://127.0.0.1:3019/?q=ikea) are active, including the [2,390-product assortment](http://127.0.0.1:3019/?q=ikea+assortment). Visibility is separate from review status. The [retained findings](../../src/roboassets/data/active_reviews.json) for 2,708 IKEA designs include 2,317 geometry or recipe reviews, 187 grasp flags, 133 photo reviews and 71 preview matches. Studio shows these on the detail page and stores them in saved pack metadata. Use `ra.catalog_review(name)` to retrieve the primary finding for an active or extended entry.

[46 electronics](electronics.md) returned to Active after individual shape review. All retain grasp warnings.

[Furniture](http://localhost:3019/?category=furniture) includes 2,193 designs. We restored 916 designs with clear surfaces, including 900 template combinations. Empty shelves, built-in mirrors, basins, rails and upholstery are part of the furniture. The remaining 16 restored designs carry 14 geometry flags and two grasp flags. The marble side table and beanbag chair still need better grasp points. All widths inherit the same visibility and review note.

[Furniture with props](http://localhost:3019/?reuse=furnished) includes 100 floral counters, 100 sewing desks, 100 production desks, 100 screen consoles and one TV stand. This takes priority over the template label. Existing links and placements still load.

Active means an entry appears in the default library. It does not guarantee photorealism, uniqueness, reliable contact, or fidelity to a commercial product. Check the review notes before using an extended model for manipulation.

| Primary status | Entries | Presets | Reason |
| --- | ---: | ---: | --- |
| [Active](http://127.0.0.1:3019/) | 9,463 | 13,660 | Default visibility, including IKEA |
| [Grid](http://127.0.0.1:3019/?reuse=grid) | 7,700 | 7,700 | Ten choices on each of two axes in 77 families |
| [Furniture with props](http://127.0.0.1:3019/?reuse=furnished) | 401 | 401 | Furniture bundled with separate equipment or flowers |
| [Modular](http://127.0.0.1:3019/?reuse=modular) | 2,940 | 2,940 | Earlier combinations of interchangeable parts |
| [Photo](http://127.0.0.1:3019/?reuse=photo) | 0 | 0 | Open comparisons with product photographs |
| [Review](http://127.0.0.1:3019/?reuse=review) | 123 | 483 | Similar geometry, shared recipes or open everyday product findings |
| [Preview](http://127.0.0.1:3019/?reuse=preview) | 43 | 135 | Similar appearance in side-by-side views |
| [Grasp](http://127.0.0.1:3019/?reuse=grasp) | 115 | 115 | A lateral target is more than 1 mm from the visible mesh |
| **Full release** | **20,794** | **25,434** | |

## How to select models

Studio uses the active library for ordinary searches, categories, comparisons and Latest. Choose **Extended Models** in the main navigation to see the 11,322 additional entries. The reason counts follow the search, collection and category filters. Choose **Models** to return to the active library, or **Filters → Catalog status** to include both groups. A search with no results also offers **Search Extended Models**. Direct links and Saved retain extended IDs. Details show the primary reason. Saved ZIPs record status in `index.json` under `catalogStatus` for catalog presets. Existing environments, object sets and historical pack downloads can include extended models.

Open any extended design for the reason and a suggested check. The 281 individual reviews show recorded product issues, shared construction methods, a comparison pair or measured left and right grasp gaps. When several comparisons exist, Studio shows the closest recorded layout or the highest overlap after dismissals. Width variants link to the measured preset. Inspect a pair before deciding whether it is a duplicate. The other 11,041 entries show guidance for separating props or consolidating combinations. Use **Save** to keep a local shortlist.

After regenerating catalog statuses, run `python examples/archive_evidence.py` to update the Studio notes from the published audits.

The command line uses the active library for `list` and `designs`. Add `--scope extended` or `--scope all` to change it. Python keeps full-release lookup by default for compatibility with existing experiments and exporters. In Python, use `ra.designs(scope="extended")` or `ra.search(scope="extended")`. Existing `?reuse=archive` links and `archive` scope values still work.

```python
import roboassets as ra

designs = ra.designs(scope="active")  # one default ID per entry
presets = ra.search(scope="active")   # includes alternate widths
assert ra.catalog_status("spool_tree_supply_sewing_desk") == "furnished"
```

## Evidence and limits

The [reuse audit](reuse.md) identified 11,940 combinations and 3,709 other entries for review. The [product and interaction audit](interaction-audit.md) added 84 previously unflagged entries. The two follow-up checks below started with all 5,145 entries outside the original reuse queues. An entry can have multiple findings. The table reports the primary status after applying visibility decisions. The [everyday product findings](../daily-review.csv) and [IKEA photo comparisons](ikea-triage.csv) remain available for checking references.

- **Previews.** Matched all 25,434 released thumbnails to recorded SHA-256 digests. Compared the 9,377 remaining presets against all previews outside their own design. A candidate needs at least 98.5% silhouette intersection over union at 48 × 48, an aspect ratio factor at most 1.03 and median RGB distance at most 18. The screen now returns [296 pairs](remaining-previews.csv). The [six earlier comparisons](replaced-previews.csv) between four Picardie glasses remain in the review history. Their [revised silhouettes](../glassware.md) no longer trigger this check. [43 dismissals](preview-dismissals.csv) record visible differences such as a ribbed filter versus a labeled can. They clear only the specified pair. Other flags still apply. These are thumbnail comparisons, with no new supplier photo verification.
- **Grasp targets.** Checked the [7,665 remaining free presets](remaining-grasps.csv). The audit measured 5,593 pairs against triangles in the archived GLB at rest. It accepts both `left_side` / `right_side` and `grasp_left` / `grasp_right`. The latter adds 3,700 measurements, all within 0.01 mm. This includes one vertical pair on `oxo_dough_cutter` that is ineligible for the horizontal guided lift. At least one gap exceeded 1 mm on 1,042, including 785 scans or props. Seven of those 1,042 already have a higher-priority hold. The other 2,072 presets lack a complete pair under those names. Sites can lie inside or outside the visual mesh. This test does not measure finger clearance or grasp success. The [earlier IKEA measurements](ikea-grasps.csv) also remain in force.

## Reproduce

With the checkout installed and the exchange dependencies available, run from the repository root.

```sh
python examples/audit_reuse.py
python examples/audit_remaining_previews.py > /tmp/roboassets-preview-pairs.csv
python examples/audit_remaining_grasps.py > /tmp/roboassets-grasp-gaps.csv
cmp /tmp/roboassets-preview-pairs.csv docs/reviews/remaining-previews.csv
cmp /tmp/roboassets-grasp-gaps.csv docs/reviews/remaining-grasps.csv
python examples/screen_catalog.py
python -m pytest -q tests/test_catalog_status.py
npm --prefix studio run prepare:catalog
```

Reassess affected evidence when a model changes. Regenerate the status index from the evidence. Studio checks that every preset has a status before building. A new ID without a screening record stays out of active Python selections.
