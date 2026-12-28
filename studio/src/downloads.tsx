import { Download, ExternalLink } from "lucide-react";
import { format, label, type Pack } from "./catalog";
import { Copy, Link, repository, useStudio } from "./ui";

export function Downloads() {
  const { catalog } = useStudio();
  const count = (kind: "set" | "environment") =>
    catalog.items.filter((item) => item.kind === kind).length;
  const packs: Record<Pack["id"], [string, string, string]> = {
    browser: [
      "Offline 3D browser",
      "neighborhood_market",
      "Extract and open RoboAssets.html to inspect models and layouts without an internet connection. Requires WebGL 2 for 3D.",
    ],
    robots: [
      "Robots & joint models",
      "rg_mobile_duo",
      "GLB and native models for robots, hands, docks and accessories. Articulated models include URDF files, joint limits and pose presets. Includes the original RG Mobile Duo reference.",
    ],
    quality: [
      "Catalog audit",
      "family_sedan",
      "Model origins, creators, licenses, product sources, model estimates, actions, collision shapes, grasp annotations and possible duplicates for the base release. Includes CSV and JSON.",
    ],
    throwing100: [
      "Pottery wheels",
      "bowl_pigeonhole_pottery_wheel",
      "100 template configurations. Turn hollow vessels from shallow bowls to handled carafes. Working tool and storage controls.",
    ],
    turnbins100: [
      "Parts carousels",
      "hex_tiers_split_parts_carousel",
      "100 template configurations. Rotate one or two tiers of open parts cups. Working tool and storage controls.",
    ],
    winders100: [
      "Yarn swifts",
      "twin_cross_right_bin_yarn_swift",
      "100 template configurations. Turn skeins on radial arms and pegs. Working tool and storage controls.",
    ],
    rotors100: [
      "Orbit mobiles",
      "dual_triad_card_file_orbit_mobile",
      "100 template configurations. Spin weighted arms on single and twin hubs. Working tool and storage controls.",
    ],
    winches100: [
      "Cord reels",
      "triple_braid_split_cord_winch",
      "100 template configurations. Crank bare or loaded spindles with dividing flanges. Working tool and storage controls.",
    ],
    tumblers100: [
      "Tumbling drums",
      "twin_hex_pigeonhole_barrel_tumbler",
      "100 template configurations. Rotate polygonal barrels on a hand crank. Working tool and storage controls.",
    ],
    polishers100: [
      "Buffing arbors",
      "narrow_cone_quad_buffing_arbor",
      "100 template configurations. Spin single pads, cones and abrasive stacks. Working tool and storage controls.",
    ],
    flywheels100: [
      "Flywheel stands",
      "twin_six_stack_flywheel",
      "100 template configurations. Turn single or paired spoked rims. Working tool and storage controls.",
    ],
    paddles100: [
      "Paddle wheels",
      "eight_fin_card_file_paddle_wheel",
      "100 template configurations. Crank one or two banks of paddles. Working tool and storage controls.",
    ],
    pinwheels100: [
      "Pinwheel stands",
      "four_tip_triple_pinwheel",
      "100 template configurations. Spin solid vanes and open rings. Working tool and storage controls.",
    ],
    stamps100: [
      "Block printers",
      "twin_card_stack_block_printer",
      "100 template configurations. Slide out the bed and lower single or grouped blocks. Working tool and storage controls.",
    ],
    presses100: [
      "Binding presses",
      "album_pigeonhole_book_press",
      "100 template configurations. Compress the bed with leather-faced platens. Working tool and storage controls.",
    ],
    punches100: [
      "Hole punches",
      "double_trio_triple_hole_punch",
      "100 template configurations. Lower single or paired rows of hollow punches. Working tool and storage controls.",
    ],
    crimps100: [
      "Pleating presses",
      "nine_rib_folio_pleat_press",
      "100 template configurations. Bring longitudinal or transverse ribs down to the bed. Working tool and storage controls.",
    ],
    tampers100: [
      "Coffee tampers",
      "six_cup_left_bin_coffee_tamper",
      "100 template configurations. Lower one or more tamping heads on a loading bed. Working tool and storage controls.",
    ],
    fences100: [
      "Bench clamps",
      "twin_rail_right_bin_bench_clamp",
      "100 template configurations. Close a traveling jaw against pads or pins. Working tool and storage controls.",
    ],
    sliders100: [
      "Inspection carriages",
      "grid_left_bin_inspection_carriage",
      "100 template configurations. Slide a camera array or sensor bar along a bridge. Working tool and storage controls.",
    ],
    bookstops100: [
      "Book supports",
      "arch_pigeonhole_book_support",
      "100 template configurations. Set both stops with independent slides. Working tool and storage controls.",
    ],
    gauges100: [
      "Height gauges",
      "twin_roller_folio_height_gauge",
      "100 template configurations. Lower a gauge with rollers, feet or a pointed probe. Working tool and storage controls.",
    ],
    cutters100: [
      "Paper trimmers",
      "six_blade_stack_paper_trimmer",
      "100 template configurations. Slide the cutting head on parallel guides. Working tool and storage controls.",
    ],
    sewing100: [
      "Sewing desks",
      "sewing_light_tool_sewing_desk",
      "100 template configurations. Sewing machines with spool racks, quilting arms and work lights. Move the machine, sew a seam and open the storage.",
    ],
    musicians100: [
      "Music production desks",
      "twin_display_stock_music_desk",
      "100 template configurations. Keyboards with mixing controls, displays and speaker pairs. Working doors and drawers.",
    ],
    florists100: [
      "Florist counters",
      "shelf_stand_book_floral_counter",
      "100 template configurations. Flower arrangements on raised tiers, shelves and stands. Working doors and drawers.",
    ],
    baristas100: [
      "Coffee counters",
      "twin_mills_double_coffee_counter",
      "100 template configurations. Espresso stations with mills, cup rails and menu boards. Working doors and drawers.",
    ],
    citrus100: [
      "Citrus presses",
      "carafe_lime_press",
      "100 template configurations. Lever and wheel presses with pitchers, mugs and beakers. Rigid models with static details.",
    ],
    mills100: [
      "Coffee mills",
      "flywheel_cafe_mill",
      "100 template configurations. Drawer boxes and turned bodies with side wheels and cranks. Rigid models with static details.",
    ],
    cutlery100: [
      "Knife stands",
      "utensil_pot_carving_block",
      "100 template configurations. Storage blocks with shears, steels and utensils. Rigid models with static details.",
    ],
    spices100: [
      "Spice organizers",
      "grinder_tiered_rack",
      "100 template configurations. Jar sets with shaker caps, dispensers and guard rails. Rigid models with static details.",
    ],
    tasklamps100: [
      "Task lamps",
      "dome_studio_lamp",
      "100 template configurations. Shade profiles with cantilevers, arches and twin pendants. Rigid models with static details.",
    ],
    amps100: [
      "Instrument amplifiers",
      "head_unit_blues_combo",
      "100 template configurations. Speaker arrays with pedals, carrying gear and control heads. Rigid models with static details.",
    ],
    stereos100: [
      "Portable stereos",
      "twin_tape_field_stereo",
      "100 template configurations. Receiver cabinets with cassette decks, tuners and equalizers. Rigid models with static details.",
    ],
    solder100: [
      "Soldering stations",
      "magnifier_detail_station",
      "100 template configurations. Control units with iron stands, magnifiers and spools. Rigid models with static details.",
    ],
    pillar100: [
      "Drill presses",
      "fence_gear_drill",
      "100 template configurations. Pillar assemblies with tables, guards and clamps. Rigid models with static details.",
    ],
    barrows100: [
      "Wheelbarrows",
      "slat_sides_utility_barrow",
      "100 template configurations. Tubs and undercarriages with side rails, racks and covers. Rigid models with static details.",
    ],
    jacks100: [
      "Lifting jacks",
      "twin_saddle_service_jack",
      "100 template configurations. Hydraulic bodies with lifting pads, saddles and cradles. Rigid models with static details.",
    ],
    easels100: [
      "Artist easels",
      "brush_cup_studio_easel",
      "100 template configurations. Floor and tabletop frames with panels, rollers and trays. Rigid models with static details.",
    ],
    lanterns100: [
      "Camping lanterns",
      "handle_guard_field_light",
      "100 template configurations. Globes with wire cages, hooks, bails and shades. Rigid models with static details.",
    ],
    rockets100: [
      "Wooden rockets",
      "tower_launch_wooden_capsule",
      "100 template configurations. Toy rockets with fins, side pods and launch stands. Rigid models with static details.",
    ],
    kennels100: [
      "Doghouses",
      "porch_terrier_house",
      "100 template configurations. Timber kennels with porches, vents and feeding platforms. Rigid models with static details.",
    ],
    swings100: [
      "Garden swings",
      "canopy_garden_glider",
      "100 template configurations. Braced frames with tire seats, benches, canopies and rings. Rigid models with static details.",
    ],
    hall100: [
      "Entryway benches",
      "mirror_twin_hall_bench",
      "100 template configurations. Cushioned shoe storage with hooks, mirrors and hat shelves. Working doors and drawers.",
    ],
    media100: [
      "Screen consoles",
      "tower_map_media_unit",
      "100 template configurations. Media cabinets with screens, speaker arrays and risers. Working doors and drawers.",
    ],
    potting100: [
      "Potting stations",
      "faucet_bureau_potting_station",
      "100 template configurations. Planting counters with propagation trays, lattice panels or sinks. Working doors and drawers.",
    ],
    laundry100: [
      "Laundry stations",
      "shelf_sorter_locker_laundry_unit",
      "100 template configurations. Sorting cabinets with hanging bars, clothes racks and hampers. Working doors and drawers.",
    ],
    bakers100: [
      "Stand mixers",
      "spiral_retro_mixer",
      "100 template configurations. Mixer heads with bowls, hooks, beaters and wire whisks. Rigid models with static details.",
    ],
    cookers100: [
      "Electric cookers",
      "two_tier_family_cooker",
      "100 template configurations. Cooking vessels with lids, steam baskets and control panels. Rigid models with static details.",
    ],
    scales100: [
      "Weighing stations",
      "oval_bowl_dial_scale",
      "100 template configurations. Analog and digital scales with pans, boards and scoops. Rigid models with static details.",
    ],
    toasters100: [
      "Toasters",
      "toast_cage_family_toaster",
      "100 template configurations. Slot layouts with warming racks, cages and selector controls. Rigid models with static details.",
    ],
    players100: [
      "Record players",
      "lid_open_console_deck",
      "100 template configurations. Plinths and tonearms with preamps, pitch sliders and meters. Rigid models with static details.",
    ],
    terminals100: [
      "Checkout displays",
      "receipt_self_checkout",
      "100 template configurations. Counter terminals with pin pads, printers and customer displays. Rigid models with static details.",
    ],
    synths100: [
      "Studio keyboards",
      "dual_bank_studio_keys",
      "100 template configurations. Key layouts with pads, faders, knobs and switches. Rigid models with static details.",
    ],
    projectors100: [
      "Projectors",
      "dual_optic_movie_projector",
      "100 template configurations. Lens barrels with rails, handles and mounting options. Rigid models with static details.",
    ],
    vices100: [
      "Bench vises",
      "handwheel_shop_vise",
      "100 template configurations. Fixed jaw and screw arrangements with cranks, levers and wheels. Rigid models with static details.",
    ],
    grinders100: [
      "Bench grinders",
      "lamp_arm_twin_grinder",
      "100 template configurations. Motor assemblies with paired wheels, guards and tool rests. Rigid models with static details.",
    ],
    reels100: [
      "Hose reels",
      "feed_roller_yard_reel",
      "100 template configurations. Tubular stands and carts with feed rollers, hoses and spray fittings. Rigid models with static details.",
    ],
    feeders100: [
      "Birdhouses",
      "porch_sparrow_house",
      "100 template configurations. Timber nest boxes with perches, porches and feeding baskets. Rigid models with static details.",
    ],
    grills100: [
      "Patio grills",
      "twin_shelves_garden_kettle",
      "100 template configurations. Barbecue bowls with racks, hoods, side tables and spits. Rigid models with static details.",
    ],
    drums100: [
      "Floor drums",
      "cymbal_arm_floor_tom",
      "100 template configurations. Tensioned drum shells with stands, braces and cymbal arms. Rigid models with static details.",
    ],
    boats100: [
      "Wooden boats",
      "crane_riverboat",
      "100 template configurations. Toy hulls with cabins, cranes, cargo and fishing rigs. Rigid models with static details.",
    ],
    planes100: [
      "Wooden airplanes",
      "biplane_stunt_plane",
      "100 template configurations. Toy fuselages with stacked wings, pontoons and auxiliary engines. Rigid models with static details.",
    ],
    desks100: [
      "Writing desks",
      "gallery_bin_writing_desk",
      "100 template configurations. Storage pedestals with trestles, monitor bridges and document racks. Working doors and drawers.",
    ],
    washstands100: [
      "Washstands",
      "double_round_locker_washstand",
      "100 template configurations. Basin cabinets with framed, round and segmented mirrors. Working doors and drawers.",
    ],
    benches100: [
      "Workshop benches",
      "parts_wall_journal_workbench",
      "100 template configurations. Rolling tool cabinets with vises, parts bins and tool rails. Working doors and drawers.",
    ],
    counters100: [
      "Caf\u00e9 counters",
      "kiosk_bin_cafe_counter",
      "100 template configurations. Serving bases with pastry cases, raised shelving and canopies. Working doors and drawers.",
    ],
    kettles100: [
      "Stovetop kettles",
      "cane_tea_kettle",
      "100 template configurations. Kettle profiles with side handles and raised bails. Rigid models with static details.",
    ],
    blenders100: [
      "Countertop blenders",
      "glass_jug_smoothie_blender",
      "100 template configurations. Motor housings and control layouts paired with pitcher designs. Rigid models with static details.",
    ],
    pans100: [
      "Pans and pots",
      "brass_knobs_braiser",
      "100 template configurations. Cookware profiles with side lugs, long grips and lids. Rigid models with static details.",
    ],
    drippers100: [
      "Pour-over stands",
      "arch_ribbed_brewer",
      "100 template configurations. Brewing funnels with arches, support arms and weighing platforms. Rigid models with static details.",
    ],
    fans100: [
      "Table fans",
      "tripod_classic_fan",
      "100 template configurations. Blades and wire guards on stands, sleds and tripods. Rigid models with static details.",
    ],
    radios100: [
      "Portable radios",
      "folding_handle_transistor_radio",
      "100 template configurations. Receiver layouts with tuning wheels, handles, antennas and docks. Rigid models with static details.",
    ],
    meters100: [
      "Bench instruments",
      "flying_leads_waveform_monitor",
      "100 template configurations. Displays, sockets and control layouts with mounts and expansion modules. Rigid models with static details.",
    ],
    optics100: [
      "Optical scopes",
      "twin_pier_star_scope",
      "100 template configurations. Objective housings on tripod, rail and pier mounts. Rigid models with static details.",
    ],
    drills100: [
      "Power drivers",
      "spade_bit_hammer_drill",
      "100 template configurations. Drill bodies, chucks and interchangeable bit shapes shown assembled. Rigid models with static details.",
    ],
    watering100: [
      "Watering cans",
      "broad_spray_allotment_can",
      "100 template configurations. Can bodies and handles with straight spouts and diffuser heads. Rigid models with static details.",
    ],
    carts100: [
      "Utility carts",
      "deep_bin_shop_cart",
      "100 template configurations. Rolling frames and shelves with trays, bins and rails. Rigid models with static details.",
    ],
    cats100: [
      "Cat furniture",
      "tunnel_play_tree",
      "100 template configurations. Climbing posts, scratching platforms, tunnels and perches. Rigid models with static details.",
    ],
    stools100: [
      "Padded stools",
      "hoop_channel_stool",
      "100 template configurations. Upholstered seats with timber, pedestal and tubular bases. Rigid models with static details.",
    ],
    tables100: [
      "Side tables",
      "hairpin_chess_table",
      "100 template configurations. Tabletops on trestles, turned bases and hairpin legs. Rigid models with static details.",
    ],
    trains100: [
      "Wooden trains",
      "timber_mountain_engine",
      "100 template configurations. Locomotives paired with passenger, timber and freight cars. Rigid models with static details.",
    ],
    trucks100: [
      "Toy trucks",
      "mixer_expedition_truck",
      "100 template configurations. Cab designs with cargo bodies, mixers and recovery equipment. Rigid models with static details.",
    ],
    consoles100: [
      "Storage consoles",
      "record_cupboard_console",
      "100 models created by RoboAssets. Two adjoining storage bays with working drawers and doors.",
    ],
    towers100: [
      "Stepped storage towers",
      "record_cupboard_tower",
      "100 models created by RoboAssets. Tall cabinets with stepped side units and working hinges and slides.",
    ],
    pottery100: [
      "Studio pottery",
      "scalloped_moon_jar",
      "100 models created by RoboAssets. Hollow vessels with profiles from narrow-necked bottles to wide planters. Rigid models with static controls and estimated contacts.",
    ],
    lights100: [
      "Reading lamps",
      "capsule_bell_lamp",
      "100 models created by RoboAssets. Sculpted shades on stands, cantilevers and tripods. Rigid models with static controls and estimated contacts.",
    ],
    hifi100: [
      "Hi-fi speakers",
      "studio_three_way_speaker",
      "100 models created by RoboAssets. Loudspeaker cabinets with individual cones, dust caps and surrounds. Rigid models with static controls and estimated contacts.",
    ],
    mixers100: [
      "Mixers and audio processors",
      "rackmount_analog_console",
      "100 models created by RoboAssets. Control surfaces with channel strips, patch bays and meters. Rigid models with static controls and estimated contacts.",
    ],
    coffee100: [
      "Espresso machines",
      "surround_steam_brewer",
      "100 models created by RoboAssets. Countertop brewers with portafilters, boilers and drip trays. Rigid models with static controls and estimated contacts.",
    ],
    seating100: [
      "Dining chairs",
      "splayed_wishbone_chair",
      "100 models created by RoboAssets. Seat and back assemblies on ten base structures. Rigid models with static controls and estimated contacts.",
    ],
    instruments100: [
      "Cameras",
      "zoom_field_camera",
      "100 models created by RoboAssets. Camera bodies with a range of lenses, flash units and viewfinders. Rigid models with static controls and estimated contacts.",
    ],
    workshop100: [
      "Craft tools",
      "ribbed_cabinet_scraper",
      "100 models created by RoboAssets. Hand tools with shaped handles and steel or wood working ends. Rigid models with static controls and estimated contacts.",
    ],
    appliances160: [
      "Countertop appliances",
      "pbr_dash_rapid_egg_cooker",
      "160 models of coffee makers, kettles, toasters and cookers. Includes textured GLBs, native GGG files and previews. Sizes and masses are estimated.",
    ],
    electronics160: [
      "Personal electronics",
      "pbr_satechi_slim_wireless_keypad",
      "160 models of keyboards, chargers, audio equipment and accessories. Includes textured GLBs, native GGG files and previews. Sizes and masses are estimated.",
    ],
    groceries200: [
      "Packaged groceries",
      "pbr_lawry_s_hot_seasoned_salt_3_5_oz",
      "200 models of seasonings, sauces, snacks and drinks. Includes textured GLBs, native GGG files and previews. Sizes and masses are estimated.",
    ],
    tools160: [
      "Hand tools",
      "pbr_wiha_softfinish_torxplus_screwdriver_ip9",
      "160 models of screwdrivers, pliers, hammers and cutting tools. Includes textured GLBs, native GGG files and previews. Sizes and masses are estimated.",
    ],
    bath160: [
      "Bathroom products",
      "pbr_dr_bronners_tea_tree_organic_shaving_soaps",
      "160 models of toiletries, mirrors, soap dispensers and shower storage. Includes textured GLBs, native GGG files and previews. Sizes and masses are estimated.",
    ],
    household160: [
      "Everyday household objects",
      "pbr_yamazaki_wall_mounted_magnet_board_steel",
      "160 models of organizers, cleaning tools, trays and bins. Includes textured GLBs, native GGG files and previews. Sizes and masses are estimated.",
    ],
    ikea01: [
      "IKEA 01 · Lighting, seating, tables and cups",
      "ikea_90525150",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea02: [
      "IKEA 02 · Glassware, cookware and planters",
      "ikea_30015123",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea03: [
      "IKEA 03 · Bath, organizers and racks",
      "ikea_40632015",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea04: [
      "IKEA 04 · Decor, candles and workstations",
      "ikea_60515789",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea05: [
      "IKEA 05 · Shelves, cabinets and beds",
      "ikea_s89581509",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea06: [
      "IKEA 06 · Outdoor furniture and kitchen equipment",
      "ikea_s29627826",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea07: [
      "IKEA 07 · Electronics, fittings and containers",
      "ikea_s69621554",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea08: [
      "IKEA 08 · Food storage, dishes and baking",
      "ikea_40605489",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea09: [
      "IKEA 09 · Utensils, laundry and toys",
      "ikea_40618694",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea10: [
      "IKEA 10 · Children’s furniture, wardrobes and sinks",
      "ikea_60621327",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea11: [
      "IKEA 11 · Vanities, media units and cabinetry",
      "ikea_s79629700",
      "200 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    ikea12: [
      "IKEA 12 · Appliances, storage systems and desks",
      "ikea_20471160",
      "190 product approximations with textured GLBs, native GGG models, previews and SKU references. Sets may show a representative piece.",
    ],
    access200: [
      "Access 200",
      "pbr_travsport_shelf",
      "200 interactive workstations and storage systems. Raise desktops, pull out baskets and open cabinets. Includes GGG, textured GLBs, previews and product references.",
    ],
    motion200: [
      "Motion 200",
      "pbr_orminge_gas",
      "200 interactive cabinets, appliances and storage units. Includes textured GLBs at rest, GGG fixtures with working hinges and slides, previews and product references.",
    ],
    objects200: [
      "Objects 200",
      "pbr_uppsta_fox_tower",
      "200 textured models of clocks, audio equipment, hardware, kitchenware, cleaning supplies and toys. Includes GLB and GGG files, product references, measurements and previews.",
    ],
    spaces200: [
      "Spaces 200",
      "pbr_varptross_linear_pendant",
      "200 new designs for workspaces, bedrooms, kitchens and patios. Includes textured GLBs, native GGG models, previews and a numbered inventory with product sources.",
    ],
    home200: [
      "Home 200",
      "pbr_arstid_pleated_lamp",
      "200 textured household models from lamps and seating to cookware and storage. Includes GLB and GGG files, product sources, measurements and previews.",
    ],
    studio200: [
      "Studio 200",
      "pbr_balloon_whisk",
      "200 textured designs across eight categories, with GLB files, native GGG models, product references, dimensions and previews. Includes both knives from Retail expansion.",
    ],
    retail: [
      "Retail expansion",
      "mustard_squeeze_bottle",
      `${format(catalog.models.filter((m) => m.supplement === "retail expansion").length)} products including electronics, tools, groceries and lab bottles with GLB and GGG files, previews and dimensions.`,
    ],
    workbench: [
      "Workbench originals",
      "kestrel_twin_paddle_key",
      "Individually authored mechanisms with native joints, GLBs and previews.",
    ],
    refrigerators: [
      "Refrigerators",
      "refrigerator_french_door",
      "Ten articulated refrigerators with textured GLBs, native models, joint definitions and previews.",
    ],
    visuals: [
      "Base designs",
      "cabover_drop_side",
      `One GLB per design, with adjustable models at their default width. Includes ${format(catalog.designs.filter((m) => !m.supplement).length)} models and a CSV inventory.`,
    ],
    sizes: [
      "Additional widths",
      "jack_hand_plane_67mm",
      `${format(catalog.models.length - catalog.designs.length)} extra GLBs for ${format(catalog.designs.filter((model) => model.line).length)} adjustable designs. The default width is in Base designs.`,
    ],
    environments: [
      "Furnished environments",
      "studio_apartment",
      `${count("environment")} demonstrations with robots and cargo, individual GLB and GGG models and a JSON placement index. For a room without a robot, download it individually from Environments.`,
    ],
    everyday: [
      "Object sets",
      "wooden_railway",
      `${count("set")} assembled collections with individual visual and native models, plus a JSON layout index.`,
    ],
    catalog: [
      "Native catalog",
      "parallel_gripper",
      `Searchable preset and reference recipes for ra.ggg.Catalog. Install RoboAssets ${catalog.version} to resolve these recipes.`,
    ],
  };
  for (const pack of catalog.downloads) {
    if (pack.id.startsWith("workbench") && pack.cover && pack.count) {
      const number = pack.id.slice(9) || "01";
      packs[pack.id] = [
        "Workbench originals · " + number,
        pack.cover,
        format(pack.count) +
          " individually authored mechanisms with native joints, GLBs and previews.",
      ];
      continue;
    }
    if (!/^objects\d{2}$/.test(pack.id)) continue;
    const models = catalog.models.filter((m) => m.supplement === pack.id);
    const families = [
      ...new Set(models.map((m) => label(m.family.replace(/^captured_/, "")))),
    ];
    const credit = models[0].product
      ? "Scanned Objects by Google Research (© Google LLC, CC BY 4.0). Some scans show retail packaging."
      : "Poly Haven props (CC0). Artist credits in inventory.csv.";
    packs[pack.id] = [
      "Object library " + pack.id.slice(-2) + " · " + families.join(", "),
      models[0].name,
      models.length +
        " adapted models with textured GLBs and rigid GGG box proxies. " +
        credit,
    ];
  }
  return (
    <section className="downloads">
      <div className="library-head">
        <h1>Downloads</h1>
        <span className="version">RoboAssets {catalog.version}</span>
      </div>
      <p>
        These release packages include Active and{" "}
        <Link className="link-text" to={{ reuse: "extended" }}>
          Extended Models
        </Link>
        . To download active models individually, choose them in the{" "}
        <Link className="link-text" to={{}}>
          active library
        </Link>{" "}
        and export from Saved.
      </p>
      <p>
        <a className="link-text" href="/kitchens/tasks/">
          Kitchen gripper replays
        </a>{" "}
        · Watch seven recorded MuJoCo simulations or{" "}
        <a className="link-text" href="/kitchen-tasks.zip" download>
          download the models and trajectories (ZIP)
        </a>
        .
      </p>
      <div className="download-grid">
        <div className="archives">
          {catalog.downloads.map((pack) => {
            const [title, image, description] = packs[pack.id];
            return (
              <article key={pack.id} className="archive">
                <img
                  src={catalog.base + image + ".webp"}
                  alt=""
                  width="180"
                  height="130"
                />
                <div>
                  <h2>{title}</h2>
                  <p>{description}</p>
                  <div className="checksum">
                    <span>SHA-256</span>
                    <code title={pack.sha256}>{pack.sha256}</code>
                    <Copy
                      value={pack.sha256}
                      title={"Copy checksum for " + title}
                    />
                  </div>
                </div>
                <a
                  className="btn"
                  aria-label={`Download ${title} ZIP · ${format(pack.bytes / 1000000)} MB`}
                  href={catalog.base + pack.file}
                  download={pack.file}
                >
                  <Download size={17} />
                  ZIP · {format(pack.bytes / 1000000)} MB
                </a>
              </article>
            );
          })}
        </div>
        <aside className="guide">
          <h2>Everyday props</h2>
          <p>
            Open an <Link to={{ reuse: "props" }}>Extended prop</Link> for its
            pack of 45 rigid models, previews, source credits and estimated
            dimensions.
          </p>
          <hr />
          <h2>Construction parts</h2>
          <p>
            Open a <Link to={{ reuse: "construction" }}>construction part</Link>{" "}
            to download its pack of 200. The GLB includes the LDraw credits. The
            GGG contains the rigid box and grasp points.
          </p>
          <hr />
          <h2>Model origin</h2>
          <p>
            Created by RoboAssets means we built the geometry. A reference
            product identifies the object we modeled. Adapted models credit
            their original creators.
          </p>
          <p>
            See the catalog audit for individual credits and licenses. Saved
            ZIPs include origins in index.json.
          </p>
          <hr />
          <h2>File formats</h2>
          <h3>GLB</h3>
          <p>Visual meshes at rest. The glTF files use metres with Y up.</p>
          <h3>GGG</h3>
          <p>
            Native RoboAssets definitions include collision shapes, joint limits
            and interaction points. Individual downloads are self-contained.
          </p>
          <h3>JSON</h3>
          <p>
            Object names and poses in metres and radians. Layouts and GGG files
            use Z up.
          </p>
          <hr />
          <h3>Your own collection</h3>
          <p>
            Save models and layouts, then download them together from{" "}
            <Link to={{ section: "saved" }}>Saved</Link>.
          </p>
          <h3>Attribution</h3>
          <p>
            Credit RoboGoGoGo and contributors, link to the source and CC BY
            4.0, and indicate any changes. For the object library, retain the
            scan credits and source links in inventory.csv or
            object-sources.json.
          </p>
          <a
            href={repository + "/blob/main/LICENSING.md"}
            target="_blank"
            rel="noreferrer"
          >
            License details <ExternalLink size={13} />
          </a>
        </aside>
      </div>
    </section>
  );
}
