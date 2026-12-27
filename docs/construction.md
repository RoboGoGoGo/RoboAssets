# Construction parts

[Browse 2,200 parts](http://localhost:3019/?reuse=construction) · [Suspension arm](http://localhost:3019/?reuse=construction&id=ldraw_6572) · [Wheels](http://localhost:3019/?reuse=construction&family=ldraw_wheel) · [Inventory and checksums](../src/roboassets/data/construction.json)

These 56 families of toy-scale components are in **Extended Models** under **Simulation Components**. Search by part name or ID. Open a part to inspect the mesh, compare dimensions, try a drop or guided lift, or download its pack. Saved ZIPs include GLB, GGG and source credits. A plate, a wheel and a suspension arm are three separate rigid objects.

Each pack contains 200 parts, a JSON index, license and attribution instructions. The inventory gives the pack name for each ID. Family boundaries can fall inside a pack.

| ZIP | First through last family |
| --- | --- |
| [01](construction01-0.21.0.zip) | Animal through Bar |
| [02](construction02-0.21.0.zip) | Bar through Car |
| [03](construction03-0.21.0.zip) | Car through Fence |
| [04](construction04-0.21.0.zip) | Fence through Minifig Accessory |
| [05](construction05-0.21.0.zip) | Minifig Accessory |
| [06](construction06-0.21.0.zip) | Minifig Accessory through Plane |
| [07](construction07-0.21.0.zip) | Plane through Plate |
| [08](construction08-0.21.0.zip) | Plate through Technic |
| [09](construction09-0.21.0.zip) | Technic |
| [10](construction10-0.21.0.zip) | Technic through Vehicle |
| [11](construction11-0.21.0.zip) | Vehicle through Znap |

## Use in Python

Install RoboAssets from this checkout. The Python package includes the inventory and rigid proxies. For visual geometry, use the repository's `docs` directory or set `ROBOASSETS_PACKS` to the directory holding the downloaded ZIPs. The example uses pack 10.

```python
from roboassets import construction_parts

ids = construction_parts.names("suspension arm", family="ldraw_technic")
part = construction_parts.load("ldraw_6572")
record = construction_parts.info(part.name)
print(record["pack"], record["title"], record["size"])
glb_bytes = construction_parts.visual(part.name)
```

The original 0.21.0 recipe catalog, Python `ra.designs()` and quality archive cover the base release. Studio merges these additional IDs with the base catalog during preparation. Direct GGG downloads contain the complete proxy definition.

## Scale and limitations

The geometry uses 0.4 mm per LDraw unit. The GLB is Y-up and the native model Z-up, with the lowest point at zero. Colors illustrate the parts. Materials, friction and mass are estimates. Mass uses 260 kg/m³ times the bounding volume, with a 0.05 g minimum. The collision box fills openings, wheel hubs and sockets. Two horizontal ray contacts supply opposing grip targets. The guided lift assumes the pads can reach these points. Check clearance and gripper opening for your robot. No snap fits, internal joint travel, electric functions or assembled mechanisms are simulated.

## Selection and review

The importer groups official standalone parts by title after removing dimensions, handedness and common variant words. It skips aliases, patterned pieces, many flexible parts and any dependency lacking the required author or CC BY 4.0 declaration. It keeps one candidate per group. From 2,599 candidates, it removes close matches using three scale-normalized 48 × 48 orthographic silhouettes and their reflections. Each inventory row records its nearest selected peer and mean intersection over union. The largest retained score is 0.95933. Similar parts may remain. This screen does not establish that each entry represents a separate functional design.

The 2,200 exported position buffers are distinct. Tests check native round trips, mesh bounds, all 4,400 surface targets, Three.js loading and guided grip and release with a suitable jaw opening and force. All 2,200 upright box drops from 100 mm finished below 0.01 m/s. For 324 parts the final center height differed by more than 1 mm from half the starting box height, so check the resting pose before placement tasks. Visual inspection sampled 48 previews, including the six closest pairs, and compared relevant older catalog entries such as packaged sets and assembled toys. Individual visual and physical review remains necessary before promotion to Active.

## Source and reproduction

Adapted from the [LDraw official parts library](https://library.ldraw.org/) by the named authors and contributors under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Each GLB stores the original source URL, transformations and per-file contributors in `asset.extras`. Retain these credits, the license link and a description of any further changes. RoboAssets resolved nested references, converted coordinates and units, triangulated, centered, recolored and shaded the meshes and added the previews and physics proxies.

To rebuild, use the [official complete archive](https://library.ldraw.org/library/updates/complete.zip) with SHA-256 `5aa29ab0e89f8956922eb3ccee8bdc98b99c1b51f2766ca3419315b9ad210241`. The download changes with upstream releases. The importer rejects a different digest. Store the pinned file as `build/extended-parts/complete.zip`. Run from the module root with the development environment, NumPy, OpenCV, Pillow and Numba installed. The export command rewrites all eleven packs and the inventory.

```sh
python tools/construction/read_parts.py
python tools/construction/select_parts.py
python tools/construction/export_parts.py
python -m pytest -q tests/test_construction_parts.py
cd studio
node scripts/prepare.mjs --if-needed
node --experimental-strip-types --test tests/construction.test.mjs
```
