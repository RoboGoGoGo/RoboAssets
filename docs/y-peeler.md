# OXO Good Grips Y Peeler

[Open the model](http://localhost:3019/?id=oxo_y_peeler) and select **Peel test**. The Y peeler draws the blade down a [Telegraph cucumber](http://localhost:3019/?id=cucumber&variant=telegraph). Drag the time control to inspect the skin as it lifts through the slot. Exit the test to grip the free model or [view it on the prep counter](http://localhost:3019/kitchens/?seed=6648&density=everyday&swap.pbr_swivel_peeler=oxo_y_peeler&focus=pbr_swivel_peeler).

![The original Y peeler alongside the shorter peeler, a side profile and three poses of the cucumber draw](reviews/y-peeler.webp)

For a shorter Y peeler, see the [green UPPFYLLD on a Royal Chantenay carrot](uppfylld-peeler.md). For a straight blade, compare the [backed OXO on a carrot](swivel-peeler.md) and the [VARDAGEN on a potato](peeler.md).

## Select by workspace and gripper

```python
import roboassets as ra

ids = ra.variants_for("peeler", grasp_mm=(32, 40), max_size_mm=(80, 135, 30))
assert ids == ("oxo_y_peeler",)
free = ra.load_variant("peeler", ids[0], fidelity="L1")
rig = ra.load_variant("peeler", ids[0], fidelity="L2")
info = ra.model_info(ids[0])
print(info["grip_points_mm"], info["blade"], info["mechanism"])
```

The five peelers fit 45 counter positions and 670 drawer positions across 150 kitchen plans. The Y peeler has at least 12.65 mm clearance from neighboring drawer items and 32 mm from drawer walls, including the opening path. Its closest counter neighbor is a cutting board 46 mm away. These gaps use the object envelopes. They exclude the robot and its approach.

## Construction and fit

[OXO UK lists SKU 21081](https://www.oxouk.com/products/kitchenware/tools-and-gadgets/peelers-choppers/y-peeler/) at 12.7 × 7.6 × 2.5 cm. Its drawing determines the modeled length and width. The catalog uses X across the blade, Y from heel to head and Z up. The 64 g bare mass, component dimensions, friction, colors and pivot travel are estimates. The listed packaged weight includes packaging.

- The earlier 152 mm model had a straight 25 mm grip and stationary bars. The repaired ID keeps the earlier grip names. Saved versions recover their original supports and dimensions.
- Two opposed stainless edges share a curved blank, a 4.98 × 48.36 mm slot and two pivot pins. The molded yoke has blind bearings and a cupped potato eyer. The dark grip has a recessed 11.1 mm hanging hole and 15 fins along each side. The visible fins stay rigid.
- The frontal silhouette overlaps the manufacturer's drawing by 96.8% after filling each horizontal span and 90.0% using the foreground mask. Glare on the steel and cast shadows affect the mask. The [five photo references](reviews/peeler-photos.csv) and [model measurements and hashes](reviews/peeler.csv) distinguish this repair from the [straight VARDAGEN](peeler.md).

## Physical checks

**GGG** is a free rigid model in Studio. The 852 convex pieces at L1 leave the mounting eye, blade slot and scoop open. A 10 mm peg, 4.71 × 44 mm gauge and 7 mm ball fit the respective openings on both surfaces and contacts. Two 12 mm pads grasped the handle across 35.94 mm and lifted it 79.91 mm by friction. On release it returned within 0.08 mm of its start. The L0 envelope and box-only exports simplify the openings.

**Swivel GGG** holds the handle fixed. A passive transverse joint rotates the blade and pins through 25° around −X. The moving parts clear the fixed surfaces by at least 0.207 mm at 51 poses. The eyer is a fixed scoop with a contact site. There is no eye removal simulation.

**Peel test** solves a 33 mm draw with a prescribed handle angle and a torsion fixture on the pivot. MuJoCo steps at 10 kHz. A 0.7 mm pre-cut strip has 31 passive bends. The blade moved from 16.7° to 7.8° from the first stop and the strip rose 8.70 mm. Maximum simulated overlap was 0.030 mm. [All 20 friction and stiffness combinations](reviews/y-peeler-trials.csv) completed the stroke. Peak simulated force pertains only to the separated strip.

Studio loads the cucumber on demand, verifies its GLB digest and fits a copy of its surface to the 205 mm guide radius. Across 87 frames the fixed head cleared this surface by 2.40 mm and the blade by 0.034 mm. The strip is separate. The fixture omits fracture, adhesion, motion of the cucumber and grip forces. Run `python examples/guide_peel.py` to regenerate the replays and `python -m pytest tests/test_peeler.py` to check the tools.
