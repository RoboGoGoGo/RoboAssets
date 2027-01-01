# Reference objects

Use `ra.reference(name)` for a model and `ra.references(action="press")` to find controls.
Locations are attached to parts and move with the simulation. Read them with `place.interaction_points(world)`.
An action describes the purpose of a part. Task success depends on the environment and controller.

![Original reference collection](references.jpg)

| Name | Level | Behavior | Interaction points |
| --- | --- | --- | --- |
| `refrigerator` | L2 | refrigerator | `handle` (grasp, pull, close), `floor` (place) |
| `microwave` | L2 | microwave | `handle` (grasp, pull, close), `tray` (place), `key_0` (press), `key_1` (press), `key_2` (press), `key_3` (press), `key_4` (press), `key_5` (press), `key_6` (press), `key_7` (press), `key_8` (press), `key_9` (press), `key_10` (press), `key_11` (press) |
| `faucet` | L2 | water | `lever` (grasp, turn, meter), `outlet` (collect) |
| `frying_pan` | L1 | — | `grip` (grasp, tilt), `well` (place) |
| `milk_carton` | L1 | — | `body` (grasp, tilt), `fold` (pinch) |
| `water_bottle` | L1 | — | `body` (grasp, tilt), `lid` (grasp) |
| `mug` | L1 | — | `handle` (grasp, tilt), `rim` (pour) |
| `storage_box` | L0 | — | `handle` (grasp, lift, close), `inside` (place) |
| `hammer` | L1 | — | `grip` (grasp), `face` (strike), `claw` (pry) |
| `screwdriver` | L1 | — | `grip` (grasp, turn), `tip` (align, insert) |
| `scissors` | L0 | — | `thumb` (grasp, open, close), `finger` (support), `blade` (align) |
| `wrench` | L1 | — | `grip` (grasp, turn), `jaw` (align) |
| `smartphone` | L0 | — | `case` (grasp), `touch` (touch) |
| `laptop` | L0 | — | `handle` (lift, close), `touchpad` (touch) |
| `power_plug` | L1 | — | `grip` (grasp), `pin_a` (insert), `pin_b` (insert) |
| `keyboard` | L2 | keyboard | `space` (press), `key_0_0` (press), `key_0_1` (press), `key_0_2` (press), `key_0_3` (press), `key_0_4` (press), `key_0_5` (press), `key_0_6` (press), `key_0_7` (press), `key_0_8` (press), `key_0_9` (press), `key_0_10` (press), `key_0_11` (press), `key_1_0` (press), `key_1_1` (press), `key_1_2` (press), `key_1_3` (press), `key_1_4` (press), `key_1_5` (press), `key_1_6` (press), `key_1_7` (press), `key_1_8` (press), `key_1_9` (press), `key_1_10` (press), `key_1_11` (press), `key_2_0` (press), `key_2_1` (press), `key_2_2` (press), `key_2_3` (press), `key_2_4` (press), `key_2_5` (press), `key_2_6` (press), `key_2_7` (press), `key_2_8` (press), `key_2_9` (press), `key_2_10` (press), `key_2_11` (press), `key_3_0` (press), `key_3_1` (press), `key_3_2` (press), `key_3_3` (press), `key_3_4` (press), `key_3_5` (press), `key_3_6` (press), `key_3_7` (press), `key_3_8` (press), `key_3_9` (press), `key_3_10` (press), `key_3_11` (press) |
| `door` | L2 | latched | `handle` (press), `panel` (push, pull, close) |
| `drawer` | L0 | — | `handle` (grasp, pull, close), `inside` (place) |
| `towel` | L3 | sheet | `edge` (pinch, lift) |
| `sponge` | L3 | foam | `pad` (grasp, compress), `scour` (wipe) |

![label_roll_holder through casserole](task-1.jpg)

