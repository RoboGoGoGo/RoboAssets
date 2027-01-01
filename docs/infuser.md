# IDEALISK tea infuser

[Open the infuser](http://localhost:3019/?id=ikea_46956800) and choose **Squeeze test** to watch both baskets empty into a glass. Drag the timeline to inspect a pin or a falling clump. To see the free tool at rest, [open its kitchen drawer](http://localhost:3019/kitchens/?seed=320043&density=everyday&swap.drawers_2__drawer_1_bottom__82_m73=ikea_46956800&focus=drawers_2__drawer_1_bottom__82_m73).

![The earlier whisk and the corrected tea infuser at the same scale above a three-frame squeeze, pour and release](reviews/infuser.webp)

## Choose by size and grip

```python
import roboassets as ra

key = ra.pick_variant("tea_infuser", seed=7, grasp_mm=(0, 25))
tool = ra.load_variant("tea_infuser", key, fidelity="L1")
info = ra.model_info(key)
print(info["size_mm"], info["basket"], info["grip_points_mm"])
rig = ra.load_variant("tea_infuser", key, fidelity="L2")
```

The type resolves to one existing catalog ID. This repair replaces a 411.2 mm scaled dough whisk. Older checksum-pinned GGG files still load their original shapes. Two drawer positions accept the corrected tool, with 670 placements across 150 kitchen plans. The smallest clearance was 31.89 mm beside a cheese plane.

[IKEA Canada](https://www.ikea.com/ca/en/p/idealisk-tea-infuser-stainless-steel-46956800/) lists a 15 cm stainless steel infuser. The [US listing](https://www.ikea.com/us/en/p/idealisk-tea-infuser-stainless-steel-46956800/) rounds the length to 6 inches. The model rests on its rims and spring eye. Its resting box measures 37.53 × 148.68 × 42.55 mm. The 16 g mass, section dimensions, spring response and travel are estimates.

- Each folded rim holds 132 woven strands of 0.163 mm wire. The 42.56 mm rims swing apart by up to 37° per side. The handle ends approach each other while the spring eye travels 5.84 mm.
- **GGG** gives the free tool with 853 convex contact pieces. The baskets are hollow with continuous contact walls. A pair of 12 mm pads lifted the free tool 80.1 mm by friction at a 24.82 mm grip span. The closed handle is rigid in this test.
- **Squeeze GGG** mounts the central rivet. The five moving links follow one squeeze coordinate. Native box contacts approximate the motion of the sliding arms to within 0.88 mm in 121 checked poses. The visible pin paths use the full linkage.

The [review record](reviews/infuser.csv) identifies the geometry, downloads and product dimensions. The [four references](reviews/infuser-photos.csv) show the steel finish, screen, linkage and scale in use. After camera alignment, the front view overlapped 94.7% of the row-filled outline, 98.5% at the handle and 84.8% of the raw foreground mask. The scan-line comparison includes the gaps in the handle and small openings in the weave. It does not measure optical realism.

## Test a different glass

The [MuJoCo example](../examples/guide_infuser.py) loads a full-size `drinking_glass` variant and keeps the closed basket 13 mm above its rim. Only two pads have motors. Their passive vertical slides follow the handles. The glass and central rivet are fixed. The pin constraints, spring return and contact forces determine the motion.

```python
from examples.guide_infuser import simulate

for glass in ("picardie_3", "picardie_1038"):
    result, poses = simulate(seed=46956804, count=38, friction=0.78, collector=glass)
    print(glass, result["held"], result["samples"][-1][-1])
```

In the [comparison runs](reviews/infuser-trials.csv), the narrow glass caught 36 of 38 clumps at high friction. Two passed outside the lip. The wider glass caught all 38 with the same initial load and passed all twelve combinations of load and friction. The solver can resolve near-simultaneous collisions differently across platforms. Use the recorded replay to inspect the published result.

The Studio recording starts after a 0.2 s hold. A 40 kHz solve supplied 169 frames at 200 Hz. All 32 clumps reached the glass. Peak pad force was 4.17 N, maximum pin error was 0.00056 mm and maximum contact overlap was 0.083 mm. Each clump is a dry rigid capsule with a curled visual surface. This tests retention and release. Water flow, filtration, leaf swelling and brewing are outside the model.

Run `python examples/guide_infuser.py` to regenerate the replay and `python -m pytest tests/test_infuser.py` to verify the geometry, joints and loaded squeeze.

## Export the linkage

MuJoCo XML contains the pin constraints, the sliding eye, the return springs and the full L1 contact surfaces. URDF, SDF and USD carry the arm hinges on the moving spring eye. Use an external controller to synchronize those formats. For example, `roboassets.collection.infuser.coordinates(angle)` maps one jaw angle in radians to the five physical joint positions. The slide value is in metres. These physical positions differ from the nominal geared coordinates used by the native fixture.
