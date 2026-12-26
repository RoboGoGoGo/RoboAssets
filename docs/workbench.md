# Workbench originals

[Download GLBs, GGG models and previews](workbench-0.21.0.zip) · [Individual records and file hashes](workbench.csv) · [Browse Latest](http://localhost:3019/?sort=latest)

Five new designs since RoboAssets `0ee6b01`. The [46 restored electronics](reviews/electronics.md) are tracked separately. Each original has its own drawing in [workbench.py](../src/roboassets/workbench.py). Dimensions, moving masses and material properties are design estimates. All use a fixed base and have no commercial reference SKU.

## [Kestrel twin-paddle key](http://localhost:3019/?sort=latest&id=kestrel_twin_paddle_key)

![Kestrel at rest](workbench/kestrel_twin_paddle_key.webp)

The existing [Morse key](http://localhost:3019/?id=morse_key) has a single push switch. Kestrel has two side paddles on separate vertical pivots, turned bearing supports, silver contacts and an amber signal lens. The enamel base and brass levers carry dot and dash inlays.

- Press the left or right pad to send a 0.3 or 0.9 second pulse. The matching arm swings inward. **Stop** interrupts the pulse. **Clear** erases the 32-symbol history.
- In Python, load `kestrel_twin_paddle_key` and apply torque to `dot` or `dash`. Each arm returns under its own torsional spring. The nominal rear gap is 0.75 mm. The [travel tests](../tests/test_workbench.py) check closure, clearance with both paddles pressed and independent return.
- The signal is a local Studio state. The native model simulates the two levers. It has fixed adjustment screws and terminals, with no electrical contact solver, radio or audio output.

## [Oriole darkroom safelight](http://localhost:3019/?sort=latest&id=oriole_darkroom_safelight)

![Oriole at rest](workbench/oriole_darkroom_safelight.webp) ![Oriole tilted](workbench/oriole_darkroom_safelight-travel.webp)

The [bench floodlight](http://localhost:3019/?id=bench_floodlight_135mm) has a rectangular six-emitter panel. Oriole has a round filter with raised ribs, two side supports, a finned rear housing and a sliding switch.

- Use **Power on**, **Dim**, **Brighten** and **Stop**. The red diffuser changes emission. Set **Tilt** to aim the head up to 75 degrees. The 18 mm power slide operates independently.
- The head clears the switch and both supports through its full travel. The side knobs and fasteners are fixed to the frame. The native model provides the slide and hinge. Studio emission is illustrative. It does not simulate scene illumination or spectral response.

## [Tandem chess clock](http://localhost:3019/?sort=latest&id=tandem_chess_clock)

![Tandem with keys up](workbench/tandem_chess_clock.webp) ![Tandem travel limits](workbench/tandem_chess_clock-travel.webp)

The [kitchen timer](http://localhost:3019/?id=kitchen_timer) has a single display and three front buttons. Tandem has a wide upright display, a pair of spring-loaded player paddles and a smaller orange pause button between them. Each clock starts with five minutes. Press your paddle to run the opponent’s clock. Pause, resume or reset the game. An expired clock locks both timers until reset.

The travel image shows the three individual stroke limits together. In play the active side determines which key is depressed. Timekeeping runs in Studio. The native file supplies three independent slides. The rear slots and wood side panels stay fixed.

## [Cairn split-lid tool chest](http://localhost:3019/?sort=latest&id=cairn_split_lid_tool_chest)

![Cairn closed](workbench/cairn_split_lid_tool_chest.webp) ![Cairn open](workbench/cairn_split_lid_tool_chest-travel.webp)

Compare the [site toolbox](http://localhost:3019/?id=site_toolbox_360mm), a single rigid case. Cairn has separate front and rear hinges, a ribbed central grip and two sleeved lid pulls. Lift the front leaf to access three small tool bins. The rear opens over a full-length bay. Either leaf can stay open independently. The mounted chest, bridge and dividers stay fixed. The DeWalt reference in Studio applies to the toolbox family only. Cairn is an original design. The handle is a hold point for stabilizing the assembly.

## [Ferry queue dispenser](http://localhost:3019/?sort=latest&id=ferry_queue_dispenser)

![Ferry at rest](workbench/ferry_queue_dispenser.webp) ![Ferry extended](workbench/ferry_queue_dispenser-travel.webp)

The [receipt printer](http://localhost:3019/?id=receipt_printer) feeds upward through a rectangular case. Ferry has a round drum above a flared stand. A ticket emerges horizontally through guides under a serrated lip. Pull the stub to extend it by 43 mm. Taking a ticket advances the display once. Returning the ticket leaves the number unchanged.

The printed strip slides as a rigid link with a contact proxy at the exposed end. The roll housing, counter and cutter are fixed. Studio models the number change and strip return. It does not simulate paper tearing or an independently graspable detached ticket.

## Release checks

All five GLBs were inspected at rest and at full travel against the existing devices above. The review moved Kestrel’s signal lens into view and replaced Ferry’s solid feed block with separate guides. Checks cover normalized layouts, preview overlap, exact mesh reuse, finite vertices, nonzero triangle area, dimensions, native round trips, link membership and controls. The reviews establish the construction and movement shown here. Close-range appearance, robot contact and placement in a training scene still require scene-specific checks.

Run `python examples/export_workbench.py`, then `npm --prefix studio run previews -- --workbench` for the download and `npm --prefix studio run previews -- --workbench --travel` to inspect the working poses. The [catalog screen](reviews/active.md) and [operation audit](reviews/functionality.md) cover release integration.

With Studio prepared, run `python examples/audit_workbench.py > build/workbench.csv` with trimesh installed, then `diff docs/workbench.csv build/workbench.csv`. Run `python -m pytest -q tests/test_workbench.py` with RoboPhysics installed to exercise the mechanisms.