| Name | Level | Behavior | Interaction points |
| --- | --- | --- | --- |
| `label_roll_holder` | L1 | — | `grip` (grasp, lift) |
| `receipt_printer` | L1 | — | `grip` (grasp, lift) |
| `camera_cage` | L1 | — | `grip` (grasp, lift) |
| `limit_switch_module` | L1 | — | `grip` (grasp, lift) |
| `flanged_drive_spindle` | L1 | — | `grip` (grasp, lift) |
| `brass_valve_insert` | L1 | — | `grip` (grasp, lift) |
| `potted_basil` | L1 | — | `grip` (grasp, lift) |
| `butterhead_lettuce` | L1 | — | `grip` (grasp, lift) |
| `espresso_tamper` | L1 | — | `grip` (grasp, lift), `palm` (press) |
| `sampler_test_weight` | L1 | — | `grip` (grasp, lift) |
| `dinner_fork` | L1 | — | `grip` (grasp, lift), `tines` (lift), `grasp_left` and `grasp_right` (grasp) |
| `slotted_spatula` | L1 | — | `grip` (grasp, lift), `blade` (turn, lift) |
| `pasta_server` | L1 | — | `grip` (grasp, lift), `bowl` (scoop, drain) |
| `toast_tongs` | L1 | — | `grip` (grasp, lift), `jaw` (grasp) |
| `cheese_plane` | L1 | — | `grip` (grasp, lift), `blade` (slide) |
| `pie_server` | L1 | — | `grip` (grasp, lift), `blade` (lift) |
| `butter_spreader` | L1 | — | `grip` (grasp, lift), `blade` (slide), `grasp_left` and `grasp_right` (grasp) |
| `salad_paddle` | L1 | — | `grip` (grasp, lift), `bowl` (scoop) |
| `box_grater` | L1 | — | `grip` (grasp, lift), `face` (grasp) |
| `rolling_pin` | L1 | — | `grip` (grasp, lift), `roller` (push) |
| `kitchen_sieve` | L1 | — | `grip` (grasp, lift), `mesh` (strain) |
| `garlic_masher` | L1 | — | `grip` (grasp, lift), `grate` (press) |
| `lemon_zester` | L1 | — | `grip` (grasp, lift), `teeth` (slide) |
| `pizza_peel` | L1 | — | `grip` (grasp, lift), `paddle` (transfer) |
| `pastry_blender` | L1 | — | `grip` (grasp, lift), `blade` (press) |
| `herb_stripper` | L1 | — | `grip` (grasp, lift), `slot` (strip) |
| `gravy_boat` | L1 | — | `grip` (grasp, lift), `spout` (tilt) |
| `tea_strainer` | L1 | — | `grip` (grasp, lift), `mesh` (carry) |
| `saucepan` | L1 | — | `grip` (grasp, lift), `floor` (carry, fill) |
| `casserole` | L1 | — | `grip` (grasp, lift), `floor` (carry, fill) |

![serving_cloche through caliper](task-2.jpg)

