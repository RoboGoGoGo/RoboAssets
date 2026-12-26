// Mixed collections include passive accessories and retail boxes. An unknown SKU
// must stay unbound until its geometry has been checked.
import type { Spec, Device, State, Hardware } from "./devices.ts";
const models = new Map<string, Spec>();
function group(kind: Spec["kind"], ids: string[]) {
  for (const id of ids) {
    if (models.has(id)) throw Error("Duplicate electronic device " + id);
    models.set(id, { kind });
  }
}
group("label", ["label_maker", "pbr_label_maker"]);
group("phone", ["desk_phone"]);
group("checkout", ["card_terminal"]);
group("player", [
  "audio_player",
  "prop_boombox",
  "prop_cassette_player",
  "prop_portable_cassette_player",
]);
group("scanner", ["parcel_scanner", "pbr_barcode_scanner"]);
group("probe", [
  "digital_meter",
  "ikea_50618957",
  "ikea_70609396",
  "ikea_80100406",
  "light_meter",
  "prop_retro_multimeter",
]);
group("handset", ["radio_handset"]);
group("gamepad", [
  "drone_controller",
  "pbr_8bitdo_arcade_stick_purple",
  "pbr_8bitdo_gc_bluetooth_gamepad",
  "pbr_8bitdo_sn30_pro_2_4g_wireless_gamepad",
  "pbr_8bitdo_ultimate_3_mode_controller_rare_40th_annivers",
  "pbr_8bitdo_ultimate_3c_bluetooth_controller",
  "pbr_8bitdo_ultimate_3e_controller_for_xbox",
  "pbr_8bitdo_ultimate_mobile_gaming_controller_xbox_editio",
  "pbr_game_controller",
  "pocket_game",
  "prop_gamepad",
  "scan_blackblack_nintendo_3dsxl",
  "scan_blueblack_nintendo_3dsxl",
  "scan_nintendo_2ds_crimson_red",
  "scan_redblack_nintendo_3dsxl",
]);
group("charger", [
  "ikea_00559615",
  "ikea_10574470",
  "ikea_10604434",
  "ikea_10618445",
  "ikea_30618425",
  "ikea_50506525",
  "ikea_60442571",
  "ikea_60539182",
  "ikea_60618462",
  "ikea_90546690",
  "ikea_90555651",
  "ikea_90618432",
  "ikea_s49419647",
  "ikea_s89419631",
  "pbr_aukey_aivyo_swift_45w_gan_wall_charger_with_tft_smar",
  "pbr_aukey_cc_p4_pathfinder_mix_3_165w_fast_charging_car",
  "pbr_aukey_comet_slim_67w_pd_wall_charger_with_gan_techno",
  "pbr_aukey_magfusion_10000_10000mah_30w_magnetic_wireless",
  "pbr_aukey_magfusion_10000_30w_magnetic_wireless_charging",
  "pbr_aukey_magfusion_3_in_1_pro_plus_magnetic_wireless_ch",
  "pbr_aukey_magfusion_l_plus_foldable_2_in_1_magnetic_wire",
  "pbr_aukey_magfusion_l_qi2_2_in_1_foldable_magnetic_fast",
  "pbr_aukey_magfusion_vista_10000plus_qi2_2_magnetic_wirel",
  "pbr_aukey_pb_n83s_20w_10000mah_mini_power_bank",
  "pbr_aukey_qi2_2_magfusion_1x_magnetic_wireless_charger_l",
  "pbr_aukey_spark_reel_10000_hue_fast_charging_power_bank",
  "pbr_aukey_spark_vista_10000_fast_charging_power_bank_wit",
  "pbr_aukey_sprint_x_27_6k_140w_ultra_fast_charging_power",
  "pbr_aukey_swift_45w_pd_wall_charger_pa_f9t",
  "pbr_aukey_swivel_det_duo_20000_fast_charging_power_bank",
  "pbr_charging_pad",
  "pbr_satechi_100w_usb_c_pd_compact_gan_charger",
  "pbr_satechi_100w_usb_c_pd_wall_charger",
  "pbr_satechi_200w_usb_c_6_port_gan_charger",
  "pbr_satechi_3_in_1_foldable_wireless_charging_stand_with",
  "pbr_satechi_72w_type_c_pd_car_charger_adapter",
  "pbr_satechi_chargeview_140w_desktop_charger",
  "pbr_satechi_chargeview_240w_desktop_charger",
  "pbr_satechi_dock5_multi_device_charging_station",
  "pbr_satechi_duo_wireless_charger_power_stand",
  "pbr_satechi_onthego_45w_charger_with_60w_max",
  "pbr_satechi_qi2_trio_wireless_charging_pad",
  "pbr_satechi_usb_c_magnetic_charging_dock_for_apple_watch",
  "pbr_ugreen_300w_48000mah_power_bank_with_smart_digital_d",
  "pbr_ugreen_magflow_2_in_1_magnetic_wireless_charger_25w",
  "pbr_ugreen_magflow_2_in_1_magnetic_wireless_charger_25w_024027",
  "pbr_ugreen_magflow_3_in_1_magnetic_wireless_charger_25w",
  "pbr_ugreen_magflow_pro_qi2_25w_2_in_1_wireless_charger_w",
  "pbr_ugreen_magflow_pro_qi2_25w_magnetic_charger_with_coo",
  "pbr_ugreen_nexode_65w_3_port_charger_edisi_pop_mart_haci",
  "pbr_ugreen_nexode_air_usb_c_charger_45w_gan_foldable_plu",
  "pbr_usb_charger",
  "pbr_vastmarke_charging_stand",
  "power_adapter",
  "power_bank",
  "three_bay_charger",
]);
group("storage", [
  "exodia_usb_drive",
  "pbr_external_drive",
  "pbr_ugreen_5_bay_usb_c_raid_hard_drive_enclosure_100tb",
  "pbr_ugreen_80gbps_thunderbolt_5_m_2_nvme_ssd_enclosure",
  "pbr_ugreen_nasync_dxp2800_gt",
  "pbr_ugreen_nasync_dxp4800_gt",
  "samsung_t7_ssd",
  "scan_kingston_dt4000mr_g2_management_ready_usb_64gb",
  "scan_seagate_1tb_backup_plus_portable_drive_blue",
  "scan_seagate_1tb_backup_plus_portable_drive_for_mac",
  "scan_seagate_1tb_backup_plus_portable_drive_silver",
  "scan_seagate_1tb_wireless_plus_mobile_device_storage",
  "scan_seagate_3tb_central_shared_storage",
  "scan_seagate_archive_hdd_8_tb_internal_hard_drive_sata_6gbs_35_st8000as0002",
  "server_drive",
]);
group("flash", [
  "flash_unit",
  "pbr_camera_flash",
  "pbr_ulanzi_f16r_camera_flash_led_light",
  "pbr_ulanzi_ft16_ttl_camera_flash_led_light_sony_compatib",
  "pbr_ulanzi_kl01_mini_camera_flash_with_built_in_color_fi",
]);
group("recorder", [
  "condenser_microphone",
  "pbr_desk_microphone",
  "pbr_hyperx_quadcast_microphone",
  "pbr_hyperx_quadcast_s_usb_microphone_rgb_lighting",
  "pbr_hyperx_solocast_usb_microphone",
  "pbr_presonus_px_1_large_diaphragm_cardioid_condenser_mic",
  "vocal_microphone",
]);
group("audio", [
  "scan_logitech_ultimate_ears_boom_wireless_speaker_night_black",
  "graphic_equalizer",
  "headphones",
  "ikea_30619585",
  "ikea_40605856",
  "ikea_50646856",
  "ikea_70605893",
  "ikea_80605034",
  "ikea_80606991",
  "mixing_console",
  "pbr_blomprakt_horn_speaker",
  "pbr_bluetooth_speaker",
  "pbr_edifier_au4_compact_bluetooth_speaker",
  "pbr_edifier_es20_portable_bluetooth_speaker",
  "pbr_edifier_es300_tabletop_wireless_speaker",
  "pbr_edifier_mr4_5_bi_amped_studio_monitor",
  "pbr_edifier_mr5_tri_amped_powered_studio_monitor_speaker",
  "pbr_edifier_qs30_pc_speaker_with_quality_sound_and_splen",
  "pbr_edifier_r1855db_active_2_0_bluetooth_bookshelf_speak",
  "pbr_edifier_s1000db_hi_fi_2_0_active_bookshelf_speakers",
  "pbr_edifier_s2000pro_bookshelf_studio_monitor_speakers",
  "pbr_edifier_s300_tabletop_wireless_speaker",
  "pbr_edifier_s880db_mkii_2_0_active_hi_fi_speaker",
  "pbr_headphones",
  "pbr_jlab_go_party_portable_bluetooth_speaker_black_2_pac",
  "pbr_jlab_go_work_wireless_on_ear_headset_black",
  "pbr_jlab_go_work_wireless_on_ear_headset_gen_3_2027_blac",
  "pbr_jlab_jbuds_lux_anc_birmingham_bowl_limited_edition_h",
  "pbr_jlab_jbuds_lux_anc_headphones_navy",
  "pbr_jlab_jbuds_lux_anc_jelle_headphones_royal_caviar",
  "pbr_jlab_jbuds_party_portable_bluetooth_speaker_navy",
  "pbr_jlab_midnight_wireless_gaming_headset_black",
  "pbr_jlab_mrbeast_wired_gaming_headset_black",
  "pbr_jlab_star_spangled_jbuds_lux_anc_headphones",
  "pbr_jlab_studio_2_wireless_on_ear_headphones_black",
  "pbr_kallsup_cube_speaker",
  "pbr_kulglass_lamp_speaker",
  "pbr_nattbad_speaker",
  "pbr_presonus_air_xd_sub_15_1_x_15_active_extended_defini",
  "pbr_presonus_audiobox_itwo",
  "pbr_presonus_audiobox_usb_96_black",
  "pbr_presonus_audiobox_usb_96_blue",
  "pbr_presonus_eris_e66_studio_monitor",
  "pbr_presonus_eris_sub8_studio_subwoofer",
  "pbr_presonus_eris_sub_8bt",
  "pbr_presonus_monitor_station",
  "pbr_presonus_quantum_2",
  "pbr_presonus_r80_studio_monitor",
  "pbr_presonus_r80_v2_studio_monitor",
  "pbr_presonus_revelator_io24",
  "pbr_presonus_studio_1810",
  "pbr_presonus_studio_26c",
  "pbr_presonus_studio_68c",
  "pbr_presonus_studiolive_se_16_digital_console_mixer",
  "pbr_presonus_studiolive_se_16r_digital_rack_mixer",
  "pbr_presonus_studiolive_se_24_digital_console_mixer",
  "pbr_presonus_studiolive_se_24r_digital_rack_mixer",
  "pbr_presonus_studiolive_series_iii_16_digital_console_mi",
  "pbr_vappeby_lantern_speaker",
  "pbr_vappeby_shower_speaker",
  "pbr_wireless_earbuds",
  "prop_megaphone_01",
  "rack_amplifier",
  "scan_jbl_charge_speaker_portable_wireless_wired_green",
  "scan_razer_kraken_pro_headset_full_size_black",
  "stereo_compressor",
  "studio_monitor",
  "valve_preamp",
]);
group("remote", [
  "ikea_20620056",
  "ikea_70617457",
  "ikea_70617891",
  "ikea_80617876",
  "ikea_80617904",
  "pbr_edifier_remote_rc13d_remote_control_for_r1380db",
  "pbr_edifier_remote_rc20f_remote_for_s2000pro",
  "roku_voice_remote",
  "streaming_remote",
  "television_remote",
]);
group("thermostat", ["climate_remote"]);
group("screen", [
  "ipad_a16",
  "iphone_15",
  "iphone_15_plus",
  "iphone_16",
  "iphone_16_plus",
  "monitor",
  "pbr_hyperx_omen_23_8_inch_fhd_144hz_gaming_monitor_omen",
  "pbr_hyperx_omen_27_inch_uhd_fhd_160hz_320hz_dual_mode_ga",
  "pbr_hyperx_omen_34_inch_wqhd_180hz_curved_gaming_monitor",
  "pbr_hyperx_omen_by_hp_31_5_inch_qhd_165hz_gaming_monitor",
  "pbr_hyperx_omen_by_hp_31_5_inch_uhd_144hz_smart_gaming_m",
  "pbr_hyperx_omen_oled_34_inch_wqhd_360hz_gaming_monitor_o",
  "pbr_monitor",
  "pbr_vr_headset",
  "prop_television_01",
  "prop_television_02",
  "reading_tablet",
  "scan_hp_1800_tablet_8gb_7",
]);
group("network", [
  "pbr_aukey_uh_cuh06_officedok_5_in_1_usb_hub_adapter",
  "pbr_satechi_4_port_usb_c_hub_with_power_delivery",
  "pbr_satechi_aluminum_type_c_clamp_hub_pro",
  "pbr_satechi_dual_usb_c_hub_for_surface_pro",
  "pbr_satechi_extendview_usb4_dual_hdmi_multiport_adapter",
  "pbr_satechi_mac_mini_m6_m5_pro_m4_stand_hub_with_ssd_enc",
  "pbr_satechi_pro_hub_slim",
  "pbr_satechi_thunderbolt_4_docking_station_with_displayli",
  "pbr_satechi_thunderbolt_4_multimedia_pro_dock",
  "pbr_satechi_thunderbolt_5_cubedock_with_ssd_enclosure",
  "pbr_satechi_type_c_2_in_1_usb_hub_with_ethernet",
  "pbr_satechi_usb_c_combo_hub_for_desktop",
  "pbr_satechi_usb_c_monitor_stand_hub_xl",
  "pbr_satechi_usb_c_multimedia_adapter_m1",
  "pbr_satechi_usb_c_snap_hub",
  "pbr_ugreen_16_in_1_docking_station_for_4_monitors",
  "pbr_ugreen_revodok_7_in_1_usb_c_hub_4k_hdmi_100w_chargin",
  "pbr_ugreen_revodok_maxidok_10_in_1_thunderbolt_5_docking",
  "pbr_ugreen_revodok_maxidok_17_in_1_thunderbolt_5_docking",
  "pbr_wireless_router",
  "startech_hb30a4aib",
  "startech_st4300mini",
  "startech_st7202usbgb",
  "startech_st73007ua",
]);
group("tracker", [
  "airtag_tracker",
  "pbr_satechi_findall_magnetic_wallet_stand",
]);
group("keyboard", [
  "laptop",
  "pbr_jlab_midnight_tkl_wired_mechanical_gaming_keyboard_b",
  "pbr_jlab_nightfall_full_size_wired_gaming_keyboard_black",
  "pbr_laptop",
  "pbr_mechanical_keyboard",
  "pbr_satechi_slim_lx3_wired_keyboard",
  "pbr_satechi_slim_x3_bluetooth_backlit_keyboard",
  "pbr_satechi_sm3_slim_mechanical_backlit_bluetooth_keyboa",
  "prop_classic_laptop",
  "scan_kanex_multisync_wireless_keyboard",
  "scan_lenovo_yoga_2_11",
  "scan_razer_blackwidow_stealth_2014_keyboard",
  "scan_razer_blackwidow_tournament_edition_keyboard",
  "scan_razer_blackwidow_ultimate_2014_mechanical_gaming_keyboard",
  "scan_travel_mate_p_series_notebook",
]);
group("mouse", [
  "pbr_ergonomic_mouse",
  "pbr_jlab_midnight_wireless_gaming_mouse_black",
  "pbr_jlab_nightfall_wireless_gaming_mouse_black",
  "pbr_keychron_bm27_wireless_ergonomic_mouse",
  "pbr_keychron_m8_he_8k_wireless_mouse",
  "pbr_satechi_c1_usb_c_wired_mouse",
  "pbr_satechi_m1_bluetooth_mouse",
  "pbr_satechi_onthego_bluetooth_mouse",
  "pbr_satechi_slim_ex_wireless_mouse",
  "pbr_ugreen_dikey_kablosuz_mouse_2_4g_siyah",
  "pbr_ugreen_ergonomik_kablosuz_mouse_2_4g",
  "scan_razer_abyssus_ambidextrous_gaming_mouse",
  "scan_razer_naga_mmo_gaming_mouse",
  "scan_razer_taipan_black_ambidextrous_gaming_mouse",
  "scan_razer_taipan_white_ambidextrous_gaming_mouse",
]);
group("camera", [
  "pbr_action_camera",
  "pbr_dslr_camera",
  "pbr_ugreen_4k_webcam_for_pc_ultra_hd_1080p_60fps_web_cam",
  "pbr_webcam",
  "prop_camera_01",
  "prop_security_camera_01",
  "prop_security_camera_02",
]);
group("printer", [
  "pbr_laser_printer",
  "scan_fujifilm_instax_share_sp1_10_photos",
]);
group("clock", [
  "ikea_10575064",
  "ikea_20636123",
  "ikea_30557078",
  "ikea_60540864",
  "ikea_60620460",
  "ikea_70620469",
  "ikea_70636125",
  "ikea_90601709",
  "ikea_90615344",
  "pbr_bravur_railway_clock",
  "pbr_flodkrafta_ribbon_clock",
  "pbr_ikea_ps_1995_keyhole_clock",
  "pbr_ikea_ps_2026_pipe_clock",
  "pbr_klockis_cube_clock",
  "pbr_kupong_bridge_clock",
  "pbr_kuttersmycke_pendant_clock",
  "pbr_ljungpipare_speech_clock",
  "pbr_pugg_chrome_clock",
  "pbr_rodbena_weather_clock",
  "pbr_rodstrafse_pill_clock",
  "pbr_rotblota_wire_clock",
  "pbr_skarig_midnight_clock",
  "pbr_skogssvala_oak_clock",
  "pbr_smartwatch",
  "pbr_svartgok_cork_clock",
  "pbr_tallsparv_numeral_clock",
  "pbr_tjinga_dial_alarm",
  "prop_alarm_clock_01",
  "prop_digital_wrist_watch",
  "prop_mantel_clock_01",
  "prop_pocket_watch",
  "prop_vintage_pocket_watch",
  "scan_crosley_alarm_clock_vintage_metal",
]);
group("fan", ["ikea_s29471330", "pbr_starkvind_purifier"]);
group("alarm", ["ikea_50617769", "ikea_60617641", "prop_fire_alarm"]);
group("light", [
  "ikea_00262657",
  "ikea_00323887",
  "ikea_00399735",
  "ikea_00469120",
  "ikea_00514373",
  "ikea_00564198",
  "ikea_00567564",
  "ikea_00585921",
  "ikea_00592634",
  "ikea_00595656",
  "ikea_00618808",
  "ikea_00637487",
  "ikea_10309206",
  "ikea_10331392",
  "ikea_10464283",
  "ikea_10516786",
  "ikea_20110903",
  "ikea_20449895",
  "ikea_20459846",
  "ikea_20498013",
  "ikea_20564178",
  "ikea_20651019",
  "ikea_30408309",
  "ikea_30431649",
  "ikea_30455664",
  "ikea_30577632",
  "ikea_40297495",
  "ikea_40437684",
  "ikea_40477750",
  "ikea_40494349",
  "ikea_40542430",
  "ikea_40578457",
  "ikea_40594612",
  "ikea_50577612",
  "ikea_50597785",
  "ikea_50601240",
  "ikea_50614148",
  "ikea_50635476",
  "ikea_50638597",
  "ikea_50645611",
  "ikea_60146764",
  "ikea_60321324",
  "ikea_60337706",
  "ikea_60357916",
  "ikea_60424794",
  "ikea_60464049",
  "ikea_60489813",
  "ikea_60592990",
  "ikea_60595677",
  "ikea_60608509",
  "ikea_60633269",
  "ikea_60639756",
  "ikea_70431614",
  "ikea_70437814",
  "ikea_70459716",
  "ikea_70486395",
  "ikea_70524444",
  "ikea_70542160",
  "ikea_70594842",
  "ikea_70599463",
  "ikea_80514171",
  "ikea_80520935",
  "ikea_80552318",
  "ikea_80563581",
  "ikea_80601291",
  "ikea_80613524",
  "ikea_80624301",
  "ikea_80632546",
  "ikea_80642461",
  "ikea_90359773",
  "ikea_90399726",
  "ikea_90525150",
  "ikea_90541536",
  "ikea_90586959",
  "ikea_90615155",
  "ikea_s29388128",
  "ikea_s29618167",
  "ikea_s29626902",
  "ikea_s29654971",
  "ikea_s59387448",
  "ikea_s59387542",
  "ikea_s59625406",
  "ikea_s79392608",
  "pbr_akterspring_fluted_lamp",
  "pbr_arstid_pleated_lamp",
  "pbr_barometer_brass_track",
  "pbr_blasverk_twin_pendant",
  "pbr_brunbage_organizer_lamp",
  "pbr_bunkeflo_collar_pendant",
  "pbr_dejsa_opal_lamp",
  "pbr_dykarklocka_stepped_pendant",
  "pbr_evedal_marble_lamp",
  "pbr_fado_globe",
  "pbr_grono_box_lamp",
  "pbr_gullsudare_paper_orb",
  "pbr_halgatt_ceramic_lamp",
  "pbr_hogvind_cluster_pendant",
  "pbr_hogvind_glass_lamp",
  "pbr_kattarp_framed_ceiling",
  "pbr_kranbalk_globe_ceiling",
  "pbr_lanespelare_ring_light",
  "pbr_lauters_floor_lamp",
  "pbr_melodi_cone_lamp",
  "pbr_misterhult_lattice_pendant",
  "pbr_mudderverk_dome_pendant",
  "pbr_narrkolv_basket_pendant",
  "pbr_navlinge_flex_lamp",
  "pbr_nosund_spiral_lamp",
  "pbr_nymane_charging_lamp",
  "pbr_ps_portable_lamp",
  "pbr_ranarp_brass_pendant",
  "pbr_ranarp_reading_lamp",
  "pbr_risbyn_rice_pendant",
  "pbr_rodflik_arch_lamp",
  "pbr_rodflik_bell_pendant",
  "pbr_simrishamn_globe_tree",
  "pbr_sinnerlig_cane_pendant",
  "pbr_skurup_enamel_pendant",
  "pbr_skurup_triple_spot",
  "pbr_solklint_flush_lamp",
  "pbr_solklint_ribbed_pendant",
  "pbr_spetsboj_tube_lamp",
  "pbr_stockholm_2025_pleat_pendant",
  "pbr_stockholm_textile_lamp",
  "pbr_storsegel_tripod_lamp",
  "pbr_svallet_work_lamp",
  "pbr_tertial_spring_lamp",
  "pbr_tokabo_mushroom",
  "pbr_trubbrufse_drum_lamp",
  "pbr_tvarfot_bedside_lamp",
  "pbr_ulanzi_100w_cob_portable_fill_light_with_condenser_l",
  "pbr_ulanzi_c10_rgb_pocket_power_10w_rgb_video_light",
  "pbr_ulanzi_l023_40w_pro_portable_led_video_light",
  "pbr_ulanzi_lm24_quick_release_mini_fill_light_ii_for_act",
  "pbr_ulanzi_pl25_25w_high_power_pocket_light",
  "pbr_ulanzi_vl120_rgb_led_video_light_2495",
  "pbr_varptross_bamboo_lamp",
  "pbr_varptross_linear_pendant",
  "pbr_zebrasav_cone_pendant",
  "prop_desk_lamp_arm_01",
  "prop_lightbulb_01",
  "prop_lightbulb_led",
  "prop_portable_searchlight",
  "prop_security_light",
  "prop_signal_flashlight",
  "prop_vintage_flashlight",
]);
group("styler", [
  "scan_remington_1_12_inch_hair_straightener",
  "scan_remington_tstudio_silk_ceramic_hair_straightener_2_inch_floating_plates",
]);
group("dryer", ["scan_remington_tstudio_hair_dryer"]);
group("activity", ["scan_jawbone_up24_wireless_activity_tracker_pink_coral_l"]);
group("outlet", [
  "ikea_00086428",
  "ikea_10280825",
  "ikea_20640479",
  "ikea_30409587",
  "ikea_70085345",
  "ikea_70086401",
  "ikea_70624740",
  "ikea_70640467",
  "ikea_90622066",
]);
group("scale", ["ikea_40480494"]);
const families: Record<string, Spec["kind"]> = {
  speakers: "audio",
  sound_systems: "audio",
  loudspeakers: "audio",
  instrument_amplifiers: "audio",
  audio_processors: "audio",
  studio_audio: "audio",
  portable_stereos: "player",
  portable_receivers: "radio",
  radios: "radio",
  scales: "scale",
  photographic_cameras: "camera",
  flashlights: "light",
  led_worklights: "light",
  task_lamps: "light",
  projection_units: "projector",
  portable_projectors: "projector",
  usb_hubs: "network",
  network_hardware: "network",
  rack_switches: "network",
  power_strips: "outlet",
  battery_chargers: "charger",
  graphics_tablets: "drawing",
  midi_controllers: "notes",
  studio_keyboards: "notes",
  record_decks: "deck",
  air_circulators: "fan",
  field_meters: "probe",
  bench_instruments: "probe",
  lab_instruments: "probe",
  checkout_displays: "checkout",
};
export function electronics(name: string, family: string): Spec | undefined {
  const model = models.get(name);
  if (model) return model;
  if (!Object.hasOwn(families, family)) return;
  if (family === "lab_instruments" && name.endsWith("_process_timer"))
    return { kind: "timer" };
  if (family === "audio_processors" && name.endsWith("_field_recorder"))
    return { kind: "recorder" };
  if (family === "audio_processors" && name.endsWith("_drum_machine"))
    return { kind: "notes" };
  if (["drum_machine", "sampler_pad", "synth_module"].includes(name))
    return { kind: "notes" };
  return { kind: families[family] };
}

