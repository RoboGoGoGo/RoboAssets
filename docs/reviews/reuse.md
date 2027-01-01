# Template reuse in RoboAssets 0.21.0

The 20,794 catalog rows include **11,940 combinations**. Each row has a default ID. Another 4,640 IDs select widths of existing rows. A separate ID, a working mechanism or a unique export hash cannot establish visual originality.

| Group | Rows | Preset IDs | Evidence |
| --- | ---: | ---: | --- |
| [10 × 10 templates](grid-ids.txt) | 9,000 | 9,000 | 90 families with 100 combinations each |
| [Other modular combinations](modular-ids.txt) | 2,940 | 2,940 | Repeated component sets in six earlier generators |
| [Other review flags](review-ids.txt) | 3,708 | 4,116 | Similar geometry, shared recipes or an open review |
| No flag from these checks | 5,146 | 9,378 | Visual quality and distinctness remain unverified |

The baseline includes the [individually authored additions](../workbench.md). The [current library](active.md) applies additional checks and uses the resulting status for default browsing. Each linked text file above lists every affected preset in its original group, one ID per line.

## Which rows were combined?

[Originals](../originals.md) has 10 families. [Living](../living.md), [Habitat](../habitat.md), [Craft](../craft.md) and [Operate](../operate.md) have 20 each. The generators pair ten choices on each of two axes. For example, each of the 20 Operate families pairs ten equipment choices with ten bases. All 100 sewing desks belong to Craft. The later motion updates count as repairs.

Older modular families contribute 1,280 tools (160 heads × 8 grips), 960 cases (24 inserts × 8 supports × 5 closures), 400 adapters (20 × 20 patterns), 48 trucks (4 chassis × 12 bodies), 72 carriages (6 rails × 12 carriages) and 180 attachments (12 sockets × 15 attachments). The six bare rails and twelve bare sockets are separate. These combinations can have physical uses even when a study requires distinct object designs.

## What else needs inspection?

Outside the two groups above, 2,916 rows have a matching normalized part layout in another row. Another 515 have a near match within 1.5% of each axis. This compares visible part types, centers, extents and profiles after scaling. It ignores finish and absolute size. For a single sculpted part it uses corresponding vertices on meshes with matching topology, sampled produce profiles or oval parameters. Different tessellations can hide a match. A match can reflect legitimate product variants. A changed attachment can also make two similar designs escape this check. **Zero of the 2,000 Operate rows triggered it.**

A further 277 rows have at least one other signal. These checks cover shared IKEA basis keys within the IKEA assortment, repeated pack/form/variant keys within the everyday products, [similar scan surfaces](capture-pairs.csv) and [open product review findings](../daily-review.csv) and earlier matches from simplified boxes, the shared [ladle recipe](../ladles.md), a [cooking spoon used for a scoop](../scoops.md), two [balloon whisk](../whisks.md) matches and the [dough whisk](../dough-whisk.md) previously shared with a tea infuser. The [earlier layouts](earlier-layouts.csv) record the closest peer for each affected ID before repair. Overlapping flags count once. A shared key alone does not prove a wrong product shape. The 3,708 review entries need inspection before deciding which to keep.

[Earlier layout matches](earlier-layouts.csv) keep each original pair and its review revision. Once either object is rebuilt, a former match can disappear from the current geometry comparison. The historical flag keeps the other product in the inspection queue. It does not add a current match.

## Single sculpted surfaces

A [previous version](https://github.com/RoboGoGoGo/RoboAssets/tree/4cc2660d31d612663e9b94908d4810bef1a12590) treated 62 models with one bounding box as the same shape. The [surface review](single-surfaces.csv) records the former peer, all current matches and a visual observation for each model. Of 1,891 pairs, 38 have matching normalized shapes and one pair of glasses differs by up to 1.352%. The 34 matching models form 12 groups. The 28 other models keep their prior review history with an empty peer field. No visibility decisions changed.

Two KALAS finishes have the same geometry. Other groups need further work. For example, a watering insert shares its outline with vases, and some serving bowls and food covers share a profile. A similar mesh alone is insufficient evidence of the same function. The comparison used the published thumbnails and geometry. It did not check new supplier photos.

## Reproduce the inventory

Run `python examples/audit_reuse.py` with this checkout installed. [Download reuse.csv](reuse.zip) for all 25,434 IDs. Filter to `id == default_id` to count rows. Each width inherits its row's status. Grid positions are one-based in generator order. The two preset columns identify the closest reported pair across different rows, including matches at nondefault widths. Join by ID with [inventory.csv](../quality-0.21.0.zip) and [coverage.csv](after-operate.zip) for reference links, origins, measurements and previous image checks. Preview hashes follow Studio’s released packs, including [Workbench downloads](../workbench.md), revised meshes and the separate striking tool previews.

This is a generator and metadata audit of the published release. It uses existing geometry and image records. It does not establish photorealism or include a fresh visual comparison of every model.
