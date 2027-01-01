# Workbench originals

[Volume 01](workbench-0.21.0.zip) · [Volume 02](workbench02-0.21.0.zip) · [Individual records and file hashes](workbench.csv) · [Browse Latest](http://localhost:3019/?sort=latest)

125 new designs since RoboAssets `0ee6b01`. The [46 restored electronics](reviews/electronics.md) are tracked separately. Each original has a [separate drawing and operation notes](../src/roboassets/originals). The [index](../src/roboassets/workbench.py) lists the drawings in delivery order. Dimensions, moving masses and material properties are design estimates. All use a fixed base and have no commercial reference SKU.

Each volume includes GLBs, native GGG models, operating notes and previews. Volume 01 contains the first 75 designs through Loam. Volume 02 starts with Ginkgo.

The 125 drawings list every action available at a named interaction site. The [link review](reviews/workbench-links.csv) records 36 links on 31 designs outside the kitchen that still need visual inspection. The check looks for a closed volume on each visible mesh and a continuous path of touching triangle surfaces within each link, with 0.01 mm tolerance. Fully enclosed parts and separate accessories can trigger a flag. These results alone cannot distinguish intentional gaps from detached parts. The Pipit tray and guide repairs are included under the existing ID.

## Equipment prototype

[Open the Quince wire cheese cutter](http://localhost:3019/?equipment=all&id=quince_wire_cheese_cutter) under **Models → Equipment**. The [equipment collection](equipment.md) counts this drawing separately from the 125 Workbench designs. Save the GLB for the mesh or the GGG for both native joints. Studio supports motion preview, effort tests and reset. In Python, import `equipment` from `roboassets` and use `equipment.load("quince_wire_cheese_cutter")`.

| Closed at 4 mm | Raised at 30 mm |
| --- | --- |
| ![Wire resting in the slot between two oak surfaces](../studio/public/prototypes/quince_wire_cheese_cutter.webp) | ![Rear view with the bow raised and fence extended](workbench/quince_wire_cheese_cutter-travel.webp) |

Raise **Bow**, slide **Fence** and lower the wire. The displayed slice thickness is the gap from the center of the wire to the working face of the fence. The 34 mm slide gives a 4–38 mm gap at the original scale. **Reset** returns the bow and fence to the closed position.

The [drawing](../src/roboassets/equipment/quince.py) uses estimated dimensions of 230 × 208.5 × 44.9 mm and 308.4 g of moving mass. The fixed board has a 3 mm slot for a single 0.6 mm wire, two slide guides and an 82° pivot. The display includes a brass scale, axle and fixed hardware. The model omits wire tension, food deformation and cutting.

The [cheese board](http://localhost:3019/?id=cheese_board_290mm) has a carrying handle. The [cheese plane](http://localhost:3019/?id=cheese_plane) uses a fixed blade. [Finch](http://localhost:3019/?id=finch_wire_egg_slicer) has a nine-wire bow and a dished nest with fixed spacing. Front and rear comparisons confirmed that Quince combines a single-wire bow with an independently moving fence. A check across 27,834 published preset IDs found no matching mesh or preview. The 58 existing 84-part presets in the quality inventory had different normalized layouts.

The [native tests](../tests/test_quince.py) sweep 181 positions per joint, check the entire fence envelope against the bow and drive both mechanisms out and back. The [Studio test](../studio/tests/prototypes.test.mjs) checks the displayed thickness against the transformed parts. Use the [equipment review process](equipment.md#release-checks) to rebuild the packet and render both poses after changes.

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

## [Sora swivel salt cellar](http://localhost:3019/?sort=latest&id=sora_swivel_salt_cellar)

![Sora closed](workbench/sora_swivel_salt_cellar.webp) ![Sora open](workbench/sora_swivel_salt_cellar-travel.webp)

The [salt cellar](http://localhost:3019/?id=salt_cellar_85mm) and [salt crock](http://localhost:3019/?id=salt_crock_140mm) are open vessels. Sora has a thrown profile with an exposed foot, three bands of cream slip, a glazed well and an oak lid. Move **Lid** to sweep the front pull through 180 degrees around the brass pin. The lid clears the rim by 1 mm and reveals the full 94 mm opening. The fixed bowl has an approximate stepped collision wall. Salt particles are omitted.

## [Arden countertop pasta roller](http://localhost:3019/?sort=latest&id=arden_countertop_pasta_roller)

![Arden at rest](workbench/arden_countertop_pasta_roller.webp) ![Arden partway through a turn](workbench/arden_countertop_pasta_roller-travel.webp)

The [fettuccine](http://localhost:3019/?id=fettuccine_roller_128mm) and [pappardelle](http://localhost:3019/?id=pappardelle_roller_128mm) rollers use banks of blades on handheld frames. Arden mounts two smooth steel drums between enamel cheeks over a receiving tray. The **Roller crank** turns the front drum through one revolution and drives the rear drum in the opposite direction. Drag back to reverse. Load `ra.load("arden_countertop_pasta_roller", fidelity="L2")` for synchronized motion. The downloaded L0 model provides both independent joints.

The nominal gap is 2 mm. Inscribed strips approximate the drums in the native contact solver. The crank grip turns with the arm. The mount and gap are fixed. Dough deformation and traction are outside the model.

## [Finch wire egg slicer](http://localhost:3019/?sort=latest&id=finch_wire_egg_slicer)

![Finch closed](workbench/finch_wire_egg_slicer.webp) ![Finch lifted](workbench/finch_wire_egg_slicer-travel.webp)

Unlike a [garlic press](http://localhost:3019/?id=pbr_garlic_press) with opposing handles or the [rotary pasta cutter](http://localhost:3019/?id=tagliatelle_cutter_128mm), Finch has a fixed cradle with ten stepped ribs. Lift **Bow** at the front paddle to expose the nest. Press down to lower nine individual wires into the slots. Each wire has over 0.6 mm lateral clearance per side. The wires stay taut. This is a rigid mechanism with no egg fracture or wire flex.

## [Pipit cherry pitter](http://localhost:3019/?sort=latest&id=pipit_cherry_pitter)

![Pipit ready](workbench/pipit_cherry_pitter.webp) ![Pipit pressed and tray extended](workbench/pipit_cherry_pitter-travel.webp) ![Extended tray from the back](workbench/pipit_cherry_pitter-rear.webp)

Compare the flat platen on the [arbor press](http://localhost:3019/?id=arbor_press) and the perforated cup on the [potato press](http://localhost:3019/?id=pbr_idealisk_potato_press). Pipit has a spring-loaded punch, a ceramic seat with an open throat and an independent catch tray. Move **Punch** down 47 mm, release the spring under **Joint physics**, then pull **Tray** forward 79 mm. The tray clears the pin even with the punch down. The 13 mm shaft slides through a 13.7 mm bore in the fixed guide. The model omits fruit and pit separation.

## [Rill photo turntable](http://localhost:3019/?sort=latest&id=rill_photo_turntable)

![Rill at zero](workbench/rill_photo_turntable.webp) ![Rill in motion](workbench/rill_photo_turntable-travel.webp)

The [indexing table](http://localhost:3019/?id=indexing_table) has a slotted metal platform with a peg, and the [record deck](http://localhost:3019/?id=turntable_player) has a tonearm. Rill has a grooved aluminum rim, three centering rings, 24 index marks and five spring-loaded keys. The orange mark starts at the front of the platter.

Use **Run**, **Stop**, **Reverse** and **Cycle speed** for continuous motion at 3, 6 or 12 rpm. **Step 15°** pauses and moves one division in the selected direction. Drag **Platter** for manual alignment. The Studio display shows the angle, direction and selected speed. The download has a fixed initial legend. The second preview shows key and platter travel together.

Native joints provide one revolution and the independent key strokes. The Studio motor wraps at the end of a revolution. The control deck is fixed. A payload needs its own contact setup in a scene. The model does not attach other objects automatically.

## [Meridian cell tester](http://localhost:3019/?sort=latest&id=meridian_cell_tester)

![Meridian at rest](workbench/meridian_cell_tester.webp) ![Meridian at full scale](workbench/meridian_cell_tester-travel.webp)

The [battery tester](http://localhost:3019/?id=battery_tester) has exposed cell contacts and the [bench multimeter](http://localhost:3019/?id=bench_multimeter) has a digital readout. Meridian has a semicircular scale with 31 dots, a red-tipped needle, a sample selector and a spring-return test button. The round scale projects from a dark case over a wood base.

Select **Low cell**, **NiMH** or **AA**, then **Test**. The needle rises over 0.3 seconds. The simulated samples read 0.85, 1.20 and 1.50 V respectively. The test ends after two seconds, on **Stop** or on a sample change. The native file provides the slider, button and pointer. All electrical readings are Studio examples. The cells, measurement circuitry and electrical contacts are omitted.

## [Wren rail paper trimmer](http://localhost:3019/?sort=latest&id=wren_rail_paper_trimmer)

![Wren with the fence at maximum width](workbench/wren_rail_paper_trimmer.webp) ![Wren with the clamp raised](workbench/wren_rail_paper_trimmer-travel.webp)

The [trimmer](http://localhost:3019/?id=single_blade_single_paper_trimmer&reuse=extended) has an overhead crossbar and a wooden drawer base. Wren has a thin gridded bed, a 145 mm sliding registration fence, a hinged hold-down with a rubber strip and a side-mounted carriage. Set **Fence**, lift **Clamp** to load the bed, lower it and slide **Carriage** along the 310 mm stroke. The blade follows the slot between two guide rods. The cartridge is fixed to the carriage. No paper cutting or deformation is simulated.

## [Linden reading stand](http://localhost:3019/?sort=latest&id=linden_reading_stand)

![Linden upright](workbench/linden_reading_stand.webp) ![Linden reclined with keepers folded out](workbench/linden_reading_stand-travel.webp)

The [standing lectern](http://localhost:3019/?id=standing_lectern) and [tablet stand](http://localhost:3019/?id=tablet_stand) have fixed supports. Linden's ash frame has an open center for the book spine, felt strips on each wing and a fixed bottom shelf. Adjust **Tilt** through 48 degrees. Swing **Left** and **Right** outward independently to free the pages. The keeper tips are rigid. Page bending and elastic clamping are omitted.

## [Rook badge laminator](http://localhost:3019/?sort=latest&id=rook_badge_laminator)

![Rook ready](workbench/rook_badge_laminator.webp) ![Rook with the input clear](workbench/rook_badge_laminator-travel.webp) ![Rook output tray](workbench/rook_badge_laminator-output.webp)

Compare the enclosed [laser printer](http://localhost:3019/?id=pbr_laser_printer) and the upward feed on the [receipt printer](http://localhost:3019/?id=receipt_printer). Rook has two short open trays, a horizontal slot and three spring keys. **Feed** starts a simulated two-second warmup. The sleeve then moves 90 mm in six seconds. **Stop** holds the current position, while **Reverse** returns the badge without heating. Drag the feed slider to position the sleeve and both rollers by hand.

The native file has six independent joints. Studio synchronizes the sleeve with both rollers using the drum circumference. The housing and guides are fixed. The printed badge and sleeve move together as one captive part. The model omits heat transfer and film bonding.

## [Porter wall key cabinet](http://localhost:3019/?sort=latest&id=porter_key_cabinet)

![Porter with its catch engaged](workbench/porter_key_cabinet.webp) ![Two numbered hook rails behind the door](workbench/porter_key_cabinet-travel.webp)

The [key safe](http://localhost:3019/?id=key_safe) has a small opaque door. Porter has a shallow case with three viewing slots, a horizontal pull and a separate keypad beside the latch. Enter **314** to retract the catch by 18 mm. Swing the door up to 110 degrees using **Door** or use **Open / close**. Close it before choosing **Lock**. The six hooks are fixed. The training code operates in Studio. Python L2 couples the release and door, while L0 leaves the joints independent.

## [Gull hanging scale](http://localhost:3019/?sort=latest&id=gull_hanging_scale)

![Gull unloaded](workbench/gull_hanging_scale.webp) ![Gull at full extension](workbench/gull_hanging_scale-travel.webp)

Compare the flat pan on the [shipping scale](http://localhost:3019/?id=shipping_scale_165mm). Gull hangs from a fixed bail. Its open hook pulls a sprung shaft through a lower guide. Leave at least 24 mm clear below the hook when placing the model. **Power** enables the reading. Drag **Hook** through its 24 mm stroke to simulate up to 5 kg. **Tare** sets a new zero and **Hold** freezes the reading as the load changes. **Units** changes the display. The native test applies forces at the hook. Contact around the curve uses a chain of spheres. Readings are estimates.

## [Relay parcel hatch](http://localhost:3019/?sort=latest&id=relay_parcel_hatch)

![Relay shut](workbench/relay_parcel_hatch.webp) ![Dispatch side raised](workbench/relay_parcel_hatch-travel.webp) ![Receiving side raised](workbench/relay_parcel_hatch-rear.webp)

The [parcel drop](http://localhost:3019/?id=parcel_drop) uses a chute. Relay has a level transfer deck with two glazed shutters. Press **Raise front**, place a parcel, then **Lower front** before choosing **Raise rear**. Each 260 mm stroke takes two seconds. **Stop** pauses the moving shutter. Studio also blocks the opposite slider while one side is open. L0 exposes independent slides. There is no obstruction detection.

## [Strait twin throttle](http://localhost:3019/?sort=latest&id=strait_twin_throttle)

![Strait at idle](workbench/strait_twin_throttle.webp) ![Strait at full travel](workbench/strait_twin_throttle-travel.webp)

Compare the [single toggle](http://localhost:3019/?id=toggle_lever). Strait has separate drums between cast cheeks, two color-coded grips with a 10 mm gap and two spring switches. Move **Port** and **Starboard** through their independent 60 degree arcs. Select a grip to advance by ten percentage points. **Sync** copies port to starboard once. **Idle** returns both to zero. The two numbers are forward power requests. Engine response, reverse gear and steering are omitted.

## [Bower inspection scope](http://localhost:3019/?sort=latest&id=bower_inspection_scope)

![Bower at the first target](workbench/bower_inspection_scope.webp) ![Bower with the head lowered and the third target centered](workbench/bower_inspection_scope-travel.webp)

The [optical stage](http://localhost:3019/?id=optical_stage) supports a circular mount. Bower carries a vertical stack of lenses above a transverse slide. Choose **Power** to switch on the ring light and the indicator. Move **Scan** to center the bars, dots or cross at 0, 35 or 70 mm. **Focus** lowers the carriage. Set it to 33 mm for a clear reading. **Hold** freezes the display while the slide moves. Feedback uses a 6 mm centering tolerance and a 1 mm focus tolerance. The eyepiece travels with the head. There is no optical magnification.

## [Bramble coffee doser](http://localhost:3019/?sort=latest&id=bramble_coffee_doser)

![Bramble at the fill stop](workbench/bramble_coffee_doser.webp) ![Bramble open for refilling with the pocket at the outlet](workbench/bramble_coffee_doser-travel.webp)

The [box mill](http://localhost:3019/?id=crank_box_mill&reuse=extended) has a crank above a drawer. Bramble has a glass hopper, two separate ports and a cup rest. Lift **Lid** to refill. Pull **Dose** out 64 mm to move the 32.4 mL pocket to the outlet. Push it back to fill again. The inlet closes before the pocket reaches the outlet. Capacity is geometric. A cup, grounds and flow simulation are omitted.

## [Kite response console](http://localhost:3019/?sort=latest&id=kite_response_console)

![Kite ready](workbench/kite_response_console.webp) ![Kite pointer on blue](workbench/kite_response_console-travel.webp)

[Tandem](http://localhost:3019/?id=tandem_chess_clock) has two broad paddles on one upright housing. Kite has three spring domes on separate arms around a mechanical pointer. Press **Red**, **Amber** or **Blue**. The first input sets the pointer and lights the indicator. Other players can press their domes without changing the result. **Clear** parks the pointer away from the players and releases the lock. Studio uses input order. L0 exposes five independent joints. No audio or latency measurement is included.

## [Gale cup anemometer](http://localhost:3019/?sort=latest&id=gale_cup_anemometer)

![Gale in calm air](workbench/gale_cup_anemometer.webp) ![Red cup rotated past the mast](workbench/gale_cup_anemometer-travel.webp)

The [weather mast](http://localhost:3019/?id=weather_mast) has fixed sensors high above a junction box. Gale has four hollow cups on a bench instrument. Turn on **Power** and cycle **Wind** through 1, 2.5, 4 and 0 m/s. **Units** switches to km/h. **Hold** freezes the reading while the rotor continues moving. Drag **Rotor** to stop the simulated wind and position the red cup. Studio advances one revolution per two metres of wind travel. The native joint has one turn of travel. Contacts use boxes at the cups. This is an illustrative speed response with no aerodynamic forces.

## [Tern impulse sealer](http://localhost:3019/?sort=latest&id=tern_impulse_sealer)

![Tern closed](workbench/tern_impulse_sealer.webp) ![Tern with the strip exposed](workbench/tern_impulse_sealer-travel.webp)

Compare the [carton sealer](http://localhost:3019/?id=carton_sealer) and [desktop stapler](http://localhost:3019/?id=desktop_stapler). Tern has a 280 mm heating ribbon, a long pivoting pressure bar and a timer beside the hinge. **Open / close** raises the arm 48 degrees or returns it to the strip. Set **Seconds**, close the arm and select **Go / stop**. Leave it closed for the pulse and one second of cooling. Lifting or stopping early cancels the cycle. The indicator follows the heating state. The simulation omits actual heat and material bonding.

## [Vesper coffee press](http://localhost:3019/?sort=latest&id=vesper_coffee_press)

![Vesper ready to fill](workbench/vesper_coffee_press.webp) ![Vesper with the basket out and the piston depressed](workbench/vesper_coffee_press-travel.webp)

The [French press](http://localhost:3019/?id=pbr_french_press) is a hand-held jug. The [dripper](http://localhost:3019/?id=gantry_ceramic_dripper&reuse=extended) rests on a hoop. Vesper has a rear guide rod, a clear cylinder and a captive filter carrier. Pull **Basket** 92 mm to load it, slide it back and use **Press** to lower the piston through its 128 mm stroke. Two steel tongues keep the basket engaged at the end of travel. The stand stays fixed. The filter pattern is visual. No liquid or extraction is simulated.

## [Pinion angle plate](http://localhost:3019/?sort=latest&id=pinion_angle_plate)

![Pinion flat](workbench/pinion_angle_plate.webp) ![Pinion at 90 degrees](workbench/pinion_angle_plate-travel.webp)

The [angle plate](http://localhost:3019/?id=angle_plate) is a fixed square. Pinion has a hinged table with a low stop, two grip strips and a graduated dial. Move **Tilt** between 0 and 90 degrees. The dial moves with the table. **Power** enables a digital readout. **Relative** sets a local zero, so lowering the plate then gives a negative reading. **Hold** freezes the display at any angle. Release Hold before switching back to absolute angles. The mounting sockets are decorative and hinge friction is estimated.

## [Mallow pet feeder](http://localhost:3019/?sort=latest&id=mallow_pet_feeder)

![Mallow at the first bowl](workbench/mallow_pet_feeder.webp) ![Mallow with all three wells accessible](workbench/mallow_pet_feeder-travel.webp)

The [slow feeder](http://localhost:3019/?id=slow_feeder) has a rectangular maze. Mallow has three captive wells with one, two and three raised dots. **Open / close** lifts the cover to load them. Close it and press **Next bowl** to rotate the tray clockwise through 120 degrees in one second. **Stop** pauses the tray. Next bowl resumes toward the next centered well. Opening the cover cancels motor travel. The Studio interlock still permits turning the tray by hand. Bowl contacts are approximate. No food or automatic feeding schedule is included.

## [Brook paw fountain](http://localhost:3019/?sort=latest&id=brook_paw_fountain)

![Brook at rest](workbench/brook_paw_fountain.webp) ![Pedal depressed](workbench/brook_paw_fountain-travel.webp)

Compare the upright [drinking fountain](http://localhost:3019/?id=drinking_fountain). Brook sits low on a circular skid with a spun bowl and a wide textured pedal. **Tap** gives a 0.3 second pulse. **Hold down** and **Release** control longer delivery. Studio estimates the total in mL using a nominal full flow of 69.56 mL/s. Reset device to replenish the 15 L supply. Python L2 simulates the return spring and transfer between two tanks. Tests verify zero flow after release and conservation of volume during a pulse. The drain is decorative. No fluid surface is rendered.

## [Gable roadside mailbox](http://localhost:3019/?sort=latest&id=gable_roadside_mailbox)

![Gable closed](workbench/gable_roadside_mailbox.webp) ![Gable shelf down and pickup flag raised](workbench/gable_roadside_mailbox-travel.webp)

The [mailbox](http://localhost:3019/?id=pbr_umbra_postino_mailbox) is open at the top and the [mail locker](http://localhost:3019/?id=mail_locker) has six side hinges. Gable has a hollow barrel roof and a front that folds down to form a loading shelf. Lower **Door**, slide mail over the floor ribs and close it. Raise **Flag** independently for pickup. The handle clears the mounting surface by 8.5 mm. The arched surfaces use narrow box contacts. Mail and pickup detection are omitted.

## [Cove entry intercom](http://localhost:3019/?sort=latest&id=cove_entry_intercom)

![Cove with the camera exposed](workbench/cove_entry_intercom.webp) ![Cove with the lens shielded](workbench/cove_entry_intercom-travel.webp)

Compare the [doorbell](http://localhost:3019/?id=doorbell_button). Cove has a canopy, a sliding shield above the speaker grille and three independent keys. **Call** starts a two-second simulated connection. **Mic** mutes or unmutes an active session. **End call** also cancels dialing. Drag **Shutter** or select **Privacy** to cover the lens. The 54 mm stroke is independent of microphone state. There is no recording, audio, video or network connection.

## [Aspen towel warmer](http://localhost:3019/?sort=latest&id=aspen_towel_warmer)

![Aspen parked along the wall](workbench/aspen_towel_warmer.webp) ![Rails extended](workbench/aspen_towel_warmer-travel.webp)

Compare the two fixed bars of the freestanding [towel tree](http://localhost:3019/?id=towel_tree). Aspen carries three unequal arms on a wall strip. Turn any grip through 90 degrees. **Heat** switches between low and high. **Time** cycles through 15, 30, 60 and 90 minutes and restarts the countdown. **Power** starts or cancels it. Studio simulates the timer and indicator. No towel or heat transfer is modeled.

## [Mica jewelry cleaner](http://localhost:3019/?sort=latest&id=mica_jewelry_cleaner)

![Mica closed](workbench/mica_jewelry_cleaner.webp) ![Mica with raised basket](workbench/mica_jewelry_cleaner-travel.webp)

The [jewelry scale](http://localhost:3019/?id=jewelry_scale_165mm) has a flat platform. Mica has a deep steel bath under a window and a wire basket with two lifting ears. **Open / close** rotates the lid 104 degrees. **Lift / lower** moves the basket 51 mm. Lower it before closing. Select 90, 180, 300 or 60 seconds with **Time**, then press **Run / stop**. Opening the lid interrupts the cycle. Studio enforces the sequence. Native joints are independent. No fluid or ultrasound is simulated.

## [Badger boot cleaner](http://localhost:3019/?sort=latest&id=badger_boot_cleaner)

![Badger at rest](workbench/badger_boot_cleaner.webp) ![Dirt tray extended](workbench/badger_boot_cleaner-travel.webp)

Compare the [loop brush](http://localhost:3019/?id=boot_cleaner_loop&reuse=extended) and [twin wheel polisher](http://localhost:3019/?id=buffing_pad_shop_polisher&reuse=extended). Badger sits on the floor with a single brush between stepped treads. The pedal starts a 30 second run at 90 rpm in Studio. Press it again or pull the 210 mm tray to stop. Close the tray to restart. Drag **Brush** to inspect one revolution. The splayed tufts share a rigid roller contact. Bristle deflection and soil removal are omitted.

## [Rowan ironing station](http://localhost:3019/?sort=latest&id=rowan_ironing_station)

![Rowan folded against the wall](workbench/rowan_ironing_station.webp) ![Board and iron rest deployed](workbench/rowan_ironing_station-travel.webp)

The [Glide](http://localhost:3019/?id=pbr_joseph_joseph_glide_compact_110cm_grey_easy_store_ir) stands on crossed legs. Rowan folds against a wall panel. Place the panel at working height. Pull the underside handle or use **Board** to lower the tapered surface. Rotate **Rest** separately for the slatted iron shelf. Both joints travel 90 degrees. The pad is rigid and the iron is a separate prop.

## [Plover turnstile](http://localhost:3019/?sort=latest&id=plover_turnstile)

![Plover at the lock position](workbench/plover_turnstile.webp) ![Arms moving past the comb](workbench/plover_turnstile-travel.webp)

The [parcel barrier](http://localhost:3019/?id=parcel_lane_barrier_750mm) lifts a single boom and the [scan gate](http://localhost:3019/?id=conveyor_scan_gate) is fixed. Plover rotates four sets of three rails between two stationary bars. **Admit** unlocks one quarter-turn. Use **Push through**, select a yellow grip or move **Rotor** forward. Completion locks the gate and increments the three-digit counter. **Cancel** locks it mid-turn. Admit again to finish. Studio enforces the latch. Native travel is one unlatched revolution. No card or occupancy sensor is modeled.

## [Puff pressure trainer](http://localhost:3019/?sort=latest&id=puff_pressure_trainer)

![Puff extended](workbench/puff_pressure_trainer.webp) ![Puff compressed](workbench/puff_pressure_trainer-travel.webp)

Compare the [tire pump](http://localhost:3019/?id=prop_tire_pump&reuse=extended) with a T handle and hose. Puff has a palm plunger, copper riser and captive receiver. Drag **Stroke** down and back, or select **Pump / refill** twice. Studio adds about 11.6 kPa per full compression and caps the reading at 100 kPa. The estimate assumes a 32 mm bore, 107 mm travel, 750 mL receiver, constant temperature and ideal check valves. **Units** switches between kPa and psi. **Vent** clears the pressure at any piston position. The native slide has constant friction and no pressure feedback.

## [Lyra slide viewer](http://localhost:3019/?sort=latest&id=lyra_slide_viewer)

![Lyra over the color bars](workbench/lyra_slide_viewer.webp) ![Lyra over the crosshair](workbench/lyra_slide_viewer-travel.webp)

The [slide projector](http://localhost:3019/?id=standard_slide_projector&reuse=extended) has a forward-facing lens. Lyra carries its lens across a light table with four fixed test patterns. Use **Power** to light the diffuser and **Level** to cycle the brightness in 25% steps. Drag **Carriage** by the blue grip or select **Left** or **Right** to center on the next target. The display shows a dash outside 2 mm of an index. The clear lens is visual only. No magnification or projected image is simulated.

## [Morrow wall calendar](http://localhost:3019/?sort=latest&id=morrow_wall_calendar)

![Morrow on 1 January](workbench/morrow_wall_calendar.webp) ![Morrow on 31 December](workbench/morrow_wall_calendar-travel.webp)

The [desk calendar](http://localhost:3019/?id=desk_calendar) has a fixed grid. Morrow has three open frames with projecting tabs. Select **Month**, **Date** and **Weekday** independently. Studio steps through all 50 printed positions. The native slides are continuous with 53, 21 and 90 mm between adjacent labels respectively. Setting a valid combination is up to the operator. There is no clock.

## [Cinder bell kiln](http://localhost:3019/?sort=latest&id=cinder_bell_kiln)

![Cinder closed](workbench/cinder_bell_kiln.webp) ![Cinder with the shelf accessible](workbench/cinder_bell_kiln-travel.webp)

The [pottery wheel](http://localhost:3019/?id=pottery_wheel) has a single rotating disk. Cinder exposes a stationary shelf by lifting the refractory bell 250 mm. The two rear bushings travel together. Use **Lift / lower** to access the shelf. Lower the bell, select **Program** and press **Run / stop**. The accelerated Studio sequence shows warm, hold and cool phases. Stopping cancels the cycle. Studio locks the lift during a cycle. Native motion is independent. The open cavity uses four contact strips. There is no heat transfer or material change.

## [Ibis gate timer](http://localhost:3019/?sort=latest&id=ibis_gate_timer)

![Ibis at the left limit](workbench/ibis_gate_timer.webp) ![Ibis at the right limit](workbench/ibis_gate_timer-travel.webp)

The [metronome](http://localhost:3019/?id=pendulum_metronome) has an upright pointer. Ibis suspends a brass bob below a cantilever. Move **Swing** off center, then use **Release / stop** to count passes between two sensors. Stop holds the current phase. **Clear** zeros the count. Studio approximates a damped pendulum with a 306 mm equivalent length. In the native gravity test the first three crossings occur near 0.28, 0.84 and 1.41 seconds from the left stop. Native motion has no beam sensor.

## [Milpa tortilla press](http://localhost:3019/?sort=latest&id=milpa_tortilla_press)

![Milpa closed](workbench/milpa_tortilla_press.webp) ![Milpa plate and lever open](workbench/milpa_tortilla_press-travel.webp)

Compare the [sandwich press](http://localhost:3019/?id=sandwich_press). Milpa has two circular dies and opposing pivots. Raise the long lever fully with **Lift / press**. Lift the plate by its short side tab using **Open / close**. Close the plate before pressing. The steel heel meets the stop with 2 mm between the dies. Studio guards the order. The native hinges are independent. No dough deformation or lever force transmission is simulated.

## [Sencha tea steeper](http://localhost:3019/?sort=latest&id=sencha_tea_steeper)

![Sencha at rest](workbench/sencha_tea_steeper.webp) ![Basket lowered](workbench/sencha_tea_steeper-travel.webp) ![Cup extended](workbench/sencha_tea_steeper-serve.webp)

[Vesper](http://localhost:3019/?id=vesper_coffee_press) plunges through a coffee carafe. Sencha carries an open wire infuser on a short motor arm. Slide the cup back under it, set **Minutes** from two to five and select **Start / stop**. The countdown begins after the 64 mm descent. Stopping early raises the basket. **Serve / return** moves the captive tray 92 mm once the infuser is clear. Studio guards the sequence. Native slides are independent. The infuser uses a cylindrical contact approximation. No tea, liquid or heating is simulated.

## [Flicker timecode slate](http://localhost:3019/?sort=latest&id=flicker_timecode_slate)

![Flicker closed](workbench/flicker_timecode_slate.webp) ![Clapstick open](workbench/flicker_timecode_slate-travel.webp)

Compare the flat [lighting console](http://localhost:3019/?id=lighting_console). Flicker stands upright with two opposing rows of diagonal inlays. The moving stick opens 48 degrees. Set **FPS** at zero to select 24, 25 or 30 frames per second. **Run / stop** toggles the clock. Close the stick to freeze the current frame. **Zero** resets the time. This is a local Studio counter. The camera, roll and sync labels are fixed. No audio or external timecode is present.

## [Fresno panel light](http://localhost:3019/?sort=latest&id=fresno_panel_light)

![Fresno with flags forward](workbench/fresno_panel_light.webp) ![Flags spread](workbench/fresno_panel_light-travel.webp)

The [drum lamp](http://localhost:3019/?id=drum_studio_lamp&reuse=extended) has a circular shade. Fresno has a fixed rectangular diffuser with four tapered flags and a finned rear heat sink. Move **Left**, **Right**, **Top** and **Bottom** through 86 degrees independently. Turn **Power** on. **Level** cycles through four intensities and **Tone** switches between warm and cool white. Only the diffuser is emissive. The flags can occlude it but no beam is cast into the scene.

## [Swift arc camera](http://localhost:3019/?sort=latest&id=swift_arc_camera)

![Swift at zero](workbench/swift_arc_camera.webp) ![Swift at 126 degrees](workbench/swift_arc_camera-travel.webp)

The [motorized slider](http://localhost:3019/?id=motorized_slider) travels in a line. Swift has a twin-tube boom with a ribbed counterweight and a downward-facing lens. Drag **Sweep**, select **Store A**, move again and select **Store B**. **Go** alternates between the stored angles at 18 degrees per second. **Stop** holds the current angle. Go resumes toward the same destination. The camera travels along a 447 mm radius. No photo or video capture is simulated.

## [Atlas aperture wheel](http://localhost:3019/?sort=latest&id=atlas_aperture_wheel)

![Atlas at 8 mm](workbench/atlas_aperture_wheel.webp) ![Atlas rotated for inspection](workbench/atlas_aperture_wheel-travel.webp)

The [optical stage](http://localhost:3019/?id=optical_stage) translates a flat mount. Atlas is an upright disk with six through-bores. Turn **Dial** in Studio to center an 8, 14, 20, 26, 32 or 40 mm aperture at the top of the wheel. The native joint permits a continuous revolution. The mesh test checks clear sightlines and the edge of each bore independently. Collision strips omit narrow webs. No diffraction or light transport is simulated.

## [Turner counter scanner](http://localhost:3019/?sort=latest&id=turner_counter_scanner)

![Turner clear](workbench/turner_counter_scanner.webp) ![Card over glass](workbench/turner_counter_scanner-travel.webp)

The [handheld scanner](http://localhost:3019/?id=pbr_barcode_scanner) has a pistol grip. Turner has a flat window and a captive test card marked CR-08 on both sides. **Swing card** rotates the sample 90 degrees. **Read** counts one pass within 4 mm of center. Move the sample at least 82 mm away to rearm the scanner. **Clear** resets the tally. Studio infers alignment from the card angle. It cannot decode arbitrary barcodes.

## [Ducat change trainer](http://localhost:3019/?sort=latest&id=ducat_change_trainer)

![Ducat at zero](workbench/ducat_change_trainer.webp) ![Three slides out](workbench/ducat_change_trainer-travel.webp)

Compare the fixed dividers of the [coin tray](http://localhost:3019/?id=coin_tray). Ducat pairs three stationary examples with individual moving tokens. Pull the **5 cents**, **10 cents** and **25 cents** tabs to the 62 mm stops to add the values. Push any tab back to subtract. The raised tabs have their own contact surfaces. Tokens stay attached to the slides. There is no payout.

## [Larch parcel gauge](http://localhost:3019/?sort=latest&id=larch_parcel_gauge)

![Gauging corner](workbench/larch_parcel_gauge.webp) ![Stops moved](workbench/larch_parcel_gauge-travel.webp)

The [bench micrometer](http://localhost:3019/?id=bench_micrometer) has a single spindle. Larch measures a box against a fixed corner with three sliding stops. Lift **Height** before loading. Adjust **Width** from 400 to 100 mm, **Depth** from 300 to 60 mm and height from 60 to 320 mm. **Hold** stores all three readings and **Volume** toggles liters. The clearance test fits 27 box sizes against the six faces. Studio uses nominal dimensions with manual placement. There is no automatic contact sensing or sample parcel.

## [Selvedge folding board](http://localhost:3019/?sort=latest&id=selvedge_folding_board)

![Board flat](workbench/selvedge_folding_board.webp) ![Right wing folded](workbench/selvedge_folding_board-travel.webp) ![Hem folded](workbench/selvedge_folding_board-hem.webp)

The [sweater board](http://localhost:3019/?id=sweater_folding_board) is a rigid sheet. Selvedge has a solid central panel, two long openwork wings and a short lower leaf. Fold and return **Left wing**, **Right wing** and **Hem** in numerical order. Each hinge travels 176 degrees. Studio allows one leaf off the table at a time. The native joints move independently. No fabric is simulated.

## [Vireo service call](http://localhost:3019/?sort=latest&id=vireo_service_call)

![Vireo ready](workbench/vireo_service_call.webp) ![Help requested](workbench/vireo_service_call-travel.webp)

Compare the [wall button](http://localhost:3019/?id=call_button_85mm) and [stack light](http://localhost:3019/?id=signal_beacon). Vireo has a spring plunger in a turned brass cup and a two-sided HELP flag inside a vertical channel. **Call** lifts the flag 44 mm and lights the pilot. Press the top rail to **Acknowledge**. Only the bottom stop clears a call. The two native slides are independent. Signaling is local and silent.

## [Vellum tracing board](http://localhost:3019/?sort=latest&id=vellum_tracing_board)

![Vellum at zero](workbench/vellum_tracing_board.webp) ![Clips up and rule at the rear](workbench/vellum_tracing_board-travel.webp)

Compare the standalone [drafting rule](http://localhost:3019/?id=drafting_rule_250mm) and [desk](http://localhost:3019/?id=drafting_desk). The [animation tablet](http://localhost:3019/?id=animation_tablet_242mm&reuse=extended) shares the low silhouette and has a side keypad. Vellum combines a luminous A3 tracing surface, two rear clips and a straightedge riding twin rails. **Power** enables the panel. **Brightness** cycles in 25% steps. Raise each clip with its tab. Drag **Rule** through 280 mm or tap either orange grip to step by 10 mm. The scale reads the front edge. Paper, drawing and optical transmission are outside this model.

## [Secant angle rule](http://localhost:3019/?sort=latest&id=secant_angle_rule)

![Blade closed](workbench/secant_angle_rule.webp) ![Rule at 180 degrees](workbench/secant_angle_rule-travel.webp) ![Rear view at 60 degrees](workbench/secant_angle_rule-sixty.webp)

The [Pinion plate](http://localhost:3019/?id=pinion_angle_plate) tilts vertically. Secant opens in the plane of the bench. Its stock and ruled blade share the pivot as the origin for their inside edges. Rotate **Angle** through 180 degrees. **Hold** freezes the reading while the blade moves. **Miter** shows half the supplement for an equal pair of cuts. Studio shows the live reading. The static export has dashes. There is no cutting operation.

## [Sienna pigment fan](http://localhost:3019/?sort=latest&id=sienna_pigment_fan)

![Sienna stacked](workbench/sienna_pigment_fan.webp) ![All 24 colors exposed](workbench/sienna_pigment_fan-travel.webp)

Compare the rigid [sample book](http://localhost:3019/?id=sample_book_150mm) and [leaf gauge](http://localhost:3019/?id=alignment_leaf_gauge_27mm). Five swatch cards rotate independently above a fixed umber card. Select any offset tab or tap the brass pivot for **Fan all**. Tap it again to stack the cards. The full spread covers 240 degrees. Checks verify that higher cards and tabs leave every lower chip and code clear from above. The coating colors are illustrative and vary with scene lighting.

## [Mavis Braille cell](http://localhost:3019/?sort=latest&id=mavis_braille_cell)

![Mavis blank](workbench/mavis_braille_cell.webp) ![All pins raised](workbench/mavis_braille_cell-travel.webp)

The [alarm keypad](http://localhost:3019/?id=alarm_keypad_108mm) has a rigid grid of keys. Mavis uses six independently raised pins with 9 mm travel. Toggle **Dot 1** through **Dot 6**, select **Next letter** to cycle from a through z, or **Clear** the pins. Studio maps the enlarged cell to single lowercase letters using [Hadley’s Braille alphabet](https://hadleyhelps.org/sites/default/files/2023-08/BasicBraille_BrailleAlphabet_handout.pdf). Tests compare all 64 patterns to Unicode Braille cells. Other patterns display their active dot numbers. There is no speech, contraction handling or real-size tactile output.

## [Rally knockdown game](http://localhost:3019/?sort=latest&id=rally_knockdown_game)

![Rally standing](workbench/rally_knockdown_game.webp) ![Targets down](workbench/rally_knockdown_game-travel.webp)

Compare the loose [table tennis paddle](http://localhost:3019/?id=table_tennis_paddle) and single [paddle switch](http://localhost:3019/?id=paddle_switch). Rally has five graduated targets on a common horizontal shaft. Push a numbered face down to its rubber stop to score. Raise it again to subtract. **Reset device** returns the row upright. Studio checks the stop positions for a maximum of 15 points. No projectile or automatic impact detection is included.

## [Sirocco wall register](http://localhost:3019/?sort=latest&id=sirocco_wall_register)

![Sirocco closed](workbench/sirocco_wall_register.webp) ![Blades open](workbench/sirocco_wall_register-travel.webp)

Compare the [louver bay](http://localhost:3019/?id=louver_bay) and [awning window](http://localhost:3019/?id=awning_window). Sirocco has four separate blades with end bearings and copper tabs. **Open** and **Close** drive them through 86 degrees in four seconds. **Stop** or adjust one blade to pause. The display gives the mean angle. The native hinges operate independently. There is no airflow, seal or duct model.

## [Tundra boot dryer](http://localhost:3019/?sort=latest&id=tundra_boot_dryer)

![Tundra retracted](workbench/tundra_boot_dryer.webp) ![Shelves extended](workbench/tundra_boot_dryer-travel.webp)

The [Aspen towel warmer](http://localhost:3019/?id=aspen_towel_warmer) has horizontal swing arms. Tundra has two vertically telescoping outlets with ribbed toe shelves above a floor intake. Raise each over 116 mm using **Left** and **Right**. The timer keys start or cancel independent 30 minute cycles. Adjusting a tube cancels only its own timer. Studio models the countdown without heat, airflow or moisture transfer. The stand comes empty.

## [Alder hook rail](http://localhost:3019/?sort=latest&id=alder_hook_rail)

![Alder stowed](workbench/alder_hook_rail.webp) ![Hooks deployed](workbench/alder_hook_rail-travel.webp)

Compare the [display hook](http://localhost:3019/?id=display_hook) and the [standing coat tree](http://localhost:3019/?id=pbr_coat_rack). Alder has three brass hooks on individual pivots. Lower **Left**, **Middle** or **Right** through 83 degrees. The curved tip turns up over the wooden grip. Reverse to stow. Five contact blocks approximate each quarter circle. No load rating or garments are provided.

## [Otter pet passage](http://localhost:3019/?sort=latest&id=otter_pet_passage)

![Passage closed](workbench/otter_pet_passage.webp) ![Side pockets open](workbench/otter_pet_passage-travel.webp)

The [pet flap](http://localhost:3019/?id=pet_flap) swings. Otter has two sliding leaves with 188 mm travel each. Select **Treadle** to open and select it again to unload the plate. In **Auto**, the panels close after three seconds clear and reopen on a new request. **Hold open** keeps both panels retracted. Moving one panel manually pauses the drive. The treadle is a manual input. Native slides are independent. No animal detection or obstruction sensing is implemented.

## [Rainier umbrella stand](http://localhost:3019/?sort=latest&id=rainier_umbrella_stand)

![Rainier stored](workbench/rainier_umbrella_stand.webp) ![Height raised and tray forward](workbench/rainier_umbrella_stand-travel.webp)

Compare the [tube stand](http://localhost:3019/?id=archive_tube_stand_168mm) and [drip tray](http://localhost:3019/?id=drip_tray_310mm). **Lift** extends Rainier’s central post by 218 mm. Each 180 mm opening clears the rectangular collision box of the [closed umbrella](http://localhost:3019/?id=pbr_umbrella) on a centered vertical insertion path. Remove contents before pulling **Tray** forward by 86 mm. Contact blocks approximate the circular walls. The model is empty and has no water simulation.

## [Tangelo citrus juicer](http://localhost:3019/?sort=latest&id=tangelo_citrus_juicer)

![Tangelo ready](workbench/tangelo_citrus_juicer.webp) ![Spout parked](workbench/tangelo_citrus_juicer-travel.webp)

Compare the [juice fountain](http://localhost:3019/?id=juice_fountain). Tangelo uses a tapered reamer with ten twisting ribs and two radial sweepers above a ring strainer. **Run / stop** toggles the illustrated 45 rpm drive. **Reverse** changes direction when stopped. **Tip spout** pivots the channel up by 46 degrees. The cone has stepped contacts. There is no fruit, extraction or flow model.

## [Russet roller toaster](http://localhost:3019/?sort=latest&id=russet_roller_toaster)

![Crumb pan in](workbench/russet_roller_toaster.webp) ![Crumb pan out](workbench/russet_roller_toaster-travel.webp)

The [slot toaster](http://localhost:3019/?id=slot_toaster) loads from above. Russet has a horizontal tunnel, eleven drive rollers, a guarded heating strip and a sliding crumb pan. **Run / stop** turns the rollers in Studio. **Speed** selects 6, 12 or 18 rpm. **Heat** toggles the glow during motion. Opening the pan interrupts both. Native rollers turn independently. The [bagel](http://localhost:3019/?id=pbr_bagel) fits the tunnel by bounding box. Transport by friction, heat transfer and browning are unverified.

## [Chirp pickup pager](http://localhost:3019/?sort=latest&id=chirp_pickup_pager)

![Pager docked](workbench/chirp_pickup_pager.webp) ![Pager checked out](workbench/chirp_pickup_pager-travel.webp)

The [patient pager](http://localhost:3019/?id=patient_pager) is handheld. Chirp has a numbered puck on a 118 mm track. **Check out / return** moves it between the brass contacts and pickup stop. **Call** flashes the perimeter lens once per second at checkout. Press **End** or return the puck to clear the call. The puck stays captive. No radio, battery charge, sound or vibration is modeled.

## [Dulce syrup station](http://localhost:3019/?sort=latest&id=dulce_syrup_station)

![Cup under cocoa](workbench/dulce_syrup_station.webp) ![Cup under vanilla](workbench/dulce_syrup_station-travel.webp)

Compare the single [condiment pump](http://localhost:3019/?id=condiment_pump). Dulce has independent spring heads and a sliding graduate. **Slide cup** selects a nozzle. At the matching stop **Cocoa** adds 15 ml and **Vanilla** adds 10 ml to a Studio counter. The counter rejects overfills beyond 100 ml. **Reset device** clears it. The printed divisions follow the tapered inner volume. Jars stay fixed and the cup stays empty. The native springs return independently.

## [Clover steam trainer](http://localhost:3019/?sort=latest&id=clover_steam_trainer)

![Wand raised](workbench/clover_steam_trainer.webp) ![Lance lowered](workbench/clover_steam_trainer-travel.webp)

Compare the [milk frother](http://localhost:3019/?id=milk_frother). Clover has a sliding wand, fixed open bronze pitcher and a separate ribbed valve. **Move wand** lowers the lance. **Turn valve** controls an illustrative warming rate once the lance has completed 60% of its travel. In Studio, raising it closes the valve. The reading stops at 90°C. Use **Reset device** for another trial. There is no physical steam, pressure, liquid or temperature simulation.

## [Largo reel deck](http://localhost:3019/?sort=latest&id=largo_reel_deck)

![Reels cued](workbench/largo_reel_deck.webp) ![Reels turning](workbench/largo_reel_deck-travel.webp)

Compare the [handheld cassette player](http://localhost:3019/?id=prop_cassette_player). Largo exposes two three-spoke reels above a tape path and head cover. Press **Play** to advance a silent 60-second cue, **Stop** to hold, or **Rewind** and **Fast forward** to wind at six times speed. Drag either reel to jog within the current turn. Native joints are independent. Studio synchronizes the reels at a fixed winding radius. The guides and tape path stay fixed. There is no tape deformation or audio playback.

The silhouette audit paired the casing with a [digital clock](http://localhost:3019/?id=ikea_80100406) and a [speaker cabinet](http://localhost:3019/?id=open_cones_studio_combo). They share rectangular proportions. Only Largo has a pair of moving flanges, a tape path and a transport key bank.

## [Linnet conference microphone](http://localhost:3019/?sort=latest&id=linnet_conference_mic)

![Microphone forward](workbench/linnet_conference_mic.webp) ![Microphone across](workbench/linnet_conference_mic-travel.webp)

The [desk microphone](http://localhost:3019/?id=pbr_desk_microphone) has a large upright body in a yoke. Linnet has a narrow capsule on a corrugated quarter bend. **Talk / mute** starts or ends a 30-second turn. **Aim across** swings the neck toward the next speaker and mutes the channel. The jacket stays rigid. The cue light and timer are local to Studio, with no audio capture.

## [Estuary monitor router](http://localhost:3019/?sort=latest&id=estuary_monitor_router)

![Router at A](workbench/estuary_monitor_router.webp) ![Router at D](workbench/estuary_monitor_router-travel.webp)

Compare the [monitor controller](http://localhost:3019/?id=monitor_controller) and [channel selector](http://localhost:3019/?id=channel_selector_dial_147mm). **Route** turns the bronze ring to A through D. Move between positions to disconnect. **Trim** turns the fluted inner dial, setting a shared relative level. **Mute** presses the center key without changing either selection. The contact model approximates both rings with radial groups of pads. The four rear pairs are fixed. No signal processing is modeled.

## [Bracken reflection shield](http://localhost:3019/?sort=latest&id=bracken_reflection_shield)

![Shield open](workbench/bracken_reflection_shield.webp) ![Shield folded](workbench/bracken_reflection_shield-travel.webp)

The [wood diffuser](http://localhost:3019/?id=wood_diffuser_screen) has a fixed relief. Bracken has two independent hinged wings and a bank of 22 tapered foam wedges. Swing **Left** or **Right** forward by up to 90 degrees. The native test checks clearance to a forward-facing Linnet placed 132 mm toward the operator from the screen origin on the same tabletop. The rails stay fixed. Each foam wedge uses a box contact. Acoustic response and compression are omitted.

## [Lagoon record cleaner](http://localhost:3019/?sort=latest&id=lagoon_record_cleaner)

![Brush retracted](workbench/lagoon_record_cleaner.webp) ![Brush engaged](workbench/lagoon_record_cleaner-travel.webp)

Compare the [turntable](http://localhost:3019/?id=turntable_player). Lagoon carries a vertical 300 mm disc through a pair of pads. **Set brush** advances the carriage 13.8 mm. **Run** turns the disc four times at 15 rpm. **Stop** pauses the pass. Moving the pad or turning the disc by hand cancels progress. The disc stays captive. Each pad stops 0.07 mm from the raised edge. Relief bands represent groups of grooves. No fluid or dirt removal is simulated.

## [Cress irrigation timer](http://localhost:3019/?sort=latest&id=cress_irrigation_timer)

![Cress shut](workbench/cress_irrigation_timer.webp) ![Cress open](workbench/cress_irrigation_timer-travel.webp)

The [garden spigot](http://localhost:3019/?id=garden_spigot) has a cross handle. Cress has a ribbed union, barbed tail, two spring buttons and a quarter-turn valve. **Seconds** selects a 10, 20 or 30 second exercise. **Run / close** opens or closes the valve. Drag the valve to change the opening. The Studio timer closes it automatically.

Load `ra.load("cress_irrigation_timer", fidelity="L2")` to transfer water between virtual tanks by applying torque to the valve. The native test verifies flow, shutoff and conservation. The two time controls act in Studio. Connections stay fixed and the internal ridges approximate threads. Hoses and visible water are omitted.

## [Sorrel nursery light](http://localhost:3019/?sort=latest&id=sorrel_nursery_light)

![Sorrel seated](workbench/sorrel_nursery_light.webp) ![Sorrel extended](workbench/sorrel_nursery_light-travel.webp)

Compare the full-size [grow light bench](http://localhost:3019/?id=grow_light_bench). Sorrel has six open ceramic pots under a domed diffuser. **Adjust height** lifts the hood 93 mm. **Move tray** slides the cups out by 94 mm. With the tray home, select 10, 30 or 60 seconds with **Time** and toggle **Light**. Moving the tray shuts off the diffuser. Pots travel with the carrier and use segmented wall contacts. Studio omits cast light, water and plant growth.

## [Dapple soil blocker](http://localhost:3019/?sort=latest&id=dapple_soil_blocker)

![Dapple ready](workbench/dapple_soil_blocker.webp) ![Dapple stripping position](workbench/dapple_soil_blocker-travel.webp)

Compare the single [bench press](http://localhost:3019/?id=bench_screw_press). Lower **Press** by the wooden bar to form four 38 mm tall blocks with seed dimples. Raise **Mold** by its front grip while the punches stay down, then return the punch bar. Each slide moves independently. The native clearance test covers both swept volumes. The bed stays fixed. Soil compression and sticking are omitted.

## [Nimbus rain gauge](http://localhost:3019/?sort=latest&id=nimbus_rain_gauge)

![West cup lowered](workbench/nimbus_rain_gauge.webp) ![East cup lowered](workbench/nimbus_rain_gauge-travel.webp)

Compare the [weather mast](http://localhost:3019/?id=weather_mast). Nimbus exposes two wedge-shaped chambers below an open funnel. **Tip** rocks the bucket through 64 degrees. Moving to the opposite stop increments the Studio counter once. **Zero** clears it in place. Bucket contacts cover the floors and divider. Funnel contacts cover the rim. Manual operation only, without simulated precipitation or calibrated depth.

## [Loam soil sieve](http://localhost:3019/?sort=latest&id=loam_soil_sieve)

![Loam seated](workbench/loam_soil_sieve.webp) ![Loam pan out](workbench/loam_soil_sieve-travel.webp)

Compare the [soil tub](http://localhost:3019/?id=soil_mixing_tub) and [hand sifter](http://localhost:3019/?id=pbr_idealisk_sifter). Slide **Screen** back and forth by the rubber grip. Pull **Pan** forward to inspect it. The 52 crossed rods have individual box contacts with 8.2 mm openings. The screen stays over the seated pan through its entire 76 mm stroke. Both carriages are captive. No soil or particle sorting is simulated.

## [Ginkgo time recorder](http://localhost:3019/?sort=latest&id=ginkgo_time_recorder)

![Card up](workbench/ginkgo_time_recorder.webp) ![Card inserted](workbench/ginkgo_time_recorder-travel.webp)

Compare the [stamp press](http://localhost:3019/?id=time_stamp_press_164mm) and [Rook badge laminator](http://localhost:3019/?id=rook_badge_laminator). Ginkgo draws a staff card down through a brass throat beside a wall clock. **Slide card** seats it. **Clock in** starts a shift at 09:00. Each second advances the hands by one simulated minute. Removing the card leaves the shift running. Insert it again to **Clock out**. Drag either hand during a shift to set the elapsed time. The shift ends at 12 hours. Reset to begin again.

The card stays captive. Both clock hands have independent native pivots. Studio coordinates them and shows the elapsed minutes. The travel image illustrates joint movement. There is no printing or persistent employee record.

## [Whittle electric sharpener](http://localhost:3019/?sort=latest&id=whittle_pencil_sharpener)

![Whittle ready](workbench/whittle_pencil_sharpener.webp) ![Whittle feed and drawer travel](workbench/whittle_pencil_sharpener-travel.webp)

Compare the loose [graphite pencil](http://localhost:3019/?id=graphite_pencil). Whittle holds a pencil above a hollow steel chuck and open chip box. **Feed pencil** lowers the pencil 34 mm. Watch the yellow index rotate for three seconds. **Move drawer** interrupts the motor. Close the drawer and cycle the pencil to restart. The three native links move independently. Studio omits material removal and shavings.

## [Marten rotary index](http://localhost:3019/?sort=latest&id=marten_rotary_index)

![Marten first tab](workbench/marten_rotary_index.webp) ![Marten rotated](workbench/marten_rotary_index-travel.webp)

Compare the [index card box](http://localhost:3019/?id=index_card_box) and [stock carousel](http://localhost:3019/?id=stock_carousel). Turn either side wheel to place one of eight numbered dividers upright. **Next card** and **Previous card** step through the drum in 45° increments. The slider also allows intermediate angles. The native model uses narrow contact strips on rigid sheets. Tabs and ruled lines are visual details. Cards stay in the drum.

## [Quill thermal spine binder](http://localhost:3019/?sort=latest&id=quill_spine_binder)

![Quill raised manuscript](workbench/quill_spine_binder.webp) ![Quill clamped](workbench/quill_spine_binder-travel.webp)

The [book press](http://localhost:3019/?id=book_press) has a vertical screw over a flat bed. Quill guides a booklet vertically between two towers. Use **Seat or lift**, close the sliding **Clamp** and press **Bind**. The heater light stays on for six seconds before a four-second cooldown. **Stop** or release the clamp to interrupt. Open the clamp to lift the booklet. Native movement is independent. No temperature or adhesive simulation.

## [Rosin transcription pedals](http://localhost:3019/?sort=latest&id=rosin_transcription_pedals)

![Rosin released](workbench/rosin_transcription_pedals.webp) ![Rosin pressed](workbench/rosin_transcription_pedals-travel.webp)

Compare the single [footswitch](http://localhost:3019/?id=footswitch) and [sustain pedal](http://localhost:3019/?id=sustain_pedal). Rosin has a long central tread between shorter wings, each on its own sprung hinge. Press the center to start or pause a silent 90-second timeline. Step back or forward five seconds with the left or right wing. The top display tracks minutes and seconds. Play at the end restarts the exercise. No audio file is loaded.

## [Basil rotary phone](http://localhost:3019/?sort=latest&id=basil_rotary_phone)

![Basil on hook](workbench/basil_rotary_phone.webp) ![Basil lifted](workbench/basil_rotary_phone-travel.webp)

Compare the keypad [desk phone](http://localhost:3019/?id=desk_phone). Basil has a horizontal handset in a four-horn cradle. **Lift or hang up** raises it by 119 mm. Select one of ten holes in the brass dial to wind to the stop. Studio registers the digit after the wheel returns. Alternatively, drag the wheel one tenth per pulse and use **Release wheel**. Ten pulses enter zero. Hang up to clear the sequence. The native spring dial has discrete contacts on the webs and rings. Handset travel is vertical. Cord, audio and phone service are omitted.

## [Ember clamp meter](http://localhost:3019/?sort=latest&id=ember_clamp_meter)

![Ember closed](workbench/ember_clamp_meter.webp) ![Ember open](workbench/ember_clamp_meter-travel.webp)

Compare the [handheld multimeter](http://localhost:3019/?id=handheld_multimeter). Ember has a split orange core with one sprung jaw. Select current or frequency with **Range**, then use **Open or close** to work the jaw. **Hold** freezes a closed reading through the next opening. Choose a new range to clear it. Contacts approximate the rounded core with segments. Values are fixed practice samples, with no wire, electrical circuit or calibration.

## [Barlow thickness gauge](http://localhost:3019/?sort=latest&id=barlow_thickness_gauge)

![Barlow zero](workbench/barlow_thickness_gauge.webp) ![Barlow fully raised](workbench/barlow_thickness_gauge-travel.webp)

Compare the sliding [depth gauge](http://localhost:3019/?id=depth_gauge) and [caliper](http://localhost:3019/?id=caliper). Barlow holds a spring probe over a circular anvil. **Lift** opens a 20 mm gap. **Release** returns the probe to zero. The Studio sliders synchronize the pointer and spindle. Each small division measures a quarter millimeter of travel. The native spring and needle are independent. Studio shows a slowed return without workpiece detection.

## [Cobalt logic trainer](http://localhost:3019/?sort=latest&id=cobalt_logic_trainer)

![Cobalt unlocked](workbench/cobalt_logic_trainer.webp) ![Cobalt module seated](workbench/cobalt_logic_trainer-travel.webp)

Compare the enclosed [logic probe station](http://localhost:3019/?id=logic_probe_station) and the [circuit board](http://localhost:3019/?id=circuit_board). Use **Seat or lift** to lower the enlarged module into eight sockets. **Lock or release** lowers the orange lever. The lamp lights only when both sliders are fully forward with the module locked. The lever must return upright before withdrawal. The native links are independent. Wiring is illustrative and Studio evaluates a Boolean expression.

## [Elver bench extractor](http://localhost:3019/?sort=latest&id=elver_bench_extractor)

![Elver ready](workbench/elver_bench_extractor.webp) ![Elver filter raised](workbench/elver_bench_extractor-travel.webp)

The [cooling fan](http://localhost:3019/?id=cooling_fan) has a four-blade axial rotor. Elver uses an 18-vane horizontal drum behind a crossed intake guard. **Run or stop** toggles the drum. **Speed** selects an illustrative 30, 60 or 90 rpm. The gold vane makes the rotation visible. **Lift filter** slides the pleated cassette up by 96 mm and stops motion. Seat it before starting again. The native contact strips approximate the vanes. No airflow or particle capture is simulated.

## [Keel board carrier](http://localhost:3019/?sort=latest&id=keel_board_carrier)

![Keel component face](workbench/keel_board_carrier.webp) ![Keel solder face](workbench/keel_board_carrier-travel.webp)

The [PCB holder](http://localhost:3019/?id=pcb_holder) adjusts the jaw spacing. Keel holds a populated board between two uprights. **Flip** exchanges the component and solder faces. Set an intermediate angle with the turn slider. **Brake** seats a friction pad against the side disc and locks the wheel in Studio. The native slide and wheel are independent. The board stays captive. Components, traces and solder beads have no electrical behavior.

## [Marlin parking meter](http://localhost:3019/?sort=latest&id=marlin_parking_meter)

![Marlin expired](workbench/marlin_parking_meter.webp) ![Marlin full travel](workbench/marlin_parking_meter-travel.webp)

Compare the standing [ticket machine](http://localhost:3019/?id=ticket_machine) and the [Ginkgo time recorder](http://localhost:3019/?id=ginkgo_time_recorder). **Insert token** and **Wind** add 15 minutes of credit, up to 60. The hand sweeps across a numbered half circle. The handle and token return for the next cycle. Studio advances one minute per second. Reset clears credit. The native file has an independent token slide, sprung handle and hand. No money, network or payment system.

## [Koa wheel stand](http://localhost:3019/?sort=latest&id=koa_wheel_stand)

![Koa parked](workbench/koa_wheel_stand.webp) ![Koa probes set](workbench/koa_wheel_stand-travel.webp)

Compare the [bike stand](http://localhost:3019/?id=bike_stand). Koa holds a 28-spoke wheel with 5.8 mm of deliberate lateral runout at the probe centers. Adjust **Near probe** and **Far probe** separately. **Spin or stop** toggles a slow rotation. Track the orange valve and read the nominal gaps from the front and back, or drag the wheel to inspect one spot. The native rim uses discrete contacts. The spokes, valve and wheel remain captive, with no tension or deformation.

## [Cicada crossing button](http://localhost:3019/?sort=latest&id=cicada_crossing_button)

![Cicada idle](workbench/cicada_crossing_button.webp) ![Cicada pressed](workbench/cicada_crossing_button-travel.webp)

Compare the [call button](http://localhost:3019/?id=call_button_85mm). Press the raised arrow on the 5 mm spring plate. Studio counts down three seconds before the lamp and ridged cone run for seven seconds. Repeated requests leave the interval unchanged. Reset to cancel. The independent native cone has a simplified contact core. The mount and hood are fixed. No traffic interface, vibration or sound.

## [Pennant gate sign](http://localhost:3019/?sort=latest&id=pennant_gate_sign)

![Gate one waiting](workbench/pennant_gate_sign.webp) ![Gate two open](workbench/pennant_gate_sign-travel.webp)

Compare the pole-mounted [departure board](http://localhost:3019/?id=departure_board). Pennant displays a gate number and boarding message on separate four-sided drums. **Next gate** and **Next status** step by a quarter turn. Drag either slider to stop between faces. Studio marks incomplete turns with ALIGN. Native knobs and corresponding drums share a shaft. The shafts, labels and knurling have no separate contacts. No network connection.

## [Fjord parking hoop](http://localhost:3019/?sort=latest&id=fjord_parking_hoop)

![Fjord upright](workbench/fjord_parking_hoop.webp) ![Fjord lowered](workbench/fjord_parking_hoop-travel.webp)

Compare the [low parking rail](http://localhost:3019/?id=low_parking_rail) and [yard crossing arm](http://localhost:3019/?id=yard_crossing_arm_750mm). Fjord folds an arched hoop down over a parking space. **Move** starts a three-second stroke with an amber indicator. **Stop** holds the current angle. Press **Move** again to reverse direction. The native hinge and buttons move independently. Contacts follow the curved rail in segments. No vehicle or obstacle sensing.

## [Violet fabric shaver](http://localhost:3019/?sort=latest&id=violet_fabric_shaver)

![Violet seated](workbench/violet_fabric_shaver.webp) ![Violet cup out](workbench/violet_fabric_shaver-travel.webp)

Compare the [lint brush](http://localhost:3019/?id=lint_brush) and [BÄSTIS roller](http://localhost:3019/?id=pbr_bastis_lint_roller). Press **Power** and look through the 138 apertures in the foil to follow the marked cutter. **Lint cup** opens the drawer in the handle and cuts power. Close the cup before restarting. The native guard has a solid contact disk. The shaver rests on its back and stays in place. No fabric cutting or fiber simulation.

## [Calder front loader](http://localhost:3019/?sort=latest&id=calder_front_loader)

![Calder closed](workbench/calder_front_loader.webp) ![Calder open](workbench/calder_front_loader-travel.webp)

Compare the flat panel [dishwasher](http://localhost:3019/?id=dishwasher). Calder has an open annular gasket, side hinge, divided detergent drawer and a steel drum with four lifters. Cycle **Program** through wash, rinse, spin or a combined run. With both panels closed, **Run or pause** starts and pauses the cycle. Pause to open either panel. The sliders also permit hand turning the basket. Native links move independently. The door insert is opaque. Drum contacts approximate the cylinder in strips. Hose fittings stay fixed. Water, cloth and actual washing are omitted.

## [Balsa trouser hanger](http://localhost:3019/?sort=latest&id=balsa_trouser_hanger)

![Balsa relaxed](workbench/balsa_trouser_hanger.webp) ![Balsa squeezed](workbench/balsa_trouser_hanger-travel.webp)

Compare the [bar hanger](http://localhost:3019/?id=clothes_hanger) and [wooden hanger](http://localhost:3019/?id=pbr_bumerang_wood_hanger). Each green thumb pad opens a separate sprung jaw. Studio holds the clip until the next press. **Swivel** turns the bent hook a quarter turn. The native hook has segmented contacts. The rail stays fixed. No draped garment or cloth grip.

## [Haze dehumidifier](http://localhost:3019/?sort=latest&id=haze_dehumidifier)

![Haze ready](workbench/haze_dehumidifier.webp) ![Haze drawer and flap travel](workbench/haze_dehumidifier-travel.webp)

Compare the [air purifier](http://localhost:3019/?id=air_purifier). Haze has a tilting outlet above the fins and a low open reservoir. **Target** selects 65, 55 or 45 percent. **Dry** starts or stops a practice cycle. Studio removes one percentage point per second from a starting value of 72. The reservoir holds ten points. **Pull tank** stops the cycle. Fully extend the drawer to empty it. Close and restart as needed. The static level marks, inlet slots and outlet fins do not simulate liquids or airflow.

## [Lupin shoe tree](http://localhost:3019/?sort=latest&id=lupin_shoe_tree)

![Lupin relaxed](workbench/lupin_shoe_tree.webp) ![Lupin extended](workbench/lupin_shoe_tree-travel.webp)

Compare the [shoe last](http://localhost:3019/?id=shoe_last). Lupin has a split carved forefoot and a separate heel block with paired telescoping rods. Pull the brass toe studs separately for 8 mm of travel per side. The heel adds up to 35 mm of length. Studio holds the extensions and displays length and width. The spine stays fixed. Each native slide has its own return spring. Box contacts approximate the contours. The model omits footwear and material deformation.

## [Calyx food dehydrator](http://localhost:3019/?sort=latest&id=calyx_food_dehydrator)

![Calyx closed](workbench/calyx_food_dehydrator.webp) ![Calyx extended](workbench/calyx_food_dehydrator-travel.webp)

Compare the [rice cooker](http://localhost:3019/?id=rice_cooker) and [Sora swivel cellar](http://localhost:3019/?id=sora_swivel_salt_cellar). Each wire screen turns 120 degrees around the rear post. With both open the two loading areas clear each other and the canopy. **Time** selects two, four, six or eight hours when stopped. **Dry or pause** advances ten minutes per second in Studio. Opening either tray pauses the timer. Native contacts approximate each mesh floor with a disk and omit the rims. The canopy and grilles stay fixed. No heat or moisture simulation.

## [Sorbet gelato freezer](http://localhost:3019/?sort=latest&id=sorbet_gelato_freezer)

![Sorbet closed](workbench/sorbet_gelato_freezer.webp) ![Sorbet open](workbench/sorbet_gelato_freezer-travel.webp)

Compare the overhead [stand mixer](http://localhost:3019/?id=stand_mixer). Sorbet has a ribbed well, a side condenser and two offset scrapers on a bottom drive. **Lift lid** exposes the bowl. **Index** steps the dasher a quarter turn with the lid up. Select **Recipe**, close the lid and use **Churn or pause**. Soft and Firm begin with three seconds of cooling. Chill leaves the blades still. Lifting the lid pauses the cycle in Studio. The native lid and dasher are independent. Bowl contacts use short wall segments. The vents are fixed. The cycle omits food and heat transfer.

## [Hopfen crown capper](http://localhost:3019/?sort=latest&id=hopfen_crown_capper)

![Hopfen ready](workbench/hopfen_crown_capper.webp) ![Hopfen at the travel limits](workbench/hopfen_crown_capper-travel.webp)

Compare the [arbor press](http://localhost:3019/?id=arbor_press). Hopfen has a captive practice bottle on a sliding carrier. Seat the sled and use **Press lever** to move the bell 30 mm. **Release** lifts it again. The cap registers as seated only after a full stroke. Withdraw the sled completely to reset. The travel image shows all three independent native limits. Studio couples lever and bell and keeps the sled seated during pressing. The column is fixed. There are no internal gears, liquid or cap deformation.

## [Sloe fruit refractometer](http://localhost:3019/?sort=latest&id=sloe_fruit_refractometer)

![Sloe covered](workbench/sloe_fruit_refractometer.webp) ![Sloe open](workbench/sloe_fruit_refractometer-travel.webp)

Compare the [light meter](http://localhost:3019/?id=light_meter) and [moisture meter](http://localhost:3019/?id=moisture_meter). Sloe has a tapered grip and a recessed prism under a hinged shade. Open **Shade**, tap **Sample** for water, close and press **Zero**. Reopen to choose pear, grape or jam. Close and press **Read** to see the example in degrees Brix. The native shade and two sprung buttons move on a fixed case. Studio uses preset readings and omits fluids and optical simulation.

## [Zinnia reflow plate](http://localhost:3019/?sort=latest&id=zinnia_reflow_plate)

![Zinnia open](workbench/zinnia_reflow_plate.webp) ![Zinnia fences in](workbench/zinnia_reflow_plate-travel.webp)

Compare the [PCB holder](http://localhost:3019/?id=pcb_holder) and [solder station](http://localhost:3019/?id=solder_station). Move the two fences on the guide rods above the ceramic plate. Choose **Profile** and **Run or stop** to see the preheat, soak, peak and cooling stages. In Studio the fences stay locked during a run. Stopping resets the display. Native slides, dial and spring key move independently. The posts, fins and ceramic plate are fixed. No board, solder or physical heat transfer. The display uses illustrative values.

## [Lode desoldering pump](http://localhost:3019/?sort=latest&id=lode_desoldering_pump)

![Lode ready](workbench/lode_desoldering_pump.webp) ![Lode compressed](workbench/lode_desoldering_pump-travel.webp)

Compare the [caulking gun](http://localhost:3019/?id=pbr_caulking_gun) and [soldering iron](http://localhost:3019/?id=pbr_soldering_iron). Lode has a hollow nozzle, a turned collet, an axial spring plunger and a separate thumb release. **Cock** fully depresses the plunger. **Trigger** returns it in slow motion and counts the completed stroke. Studio supplies the latch. The native springs return independently. The tool rests in a fixed cradle. No solder or airflow.

## [Joule electronic load](http://localhost:3019/?sort=latest&id=joule_electronic_load)

![Joule ready](workbench/joule_electronic_load.webp) ![Joule current adjustment and rotor](workbench/joule_electronic_load-travel.webp)

Compare the enclosed [two-channel supply](http://localhost:3019/?id=dual_channel_supply). Joule places the controls beside a finned sink and seven curved fan blades. Select **Source** at a terminal, choose **Current** and press **Load**. The calculated power changes with the setting and drives the fan speed. A source change stops the fan. Native links control the fan, dial and button independently. The grille and terminals stay fixed. No external wiring, airflow or heat simulation.

## [Spar lead former](http://localhost:3019/?sort=latest&id=spar_lead_former)

![Spar flat](workbench/spar_lead_former.webp) ![Spar folded](workbench/spar_lead_former-travel.webp)

Compare the [crimping pliers](http://localhost:3019/?id=crimping_pliers_170mm). Spar has a central resistor nest and two folding wings with grooved dies. Close the **Keeper** and raise one or both grips to form the leads. Two right angles leave the tips 26 mm apart. Open the keeper for inspection. Studio blocks further bending until it closes. Native hinges move independently. The sample stays captive and the wires bend as rigid segments. No plastic deformation.

## [Iota component counter](http://localhost:3019/?sort=latest&id=iota_component_counter)

![Iota home](workbench/iota_component_counter.webp) ![Iota advanced](workbench/iota_component_counter-travel.webp)

Compare the pivoting sample on the [Turner scanner](http://localhost:3019/?id=turner_counter_scanner). Iota moves a carrier strip past a fixed overhead reader. **Step** advances one pitch and **Run or pause** scans two pitches per second. Three of the twelve pockets are empty. The display tracks components and total pockets passed, including when the slider reverses. **Home** rewinds. Native contacts approximate the strip as one piece with end stops. Studio uses known positions. No loose parts or optical sensing.

## [Tide aquarium feeder](http://localhost:3019/?sort=latest&id=tide_aquarium_feeder)

![Tide slot up](workbench/tide_aquarium_feeder.webp) ![Tide rotating](workbench/tide_aquarium_feeder-travel.webp)

Compare the [Mallow feeder](http://localhost:3019/?id=mallow_pet_feeder). Tide has a horizontal drum with a cutout between two orange lips. **Fit rim** advances the mounting shoe. **Portions** selects one or two turns. **Feed or pause** rotates the drum and the counter registers each downward pass. Loosening the shoe pauses the drive. Manual rotation is available when stopped. The native contact drum is solid. The saddle is fixed. No tank, food or water.

## [Kelp canister filter](http://localhost:3019/?sort=latest&id=kelp_canister_filter)

![Kelp valves open](workbench/kelp_canister_filter.webp) ![Kelp isolated](workbench/kelp_canister_filter-travel.webp)

Compare the [irrigation cistern](http://localhost:3019/?id=irrigation_cistern) and [Haze](http://localhost:3019/?id=haze_dehumidifier), whose top flap oscillates over an open water drawer. Kelp has two quarter-turn shutoffs and a pleated cartridge on runners. With both handles upright, press **Prime** twice and **Pump**. Turning either valve stops the pump. After 30 simulated litres, isolate both ports and use **Service**. Fully extend the cartridge to refresh it, reseat it, reopen both valves and prime again. Studio handles the sequence. The native links move independently. No hoses, rendered liquid or filtration physics.

## [Shoal float valve](http://localhost:3019/?sort=latest&id=shoal_float_valve)

![Shoal closed](workbench/shoal_float_valve.webp) ![Shoal drawn down](workbench/shoal_float_valve-travel.webp)

Compare the manual [ball valve](http://localhost:3019/?id=ball_valve). Shoal has a hollow outlet, two suction cups and a long arm with a seamed float. **Lower float** opens the valve. **Refill or pause** simulates a rising level and the display shows the remaining volume. **Raise float** closes it. The independent Python L2 model transfers water between supply and basin when the arm drops. The native test checks flow and total volume. The mounting rail stays fixed. No native buoyancy or rendered water.

## [Mako magnetic scraper](http://localhost:3019/?sort=latest&id=mako_magnetic_scraper)

![Mako left](workbench/mako_magnetic_scraper.webp) ![Mako right](workbench/mako_magnetic_scraper-travel.webp)

Compare the [whiteboard eraser](http://localhost:3019/?id=whiteboard_eraser). Mako has a handle outside the glass and a twin-edge scraper inside. **Sweep** moves the pair through a 200 mm stroke. **Couple or release** separates the pads so each slider moves independently. Use **Align** or bring the pads within 4 mm before coupling again. Studio simulates tracking. Native slides move separately on a fixed test pane. No magnetic field, surface cleaning or water.

## [Reef dosing pump](http://localhost:3019/?sort=latest&id=reef_dosing_pump)

![Reef closed](workbench/reef_dosing_pump.webp) ![Reef open](workbench/reef_dosing_pump-travel.webp)

Compare the plunger heads on the [Dulce station](http://localhost:3019/?id=dulce_syrup_station). Reef has a three-roller rotor behind a transparent guard. Set **Volume** to 5, 10 or 15 mL and press **Dose or pause**. Opening the shield pauses delivery. Close it to resume the remainder or use **Index** while open to jog a third turn and clear the count. Studio illustrates 2.5 mL per revolution. The native guard and rotor move independently. Rollers travel with the rotor. The tube remains rigid. No independent roller spin, tube compression or liquid model.

## [Solstice room thermostat](http://localhost:3019/?sort=latest&id=solstice_room_thermostat)

![Solstice at minimum](workbench/solstice_room_thermostat.webp) ![Solstice at maximum](workbench/solstice_room_thermostat-travel.webp)

Compare the [climate meter](http://localhost:3019/?id=climate_meter). A turning ring surrounds the stationary display. Its pointer lines up with thirteen marks. Use **Warmer** and **Cooler** or drag the ring between 16 and 28 °C. **Mode** cycles through automatic, heat, cool and off. In Studio the simulated room starts at 21 °C and changes by half a degree per second until it reaches the target or the selected mode blocks further changes.

## [Boreal sectional radiator](http://localhost:3019/?sort=latest&id=boreal_sectional_radiator)

![Boreal off](workbench/boreal_sectional_radiator.webp) ![Boreal both banks selected](workbench/boreal_sectional_radiator-travel.webp)

Compare the [Aspen towel warmer](http://localhost:3019/?id=aspen_towel_warmer). Boreal has eight pressed sections with top and bottom manifolds. **Bank A** and **Bank B** tilt independent rockers. Select 400 W, 600 W or both. **Wind** adds 15 minutes up to an hour. With both banks off the dial pauses. **Cancel** unwinds it. Studio advances one minute per second. No heat transfer.

## [Cirrus air diffuser](http://localhost:3019/?sort=latest&id=cirrus_air_diffuser)

![Cirrus seated](workbench/cirrus_air_diffuser.webp) ![Cirrus open](workbench/cirrus_air_diffuser-travel.webp)

Compare the [Sirocco wall register](http://localhost:3019/?id=sirocco_wall_register). Pull **Cone** to move the poppet up to 41 mm and turn **Damper** to swing the butterfly inside the sleeve. The opening index combines cone travel and projected disc area. Either control can bring it to zero. The shell and cone have partial contacts. No airflow simulation.

## [Mistral table humidifier](http://localhost:3019/?sort=latest&id=mistral_table_humidifier)

![Mistral dry](workbench/mistral_table_humidifier.webp) ![Mistral open with float raised](workbench/mistral_table_humidifier-travel.webp)

Compare the [Haze dehumidifier](http://localhost:3019/?id=haze_dehumidifier). The closest proportional electronics silhouette was the [TÄRNABY lamp](http://localhost:3019/?id=ikea_00323887). Mistral has a graduated bowl with a float and a flared base. The mist chimney lifts with the lid to expose the bowl and transducer. Raise **Hood**, press **Refill** and close the hood. Press **Mist** for low, high or off. The orange float descends over twenty seconds on low or ten on high. Opening the hood or running dry stops the cycle. The native float and hinge are independent. Partial shell contacts. No liquid or mist rendering.

## [Tamarack wood stove](http://localhost:3019/?sort=latest&id=tamarack_wood_stove)

![Tamarack closed](workbench/tamarack_wood_stove.webp) ![Tamarack open](workbench/tamarack_wood_stove-travel.webp)

Compare the [oven](http://localhost:3019/?id=oven) and [fire grate](http://localhost:3019/?id=fire_grate). Raise the brass **Catch** fully before opening **Fire door**. Studio prevents relatching until the door closes. **Draft** uncovers the intake slots. **Ash pan** draws the tray 219 mm along its runners. The grate, liner and flue are fixed. Cold handling only. No fire, ash or heat model.

## [Argent photo enlarger](http://localhost:3019/?sort=latest&id=argent_photo_enlarger)

![Argent carrier home](workbench/argent_photo_enlarger.webp) ![Argent inspecting the negative](workbench/argent_photo_enlarger-travel.webp)

Compare the [Lyra slide viewer](http://localhost:3019/?id=lyra_slide_viewer). The [Bower inspection scope](http://localhost:3019/?id=bower_inspection_scope) carries an eyepiece above a specimen slide. Argent has a column-mounted lamphouse, a lateral negative carrier and a sliding objective. Use **Carrier** to check the negative and reseat it. **Focus** steps by 6 mm. Set 12 mm for the sharp indication. **Seconds** cycles through 5, 10 and 20. **Expose or stop** controls the timer. Moving the lens or negative interrupts it. Fixed height, film sample and paper field. No image projection or processing.

## [Sepia print rocker](http://localhost:3019/?sort=latest&id=sepia_print_rocker)

![Sepia level](workbench/sepia_print_rocker.webp) ![Sepia tipped](workbench/sepia_print_rocker-travel.webp)

Compare the [oven tray](http://localhost:3019/?id=oven_tray_310mm). A rolled lip surrounds the sloping sides of Sepia’s ribbed bath. Side bearings carry the saddle. Select four, eight or twelve **Strokes**. **Rock or pause** starts or resumes the two-second strokes. **Tip** interrupts the sequence for manual positioning. The tray stays attached and has simplified wall contacts. No paper, chemicals or fluid motion.

## [Lucida contact frame](http://localhost:3019/?sort=latest&id=lucida_contact_frame)

![Lucida clamped](workbench/lucida_contact_frame.webp) ![Lucida open](workbench/lucida_contact_frame-travel.webp)

Compare the [book press](http://localhost:3019/?id=book_press). Two brass clips hold the felt backs against a glass plate. Turn **Left clip** before opening **Left leaf** to inspect one half while the right side stays registered. Both sides work independently. Studio prevents fastening an open leaf. The native joints move independently. Loading side faces up. No paper, compression or exposure simulation.

## [Halide spiral tank](http://localhost:3019/?sort=latest&id=halide_spiral_tank)

![Halide closed](workbench/halide_spiral_tank.webp) ![Halide with the spiral exposed](workbench/halide_spiral_tank-travel.webp)

Compare the [Sorbet freezer](http://localhost:3019/?id=sorbet_gelato_freezer) and [film cartridge](http://localhost:3019/?id=film_cartridge). **Cover** exposes two nine-turn winding guides on a common hub. The fluted lower ring turns the reel. Use **Agitate or stop** to alternate half turns. Only completed strokes with the cover shut count. Opening the cover or manually turning the ring clears the tally. Partial reel and shell contacts. No film or liquid.

## [Dorian densitometer](http://localhost:3019/?sort=latest&id=dorian_densitometer)

![Dorian head raised](workbench/dorian_densitometer.webp) ![Dorian head lowered](workbench/dorian_densitometer-travel.webp)

Compare the [light meter](http://localhost:3019/?id=light_meter). The sample wheel has ten patches at nominal 0.20 density intervals. **Step** advances the wheel when the probe is raised. Lower **Head**, then **Measure**. Use **Set reference** to subtract the selected value from subsequent readings. Studio handles the interlock and readings. No scene light sampling or calibrated optics.

## [Pace cycle inflator](http://localhost:3019/?sort=latest&id=pace_cycle_inflator)

![Pace chuck open](workbench/pace_cycle_inflator.webp) ![Pace lever locked](workbench/pace_cycle_inflator-travel.webp)

Compare the [tire gauge](http://localhost:3019/?id=tire_gauge). Pace has a cam lever above a finned pump housing. Lock **Chuck**, choose a **Target** and press **Inflate or stop**. Opening the lever stops the pump. **Bleed** subtracts up to five simulated psi. Studio retains the reading after disconnection. The tire and air flow are simulated values.

## [Lark cycle bell](http://localhost:3019/?sort=latest&id=lark_cycle_bell)

![Lark saddle open](workbench/lark_cycle_bell.webp) ![Lark saddle raised and hammer at the rim](workbench/lark_cycle_bell-travel.webp)

Compare the [hand bell](http://localhost:3019/?id=hand_bell). **Fit bar** moves the sliding saddle through gaps of 32, 27 and 22 mm. **Strike** swings a spring-loaded hammer into the brass dome. Studio counts contacts at the rim. Partial strokes leave the count unchanged. The bell has no audio or resonance model.

## [Spica spoke gauge](http://localhost:3019/?sort=latest&id=spica_spoke_gauge)

![Spica at rest](workbench/spica_spoke_gauge.webp) ![Spica with the probe clear](workbench/spica_spoke_gauge-travel.webp)

[Barlow](http://localhost:3019/?id=barlow_thickness_gauge) uses a vertical spindle. Spica carries a roller and a pointer on the same pivoting arm. **Squeeze** moves the roller clear of the two supports. **Hold reading** freezes the signed offset in millimetres while **Release** returns the arm. The model omits the spoke and tension calibration.

## [Altair dynamo light](http://localhost:3019/?sort=latest&id=altair_dynamo_light)

![Altair lamp level](workbench/altair_dynamo_light.webp) ![Altair lamp dipped](workbench/altair_dynamo_light-travel.webp)

Compare the [bench floodlight](http://localhost:3019/?id=bench_floodlight_135mm). Altair pairs an adjustable round reflector with a bottle dynamo. Turn on **Switch** and select **Roll**. The lens dims as the roller coasts for six seconds. **Brake** stops the roller. **Dip** tilts the reflector in 15-degree steps. Studio simulates brightness without wiring, wheel contact or scene lighting.

## [Orion hand cycle](http://localhost:3019/?sort=latest&id=orion_hand_cycle)

![Orion grips horizontal](workbench/orion_hand_cycle.webp) ![Orion grips rotated](workbench/orion_hand_cycle-travel.webp)

Compare the [winch motor](http://localhost:3019/?id=winch_motor). Orion has opposed hand cranks on a common axle above two wide feet. **Push** either grip to add speed. **Drag** increases the rate of deceleration and **Cadence** switches between rpm and total turns. **Brake** stops the rotor without clearing the distance. The native crank has constant resistance. Studio computes coasting without modeling a rider.

## Electronics shape review

The nearest silhouettes for Rill were a low storage enclosure and, after scaling each axis independently, a macro lens. Meridian shares a cabinet outline with the dock field radio. The views below compare the footprints and profiles with those neighbors and two functionally related objects. The GLB previews show the differences in the working surfaces.

![Three silhouette views and previews for Rill and Meridian beside existing designs](workbench/stage-and-meter.png)

## Shape comparisons for the first nine designs

Each row shows the top, front and side silhouettes of an original on the left and a released comparison on the right. Each GLB is scaled independently. Sora and the salt crock have nearly identical circular footprints. Their side views and the lid mechanism distinguish them.

![Kestrel, Oriole, Tandem, Cairn, Ferry, Sora, Arden, Finch and Pipit compared with the Morse key, bench floodlight, kitchen timer, site toolbox, receipt printer, salt crock, fettuccine roller, tagliatelle cutter and arbor press](workbench/first-nine.png)

![Turner, Ducat, Larch, Selvedge and Vireo compared with a handheld scanner, coin tray, micrometer, sweater board and wall call button](workbench/market.png)

![Vellum, Secant, Sienna, Mavis and Rally compared with a drafting rule, Pinion plate, leaf gauge, alarm keypad and paddle switch](workbench/drafting.png)

![Sirocco, Tundra, Alder, Otter and Rainier compared with the louver bay, towel warmer, display hook, pet flap and tube stand](workbench/entry.png)

![Tangelo, Russet, Chirp, Dulce and Clover compared with a juice fountain, slot toaster, handheld pager, condiment pump and milk frother](workbench/cafe.png)

![Largo, Linnet, Estuary, Bracken and Lagoon compared with a cassette player, desk microphone, monitor controller, diffuser screen and record player](workbench/sound.png)

![Cress, Sorrel, Dapple, Nimbus and Loam with a spigot, lighting bench, screw press, weather mast and soil tub](workbench/garden.png)

![Ginkgo compared with the stamp press](workbench/office.png)

![Whittle, Marten, Quill, Rosin and Basil compared with a graphite pencil, card box, book press, footswitch and desk phone](workbench/desk.png)

![Ember, Barlow, Cobalt, Elver and Keel compared with a multimeter, depth gauge, probe station, fan and PCB holder](workbench/meter.png)

![Marlin, Koa, Cicada, Pennant and Fjord compared with a ticket machine, bike stand, call button, departure board and parking rail](workbench/fare.png)

![Violet, Calder, Balsa, Haze and Lupin compared with a lint brush, dishwasher, clothes hanger, air purifier and shoe last](workbench/laundry.png)

![Calyx, Sorbet, Hopfen and Sloe compared with the rice cooker, stand mixer, arbor press and light meter](workbench/preserve.png)

![Zinnia, Lode, Joule, Spar and Iota compared with the PCB holder, caulking gun, dual supply, crimping pliers and Turner scanner](workbench/board.png)

![Tide, Kelp, Shoal, Mako and Reef compared with Mallow, the irrigation cistern, ball valve, whiteboard eraser and Dulce](workbench/aquarium.png)

![Solstice, Boreal, Cirrus, Mistral and Tamarack compared with the climate meter, Aspen, Sirocco, Haze and oven](workbench/climate.png)

![Argent, Sepia, Lucida, Halide and Dorian compared with Lyra, an oven tray, a book press, Sorbet and a light meter](workbench/darkroom.png)

![Pace, Lark, Spica, Altair and Orion compared with a tire gauge, hand bell, Barlow, a bench floodlight and a winch motor](workbench/cycling.png)

## Release checks

All 125 GLBs were inspected at rest and in working poses against the existing devices above. The review moved Kestrel’s signal lens into view and replaced Ferry’s solid feed block with separate guides. Checks cover normalized layouts, preview overlap, exact mesh reuse, finite vertices, nonzero triangle area, dimensions, native round trips, link membership and controls. The reviews establish the construction and movement shown here. Close-range appearance, robot contact and placement in a training scene still require scene-specific checks.

To inspect one drawing, run `python examples/export_workbench.py --draft sencha_tea_steeper` and `npm --prefix studio run previews -- --workbench --draft`. Add `--travel` for the lowered basket or `--travel --rear` for the extended tray. The draft archive and images stay in `studio/generated`.

Run `python examples/export_workbench.py`, then `npm --prefix studio run previews -- --workbench` for the latest volume and `npm --prefix studio run previews -- --workbench --travel` to inspect the working poses. To rebuild an earlier volume, stage it with `python examples/export_workbench.py --volume workbench` for volume 01 or use the numbered ID such as `workbench02` before repeating the render commands. Append `--rear` to inspect the output side. The [catalog screen](reviews/active.md) and [operation audit](reviews/functionality.md) cover release integration.

With Studio prepared, run `python examples/audit_workbench.py > build/workbench.csv` with trimesh installed, then `diff docs/workbench.csv build/workbench.csv`. Run `python -m pytest -q tests/test_workbench.py` with RoboPhysics installed to exercise the mechanisms.