| Name | Level | Behavior | Interaction points |
| --- | --- | --- | --- |
| `serving_cloche` | L1 | — | `grip` (grasp, lift), `rim` (cover) |
| `condiment_caddy` | L1 | — | `grip` (grasp, lift), `floor` (carry, sort) |
| `toast_rack` | L1 | — | `grip` (grasp, lift), `divider` (sort) |
| `sushi_mold` | L1 | — | `grip` (grasp, lift), `divider` (mold) |
| `ice_cube_tray` | L1 | — | `grip` (grasp, lift), `floor` (fill, sort) |
| `toothbrush` | L1 | — | `grip` (grasp, lift), `bristles` (sweep) |
| `wide_tooth_comb` | L1 | — | `grip` (grasp, lift), `tooth` (sweep) |
| `hairbrush` | L1 | — | `grip` (grasp, lift), `bristles` (sweep) |
| `safety_razor` | L1 | — | `grip` (grasp, lift), `blade` (slide) |
| `nail_file` | L1 | — | `grip` (grasp, lift), `abrasive` (file) |
| `hand_mirror` | L1 | — | `grip` (grasp, lift), `mirror` (grasp) |
| `soap_dish` | L1 | — | `grip` (grasp, lift), `ridge` (carry) |
| `toothbrush_holder` | L1 | — | `grip` (grasp, lift), `divider` (sort) |
| `clothes_hanger` | L1 | — | `grip` (grasp, lift), `hook` (hang) |
| `lint_brush` | L1 | — | `grip` (grasp, lift), `pad` (sweep) |
| `clothes_iron` | L1 | — | `grip` (grasp, lift), `sole` (press) |
| `sweater_folding_board` | L1 | — | `grip` (grasp, lift), `board` (align) |
| `laundry_scoop` | L1 | — | `grip` (grasp, lift), `floor` (scoop) |
| `shoe_last` | L1 | — | `grip` (grasp, lift), `toe` (support) |
| `clothes_peg` | L1 | — | `grip` (grasp, lift), `jaw` (grasp) |
| `allen_key` | L1 | — | `grip` (grasp, lift), `shank` (insert, turn) |
| `socket_driver` | L1 | — | `grip` (grasp, lift), `socket` (turn) |
| `cat_paw_bar` | L1 | — | `grip` (grasp, lift), `claw` (pry) |
| `t_bar_handle` | L1 | — | `grip` (grasp, lift), `tip` (turn) |
| `hex_bit_holder` | L1 | — | `grip` (grasp, lift), `bit` (sort) |
| `coping_saw` | L1 | — | `grip` (grasp, lift), `blade` (grip) |
| `try_square` | L1 | — | `grip` (grasp, lift), `rule` (align) |
| `carpenter_square` | L1 | — | `grip` (grasp, lift), `rule` (align) |
| `marking_gauge` | L1 | — | `grip` (grasp, lift), `pin` (align) |
| `caliper` | L1 | — | `grip` (grasp, lift), `jaw` (align) |

![depth_gauge through ribbon_header](task-3.jpg)

| Name | Level | Behavior | Interaction points |
| --- | --- | --- | --- |
| `depth_gauge` | L1 | — | `grip` (grasp, lift), `probe` (align) |
| `tape_measure` | L1 | — | `grip` (grasp, lift), `hook` (hook) |
| `mitre_box` | L1 | — | `grip` (grasp, lift), `fence` (guide) |
| `spirit_square` | L1 | — | `grip` (grasp, lift), `level` (align) |
| `garden_rake` | L1 | — | `grip` (grasp, lift), `tine` (drag) |
| `hand_cultivator` | L1 | — | `grip` (grasp, lift), `tine` (drag) |
| `garden_fork` | L1 | — | `grip` (grasp, lift), `tine` (lift) |
| `transplant_spade` | L1 | — | `grip` (grasp, lift), `blade` (scoop) |
| `pruning_saw` | L1 | — | `grip` (grasp, lift), `tooth` (grip) |
| `hoe` | L1 | — | `grip` (grasp, lift), `blade` (drag) |
| `seed_dibber` | L1 | — | `grip` (grasp, lift), `tip` (insert) |
| `hand_broom` | L1 | — | `grip` (grasp, lift), `bristles` (sweep) |
| `dustpan` | L1 | — | `grip` (grasp, lift), `lip` (scoop) |
| `floor_mop` | L1 | — | `grip` (grasp, lift), `strand` (wipe) |
| `scrub_brush` | L1 | — | `grip` (grasp, lift), `bristles` (sweep) |
| `toilet_brush` | L1 | — | `grip` (grasp, lift), `brush` (grip) |
| `window_washer` | L1 | — | `grip` (grasp, lift), `pad` (wipe) |
| `carpet_beater` | L1 | — | `grip` (grasp, lift), `head` (strike) |
| `dust_mitt` | L1 | — | `grip` (grasp, lift), `palm` (wipe) |
| `clipboard` | L1 | — | `grip` (grasp, lift), `clip` (carry) |
| `binder_clip` | L1 | — | `grip` (grasp, lift), `jaw` (grip) |
| `letter_opener` | L1 | — | `grip` (grasp, lift), `blade` (insert) |
| `tape_dispenser` | L1 | — | `grip` (grasp, lift), `blade` (carry) |
| `index_card_box` | L1 | — | `grip` (grasp, lift), `divider` (sort) |
| `staple_remover` | L1 | — | `grip` (grasp, lift), `tooth` (pry) |
| `pencil_tray` | L1 | — | `grip` (grasp, lift), `floor` (sort) |
| `pen_stand` | L1 | — | `grip` (grasp, lift), `slot` (support) |
| `grounded_plug` | L1 | — | `grip` (grasp, lift), `earth` (insert, remove) |
| `data_connector` | L1 | — | `grip` (grasp, lift), `tongue` (insert) |
| `ribbon_header` | L1 | — | `grip` (grasp, lift), `pin` (insert) |

