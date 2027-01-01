# Inspect water motion in Models

In [Models](http://localhost:3019/), open one of the eleven stock models below. Choose **Whisk water** on a balloon whisk, **Serve water** on a ladle or **Pour water** on a glass. Drag to orbit, zoom and use **Fit view** to return to the starting camera. Pause and scrub to compare the dip, lift and pour. Playback starts at half speed, or paused if the device requests reduced motion. Reset returns to the first frame. Press Escape to leave the replay.

The replays exercise the [wire cages](whisks.md), [ladle interiors](ladles.md) and [glass profiles](glassware.md). The grip follows a path. The water and receiving bowl move under simulation. No robot, kitchen or task recording is required. If you change the model's size or finish, reset the model to inspect the original motion.

## What moved during whisking

Open the [OXO](http://localhost:3019/?id=pbr_balloon_whisk) or [KONCIS](http://localhost:3019/?id=pbr_koncis_whisk) replay. Both whisks trace the same two circles through 955 mL of water. The bowl can move. Blue and turquoise track which half of the bowl each particle started in. **Changed sides** is the share currently on the opposite side, measured relative to the bowl. It can go down as a particle returns. It excludes the 344 markers initially on the dividing plane.

The [comparison with a still bowl](whisks.md#water-motion) uses the same starting fill. A rigid wire cage drives this motion. The grid is too coarse to resolve flow around a single wire. The test measures bulk movement and cannot predict aeration, whisk efficiency or performance in batter.

Choose **Mix batter** on [VARDAGEN](http://localhost:3019/?id=pbr_vardagen_dough_whisk) to see the same guided motion in a more viscous liquid. The [batter trial](dough-whisk.md) uses constant viscosity. The cream and brown colors mark the two initial halves of a single fluid.

## What arrived in the receiving bowl

All volumes below are in mL. The starting value counts water in the source bowl or glass before the lift. Each ladle starts empty. These are model results for one path per object. They are sensitive to both the shape and the motion.

| Model | Start | Left in source | Received | Outside at end |
| --- | ---: | ---: | ---: | ---: |
| [IKEA 365+ HJÄLTE](http://localhost:3019/?id=pbr_ikea_365_hjalte_soup_ladle) | 1054.875 | 939.5 | 115.25 | 0.125 |
| [OXO Good Grips](http://localhost:3019/?id=pbr_soup_ladle) | 1054.875 | 977.375 | 77.5 | 0 |
| [IKEA VARDAGEN](http://localhost:3019/?id=ikea_40581474) | 1054.875 | 945.5 | 109.375 | 0 |
| [Picardie 90 mL](http://localhost:3019/?id=picardie_3) | 27.5 | 0 | 27.5 | 0 |
| [Picardie 130 mL](http://localhost:3019/?id=picardie_438) | 46.625 | 0 | 46.625 | 0 |
| [Picardie 200 mL](http://localhost:3019/?id=picardie_675) | 79.375 | 0 | 79.375 | 0 |
| [Picardie 250 mL](http://localhost:3019/?id=picardie_gray) | 103.5 | 0 | 103.5 | 0 |
| [Picardie 310 mL](http://localhost:3019/?id=picardie_1038) | 144.125 | 0 | 144.125 | 0 |
| [Picardie 500 mL](http://localhost:3019/?id=picardie_highball) | 226.125 | 0 | 225.125 | 1 |

**Outside** includes water in flight, on the outside of the tool and on the floor. It can decrease as water reaches the receiver. Water inside both the source and the submerged ladle counts once, in the ladle. A coated surface can carry a little extra water. All nine held objects are empty at the end.

The nominal glass sizes in the labels identify products. Glasses start with a fill height of 86% of model height and the source bowl starts at 93 mm. The particle lattice leaves a 7.5 mm margin at the walls, which reduces the initial volume considerably in small glasses. A ladle's calculated level capacity is a separate measurement. Compare the amount delivered by two ladles using the same motion before choosing a model for that motion.

## Repeat the checks

To recompute a transfer, install the RoboAssets exchange extra and RoboPhysics with its fast extra. These captures used [RoboPhysics 20748c5](https://github.com/RoboGoGoGo/RoboPhysics/tree/20748c50d83843fab566fc1e761c4d1e442db429), Python 3.12, NumPy 2.5.5, Numba 0.68.1 and trimesh 5.2.5. Replaying the downloads in Studio only requires a browser with WebGL.

```sh
python examples/serve_ladle.py ikea_40581474
python examples/pour_glass.py picardie_highball
python examples/whisk_water.py pbr_koncis_whisk
python examples/whisk_water.py control
```

Use `all` for the three ladles or the six glasses. The [whisk example](../examples/whisk_water.py) accepts either whisk ID or `control` for the same bowl with no tool. In each example a callback to `LiquidScene.step(grip=...)` sets the held pose and velocity at the end of the step, before wall correction. Set the initial pose before the first step. The vessels use L3. Each whisk uses its L1 wire segments. Each ladle uses its L1 rigid solid and a separate test against its inner wall. See the [ladle guide](../examples/serve_ladle.py) and [glass guide](../examples/pour_glass.py) for the exact paths.

- A 10 mm grid and a 0.2 ms step resolve 5 mm particle spacing. Each marker represents 0.125 mL. The ladle runs for 3.6 s and the glass for 3.3 s, including an initial 1 s hold. The whisk runs for 2.6 s with a 0.1 s initial hold.
- The examples opt into `ParticleSpacing` to separate markers accumulating near the floor. Equal and opposite position shifts leave their velocities and volumes unchanged. At each pass the target is 1.05 times the initial spacing with strength 0.75, every third step. The taller highball uses 1.08, 0.82, every step, with a 1.5 mm wall setback. Other liquid scenes keep their original behavior unless spacing is requested.
- The mesh contact margin is 1.2 mm for whisking, 4.8 mm for the serving scene and 4.5 mm for the glasses. The tensile pressure limit is 735 Pa for whisking and the deep serving bowl and 800 Pa for the highball. The other glasses use the default. Abrupt torque after a long hold in a separate free-body test exceeded the solver's expansion limit in three small glasses. These examples check guided paths only. Keep the solver's stability checks enabled when trying a new motion.
- The blue surface is an approximation reconstructed from particles. Smoothing can join streams or hide small drops. The exporter fits the surface to total volume with a 2.5% maximum error per frame. The numbers on screen use particle counts before position rounding. Surface tension, thick soup, grip slip and real-world flow rates are unverified.

## Rebuild a replay

Install the Studio dependencies and use a Node release that supports `--experimental-strip-types`. The following command overwrites that model's zip and updates the [manifest](../studio/data/water.json). It runs the solver and can take several minutes. Use `all` to regenerate the eleven water trials and one batter trial.

```sh
python examples/export_water.py ikea_40581474
python -m pytest -q tests/test_water_replays.py tests/test_whisks.py tests/test_ladles.py tests/test_coupled.py
cd studio
node scripts/prepare.mjs --if-needed
node --experimental-strip-types --test tests/waterReplay.test.mjs
```

Only the selected model's recording loads when the viewer opens. Studio checks SHA-256 for both the zip and the selected model's GLB. Each zip contains the other bodies' GLBs, a JSON description and signed little-endian 16-bit particle coordinates in 0.25 mm units. The first sample is absolute and subsequent samples are deltas at 50 Hz. The JSON stores each body's local-to-world transform as a row-major 3 × 4 matrix in Z-up metres and each volume in integer microlitres. Read the column names before interpreting the volumes. Their order can differ from the body list.

The [release checks](../tests/test_water_replays.py) verify every recorded pose, transfer and volume count. With python-fcl installed they also measure clearance from the rigid vessels every 20 ms. The [Studio checks](../studio/tests/waterReplay.test.mjs) verify the displayed surface, framing and rejection of mismatched files. Numerical results can vary across solver builds and platforms.