const volume = ["Volume −", "Volume +", "Mute"];
const digits = [..."1234567890"];
const controls = {
  audio: ["Power on", "Stop", ...volume],
  player: ["Play", "Stop", "Previous", "Next", ...volume],
  recorder: ["Record", "Stop", "Discard"],
  deck: ["Play", "Stop", "33 rpm", "45 rpm"],
  remote: ["Power on", "Stop", ...volume, "Input"],
  screen: ["Power on", "Stop", "Next", "Previous", "Dim", "Brighten"],
  projector: ["Power on", "Stop", "Input", "Dim", "Brighten"],
  thermostat: ["Power on", "Stop", "Cooler", "Warmer"],
  charger: ["Connect", "Stop", "New battery"],
  outlet: ["Power on", "Stop", "Connect load", "Remove load"],
  storage: ["Mount", "Stop", "Write block", "Read block"],
  network: [
    "Connect",
    "Stop",
    "Send packet",
    "Disconnect cable",
    "Reconnect cable",
  ],
  fan: ["Run fan", "Stop", "Faster", "Slower"],
  dryer: ["Run fan", "Stop", "Faster", "Slower", "Heat"],
  styler: ["Heat", "Stop", "Cooler", "Warmer"],
  flash: ["Fire", "Stop"],
  clock: ["Start clock", "Stop", "+1 hour", "+1 minute"],
  handset: ["Channel +", "Channel −", "Call"],
  alarm: ["Trigger", "Silence", "Reset"],
  tracker: ["Locate", "Stop", "Mark found"],
  activity: ["Walk", "Stop", "Clear"],
  drawing: ["Stroke", "Undo", "Clear"],
  probe: ["Measure", "Stop", "Sample", "HOLD", "REL", "MAX"],
  gamepad: ["Left", "Right", "A", "B", "X", "Y"],
  notes: ["Octave −", "Octave +", "Release"],
  printer: ["Print", "Stop", "Add page", "Clear queue"],
  scanner: ["Scan", "Clear"],
  phone: [...digits, "*", "#", "Call", "End", "DEL", "Clear"],
  label: ["Print", "DEL", "Clear"],
  checkout: [...digits, "OK", "DEL", "Clear"],
};
export type ElectronicKind = keyof typeof controls;
type Add = (key: string, part?: string) => void;
export function electronicStart(kind: Spec["kind"]) {
  switch (kind) {
    case "recorder":
      return "Record";
    case "deck":
    case "player":
      return "Play";
    case "charger":
    case "network":
      return "Connect";
    case "storage":
      return "Mount";
    case "fan":
    case "dryer":
      return "Run fan";
    case "flash":
      return "Fire";
    case "styler":
      return "Heat";
    case "probe":
      return "Measure";
    case "clock":
      return "Start clock";
    case "tracker":
      return "Locate";
    case "activity":
      return "Walk";
    case "printer":
      return "Print";
  }
}
// The older generators assign ordinal names. Identify repeated switch banks by
// their dimensions in the native (unscaled) packet, never by material colour.
function bindBanks(
  family: string,
  kind: Spec["kind"],
  parts: Hardware["parts"],
  add: Add,
) {
  const sized = (w: number | null, d: number | null, h: number | null) =>
    parts.filter(
      (p) =>
        p.size?.length === 3 &&
        [w, d, h].every(
          (mm, i) => mm === null || Math.abs(p.size![i] * 1000 - mm) < 0.01,
        ),
    );
  function row(nodes: Hardware["parts"], actions: string[]) {
    nodes.slice(0, actions.length).forEach((p, i) => add(actions[i], p.name));
  }
  const levels = ["Power on", "Volume −", "Volume +", "Mute"];
  const sample = ["Measure", "Sample", "HOLD", "REL", "MAX"];
  switch (family) {
    case "portable_receivers":
      row(sized(10, 18, 9), ["Power on", "Tune −", "Tune +", "Stop"]);
      row(
        sized(null, 15, null).filter((p) => p.name.startsWith("cylinder_")),
        ["Tune +", "Tune −"],
      );
      break;
    case "lab_instruments":
      row(
        sized(null, 15, null).filter((p) => p.name.startsWith("cylinder_")),
        kind === "timer"
          ? ["+1 s", "Start", "Clear"]
          : ["Sample", "HOLD", "REL"],
      );
      break;
    case "field_meters":
      row(sized(null, 9, 4), sample);
      break;
    case "bench_instruments":
      row(sized(11, 5, 8), ["Measure", "HOLD", "REL"]);
      row(sized(23, 22, 23), ["Sample", "MAX"]);
      break;
    case "instrument_amplifiers":
      row(sized(22, 10, 22), levels);
      break;
    case "portable_stereos":
      row(sized(22, 33, 19), ["Previous", "Play", "Stop", "Next", ...volume]);
      break;
    case "studio_audio":
    case "audio_processors": {
      const pads =
        family === "studio_audio" ? sized(null, 15, 4) : sized(24, 22, 8);
      if (kind === "notes")
        pads.forEach((p, i) => add("Key " + (i + 1), p.name));
      else if (kind === "recorder") row(sized(16, 16, 13), ["Record", "Stop"]);
      else row(pads.length ? pads : sized(16, 16, 13), levels);
      break;
    }
    case "personal_electronics":
      if (kind === "recorder") add("Record", "cylinder_8");
      if (kind === "audio") {
        // The desktop amps, interfaces and party speakers have different fascia.
        if (parts.length === 8 && parts[3].name === "cylinder_3")
          row(parts.slice(3), levels);
        if (parts.length === 9 && parts[4].name === "box_4")
          row(parts.slice(5), levels);
        if (parts.length === 23 && parts[12].name === "cylinder_12") {
          row([parts[12], parts[14], parts[16]], volume);
          row([parts[13], parts[15], parts[17]], volume);
        }
      }
      break;
  }
}