![network_plug through wall_cleat](task-4.jpg)

| Name | Level | Behavior | Interaction points |
| --- | --- | --- | --- |
| `network_plug` | L1 | — | `grip` (grasp, lift), `latch` (insert) |
| `blade_fuse` | L1 | — | `grip` (grasp, lift), `pin` (insert, remove) |
| `memory_module` | L1 | — | `grip` (grasp, lift), `pad` (insert) |
| `power_adapter` | L1 | — | `grip` (grasp, lift), `pin` (insert) |
| `battery_pack` | L1 | — | `grip` (grasp, lift), `contact` (insert) |
| `circuit_board` | L1 | — | `grip` (grasp, lift), `header` (align) |
| `heat_sink` | L1 | — | `grip` (grasp, lift), `fin` (grasp) |
| `transformer_block` | L1 | — | `grip` (grasp, lift), `tab` (carry) |
| `relay_cube` | L1 | — | `grip` (grasp, lift), `pin` (insert) |
| `development_board` | L1 | — | `grip` (grasp, lift), `port` (carry) |
| `terminal_strip` | L1 | — | `grip` (grasp, lift), `terminal` (insert) |
| `server_drive` | L1 | — | `grip` (grasp, lift), `connector` (insert) |
| `power_bank` | L1 | — | `grip` (grasp, lift), `port` (carry) |
| `square_dowel` | L1 | — | `grip` (grasp, lift), `shaft` (insert) |
| `stepped_punch` | L1 | — | `grip` (grasp, lift), `tip` (insert) |
| `tee_key` | L1 | — | `grip` (grasp, lift), `stem` (insert, turn) |
| `cross_key` | L1 | — | `grip` (grasp, lift), `stem` (insert) |
| `offset_key` | L1 | — | `grip` (grasp, lift), `stem` (insert) |
| `fork_pin` | L1 | — | `grip` (grasp, lift), `prong` (insert) |
| `bridge_key` | L1 | — | `grip` (grasp, lift), `post` (insert) |
| `guide_bushing` | L1 | — | `grip` (grasp, lift), `guide` (thread) |
| `slotted_shim` | L1 | — | `grip` (grasp, lift), `fork` (slide) |
| `dowel_block` | L1 | — | `grip` (grasp, lift), `pin` (insert) |
| `angle_bracket` | L1 | — | `grip` (grasp, lift), `foot` (mount) |
| `channel_section` | L1 | — | `grip` (grasp, lift), `channel` (slide) |
| `tee_rail` | L1 | — | `grip` (grasp, lift), `base` (slide) |
| `box_section` | L1 | — | `grip` (grasp, lift), `wall` (thread) |
| `corner_gusset` | L1 | — | `grip` (grasp, lift), `brace` (align) |
| `pipe_saddle` | L1 | — | `grip` (grasp, lift), `foot` (clamp) |
| `wall_cleat` | L1 | — | `grip` (grasp, lift), `lip` (hang) |

![mounting_plate through book_press](task-5.jpg)

