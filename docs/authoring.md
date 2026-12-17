# Authoring asset data

The [data directory](../src/roboassets/data) ships inside the wheel. Edit one definition per design. Each file contains ordered groups. Keep IDs stable when changing the catalog. The JSON files are inputs to generators, while `Asset.dumps()` saves the resolved geometry, joints and behavior for a particular instance.

| File | Group properties | Row fields in order |
| --- | --- | --- |
| `items.json` | family | ID, dimensions, grams, finish, detail |
| `products.json` | family, widths_mm | ID, dimensions after width, grams, finish, detail |
| `fixtures.json` | family, motion | ID, width, depth, height, finish, count |
| `modules.json` | family, motion, widths_mm | ID, depth, height, finish, count |

Dimensions occupy consecutive fields in millimetres. Round goods use diameter and height. Spheres use diameter. A product line gives ordered preset widths. The middle width is the mass and size reference. For example, the row `["salad_bowl", 92, 480, "leaf", 47]` specifies the height, mass, finish and foot radius as a percentage of rim radius. A new bowl uses the same family generator. Add a row for a new design, never for a new color. New geometric families require a generator and contact tests.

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