export function bindElectronics(
  name: string,
  family: string,
  kind: Spec["kind"],
  hw: Hardware,
  add: Add,
) {
  const parts = hw.parts.filter((p) => p.visible);
  bindBanks(family, kind, parts, add);
  if (Object.hasOwn(controls, kind)) {
    for (const action of controls[kind as ElectronicKind]) add(action);
  }
  if (
    ["phone", "checkout", "label", "scanner", "probe", "handset"].includes(kind)
  ) {
    for (const m of hw.markings ?? []) {
      if (!m.part.startsWith("key_") || !m.text) continue;
      let k = m.text;
      if (k === "CLR" || k === "X") k = kind === "label" ? k : "Clear";
      if (k === "OK" && kind !== "checkout")
        k = kind === "label" ? "Print" : "Scan";
      if (kind === "handset") k = "Channel " + k;
      add(k, m.part);
    }
  }
  if (kind === "light") {
    if (name === "ikea_s29654971")
      for (const tone of ["Warm white", "Cool white", "Blue", "Rose"])
        add(tone);
    add("Dim");
    add("Brighten");
  }
  if (kind === "gamepad") {
    if (name === "pbr_game_controller")
      [..."BYXA"].forEach((k, i) => {
        add(k, "box_" + (22 + 2 * i));
        add(k, "cylinder_" + (21 + 2 * i));
      });
    else if (name.startsWith("pbr_8bitdo_"))
      [..."AXYB"].forEach((k, i) =>
        add(k, "cylinder_" + ((name.includes("arcade") ? 5 : 7) + i)),
      );
    else if (name === "pocket_game") {
      add("A", "a");
      add("B", "b");
    }
  }
  if (kind === "notes") {
    // The stock keybed puts the white keys first. The studio generator
    // interleaves both colours. Order by the key centre in either case.
    const keys = parts
      .filter(
        (p) =>
          p.center &&
          p.size &&
          (family === "studio_keyboards"
            ? p.name.startsWith("box_") &&
              Math.abs(p.size[2] - 0.02) < 1e-6 &&
              p.center[1] < 0
            : family === "midi_controllers" &&
              p.name.startsWith("body_") &&
              p.center[1] < 0 &&
              p.size[0] < parts[0].size![0] * 0.18),
      )
      .sort((a, b) => a.center![0] - b.center![0]);
    for (let i = 0; i < (keys.length || 12); i++)
      add("Key " + (i + 1), keys[i]?.name);
  }
  if (kind === "keyboard") {
    if (name === "pbr_mechanical_keyboard" || name === "pbr_laptop") {
      const layout =
        "Ctrl Fn Alt Cmd Space Alt Ctrl < ^ v > ⇧ Z X C V B N M , . / ⇧ Caps A S D F G H J K L ; ' ↵ Tab Q W E R T Y U I O P [ ] | ` 1 2 3 4 5 6 7 8 9 0 - = Backspace Esc F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 del";
      layout
        .split(" ")
        .forEach((k, i) =>
          add(k, "box_" + (i + (name === "pbr_laptop" ? 3 : 2))),
        );
    } else if (family === "personal_electronics") {
      // The daily keyboard uses blank caps with a small bar on each cap.
      const rows = [
        "Ctrl Fn Alt Space - - - - - Alt Ctrl ← ↓ ↑ → 0 . ↵",
        "⇧ Z X C V B N M , . / ⇧ End 1 2 3 + ↵",
        "Caps A S D F G H J K L ; ' ↵ 4 5 6 + ↵",
        "Tab Q W E R T Y U I O P [ ] 7 8 9 * /",
        "` 1 2 3 4 5 6 7 8 9 0 - = Backspace Home End del Insert",
        "Esc F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 del Home End Insert Pause",
      ];
      let index = 1;
      for (let c = 0; c < (name.includes("tkl") ? 15 : 18); c++)
        for (let r = 0; r < 6; r++) {
          if (r === 0 && c > 3 && c < 9) continue;
          const k = rows[r].split(" ")[c];
          add(k, "box_" + index++);
          if (k !== "Space") add(k, "box_" + index++);
        }
    }
  }
  if (kind === "mouse" && family === "personal_electronics") {
    const wheel =
      name.includes("bm27") || name.includes("dikey")
        ? 4
        : name.includes("onthego")
          ? 9
          : name.includes("midnight")
            ? 14
            : name.includes("nightfall") || name.includes("ergonomik")
              ? 13
              : 11;
    add("Scroll", "sculpt_" + wheel);
  }
  if (family === "photographic_cameras") {
    add("Capture", "cylinder_9");
    add("Flash", "cylinder_6");
  }
  if (family === "power_strips") add("Power on", "target");
  if (family === "graphics_tablets") add("Stroke", "target");
  if (family === "usb_hubs" || name.startsWith("startech_"))
    add("Connect", "target");
  if (family === "portable_projectors") add("Power on", "target");
  if (family === "checkout_displays") add("OK", "box_3");
  if (name === "pbr_label_maker") {
    ["-.:/0<>+=", "ZXCVBNM?!", "ASDFGHJKL", "QWERTYUIO", "123456789"].forEach(
      (row, r) => [...row].forEach((k, i) => add(k, "box_" + (3 + i * 5 + r))),
    );
    add("Print", "cylinder_48");
  }
  // Laser markings are separate nodes on the remotes. Bind both surfaces.
  if (name.startsWith("pbr_edifier_remote_")) {
    const long = name.includes("rc20");
    if (long) {
      [
        "Power on",
        "OPT",
        "PC",
        "MONITOR",
        "CLASSIC",
        "Mute",
        "COX",
        "AUX",
        "DYNAMIC",
        "VOCAL",
      ].forEach((k, i) => {
        add(k, "box_" + (4 + i * 2));
        add(k, "box_" + (5 + i * 2));
      });
    } else {
      for (const id of ["sculpt_2", "turn_3", "box_4"]) add("Power on", id);
      ["LINE 1", "LINE 2", "COAX", "OPT", "BT", "Mute"].forEach((k, i) => {
        add(k, "sculpt_" + (6 + i * 3));
        add(k, "box_" + (7 + i * 3));
      });
    }
    ["Volume +", "Volume −", "Previous", "Next", "Pause"].forEach((k, i) =>
      add(k, "box_" + ((long ? 28 : 27) + i)),
    );
    add("Pause", long ? "sculpt_27" : "sculpt_26");
  }
  // Charging surfaces from charge_stands.py. Each task tracks a single load.
  const pads: Record<string, number[]> = {
    pbr_satechi_3_in_1_foldable_wireless_charging_stand_with: [3, 9, 12],
    pbr_satechi_qi2_trio_wireless_charging_pad: [1, 5, 8],
    pbr_satechi_duo_wireless_charger_power_stand: [4, 7, 8, 9, 10],
    pbr_satechi_dock5_multi_device_charging_station: [38],
    pbr_satechi_usb_c_magnetic_charging_dock_for_apple_watch: [3, 4],
    pbr_ugreen_magflow_2_in_1_magnetic_wireless_charger_25w: [3, 4, 5, 7],
    pbr_ugreen_magflow_3_in_1_magnetic_wireless_charger_25w: [3, 4, 5, 7, 10],
    pbr_ugreen_magflow_2_in_1_magnetic_wireless_charger_25w_024027: [7, 8, 9],
    pbr_ugreen_magflow_pro_qi2_25w_2_in_1_wireless_charger_w: [64, 65],
    pbr_aukey_magfusion_vista_10000plus_qi2_2_magnetic_wirel: [1, 2],
    pbr_aukey_qi2_2_magfusion_1x_magnetic_wireless_charger_l: [4, 5],
    pbr_aukey_magfusion_l_qi2_2_in_1_foldable_magnetic_fast: [7, 8, 9],
    pbr_aukey_magfusion_l_plus_foldable_2_in_1_magnetic_wire: [8, 9],
    pbr_aukey_magfusion_3_in_1_pro_plus_magnetic_wireless_ch: [60, 61, 64],
  };
  for (const i of pads[name] ?? []) add("Connect", "sculpt_" + i);
  if (family === "projection_units") {
    const buttons = parts.filter(
      (p) =>
        p.name.startsWith("cylinder_") &&
        p.size &&
        Math.abs(p.size[2] - 0.012) < 1e-5 &&
        p.center![2] > 0.025,
    );
    buttons
      .slice(0, 4)
      .forEach((p, i) =>
        add(["Power on", "Input", "Dim", "Brighten"][i], p.name),
      );
  }
  if (family === "record_decks") add("Play", "cylinder_8");
  if (family === "air_circulators") add("Run fan", "cylinder_2");
  const bindings: Record<string, Record<string, string>> = {
    pbr_action_camera: { cylinder_15: "Capture" },
    pbr_dslr_camera: { cylinder_17: "Capture" },
    pbr_ergonomic_mouse: { cylinder_3: "Scroll", turn_4: "Scroll" },
    pbr_barcode_scanner: { box_9: "Scan" },
    pbr_laser_printer: {
      cylinder_18: "Print",
      cylinder_19: "Add page",
      cylinder_20: "Stop",
      cylinder_21: "Clear queue",
    },
    parcel_scanner: { window: "Scan" },
    audio_player: { select: "Play" },
    radio_handset: { call: "Call" },
    digital_meter: { dial: "Measure" },
    monitor: { led: "Power on" },
    pbr_monitor: { cylinder_6: "Power on" },
  };
  for (const [part, key] of Object.entries(bindings[name] ?? {}))
    add(key, part);
}