| Name | Level | Behavior | Interaction points |
| --- | --- | --- | --- |
| `mounting_plate` | L1 | — | `grip` (grasp, lift), `post` (align) |
| `latch_striker` | L1 | — | `grip` (grasp, lift), `flange` (insert) |
| `hand_truck` | L1 | — | `grip` (grasp, lift), `platform` (tilt) |
| `wire_tote` | L1 | — | `grip` (grasp, lift), `rim` (carry) |
| `pallet_fork` | L1 | — | `grip` (grasp, lift), `tine` (lift) |
| `corner_guard` | L1 | — | `grip` (grasp, lift), `face` (protect) |
| `strap_buckle` | L1 | — | `grip` (grasp, lift), `bar` (thread) |
| `packing_dispenser` | L1 | — | `grip` (grasp, lift), `roller` (grip) |
| `slip_sheet_grip` | L1 | — | `grip` (grasp, lift), `edge` (grip) |
| `stacking_corner` | L1 | — | `grip` (grasp, lift), `seat` (stack) |
| `bedpan` | L1 | — | `grip` (grasp, lift), `floor` (carry) |
| `medicine_organizer` | L1 | — | `grip` (grasp, lift), `divider` (sort) |
| `tongue_depressor` | L1 | — | `grip` (grasp, lift), `blade` (press) |
| `instrument_tray` | L1 | — | `grip` (grasp, lift), `floor` (carry) |
| `walking_frame` | L1 | — | `grip` (grasp, lift), `foot` (support) |
| `crutch` | L1 | — | `grip` (grasp, lift), `foot` (support) |
| `forearm_splint` | L1 | — | `grip` (grasp, lift), `pad` (support) |
| `slide_holder` | L1 | — | `grip` (grasp, lift), `divider` (sort) |
| `microplate` | L1 | — | `grip` (grasp, lift), `floor` (align) |
| `lab_tube_rack` | L1 | — | `grip` (grasp, lift), `guide` (insert) |
| `glass_slide` | L1 | — | `grip` (grasp, lift), `slide` (align) |
| `sample_cuvette` | L1 | — | `grip` (grasp, lift), `base` (fill) |
| `weighing_spatula` | L1 | — | `grip` (grasp, lift), `blade` (scoop) |
| `parallel_gripper` | L2 | paired | `left` (grip, release), `right` (grip, release) |
| `pcb_holder` | L2 | paired | `left` (align, clamp), `right` (align, clamp) |
| `centering_jig` | L2 | paired | `front` (center, clamp), `back` (center, clamp) |
| `expanding_mandrel` | L2 | paired | `left` (expand, grip), `right` (expand, grip) |
| `bench_vise` | L0 | — | `jaw` (clamp, release) |
| `arbor_press` | L0 | — | `ram` (press, release) |
| `book_press` | L0 | — | `platen` (press, flatten) |

![edge_clamp through loading_ramp](task-6.jpg)

| Name | Level | Behavior | Interaction points |
| --- | --- | --- | --- |
| `edge_clamp` | L0 | — | `shoe` (clamp, release) |
| `corner_clamp` | L0 | — | `shoe` (align, clamp) |
| `hold_down` | L0 | — | `arm` (clamp, release) |
| `doorbell_button` | L2 | signal | `control` (press, signal) |
| `emergency_stop` | L2 | signal | `control` (press, signal) |
| `footswitch` | L2 | signal | `control` (press, signal) |
| `limit_switch` | L2 | signal | `control` (press, signal) |
| `paddle_switch` | L2 | signal | `control` (tilt, signal) |
| `toggle_lever` | L2 | signal | `control` (tilt, signal) |
| `pressure_mat` | L2 | signal | `control` (press, signal) |
| `pull_station` | L2 | signal | `control` (pull, signal) |
| `nurse_call` | L2 | signal | `control` (press, signal) |
| `elbow_pad` | L2 | signal | `control` (press, signal) |
| `garden_spigot` | L2 | water | `valve` (turn, meter) |
| `ball_valve` | L2 | water | `valve` (turn, meter) |
| `gate_valve` | L2 | water | `valve` (lift, meter) |
| `drinking_fountain` | L2 | spring_water | `valve` (press, meter) |
| `soap_pump` | L2 | spring_water | `valve` (press, meter) |
| `safety_gate` | L2 | latched | `release` (press, release), `door` (grasp, pull, close) |
| `pet_flap` | L0 | — | `flap` (swing) |
| `swing_barrier` | L0 | — | `boom` (lift) |
| `pocket_door` | L0 | — | `panel` (slide) |
| `saloon_doors` | L0 | — | `left` (swing), `right` (swing) |
| `sash_window` | L0 | — | `sash` (lift) |
| `awning_window` | L0 | — | `sash` (tilt) |
| `casement_window` | L0 | — | `sash` (swing) |
| `sliding_screen` | L0 | — | `screen` (slide) |
| `forklift_mast` | L0 | — | `carriage` (lift, support) |
| `lift_table` | L0 | — | `deck` (lift, support) |
| `loading_ramp` | L0 | — | `deck` (tilt, support) |

