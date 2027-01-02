# RoboAssets guide

[Run Studio locally](../studio/README.md#run-locally) · [Install the Python package](../README.md#install) · [Browse the catalog](catalog.md) · [Check model reviews](reviews/active.md)

## Try one object

Start Studio, open the [280 mm rubber mallet](http://127.0.0.1:3019/?id=rubber_mallet_280mm) and select **Grip test**. Press **Lift** at 10 N per jaw. Then change **Per jaw** to 1 N and repeat. With the default friction the first trial lifts the mallet 80 mm. In the second the pads slide off and the mallet stays on the floor.

| 10 N per jaw | 1 N per jaw |
| --- | --- |
| [![The pads lift the mallet](grip/holding.png)](grip.md) | [![The pads lose contact with the handle](grip/lost.png)](grip.md) |

The trial assumes a guided vertical lift. The pads touch the marked sites and the object stays level. For a robot task, inspect the actual mesh, gripper clearance and balance separately.

## Choose a test

| Question | Where to start | What to check |
| --- | --- | --- |
| Can two pads support this load? | [Grip test and Python control](grip.md) | Opening, normal force per pad, friction, slip and release |
| Does the object tip or slide on landing? | [Drop test](../studio/README.md#drop-an-object) | Initial tilt, floor friction and the collision envelope |
| Can a joint move under load? | [Joint physics](../studio/README.md#test-a-hinge-or-slide) | Direction, stops, spring return and resistance |
| Does a striking face transfer momentum? | [Impact test](reviews/geometry-product.md#one-adjustable-striking-tool) | Travel and speed of a 60 g block over 60 ms |
| Will a cap unscrew under a limited grip? | [Python screw-cap example](grip.md#turning-a-cap-in-python) | Available rim traction, torque, pull and release |
| Which garlic press can clean its own die? | [Garlic presses](garlic-press.md) | OXO reversing comb and KONCIS removable basket |
| Can a spring tool hold and release a load? | [Tea infuser](infuser.md) | Moving pivots, two driven pads and two glass sizes |
| Will a strip pass through a peeler? | [Guided draw](peeler.md#guided-draw) | Blade angle and tip rise with pre-cut potato skin |
| Does a device respond to input? | [Device actions and capture](reviews/functionality.md) | Whether the control is on the mesh or in the panel, and which state changes |

## Choose a model

**Active** is the default in Studio and the command line. [Extended Models](http://127.0.0.1:3019/?reuse=extended) keeps additional variants, assemblies and entries with open review findings. Existing IDs and links using `reuse=archive` still work. Python searches both groups by default.

- Browse [object types](object-types.md) across product families. Use the [coverage table](reviews/object-types.csv) to see how many active IDs, extended IDs and model lines share each type.
- Use `ra.designs(scope="active")` to browse designs and `ra.search(scope="active")` to list their published presets. Use `scope="extended"` for the additional library. [See scope and status rules](reviews/active.md).
- Review the [Real Products inspection](reviews/real-products.md) before choosing a product for a task. Several IDs can share geometry, and a packaged product can be a rigid scan.
- For a new variation, check the [size and material controls](reviews/customization.md) and [adjustable builders](authoring.md#adjustable-products-and-mechanisms) before creating another ID.

## Use the result

[Save a GGG model](../README.md#save-inspect-and-reload-one-object) to carry parts, joints and physical properties into Python. [Assemble a room](assembler.md) to place multiple objects. Use [scene capture](reviews/functionality.md#collect-a-transition) for before and after observations, or [RoboScenario](../README.md#carry-physics-into-roboscenario) to define a task with a controller and a success criterion.
