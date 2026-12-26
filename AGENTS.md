# RoboAssets interaction standard

For new designs, implement the object's primary use and the other movable equipment in the assembly. A workstation with opening drawers still needs its tools to work. Support repositioning where the equipment can be moved. Preserve link membership, pivots and handles during setup.

Give each operation a discoverable Studio control, a way to stop or reset, and native joint definitions for moving mechanisms. Exercise every configuration through its travel, check clearances and inspect both resting and working views. Include the available actions and any fixed details or omitted physical effects in the pack description. Keep repairs to existing IDs separate from counts of new designs.

## Counting new designs

Count a shared design once. List base and attachment combinations, size presets, finish variants and updates to existing IDs separately. Before publishing a batch, inspect the generator choices and compare siblings with the existing catalog. A unique file hash or a passing normalized layout check alone cannot establish a distinct design. See [the reuse audit](docs/reviews/reuse.md) for exclusions and known limitations.