![sorting_pusher through pocket_radio](task-7.jpg)

| Name | Level | Behavior | Interaction points |
| --- | --- | --- | --- |
| `sorting_pusher` | L0 | — | `pusher` (push, sort) |
| `pallet_stop` | L0 | — | `stop` (lift, block) |
| `key_safe` | L2 | latched | `release` (press, release), `door` (grasp, pull, close) |
| `medicine_lockbox` | L2 | latched | `release` (press, release), `door` (grasp, pull, close) |
| `parcel_safe` | L2 | latched | `release` (press, release), `door` (grasp, pull, close) |
| `network_cabinet` | L2 | latched | `release` (press, release), `door` (grasp, pull, close) |
| `tool_locker` | L2 | latched | `release` (press, release), `door` (grasp, pull, close) |
| `locking_till` | L2 | latched | `release` (press, release), `door` (grasp, pull, close) |
| `checkout_lane` | L0 | — | `divider` (separate, slide) |
| `bagging_station` | L2 | paired | `left` (hang, spread), `right` (hang, spread) |
| `indexing_table` | L0 | — | `stage` (turn, support) |
| `pottery_wheel` | L0 | — | `wheel` (turn, support) |
| `diverter_gate` | L0 | — | `guide` (swing, sort) |
| `carousel_shelf` | L0 | — | `rack` (turn, sort) |
| `slide_bolt` | L0 | — | `bolt` (slide, lock) |
| `turn_latch` | L0 | — | `catch` (turn, lock) |
| `door_knocker` | L0 | — | `knocker` (lift, strike) |
| `talkback_key` | L2 | signal | `control` (press, signal) |
| `shutter_release` | L2 | signal | `control` (press, signal) |
| `electric_kettle` | L2 | powered | `control` (press, switch), `display` (read), `lid` (grasp, open, close) |
| `slot_toaster` | L2 | powered | `control` (press, switch), `display` (read), `carriage` (slide) |
| `waffle_iron` | L2 | powered | `control` (press, switch), `display` (read), `lid` (grasp, open, close) |
| `induction_hob` | L2 | powered | `control` (press, switch), `display` (read) |
| `espresso_machine` | L2 | powered | `control` (press, switch), `display` (read), `shaft` (rotate) |
| `bench_blender` | L2 | powered | `control` (press, switch), `display` (read), `shaft` (rotate), `lid` (grasp, open, close) |
| `cooling_fan` | L2 | powered | `control` (press, switch), `display` (read), `shaft` (rotate), `dial` (turn, adjust) |
| `rice_cooker` | L2 | powered | `control` (press, switch), `display` (read), `lid` (grasp, open, close) |
| `desk_lantern` | L2 | powered | `control` (press, switch), `display` (read) |
| `signal_beacon` | L2 | powered | `control` (press, switch), `display` (read) |
| `pocket_radio` | L2 | powered | `control` (press, switch), `display` (read), `tuner` (turn, tune) |

![solder_station through striped_tee](task-8.jpg)

