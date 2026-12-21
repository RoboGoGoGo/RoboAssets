# Assemble a room from a plan

The assembler resolves object references and relative placements in a repeatable
order. Each instance retains its own ID. A mapping or JSON plan needs only NumPy.
For the [dining room example](../examples/dining_room.yaml) and GLB output, run
`python -m pip install -e '.[yaml,exchange]'` from this repository.

```python
import roboassets as ra

scene = ra.assembler.build("examples/dining_room.yaml", strict=True)
print(scene.objects["chair_02"].center)
scene.export("dining.glb")
scene.export("placements.json")
scene.export("room.zip")
```

The example creates a floor, three walls, a rotated table with four chairs, a cup,
a book, shelves, a reading chair and a lamp. Edit the table pose and rebuild to
move the chairs and tabletop items with it. The YAML can refer to the table
before its definition. Cycles and missing references raise errors.

## Coordinates and placement

Use metres, Z up and degrees. An object's front is local −Y. Positive yaw turns
that front toward +X. `room.dimensions` gives width, depth and height. The
rectangular floor is centered on the origin with its top at Z = 0. The back
wall is at positive Y. A `walls` mapping specifies the sides to build and
their six-digit RGB colors. You can also omit `room` and specify your own
panels. Quote hex colors in YAML.

```yaml
room:
  dimensions: [5, 4, 2.7]
objects:
  table:
    asset: dining_table
    xy: [0, 0]
    yaw: 25
  chair:
    type: spindle chair
    count: 4
    placement: {around: table, gap: 0.09}
  mug:
    asset: camp_cup
    placement: {on: table, surface: top, offset: [0.35, -0.1]}
```

| Field | How the placement is resolved |
| --- | --- |
| `xy` | World XY of the bounds center. The bottom rests at Z = 0 by default. |
| `center` | Exact world XYZ of the bounds center. Set `yaw` or XYZ Euler `rotation` in degrees. |
| `on` | Align the bottom with the target's highest point or a named `surface` part. Use local XY `offset` or absolute `xy`. |
| `around` | Distribute `count` instances across the four sides of an upright target and turn each inward. Group IDs gain suffixes such as `_01`. |
| `against` | Align an edge with the target, facing away. Generated walls default to the room side. |
| `beside` | Put the object next to the target with matching yaw by default. |
| `side` | Select the target's local left, right, front or back for `beside` or `against`. |
| `gap` | Nonnegative clearance from the surface or side. |
| `facing` | Aim the front at another object's center when using a center, XY or support placement. |
| `repeat` | Use `count`, a translation `delta` matching XY or XYZ, and an optional repeating color `palette` for a row of instances. |

Use `asset` for an exact catalog ID. A `type` query prefers an exact name,
then whole words ending in the requested noun. A few common furniture names
have explicit matches. Optional `size` ranks ambiguous candidates by their
dimensions and resizes the selected visual and contact boxes. Inspect the
resolved IDs before relying on a match. This search uses no image features.
Use `color` for an entire asset or `colors` keyed by visible part. Use
`include` or `exclude` for partial models. A rectangular `panel` accepts
`paint`, `oak`, `cloth` or `rug` with a size and color.

## Inspection and export

`scene.validate()` returns issues with object IDs and distances in metres.
It checks room containment, support overhang, vertical gaps and interpenetration
of oriented part boxes at rest. The default tolerance is 1 mm. An intentional
cloth overhang can specify a maximum `overhang_m`. `strict=True` rejects a plan
with issues. These checks do not solve for stability, infer load-bearing
surfaces or guarantee clear joint motion. Inspect the final scene in simulation.

- Resolved JSON replaces relationships with absolute poses. Keep the original
  plan to retain layout intent.
- GLB keeps one named mesh per instance. It flattens joints at rest and
  approximates finishes with colors and panel textures. Printed markings and
  camera lighting are omitted.
- `scene.physics()` returns Y-up rigid-body records for the RoboVision
  RoboPhysics viewer. Free catalog objects inherit mass. Set `mass` in kg
  explicitly to override, or zero to anchor an object. Legacy
  `robovision/assembly/1` plans keep their fixed-by-default convention.
  The default contact boxes enclose individual visible parts. Use
  `collider: bounds` for one envelope or `decor: true` for fixed trim without contact.
- `scene.places` and ZIP export retain native catalog mechanisms and physical
  properties for RoboScenario. They require upright, complete, unscaled assets.
  For fixed furniture made of visible boxes, supplying a positive mass
  creates a movable compound body. The dining table and armchair use this
  option. The proxy takes its friction from the first part. Other physical
  overrides and attached trim require the rigid-body viewer. ZIP export
  requires a new filename.

### Attach trim or place a separate object

Use `on` to position a separate body, such as a book on a table. Set
`attached_to: table` for a rigid cover that moves with the table. The
viewer uses the cover's initial transform relative to its parent. Specify
the combined mass on the parent. The cover keeps its mesh and its boxes
are merged into the parent collider. Their axes must agree up to quarter
turns. For an angled, purely visual detail use `decor: true` as well.
Each attachment must refer directly to a root object.
