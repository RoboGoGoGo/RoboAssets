# Active library and archive

[Open Studio](http://127.0.0.1:3019/) · [Active model IDs](active-ids.txt) · [Status of every preset](../../src/roboassets/data/catalog_status.json) · [Archive](http://127.0.0.1:3019/?reuse=archive)

The default model library contains **6,547 entries in 442 families**. Each adjustable design gets one card. Its five published widths share the same status. The 14,122 archived entries remain accessible by ID so existing projects still load. No meshes or mechanisms were rebuilt in this cleanup.

All [3,501 IKEA references](http://127.0.0.1:3019/?q=ikea) are active, including the [2,390-product assortment](http://127.0.0.1:3019/?q=ikea+assortment). Visibility is separate from review status. The [2,708 retained findings](../../src/roboassets/data/active_reviews.json) include 2,317 geometry or recipe reviews, 187 grasp flags, 133 photo reviews and 71 preview matches. Studio shows these on the detail page and stores them in saved pack metadata. Use `ra.catalog_review(name)` to retrieve the primary finding for an active or archived entry.

Active means an entry appears in the default library. It does not guarantee photorealism, uniqueness, reliable contact, or fidelity to a commercial product. Archived models can still have legitimate uses. For example, a scan with a poor grasp target may be useful for rendering.

| Primary status | Entries | Presets | Reason |
| --- | ---: | ---: | --- |
| [Active](http://127.0.0.1:3019/) | 6,547 | 10,687 | Default visibility, including IKEA |
| [Grid](http://127.0.0.1:3019/?reuse=grid) | 9,000 | 9,000 | Ten choices on each of two axes in 90 families |
| [Modular](http://127.0.0.1:3019/?reuse=modular) | 2,940 | 2,940 | Earlier combinations of interchangeable parts |
| [Photo](http://127.0.0.1:3019/?reuse=photo) | 0 | 0 | Open comparisons with product photographs |
| [Review](http://127.0.0.1:3019/?reuse=review) | 1,266 | 1,674 | Similar geometry, shared recipes or open everyday product findings |
| [Preview](http://127.0.0.1:3019/?reuse=preview) | 68 | 160 | Similar appearance in side-by-side views |
| [Grasp](http://127.0.0.1:3019/?reuse=grasp) | 848 | 848 | A lateral target is more than 1 mm from the visible mesh |
| **Full release** | **20,669** | **25,309** | |

## How to select models

Studio uses the active library for ordinary searches, categories, comparisons and Latest. Choose **Archive** in the main navigation to see the 14,122 held designs. The reason counts follow the search, collection and category filters. Choose **Models** to return to the active library, or **Filters → Catalog status** to include both groups. A search with no results also offers **Search archive**. Direct links and Saved retain archived IDs. Details show the primary reason. Saved ZIPs record status in `index.json` under `catalogStatus` for catalog presets. Existing environments, object sets and historical pack downloads can include archived models.

Open any archived design for the reason and a suggested check. The 2,182 individual reviews show recorded product issues, shared construction methods, a comparison pair or measured left and right grasp gaps. When several comparisons exist, Studio shows the closest recorded layout or the highest overlap after dismissals. Width variants link to the measured preset. Inspect a pair before deciding whether it is a duplicate. The other 11,940 entries show family-level guidance for consolidating combinations. Use **Save** to keep a local shortlist.

After regenerating catalog statuses, run `python examples/archive_evidence.py` to update the Studio notes from the published audits.

The command line uses the active library for `list` and `designs`. Add `--scope archive` or `--scope all` to change it. Python keeps full-release lookup by default for compatibility with existing experiments and exporters. Use an explicit scope for new selections.

```python
import roboassets as ra

designs = ra.designs(scope="active")  # one default ID per entry
presets = ra.search(scope="active")   # includes alternate widths
assert ra.catalog_status("spool_tree_supply_sewing_desk") == "grid"
```

## Evidence and limits

The [reuse audit](reuse.md) identified 11,940 combinations and 3,709 other entries for review. The [product and interaction audit](interaction-audit.md) added 84 previously unflagged entries. The two follow-up checks below started with all 5,020 entries outside the original reuse queues. An entry can have multiple findings. The table assigns the first applicable archive reason in the order shown. The [everyday product findings](../daily-review.csv) and [IKEA photo comparisons](ikea-triage.csv) remain available for checking references.

- **Previews.** Matched all 25,309 released thumbnails to recorded SHA-256 digests. Compared the 9,252 remaining presets against all previews outside their own design. A candidate needs at least 98.5% silhouette intersection over union at 48 × 48, an aspect ratio factor at most 1.03 and median RGB distance at most 18. Reviewed [302 pairs](remaining-previews.csv) side by side. [43 dismissals](preview-dismissals.csv) record visible differences such as a ribbed filter versus a labeled can. They clear only the specified pair. Other flags still apply. These are thumbnail comparisons, with no new supplier photo verification.
- **Grasp targets.** Checked the [7,665 remaining free presets](remaining-grasps.csv). Of these, 1,892 exposed both left and right sites. Measured their nearest triangle distances on the archived GLB in the rest pose. At least one gap exceeded 1 mm on 1,042, including 785 scans or props. Seven of those 1,042 already have a higher-priority hold. Blank measurements mean the named pair was unavailable. Sites can lie inside or outside the visual mesh. This test does not measure finger clearance or grasp success. The [earlier IKEA measurements](ikea-grasps.csv) also remain in force.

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