| Name | Level | Behavior | Interaction points |
| --- | --- | --- | --- |
| `solder_station` | L2 | powered | `control` (press, switch), `display` (read) |
| `battery_tester` | L2 | powered | `control` (press, switch), `display` (read) |
| `motorized_slider` | L2 | powered | `control` (press, switch), `display` (read), `carriage` (slide) |
| `turntable_player` | L2 | powered | `control` (press, switch), `display` (read), `shaft` (rotate) |
| `morse_key` | L2 | powered | `control` (press, switch), `display` (read) |
| `gas_hob` | L2 | powered | `control` (press, switch), `display` (read), `valve` (turn, regulate) |
| `range_hood` | L2 | powered | `control` (press, switch), `display` (read), `shaft` (rotate), `dial` (turn, adjust) |
| `coffee_grinder` | L2 | powered | `control` (press, switch), `display` (read), `shaft` (rotate), `lid` (grasp, open, close) |
| `stand_mixer` | L2 | powered | `control` (press, switch), `display` (read), `shaft` (rotate), `dial` (turn, adjust) |
| `electric_griddle` | L2 | powered | `control` (press, switch), `display` (read), `dial` (turn, adjust) |
| `milk_frother` | L2 | powered | `control` (press, switch), `display` (read), `shaft` (rotate) |
| `sandwich_press` | L2 | powered | `control` (press, switch), `display` (read), `lid` (grasp, open, close) |
| `soup_warmer` | L2 | powered | `control` (press, switch), `display` (read), `lid` (grasp, open, close), `dial` (turn, adjust) |
| `air_purifier` | L2 | powered | `control` (press, switch), `display` (read), `shaft` (rotate) |
| `rotary_dimmer` | L2 | powered | `control` (press, switch), `display` (read), `dial` (turn, adjust) |
| `bench_supply` | L2 | powered | `control` (press, switch), `display` (read), `dial` (turn, adjust) |
| `bench_screw_press` | L2 | powered | `control` (press, switch), `display` (read), `shaft` (rotate), `ram` (press, compress) |
| `glazed_doughnut` | L3 | foam | `top` (grasp, compress) |
| `custard_flan` | L3 | foam | `top` (grasp, compress) |
| `macaron` | L3 | foam | `top` (grasp, compress) |
| `button_mushroom` | L3 | foam | `top` (grasp, compress) |
| `strawberry` | L3 | foam | `top` (grasp, compress) |
| `steamed_bun` | L3 | foam | `top` (grasp, compress) |
| `cupcake` | L3 | foam | `top` (grasp, compress) |
| `rice_ball` | L3 | foam | `top` (grasp, compress) |
| `tofu_block` | L3 | foam | `top` (grasp, compress) |
| `club_sandwich` | L3 | foam | `top` (grasp, compress) |
| `sponge_cake` | L3 | foam | `top` (grasp, compress) |
| `salmon_fillet` | L3 | foam | `top` (grasp, compress) |
| `striped_tee` | L3 | sheet | `grip` (pinch, fold, drape) |

![long_sleeve_tee through baby_bib](task-9.jpg)

| Name | Level | Behavior | Interaction points |
| --- | --- | --- | --- |
| `long_sleeve_tee` | L3 | sheet | `grip` (pinch, fold, drape) |
| `tank_top` | L3 | sheet | `grip` (pinch, fold, drape) |
| `zip_jacket` | L3 | sheet | `grip` (pinch, fold, drape) |
| `work_apron` | L3 | sheet | `grip` (pinch, fold, drape) |
| `leggings` | L3 | sheet | `grip` (pinch, fold, drape) |
| `running_shorts` | L3 | sheet | `grip` (pinch, fold, drape) |
| `tennis_skirt` | L3 | sheet | `grip` (pinch, fold, drape) |
| `sun_dress` | L3 | sheet | `grip` (pinch, fold, drape) |
| `oven_mitt` | L3 | sheet | `grip` (pinch, fold, drape) |
| `crew_sock` | L3 | sheet | `grip` (pinch, fold, drape) |
| `baby_bib` | L3 | sheet | `grip` (pinch, fold, drape) |
