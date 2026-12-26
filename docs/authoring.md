# Authoring asset data

The [data directory](../src/roboassets/data) ships inside the wheel. Edit one definition per design. Each file contains ordered groups. Keep IDs stable when changing the catalog. The JSON files are inputs to generators, while `Asset.dumps()` saves the resolved geometry, joints and behavior for a particular instance.

To distribute an object, [save it as GGG/1](../README.md#save-inspect-and-reload-one-object). Use a recipe to keep a variant tied to a shared design, or inline storage to embed the resolved model. Keep the generator inputs in source control. For collections, [publish stable IDs and semantic metadata](ggg.md#publish-and-query) so repacking leaves object references intact.

| File | Group properties | Row fields in order |
| --- | --- | --- |
| `items.json` | family | ID, dimensions, grams, finish, detail |
| `products.json` | family, widths_mm | ID, dimensions after width, grams, finish, detail |
| `fixtures.json` | family, motion | ID, width, depth, height, finish, count |
| `modules.json` | family, motion, widths_mm | ID, depth, height, finish, count |

Dimensions occupy consecutive fields in millimetres. Round goods use diameter and height. Spheres use diameter. A product line gives ordered preset widths. The middle width is the mass and size reference. For example, the row `["salad_bowl", 92, 480, "leaf", 47]` specifies the height, mass, finish and foot radius as a percentage of rim radius. A new bowl uses the same family generator. Add a row for a new design, never for a new color. New geometric families require a generator and contact tests.

## Adjustable products and mechanisms

The [stock builders](../src/roboassets/stock) use the `facets` field on a product or module group for search. List the primary material first, then the other materials present in the assembly. Give each group an environment, interaction verbs and a description of its detail parameter. A module can also specify a mechanism and an optional L2 behavior. Open, rotationally symmetric vessels use `vessel` and share one section list between visual and liquid geometry.

Register a builder by its family ID in [stock/__init__.py](../src/roboassets/stock/__init__.py). The arguments are width, depth, height, primary stock and the line's detail value. Dimensions are in millimetres and Z is the bottom of the part. Yield fixed or rigid parts, motions, action sites and markings. A motion uses the middle width as its mass reference. Use `grip` for paired contacts and `target` for a specific action. Keep a rotating control's grip off the pivot axis.

Put contact points on exposed surfaces. For a frame, use `grip(front, opposite=back)` to mark the outside of both rails. Use `banded_grip` for a ribbed shaft and `grip(shell, widest=True)` for a flared loft. The [mesh tests](../tests/test_product_meshes.py) measure the distance to the named triangle surface and check local clearance just outside it.

For a [guided lift](grip.md), give the free asset one body collider with positive mass. Place `grasp_left` and `grasp_right` at distinct points at the same height. Existing `left_side` and `right_side` pairs also work. The test reads friction from the collider. Inspect the visible surfaces independently, since a pair can satisfy the naming and height checks while sitting inside the mesh.

Test the smallest, middle, largest and intermediate widths. The [product tests](../tests/test_product_families.py) check shape differences after removing overall scale and finish, drop inserts onto paired receivers and close vises against a workpiece. Rebuild changed sheets with `python examples/catalog.py --reuse --refresh FAMILY`. After exporting the [two visual packs](../browser/README.md), install `python-fcl` and run `python -m pytest -q tests/test_product_meshes.py` to inspect the shipped triangle surfaces.

## Assemblies

`implements.json`, `settings.json` and `mechanisms.json` group models by environment and family. An assembly with a positive mass in grams represents one movable body. Omit grams for a fixed base. The following record can be added to an existing group.

```json
{
  "id": "example_caddy",
  "grams": 350,
  "actions": ["carry", "sort"],
  "parts": [
    ["box", "wood", 200, 100, 10],
    ["row", "x", 2, 190, ["box", "wood", 10, 100, 120, 0, 0, 10]],
    ["rod", "steel", "x", 190, 15, 0, 0, 110]
  ]
}
```

Box records give stock, width, depth, height and optional center X, center Y, bottom Z and name. Rod records give stock, axis, length, diameter and optional X, Y and bottom Z. Rows repeat a member symmetrically along an axis at a pitch in mm. [Stock definitions](../src/roboassets/construction.py) provide appearance and friction.

Each joint specifies a name, axis, grams and parts. Use `stroke_mm` for a slide or `pivot` in mm and `radians` for a hinge. The first moving part defines its interaction point. Resistance uses newtons or newton metres. A model can select a supported behavior. The [socket and enclosure generators](../src/roboassets/mechanisms.py) accept shared dimensions and cutouts or interior components.

Run `python -m pytest -q` after edits. Rebuild previews with `python examples/catalog.py` using the optional renderer and Pillow. Changes to an existing preset should also be checked against saved scenes.


## Tool components

Edit `src/roboassets/data/heads.json` or `grips.json`. The mount is at Y = 0 and both records describe geometry extending in positive Y. The builder reflects grip geometry about that plane. Use millimetres. Each member is an array with the following fields in order.

| Field | Meaning |
| --- | --- |
| material | Stock in `construction.py`. Append `:x`, `:y` or `:z` for a rounded shaft with equal transverse dimensions |
| width, depth, height | Full dimensions |
| start, z, x | Near Y edge, Z center and X center. Defaults are zero |
| count, pitch | Optional member row symmetric about X, defaults 1 and 0 |

A head record contains the interaction verb, member index, normalized site offset and member arrays. A grip record contains the primary stock, member index and member arrays. Indices start at zero and can count from the end with negative values. A repeated member selects the one at `count // 2`. For example, the head below has a handle mount, a thin blade and a site at the far edge of the blade.

```json
["spread", 1, [0, 1, 0], ["steel", 14, 32, 7], ["steel", 26, 146, 3, 32]]
```

Choose a unique identifier for each component. Run `python -m pytest tests/test_kits.py` to check connectivity, distinct geometry after normalizing each axis and integrated inertia. Regenerate previews with `python examples/catalog.py`. Use `--reuse` only for new families when all earlier family sheets are current.

## Storage cases

`inserts.json` holds the environment, partition axis, divider height, strips and an optional array of post grids for each insert. Measurements are in millimetres. The usable interior extends from −170 to 170 along X and −115 to 115 along Y. A strip begins at the previous boundary and specifies its end followed by crosscuts. End the last strip at the positive wall. Post grids use `[nx, ny, dx, dy, x, y, diameter, height]`. The support and the moving components are defined in `cases.py`. Preview poses use joint limits. Simulation starts closed.

## Mechanical interfaces

`keys.json` lists sorted, distinct sets of five cell indices in the range 0–11. Indices are in row-major order on a 4×3 grid with 20 mm pitch. Include cell 0 for the alignment reference. The bottom pin length is 16 mm. Nominal square pin width is 12 mm and socket width is 16 mm. The index includes each ordered plug and socket pair exactly once. A matching fixed receiver is available from `ra.dock(key)`.