// These are deterministic task inputs. No access to host devices or services.
export function electronicPress(d: Device, s: State, k: string) {
  if (!Object.hasOwn(controls, d.kind) && d.kind !== "light") return false;
  const step = (v: number, inc: number, max = 100) =>
    Math.max(0, Math.min(max, v + inc));
  if (k === d.start) {
    if (d.id === "oriole_darkroom_safelight") s.tone = "Safelight";
    if (d.kind === "charger" && s.value >= 100) s.message = "Replace battery";
    else if (d.kind === "printer" && !s.queue) s.message = "Queue empty";
    else {
      if (
        !s.running &&
        !["clock", "player", "recorder", "deck", "activity"].includes(d.kind)
      )
        s.elapsed = 0;
      s.running = true;
      if (d.kind === "network") s.connected = true;
    }
    return true;
  }
  if (k === "Brighten" || k === "Dim")
    s.brightness = step(s.brightness, k === "Dim" ? -25 : 25) || 25;
  else if (d.kind === "light") s.tone = k;
  else if (k === "Volume +" || k === "Volume −")
    s.volume = step(s.volume, k === "Volume +" ? 5 : -5);
  else if (k === "Mute") s.muted = !s.muted;
  else if (k === "Input") {
    s.source = "";
    s.channel = (s.channel + 1) % 3;
  } else if (k === "Pause") s.paused = !s.paused;
  else if (d.kind === "remote" && !["Previous", "Next"].includes(k)) {
    if (["MONITOR", "CLASSIC", "DYNAMIC", "VOCAL"].includes(k)) s.mode = k;
    else s.source = k;
  } else if (k === "Previous" || k === "Next") {
    s.channel = (s.channel + (k === "Next" ? 1 : 11)) % 12;
    s.elapsed = 0;
  } else if (k === "Faster" || k === "Slower")
    s.level = step(s.level, k === "Faster" ? 1 : -1, 3) || 1;
  else if (k === "Warmer" || k === "Cooler")
    s.level = step(s.level, k === "Warmer" ? 1 : -1, 12);
  else if (k === "Heat") s.shift = !s.shift;
  else if (k === "New battery") {
    s.running = false;
    s.value = 0;
    s.elapsed = 0;
  } else if (k === "Connect load" || k === "Remove load")
    s.value = step(s.value, k === "Connect load" ? 1 : -1, 1);
  else if (k === "Read block" || k === "Write block") {
    if (!s.running) s.message = "Mount first";
    else if (k === "Write block") s.value++;
    else if (!s.value) s.message = "Empty drive";
    else s.memory = s.value;
  } else if (k === "Disconnect cable" || k === "Reconnect cable")
    s.connected = k === "Reconnect cable";
  else if (k === "Send packet") {
    if (s.running && s.connected) s.value++;
    else s.message = "Link down";
  } else if (k === "Discard") {
    s.running = false;
    s.elapsed = 0;
  } else if (k.endsWith(" rpm")) s.value = parseInt(k);
  else if (k === "+1 hour" || k === "+1 minute")
    s.elapsed += k === "+1 hour" ? 3600 : 60;
  else if (k.startsWith("Channel "))
    s.channel = (s.channel + (k === "Channel +" ? 1 : 15)) % 16;
  else if (k === "Trigger" || k === "Silence" || k === "Reset") {
    s.running = k === "Trigger";
    s.text = k === "Reset" ? "Ready" : s.running ? "Alert" : "Silenced";
  } else if (k === "Mark found") {
    s.running = false;
    s.value++;
  } else if (k === "Stroke" || k === "Undo")
    s.value = Math.max(0, s.value + (k === "Stroke" ? 1 : -1));
  else if (d.kind === "probe") {
    if (k === "HOLD") s.hold = !s.hold;
    else if (k === "Hz") {
      s.shift = !s.shift;
      s.relative = false;
      s.memory = s.value = s.peak = 0;
    } else if (k === "REL") {
      s.relative = !s.relative;
      s.memory = s.relative ? s.value : 0;
    } else if (k === "MAX") s.max = !s.max;
    else if (!s.running) s.message = "Measure first";
    else if (s.hold) s.message = "Reading held";
    else {
      s.value = (s.value + 1) % 6;
      s.peak = Math.max(s.peak, s.value);
    }
  } else if (d.kind === "gamepad") {
    if (k === "Left" || k === "Right") s.value += k === "Left" ? -1 : 1;
    else s.text = k;
  } else if (d.kind === "notes") {
    if (k === "Release") s.value = 0;
    else if (k.startsWith("Octave"))
      s.channel = step(s.channel, k === "Octave +" ? 1 : -1, 3);
    else s.value = Number(k.slice(4));
  } else if (d.kind === "printer") {
    if (k === "Add page") s.queue++;
    else {
      s.running = false;
      s.queue = 0;
    }
  } else if (k === "DEL") s.text = s.text.slice(0, -1);
  else if (d.kind === "phone" && k === "End") s.running = false;
  else if (d.kind === "phone" && k === "Call") {
    if (s.text) s.running = true;
    else s.message = "Enter a number";
  } else if (k === "Scan" || k === "Print" || k === "OK") {
    if (!s.text && k !== "Scan")
      s.message = "Enter " + (k === "OK" ? "amount" : "label");
    else {
      s.value++;
      s.receipt = s.text || "Item " + s.value;
      s.text = "";
      s.message =
        k === "Scan" ? "Scanned" : k === "Print" ? "Printed" : "Accepted";
    }
  } else if (d.kind === "checkout" && ["*", "#"].includes(k))
    s.message = "Digits only";
  else if (!s.running && s.text.length < 16) s.text += k;
  return true;
}
export function electronicTick(d: Device, s: State, delta: number) {
  if (d.kind === "fan" || d.kind === "deck")
    s.turns =
      (s.turns +
        delta * (d.kind === "deck" ? (s.value || 33) / 60 : s.level * 0.36)) %
      1;
  if (d.kind === "charger") {
    s.value = Math.min(100, s.value + delta * 2);
    if (s.value >= 100) {
      s.running = false;
      s.message = "Charged";
    }
  }
  if (d.kind === "flash" && s.elapsed >= 0.4) {
    s.running = false;
    s.message = "Ready";
  }
  if (d.kind === "printer") {
    const pages = Math.min(s.queue, Math.floor(s.elapsed / 2));
    s.queue -= pages;
    s.value += pages;
    s.elapsed -= pages * 2;
    if (!s.queue) {
      s.running = false;
      s.message = "Complete";
      s.elapsed = 0;
    }
  }
}
function unit(id: string) {
  if (
    /climate|sensor_display|temperature|thermometer|ikea_(50618957|80100406)/.test(
      id,
    )
  )
    return "°C";
  if (/frequency|generator|oscilloscope|waveform|analyzer/.test(id))
    return "Hz";
  if (/moisture/.test(id)) return "%";
  if (/illuminance|light_meter/.test(id)) return "lx";
  if (/distance/.test(id)) return "m";
  if (/tachometer/.test(id)) return "rpm";
  if (/coating/.test(id)) return "µm";
  if (/air_quality|ikea_70609396/.test(id)) return "ppm";
  if (/load/.test(id)) return "A";
  if (/power_meter/.test(id)) return "W";
  if (/impedance/.test(id)) return "Ω";
  if (/signal_meter/.test(id)) return "dBm";
  return "V";
}
export function electronicReadout(d: Device, s: State) {
  const seconds = Math.floor(s.elapsed);
  const volume = s.muted ? "Muted" : s.volume + "%";
  const page = s.channel + 1;
  const visible = (value: string) => (s.running ? value : "OFF");
  switch (d.kind) {
    case "audio":
      return visible("Volume · " + volume);
    case "remote":
      return visible(
        [s.source || "Input " + page, s.mode, s.paused ? "Paused" : "", volume]
          .filter(Boolean)
          .join(" · "),
      );
    case "player":
      return visible("Track " + page + " · " + seconds + " s · " + volume);
    case "deck":
      return visible((s.value || 33) + " rpm · " + seconds + " s");
    case "recorder":
      return (s.running ? "REC " : "") + seconds + " s";
    case "charger":
      return (s.running ? "Charging " : "") + Math.floor(s.value) + "%";
    case "storage":
      return s.running ? s.value + " written · read " + s.memory : "Ejected";
    case "outlet":
      return s.running ? (s.value ? "Load powered" : "No load") : "OFF";
    case "network":
      return s.running && s.connected
        ? "Linked · " + s.value + " sent"
        : "Offline";
    case "light":
      return visible((s.tone ? s.tone + " · " : "") + s.brightness + "%");
    case "screen":
    case "projector":
      return visible(
        (d.kind === "screen" ? "Page " : "Input ") +
          page +
          " · " +
          s.brightness +
          "%",
      );
    case "thermostat":
      return visible(16 + s.level + " °C");
    case "styler":
      return visible(
        Math.round(20 + (100 + 5 * s.level) * (1 - Math.exp(-s.elapsed / 6))) +
          " °C",
      );
    case "fan":
    case "dryer":
      return visible("Speed " + s.level + (s.shift ? " · Heat" : ""));
    case "flash":
      return s.running ? "Flash" : "Ready";
    case "tracker":
      return s.running ? "Locating" : s.value ? "Found" : "Idle";
    case "activity":
      return Math.floor(s.elapsed * 2) + " steps";
    case "alarm":
      return s.text || "Ready";
    case "drawing":
      return s.value + " strokes";
    case "clock":
      return [
        Math.floor(seconds / 3600) % 24,
        Math.floor(seconds / 60) % 60,
        seconds % 60,
      ]
        .map((i) => String(i).padStart(2, "0"))
        .join(":");
    case "gamepad":
      return "X " + s.value + " · " + (s.text || "Ready") + " · " + s.count;
    case "notes":
      return s.value
        ? "Key " + s.value + " · MIDI " + (35 + s.channel * 12 + s.value)
        : "Released · octave +" + s.channel;
    case "probe": {
      const u = s.shift ? "Hz" : unit(d.id);
      const offset: Record<string, number> = {
        "°C": 21,
        Hz: 50,
        ppm: 400,
        rpm: 600,
        dBm: -65,
      };
      return visible(
        (s.hold ? "HOLD " : "") +
          (s.max ? "MAX " : "") +
          ((s.max ? s.peak : s.value) -
            s.memory +
            (s.relative ? 0 : (offset[u] ?? 0))) +
          " " +
          u,
      );
    }
    case "printer":
      return s.queue + " queued · " + s.value + " printed";
    case "handset":
      return "CH " + page + (s.last === "Call" ? " · TX" : "");
    case "phone":
      return (s.running ? "Call " : "") + (s.text || "Ready");
    case "label":
    case "scanner":
      return s.text || (s.receipt ? s.value + " · " + s.receipt : "Ready");
    case "checkout":
      return (
        (s.text ? "" : s.receipt ? "Paid " : "") +
        ((Number(s.text || s.receipt) || 0) / 100).toFixed(2)
      );
  }
}
