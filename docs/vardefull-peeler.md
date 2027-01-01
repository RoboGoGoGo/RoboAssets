# IKEA 365+ VÄRDEFULL potato peeler

[Open VÄRDEFULL](http://localhost:3019/?id=ikea_90578191) and select **Peel test**. The blade faces sideways when the handle rests flat on a counter. The draw turns the grip a quarter turn and follows a [Covington sweet potato](http://localhost:3019/?id=sweet_potato&variant=covington). Drag the timeline to inspect where the skin passes through the slot. Exit the test to lift the free tool or [swap peelers on the same counter](http://localhost:3019/kitchens/?seed=6648&density=everyday&swap.pbr_swivel_peeler=ikea_90578191&focus=pbr_swivel_peeler).

![Earlier and corrected VÄRDEFULL models at the same scale, a side profile and the sweet potato draw](reviews/vardefull-peeler.webp)

## Select a peeler by fit

```python
import roboassets as ra

choices = ra.variants_for("peeler", max_size_mm=(26, 170, 21), grasp_mm=(23, 26))
assert choices == ("ikea_90578191",)
tool = ra.load_variant("peeler", choices[0], fidelity="L1")
rig = ra.load_variant("peeler", choices[0], fidelity="L2")
info = ra.model_info(tool.name)
print(info["grip_points_mm"], info["blade"], info["mechanism"])
```

The grip is 25.2 mm across. Both pad centers are 67 mm from the heel and 10 mm above the worktop. The draw direction is local +Z. The [straight OXO](swivel-peeler.md) uses +X, with the cutting face on top. Check the tool axes when substituting another peeler.

VÄRDEFULL fits 45 countertop and 670 drawer placements across the 150 kitchen plans. Its bounding box stayed at least 107.2 mm from counter edges, 71.4 mm from the closest cutting board, 32 mm from drawer walls and 38.05 mm from adjacent drawer items. The placement checks cover the stock scale. They leave robot access and grasp planning to the caller.

## What changed

[IKEA Canada](https://www.ikea.com/ca/en/p/ikea-365-vaerdefull-potato-peeler-black-90578191/) lists 17 cm and also rounds that length to 7 inches, the size shown by [IKEA US](https://www.ikea.com/us/en/p/ikea-365-vaerdefull-potato-peeler-black-90578191/). The model uses 170 mm. The 25.2 mm width and 20 mm height are photo estimates. The estimated mass is 48 g. IKEA supplies package weight only.

A swept black elastomer grip meets a cast, chrome-plated frame. The offset rail ends in a dished point for removing potato eyes. Two blind sockets take the short pins of the stainless blade. The offset leaves an opening along the rail and space for the skin to curl. The handle outline overlaps the frontal reference by 98.4%. Across the entire outline, overlap was 97.3% filling each row across openings and 88.2% with the openings included. See the [five views and their source hashes](reviews/peeler-photos.csv).

This is a repair to article 905.781.91. The old tube model shared its layout with the former [UPPFYLLD](uppfylld-peeler.md). Earlier L0 and L1 files pinned by their checksums still reopen with those dimensions.

## Measured in simulation

- **Free tool**. The visible and collision surfaces leave the 4.98 × 43.72 mm blade slot open. A 4.71 × 39 mm gauge passes through, an 8 mm sphere seats inside the eye remover and a 3.04 mm rod passes beside the blade. With 662 convex contact pieces, two moving 12 mm pads lifted the free body 79.77 mm by friction. Peak force was 7.19 N per pad. It finished within 0.04 mm of its starting position after release.
- **Swivel**. L2 fixes the handle and rotates both pins with the blade about +Y. Across 51 positions in a modeled 25° arc the moving parts cleared the fixed surfaces by at least 0.26 mm. The joint has no return spring. **Reset** restores the starting angle.
- **Guided draw**. MuJoCo solves the pivot and 31 bends in an 11 × 40 × 0.7 mm pre-cut strip at 10 kHz. Over a 33 mm stroke, the blade moved from 18.3° to 6.7° from its first stop. The tip rose 14.33 mm and ended 12.97 mm above the surface. Peak contact overlap was 0.036 mm. See the [20 friction and stiffness trials](reviews/vardefull-trials.csv) and [model measurements](reviews/peeler.csv).

Studio verifies the specimen mesh and fits a copy to a 159 mm radius. Across 87 frames the casing stayed at least 8.41 mm from that surface and 4.18 mm from the skin strip. The display shows a guided motion with a pre-separated strip. It omits cutting, tearing, eye removal and the force needed to separate real skin. The spring in the guide belongs to the test fixture.

Run `python examples/guide_peel.py` to regenerate the replays and `python -m pytest tests/test_peeler.py` to check both free and fixed models.
