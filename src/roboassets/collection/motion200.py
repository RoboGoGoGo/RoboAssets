"""Motion 200. Dimensions in mm. Bays run left to right and tiers bottom to top."""

from dataclasses import dataclass

BASKETS = frozenset({"wire", "mesh", "crate", "blue", "lilac", "bin"})
SLIDES = BASKETS | {"drawer", "split", "pullout", "bypass"}


@dataclass(frozen=True)
class Bay:
    tiers: tuple[tuple[str, int], ...]
    share: int = 1
    height: int = 0


@dataclass(frozen=True)
class Design:
    width: int
    depth: int
    height: int
    base: int
    finish: str
    style: str
    hardware: str
    bays: tuple[Bay, ...]

    @property
    def mechanisms(self):
        return tuple(
            sorted(
                {
                    "slide" if kind in SLIDES else "hinge"
                    for bay in self.bays
                    for kind, _ in bay.tiers
                    if kind not in ("open", "fascia", "empty", "rail")
                }
            )
        )


# Bay shares divide the available width. Each tier has a kind and relative height.
GROUPS = (
    (
        "wardrobe_systems",
        "home",
        {
            "pbr_brimnes_mirror_trio": Design(
                1168,
                502,
                1899,
                65,
                "eeeee9",
                "flat",
                "bar",
                (
                    Bay((("left", 1),)),
                    Bay((("mirror", 1),)),
                    Bay((("right", 1),)),
                ),
            ),
            "pbr_kleppstad_triple": Design(
                1172,
                549,
                1759,
                52,
                "eeeee9",
                "flat",
                "dot",
                (
                    Bay((("pair", 1),), share=2),
                    Bay((("right", 1),)),
                ),
            ),
            "pbr_ankarudden_slider": Design(
                984,
                600,
                1899,
                80,
                "white_oak",
                "flat",
                "slot",
                (Bay((("drawer", 1), ("bypass", 5))),),
            ),
            "pbr_radmanso_wardrobe": Design(
                1184,
                645,
                1895,
                135,
                "black_walnut",
                "flat",
                "gold",
                (
                    Bay((("left", 1),)),
                    Bay((("drawer", 1), ("drawer", 1), ("drawer", 1), ("open", 3))),
                ),
            ),
            "pbr_gursken_robe": Design(
                594, 549, 1857, 53, "cbc2b2", "flat", "knob", (Bay((("pair", 1),)),)
            ),
            "pbr_rakkestad_twin": Design(
                791, 549, 1759, 69, "stained_wood", "flat", "bar", (Bay((("pair", 1),)),)
            ),
            "pbr_rakkestad_triple": Design(
                1172,
                549,
                1759,
                70,
                "stained_wood",
                "flat",
                "bar",
                (
                    Bay((("left", 1),)),
                    Bay((("pair", 1),), share=2),
                ),
            ),
            "pbr_idanas_four_panel": Design(
                1210,
                591,
                2111,
                145,
                "eeeee9",
                "frame",
                "knob",
                (
                    Bay((("pair", 1),)),
                    Bay((("pair", 1),)),
                ),
            ),
            "pbr_fagelfjallet_robe": Design(
                819, 600, 1940, 85, "f1ecdf", "frame", "gold", (Bay((("pair", 1),)),)
            ),
            "pbr_hauga_slider": Design(
                1181, 549, 1991, 70, "f1ecdf", "rim", "knob", (Bay((("bypass", 1),)),)
            ),
            "pbr_kleppstad_bypass": Design(
                1172, 549, 1759, 48, "eeeee9", "flat", "slot", (Bay((("bypass", 1),)),)
            ),
            "pbr_gullaberg_robe": Design(
                1280,
                641,
                2010,
                160,
                "eeeee9",
                "frame",
                "silver",
                (
                    Bay((("drawer", 1), ("left", 5))),
                    Bay((("drawer", 1), ("mirror", 5))),
                    Bay((("drawer", 1), ("right", 5))),
                ),
            ),
            "pbr_nordkisa_bamboo": Design(
                1200,
                470,
                1861,
                105,
                "white_oak",
                "slat",
                "slot",
                (
                    Bay((("bypass", 1),), share=2),
                    Bay((("open", 1),)),
                ),
            ),
            "pbr_rakkestad_bypass": Design(
                1172, 549, 1759, 72, "stained_wood", "frame", "bar", (Bay((("bypass", 1),)),)
            ),
            "pbr_vihals_mirrored": Design(
                1051,
                572,
                2000,
                50,
                "eeeee9",
                "flat",
                "bar",
                (
                    Bay((("mirror", 1),)),
                    Bay((("right", 1),)),
                ),
            ),
            "pbr_idanas_low_robe": Design(
                1210,
                498,
                1349,
                142,
                "eeeee9",
                "frame",
                "knob",
                (
                    Bay((("pair", 1),), share=2),
                    Bay((("pair", 1),), share=2),
                ),
            ),
            "pbr_pax_bergsbo": Design(
                1000, 600, 2013, 70, "eeeee9", "panels", "slot", (Bay((("pair", 1),)),)
            ),
            "pbr_pax_storklinta": Design(
                1000, 600, 2013, 86, "black_walnut", "flat", "slot", (Bay((("pair", 1),)),)
            ),
            "pbr_pax_mehamn_auli": Design(
                2499,
                660,
                2365,
                75,
                "eeeee9",
                "mosaic",
                "slot",
                (
                    Bay((("bypass", 1),)),
                    Bay((("bypass", 1),)),
                ),
            ),
            "pbr_smastad_junior": Design(
                600, 651, 1359, 60, "eeeee9", "flat", "dot", (Bay((("pair", 1),)),)
            ),
            "pbr_pax_lundbrasma": Design(
                1499, 660, 2359, 86, "powder", "panes", "slot", (Bay((("bypass", 1),)),)
            ),
            "pbr_godishus_robe": Design(
                600, 540, 1781, 34, "eeeee9", "flat", "disc", (Bay((("pair", 1),)),)
            ),
            "pbr_sundvik_nursery": Design(
                800, 498, 1711, 116, "eeeee9", "bead", "knob", (Bay((("drawer", 1), ("pair", 4))),)
            ),
            "pbr_smagora_robe": Design(
                800, 498, 1870, 67, "f1ecdf", "frame", "knob", (Bay((("pair", 1),)),)
            ),
            "pbr_smastad_combo": Design(
                600,
                651,
                1959,
                50,
                "eeeee9",
                "flat",
                "slot",
                (Bay((("drawer", 1), ("drawer", 1), ("drawer", 1), ("drawer", 1), ("pair", 5))),),
            ),
        },
    ),
    (
        "bedroom_drawers",
        "home",
        {
            "pbr_storklinta_wide_six": Design(
                1400,
                479,
                749,
                56,
                "eeeee9",
                "flat",
                "edge",
                (
                    Bay((("drawer", 1), ("drawer", 1), ("drawer", 1))),
                    Bay((("drawer", 1), ("drawer", 1), ("drawer", 1))),
                ),
            ),
            "pbr_storklinta_tall_six": Design(
                698,
                479,
                1200,
                54,
                "black_walnut",
                "flat",
                "edge",
                (
                    Bay(
                        (
                            ("drawer", 2),
                            ("drawer", 2),
                            ("drawer", 2),
                            ("drawer", 2),
                            ("drawer", 1),
                            ("drawer", 1),
                        )
                    ),
                ),
            ),
            "pbr_lillberget_wide_six": Design(
                1400,
                429,
                679,
                38,
                "eeeee9",
                "line",
                "slot",
                (
                    Bay((("drawer", 1), ("drawer", 1), ("drawer", 1))),
                    Bay((("drawer", 1), ("drawer", 1), ("drawer", 1))),
                ),
            ),
            "pbr_storklinta_three": Design(
                698,
                479,
                749,
                48,
                "eeeee9",
                "flat",
                "edge",
                (Bay((("drawer", 1), ("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_fagelfjallet_eight": Design(
                1600,
                511,
                1010,
                98,
                "f1ecdf",
                "frame",
                "gold",
                (
                    Bay((("drawer", 1), ("drawer", 1), ("split", 1))),
                    Bay((("drawer", 1), ("drawer", 1), ("split", 1))),
                ),
            ),
            "pbr_fagelfjallet_six": Design(
                819,
                511,
                1229,
                98,
                "f1ecdf",
                "frame",
                "gold",
                (Bay((("drawer", 2), ("drawer", 2), ("drawer", 2), ("drawer", 2), ("split", 1))),),
            ),
            "pbr_hemnes_tall_six": Design(
                1080,
                498,
                1311,
                120,
                "eeeee9",
                "rim",
                "knob",
                (Bay((("drawer", 3), ("drawer", 3), ("drawer", 3), ("drawer", 3), ("split", 2))),),
            ),
            "pbr_lillberget_three": Design(
                698,
                429,
                679,
                42,
                "eeeee9",
                "line",
                "slot",
                (Bay((("drawer", 1), ("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_rast_double": Design(
                1241,
                349,
                679,
                76,
                "pine_board",
                "flat",
                "wood",
                (
                    Bay((("drawer", 1), ("drawer", 1), ("drawer", 1))),
                    Bay((("drawer", 1), ("drawer", 1), ("drawer", 1))),
                ),
            ),
            "pbr_fagelfjallet_three": Design(
                819,
                511,
                781,
                96,
                "f1ecdf",
                "frame",
                "gold",
                (Bay((("drawer", 1), ("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_storklinta_narrow": Design(
                400,
                479,
                1200,
                61,
                "eeeee9",
                "flat",
                "edge",
                (Bay((("drawer", 1), ("drawer", 1), ("drawer", 1), ("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_hauga_six": Design(
                1381,
                460,
                841,
                74,
                "f1ecdf",
                "rim",
                "knob",
                (
                    Bay((("drawer", 3), ("drawer", 3), ("drawer", 2))),
                    Bay((("drawer", 3), ("drawer", 3), ("drawer", 2))),
                ),
            ),
            "pbr_ankarudden_six": Design(
                1384,
                479,
                873,
                63,
                "white_oak",
                "line",
                "edge",
                (
                    Bay((("drawer", 1), ("drawer", 1), ("drawer", 1))),
                    Bay((("drawer", 1), ("drawer", 1), ("drawer", 1))),
                ),
            ),
            "pbr_hemnes_triple": Design(
                1080,
                498,
                959,
                133,
                "eeeee9",
                "rim",
                "knob",
                (Bay((("drawer", 3), ("drawer", 3), ("drawer", 2))),),
            ),
            "pbr_rast_compact": Design(
                619,
                349,
                679,
                73,
                "pine_board",
                "flat",
                "wood",
                (Bay((("drawer", 1), ("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_ankarudden_four": Design(
                803,
                479,
                1073,
                78,
                "white_oak",
                "line",
                "slot",
                (Bay((("drawer", 1), ("drawer", 1), ("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_gullaberg_chest": Design(
                991,
                479,
                1000,
                181,
                "f1ecdf",
                "frame",
                "silver",
                (Bay((("drawer", 1), ("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_gullaberg_wide": Design(
                1680,
                479,
                1000,
                133,
                "eeeee9",
                "frame",
                "silver",
                (
                    Bay((("drawer", 3), ("drawer", 3), ("split", 2))),
                    Bay((("drawer", 3), ("drawer", 3), ("split", 2))),
                ),
            ),
            "pbr_godishus_chest": Design(
                600,
                429,
                600,
                26,
                "eeeee9",
                "flat",
                "disc",
                (Bay((("drawer", 1), ("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_smastad_six": Design(
                600,
                651,
                1359,
                54,
                "eeeee9",
                "flat",
                "slot",
                (
                    Bay(
                        (
                            ("drawer", 3),
                            ("drawer", 3),
                            ("drawer", 2),
                            ("drawer", 2),
                            ("drawer", 2),
                            ("drawer", 2),
                        )
                    ),
                ),
            ),
            "pbr_smastad_three": Design(
                600,
                651,
                759,
                61,
                "eeeee9",
                "flat",
                "slot",
                (Bay((("drawer", 3), ("drawer", 2), ("drawer", 2))),),
            ),
            "pbr_vitbjorn_bin": Design(
                800, 549, 781, 37, "eeeee9", "flat", "slot", (Bay((("drawer", 3), ("lift", 4))),)
            ),
            "pbr_alex_five": Design(
                359,
                581,
                698,
                19,
                "eeeee9",
                "flat",
                "scoop",
                (Bay((("drawer", 3), ("drawer", 3), ("drawer", 3), ("drawer", 2), ("drawer", 2))),),
            ),
            "pbr_alex_rolling_six": Design(
                670,
                479,
                660,
                61,
                "eeeee9",
                "wheels",
                "scoop",
                (
                    Bay(
                        (
                            ("drawer", 1),
                            ("drawer", 1),
                            ("drawer", 1),
                            ("drawer", 1),
                            ("drawer", 1),
                            ("drawer", 1),
                        )
                    ),
                ),
            ),
            "pbr_alex_nine": Design(
                359,
                479,
                1159,
                47,
                "eeeee9",
                "flat",
                "scoop",
                (
                    Bay(
                        (
                            ("drawer", 3),
                            ("drawer", 3),
                            ("drawer", 3),
                            ("drawer", 3),
                            ("drawer", 3),
                            ("drawer", 2),
                            ("drawer", 2),
                            ("drawer", 2),
                            ("drawer", 2),
                        )
                    ),
                ),
            ),
        },
    ),
    (
        "vanities_and_mirrors",
        "home",
        {
            "pbr_angsjon_orrsjon": Design(
                940,
                552,
                702,
                0,
                "white_oak",
                "basin",
                "edge",
                (Bay((("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_hemnes_vanity": Design(
                762,
                533,
                822,
                163,
                "eeeee9",
                "frame",
                "knob",
                (Bay((("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_enhet_tvallen": Design(
                648, 333, 660, 0, "eeeee9", "basin", "slot", (Bay((("pair", 1),)),)
            ),
            "pbr_hemnes_rutsjon": Design(
                797,
                556,
                940,
                144,
                "283c54",
                "basin",
                "knob",
                (Bay((("drawer", 2), ("drawer", 2))),),
            ),
            "pbr_angsjon_offset": Design(
                1245,
                546,
                718,
                0,
                "white_oak",
                "basin",
                "edge",
                (
                    Bay((("drawer", 1), ("drawer", 1)), share=2),
                    Bay((("open", 1), ("open", 1))),
                ),
            ),
            "pbr_hemnes_slat_vanity": Design(
                914,
                492,
                822,
                105,
                "eeeee9",
                "slats",
                "knob",
                (Bay((("open", 3), ("drawer", 2), ("drawer", 2))),),
            ),
            "pbr_tannforsen_orrsjon": Design(
                940,
                552,
                879,
                140,
                "8a8c88",
                "basinframe",
                "dot",
                (Bay((("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_byasjon_sink_base": Design(
                660, 365, 591, 164, "white_oak", "line", "slot", (Bay((("pair", 1),)),)
            ),
            "pbr_hemnes_double_basin": Design(
                1245,
                552,
                886,
                124,
                "eeeee9",
                "basin",
                "knob",
                (
                    Bay((("drawer", 1), ("drawer", 1))),
                    Bay((("drawer", 1), ("drawer", 1))),
                ),
            ),
            "pbr_angsjon_lersjon": Design(
                635,
                546,
                797,
                0,
                "black_walnut",
                "vessel",
                "edge",
                (Bay((("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_enhet_compact": Design(
                457, 457, 610, 0, "eeeee9", "flat", "slot", (Bay((("drawer", 1), ("drawer", 1))),)
            ),
            "pbr_tannforsen_rutsjon": Design(
                797, 556, 933, 121, "eeeee9", "basinframe", "silver", (Bay((("pair", 1),)),)
            ),
            "pbr_tannforsen_wide": Design(
                1219,
                533,
                638,
                0,
                "eeeee9",
                "frame",
                "slot",
                (
                    Bay((("drawer", 1), ("drawer", 1))),
                    Bay((("drawer", 1), ("drawer", 1))),
                ),
            ),
            "pbr_nysjon_bjorkan": Design(
                540, 400, 879, 166, "eeeee9", "basin", "silver", (Bay((("left", 1),)),)
            ),
            "pbr_faxalven_twin": Design(
                610,
                152,
                940,
                0,
                "white_oak",
                "light",
                "slot",
                (
                    Bay((("mirror", 1),)),
                    Bay((("mirror", 1),)),
                ),
            ),
            "pbr_nysjon_mirror": Design(
                498,
                130,
                600,
                0,
                "eeeee9",
                "flat",
                "dot",
                (
                    Bay((("mirror", 1),)),
                    Bay((("mirror", 1),)),
                ),
            ),
            "pbr_ivosjon_round": Design(
                441, 149, 591, 0, "abbfb3", "round", "slot", (Bay((("open", 1), ("mirror", 3))),)
            ),
            "pbr_hemnes_mirror_trio": Design(
                1200,
                159,
                981,
                0,
                "8a8c88",
                "rim",
                "dot",
                (
                    Bay((("mirror", 1),)),
                    Bay((("open", 1),)),
                    Bay((("mirror", 1),)),
                ),
            ),
            "pbr_hemnes_single_mirror": Design(
                629, 159, 981, 0, "8a8c88", "rim", "slot", (Bay((("open", 1), ("mirror", 4))),)
            ),
            "pbr_hemnes_full_mirror": Design(
                489, 311, 2000, 158, "eeeee9", "frame", "dot", (Bay((("mirror", 1),)),)
            ),
            "pbr_mossjon_display": Design(
                359, 181, 1019, 0, "powder", "wire", "bar", (Bay((("open", 1), ("glass", 5))),)
            ),
            "pbr_husbyan_locker": Design(
                279, 111, 375, 0, "365744", "flat", "silver", (Bay((("left", 1),)),)
            ),
            "pbr_mossjon_reeded": Design(
                359, 181, 441, 0, "powder", "reeded", "bar", (Bay((("glass", 1),)),)
            ),
            "pbr_angsjon_tower": Design(
                457,
                381,
                1956,
                0,
                "black_walnut",
                "flat",
                "edge",
                (Bay((("left", 3), ("left", 2))),),
            ),
            "pbr_nysjon_laundry": Design(
                400, 321, 1899, 126, "eeeee9", "port", "slot", (Bay((("left", 1), ("left", 1))),)
            ),
        },
    ),
    (
        "media_consoles",
        "home",
        {
            "pbr_brimnes_media": Design(
                1800,
                410,
                530,
                49,
                "stained_wood",
                "flat",
                "bar",
                (
                    Bay((("drawer", 1), ("open", 1))),
                    Bay((("drawer", 1), ("open", 1))),
                    Bay((("drawer", 1), ("open", 1))),
                ),
            ),
            "pbr_stockholm_2025_media": Design(
                1788, 419, 562, 141, "white_oak", "frame", "slot", (Bay((("bypass", 1),)),)
            ),
            "pbr_fjallbo_long": Design(
                1981,
                451,
                540,
                128,
                "powder",
                "mesh",
                "bar",
                (
                    Bay((("left", 1), ("open", 1))),
                    Bay((("pair", 1), ("open", 1))),
                    Bay((("right", 1), ("open", 1))),
                ),
            ),
            "pbr_hemnes_media": Design(
                1829,
                470,
                572,
                112,
                "stained_wood",
                "rim",
                "knob",
                (
                    Bay((("drawer", 1), ("open", 1))),
                    Bay((("drawer", 1), ("open", 1))),
                    Bay((("drawer", 1), ("open", 1))),
                ),
            ),
            "pbr_hauga_sideboard": Design(
                1400,
                454,
                838,
                60,
                "f1ecdf",
                "rim",
                "knob",
                (
                    Bay((("glass", 1),)),
                    Bay((("open", 2), ("drawer", 1)), share=2),
                    Bay((("glass", 1),)),
                ),
            ),
            "pbr_byas_console": Design(
                1600,
                419,
                451,
                46,
                "eeeee9",
                "flat",
                "edge",
                (
                    Bay((("drawer", 1),)),
                    Bay((("open", 1), ("open", 1))),
                    Bay((("drawer", 1),)),
                ),
            ),
            "pbr_eket_media": Design(
                2099,
                349,
                349,
                0,
                "black_walnut",
                "flat",
                "slot",
                (
                    Bay((("drawer", 1),)),
                    Bay((("open", 1),)),
                    Bay((("drawer", 1),)),
                ),
            ),
            "pbr_besta_open_top": Design(
                1200,
                419,
                740,
                105,
                "stained_wood",
                "flat",
                "slot",
                (
                    Bay((("left", 2), ("open", 1), ("open", 1))),
                    Bay((("right", 2), ("open", 1), ("open", 1))),
                ),
            ),
            "pbr_tonstad_media": Design(
                1784,
                371,
                549,
                74,
                "black_walnut",
                "frame",
                "edge",
                (
                    Bay((("drawer", 1),)),
                    Bay((("drawer", 1),)),
                    Bay((("drawer", 1),)),
                ),
            ),
            "pbr_besta_twin_rail": Design(
                1200,
                419,
                479,
                132,
                "white_oak",
                "flat",
                "edge",
                (
                    Bay((("drawer", 2), ("open", 1))),
                    Bay((("drawer", 2), ("open", 1))),
                ),
            ),
            "pbr_havsta_low": Design(
                1600, 470, 619, 87, "stained_wood", "panes", "slot", (Bay((("bypass", 1),)),)
            ),
            "pbr_besta_center_glass": Design(
                1800,
                419,
                391,
                0,
                "stained_wood",
                "flat",
                "slot",
                (
                    Bay((("left", 1),)),
                    Bay((("drop", 1),)),
                    Bay((("right", 1),)),
                ),
            ),
            "pbr_kallax_media": Design(
                1467,
                391,
                597,
                24,
                "stained_wood",
                "flat",
                "silver",
                (
                    Bay((("left", 1),)),
                    Bay((("drawer", 1), ("drawer", 1))),
                    Bay((("drawer", 1), ("drawer", 1))),
                    Bay((("right", 1),)),
                ),
            ),
            "pbr_hauga_media_wall": Design(
                3461,
                460,
                1991,
                66,
                "eeeee9",
                "rim",
                "knob",
                (
                    Bay((("left", 2), ("open", 3)), share=2),
                    Bay((("drawer", 1), ("open", 1)), share=5, height=530),
                    Bay((("drawer", 1), ("open", 1)), share=5, height=530),
                    Bay((("right", 2), ("open", 3)), share=2),
                ),
            ),
            "pbr_brimnes_media_tower": Design(
                2400,
                410,
                1899,
                53,
                "stained_wood",
                "flat",
                "bar",
                (
                    Bay((("drawer", 1), ("open", 1)), share=3, height=530),
                    Bay((("drawer", 1), ("open", 1)), share=3, height=530),
                    Bay((("drawer", 1), ("open", 1)), share=3, height=530),
                    Bay((("left", 2), ("open", 4)), share=3),
                ),
            ),
            "pbr_kallax_oak_wall": Design(
                2242,
                391,
                1470,
                22,
                "white_oak",
                "flat",
                "slot",
                (
                    Bay((("drawer", 1), ("open", 1)), share=2, height=750),
                    Bay((("open", 1), ("open", 1)), share=2, height=750),
                    Bay((("drawer", 2), ("left", 2), ("open", 1), ("open", 1)), share=2),
                ),
            ),
            "pbr_brimnes_media_pair": Design(
                3400,
                410,
                1899,
                59,
                "stained_wood",
                "frame",
                "bar",
                (
                    Bay((("glazed", 1),), share=4),
                    Bay((("drawer", 1), ("open", 1)), share=3, height=530),
                    Bay((("drawer", 1), ("open", 1)), share=3, height=530),
                    Bay((("drawer", 1), ("open", 1)), share=3, height=530),
                    Bay((("glazed", 1),), share=4),
                ),
            ),
            "pbr_tonstad_wall": Design(
                3419,
                473,
                2003,
                104,
                "white_oak",
                "frame",
                "gold",
                (
                    Bay((("pair", 2), ("glazed", 3)), share=4),
                    Bay((("drawer", 1),), share=3, height=546),
                    Bay((("drawer", 1),), share=3, height=546),
                    Bay((("drawer", 1),), share=3, height=546),
                    Bay((("pair", 2), ("glazed", 3)), share=4),
                ),
            ),
            "pbr_fjallbo_corner": Design(
                2499,
                359,
                949,
                117,
                "powder",
                "mesh",
                "bar",
                (
                    Bay((("pair", 1), ("open", 1), ("open", 1)), share=2),
                    Bay((("pair", 1), ("open", 1)), share=2, height=538),
                    Bay((("pair", 1), ("open", 1)), share=2, height=538),
                ),
            ),
            "pbr_havsta_media_pair": Design(
                2410,
                470,
                889,
                80,
                "stained_wood",
                "panes",
                "slot",
                (
                    Bay((("bypass", 1),), share=2, height=615),
                    Bay((("pair", 1),)),
                ),
            ),
            "pbr_besta_two_level": Design(
                1200,
                419,
                752,
                81,
                "black_walnut",
                "flat",
                "slot",
                (
                    Bay((("left", 1), ("drawer", 1))),
                    Bay((("right", 1), ("drawer", 1))),
                ),
            ),
            "pbr_besta_vitrine": Design(
                1800,
                419,
                1121,
                123,
                "black_walnut",
                "flat",
                "slot",
                (
                    Bay((("left", 2), ("glass", 1))),
                    Bay((("left", 2), ("glass", 1))),
                    Bay((("right", 2), ("glass", 1))),
                ),
            ),
            "pbr_lixhult_hi_low": Design(
                1200,
                349,
                572,
                178,
                "8a8c88",
                "metal",
                "dot",
                (
                    Bay((("left", 1),)),
                    Bay((("right", 1),)),
                ),
            ),
            "pbr_boastad_sideboard": Design(
                1613,
                521,
                752,
                141,
                "powder",
                "ribs",
                "edge",
                (
                    Bay((("left", 1),)),
                    Bay((("drawer", 1),)),
                    Bay((("drawer", 1),)),
                    Bay((("right", 1),)),
                ),
            ),
            "pbr_tonstad_four": Design(
                2022,
                473,
                899,
                96,
                "black_walnut",
                "line",
                "edge",
                (
                    Bay((("pair", 1),)),
                    Bay((("pair", 1),)),
                ),
            ),
        },
    ),
    (
        "fitted_cabinets",
        "kitchen",
        {
            "pbr_sektion_aspudden_three": Design(
                914,
                629,
                762,
                0,
                "eeeee9",
                "frame",
                "slot",
                (Bay((("drawer", 2), ("drawer", 2), ("drawer", 1))),),
            ),
            "pbr_sektion_double_base": Design(
                914, 629, 762, 0, "eeeee9", "frame", "bar", (Bay((("pair", 1),)),)
            ),
            "pbr_sektion_vallstena_narrow": Design(
                457,
                629,
                762,
                0,
                "eeeee9",
                "flat",
                "edge",
                (Bay((("left", 4), ("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_sektion_deep_pair": Design(
                610, 629, 762, 0, "eeeee9", "flat", "edge", (Bay((("drawer", 1), ("drawer", 1))),)
            ),
            "pbr_sektion_pullout": Design(
                305, 629, 762, 0, "eeeee9", "flat", "bar", (Bay((("pullout", 1),)),)
            ),
            "pbr_sektion_split_top": Design(
                914, 629, 762, 0, "eeeee9", "frame", "bar", (Bay((("pair", 4), ("split", 1))),)
            ),
            "pbr_sektion_four": Design(
                914,
                629,
                762,
                0,
                "eeeee9",
                "frame",
                "slot",
                (Bay((("drawer", 2), ("drawer", 2), ("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_sektion_cutlery": Design(
                914,
                629,
                762,
                0,
                "eeeee9",
                "flat",
                "slot",
                (
                    Bay(
                        (
                            ("drawer", 1),
                            ("drawer", 1),
                            ("drawer", 1),
                            ("drawer", 1),
                            ("drawer", 1),
                            ("drawer", 1),
                        )
                    ),
                ),
            ),
            "pbr_sektion_sink_sorter": Design(
                914,
                629,
                762,
                0,
                "63705a",
                "frame",
                "bar",
                (Bay((("drawer", 1), ("drawer", 1), ("fascia", 1))),),
            ),
            "pbr_sektion_enkoping_glass": Design(
                762, 394, 1016, 0, "eeeee9", "frame", "dot", (Bay((("glazed", 1),)),)
            ),
            "pbr_sektion_short_lift": Design(
                762, 394, 381, 0, "eeeee9", "flat", "edge", (Bay((("lift", 1),)),)
            ),
            "pbr_sektion_double_lift": Design(
                914, 394, 762, 0, "eeeee9", "flat", "edge", (Bay((("lift", 1), ("lift", 1))),)
            ),
            "pbr_sektion_wall_drawers": Design(
                914, 394, 1016, 0, "eeeee9", "flat", "bar", (Bay((("split", 1), ("pair", 4))),)
            ),
            "pbr_sektion_hejsta": Design(
                762, 394, 762, 0, "eeeee9", "frame", "slot", (Bay((("window", 1), ("window", 1))),)
            ),
            "pbr_sektion_lerhyttan": Design(
                660, 394, 762, 0, "283c54", "panes", "gold", (Bay((("glass", 1),)),)
            ),
            "pbr_sektion_enkoping_pantry": Design(
                762,
                629,
                2286,
                0,
                "eeeee9",
                "frame",
                "bar",
                (Bay((("drawer", 2), ("drawer", 2), ("drawer", 1), ("pair", 7))),),
            ),
            "pbr_sektion_tall_pull": Design(
                610, 629, 2286, 0, "eeeee9", "frame", "bar", (Bay((("pullout", 3), ("left", 2))),)
            ),
            "pbr_sektion_sinarp": Design(
                610, 629, 2032, 0, "black_walnut", "flat", "silver", (Bay((("left", 1),)),)
            ),
            "pbr_sektion_glass_pantry": Design(
                457,
                394,
                2286,
                0,
                "eeeee9",
                "frame",
                "silver",
                (Bay((("drawer", 1), ("drawer", 1), ("drawer", 1), ("glass", 5), ("glass", 4))),),
            ),
            "pbr_sektion_oven_bay": Design(
                762,
                629,
                2032,
                0,
                "eeeee9",
                "flat",
                "slot",
                (Bay((("drawer", 1), ("drawer", 1), ("drawer", 1), ("open", 4), ("pair", 3))),),
            ),
            "pbr_sektion_havsen": Design(
                914,
                629,
                762,
                0,
                "white_oak",
                "line",
                "bar",
                (Bay((("drawer", 2), ("drawer", 2), ("fascia", 1))),),
            ),
            "pbr_sektion_bodbyn": Design(
                610,
                629,
                762,
                0,
                "f1ecdf",
                "frame",
                "gold",
                (Bay((("drawer", 1), ("drawer", 1), ("fascia", 1))),),
            ),
            "pbr_knoxhult_counter": Design(
                1829,
                610,
                914,
                113,
                "eeeee9",
                "counter",
                "bar",
                (
                    Bay((("pair", 1),), share=2),
                    Bay((("pair", 4), ("split", 1)), share=2),
                ),
            ),
            "pbr_knoxhult_drawers": Design(
                381,
                610,
                914,
                101,
                "eeeee9",
                "counter",
                "edge",
                (Bay((("drawer", 2), ("drawer", 2), ("drawer", 1))),),
            ),
            "pbr_sektion_tistorp": Design(
                381,
                629,
                762,
                0,
                "black_walnut",
                "flat",
                "edge",
                (Bay((("drawer", 3), ("drawer", 2), ("drawer", 1), ("drawer", 1))),),
            ),
        },
    ),
    (
        "major_appliances",
        "kitchen",
        {
            "pbr_vaskarbo_wall_oven": Design(
                759, 641, 711, 0, "steel", "oven", "bar", (Bay((("drop", 5), ("fascia", 1))),)
            ),
            "pbr_hjalteby_wall_oven": Design(
                759, 641, 711, 0, "steel", "convection", "bar", (Bay((("drop", 4), ("fascia", 1))),)
            ),
            "pbr_orminge_induction": Design(
                600,
                600,
                848,
                54,
                "steel",
                "induction",
                "bar",
                (Bay((("drawer", 1), ("drop", 5), ("fascia", 1))),),
            ),
            "pbr_orminge_gas": Design(
                600,
                600,
                848,
                53,
                "steel",
                "gas",
                "bar",
                (Bay((("drawer", 1), ("drop", 5), ("fascia", 1))),),
            ),
            "pbr_orminge_ceramic": Design(
                600,
                600,
                848,
                52,
                "steel",
                "ceramic",
                "bar",
                (Bay((("drawer", 1), ("drop", 5), ("fascia", 1))),),
            ),
            "pbr_snesslinge_ceramic": Design(
                759,
                730,
                949,
                57,
                "steel",
                "radiant",
                "bar",
                (Bay((("drawer", 1), ("drop", 4), ("fascia", 1))),),
            ),
            "pbr_snesslinge_gas": Design(
                759,
                730,
                949,
                60,
                "steel",
                "burners",
                "bar",
                (Bay((("drawer", 1), ("drop", 4), ("fascia", 1))),),
            ),
            "pbr_gatebo_air_fryer": Design(
                495,
                422,
                289,
                14,
                "powder",
                "keypad",
                "slot",
                (
                    Bay((("left", 1),), share=4),
                    Bay((("fascia", 1),)),
                ),
            ),
            "pbr_skallebo_microwave": Design(
                759,
                381,
                416,
                0,
                "steel",
                "keypad",
                "bar",
                (
                    Bay((("left", 1),), share=5),
                    Bay((("fascia", 1),)),
                ),
            ),
            "pbr_askebo_built_in": Design(
                762,
                498,
                346,
                0,
                "steel",
                "inset",
                "slot",
                (
                    Bay((("left", 1),), share=4),
                    Bay((("fascia", 1),)),
                ),
            ),
            "pbr_solnebo_microwave": Design(
                606, 416, 432, 0, "steel", "under", "slot", (Bay((("fascia", 1), ("drop", 4))),)
            ),
            "pbr_tillreda_microwave": Design(
                438,
                340,
                257,
                13,
                "powder",
                "dials",
                "slot",
                (
                    Bay((("left", 1),), share=3),
                    Bay((("fascia", 1),)),
                ),
            ),
            "pbr_ygsbo_convection": Design(
                759,
                449,
                416,
                0,
                "steel",
                "convectionwave",
                "bar",
                (
                    Bay((("left", 1),), share=4),
                    Bay((("fascia", 1),)),
                ),
            ),
            "pbr_ransberg_narrow": Design(
                448, 549, 819, 89, "cbc2b2", "washer", "edge", (Bay((("drop", 1),)),)
            ),
            "pbr_fornaboda_integrated": Design(
                600, 549, 819, 105, "f1ecdf", "washer", "bar", (Bay((("drop", 1),)),)
            ),
            "pbr_lagan_dishwasher": Design(
                600,
                575,
                854,
                86,
                "eeeee9",
                "washpanel",
                "edge",
                (Bay((("drop", 8), ("fascia", 1))),),
            ),
            "pbr_vintrosa_dishwasher": Design(
                606,
                622,
                857,
                113,
                "steel",
                "washpanel",
                "bar",
                (Bay((("drop", 9), ("fascia", 1))),),
            ),
            "pbr_superkall_integrated": Design(
                540, 549, 1784, 54, "eeeee9", "fridge", "edge", (Bay((("right", 3), ("right", 5))),)
            ),
            "pbr_bergsnas_freezer": Design(
                594, 629, 1880, 87, "steel", "fridge", "bar", (Bay((("right", 2), ("right", 5))),)
            ),
            "pbr_overskadlig_french": Design(
                911, 737, 1768, 79, "steel", "fridge", "bar", (Bay((("pair", 2), ("pair", 3))),)
            ),
            "pbr_lagan_compact": Design(
                549, 572, 832, 48, "eeeee9", "fridge", "slot", (Bay((("left", 1),)),)
            ),
            "pbr_lagan_top_freezer": Design(
                749, 832, 1692, 74, "eeeee9", "fridge", "edge", (Bay((("right", 5), ("right", 2))),)
            ),
            "pbr_olofsfors_top_freezer": Design(
                749, 832, 1692, 81, "steel", "fridge", "bar", (Bay((("left", 4), ("left", 2))),)
            ),
            "pbr_numrerad_wine": Design(
                595, 595, 870, 84, "powder", "wine", "silver", (Bay((("glass", 1),)),)
            ),
            "pbr_tillreda_mini": Design(
                473, 451, 492, 19, "eeeee9", "fridge", "edge", (Bay((("right", 1),)),)
            ),
        },
    ),
    (
        "bedside_and_entry",
        "home",
        {
            "pbr_storklinta_night": Design(
                498,
                479,
                530,
                54,
                "black_walnut",
                "flat",
                "edge",
                (Bay((("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_hemnes_bedside": Design(
                540,
                381,
                660,
                142,
                "stained_wood",
                "rim",
                "knob",
                (Bay((("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_storklinta_bedside": Design(
                400, 479, 530, 34, "eeeee9", "flat", "edge", (Bay((("open", 3), ("drawer", 2))),)
            ),
            "pbr_tonstad_bedside": Design(
                400, 400, 591, 395, "white_oak", "table", "gold", (Bay((("drawer", 1),)),)
            ),
            "pbr_brimnes_bedside": Design(
                391,
                410,
                530,
                47,
                "stained_wood",
                "glazed",
                "bar",
                (Bay((("drawer", 1), ("open", 1))),),
            ),
            "pbr_radmanso_bedside": Design(
                540,
                384,
                581,
                319,
                "black_walnut",
                "table",
                "gold",
                (Bay((("drawer", 2), ("open", 1))),),
            ),
            "pbr_lillberget_bedside": Design(
                400, 419, 489, 29, "eeeee9", "line", "slot", (Bay((("open", 2), ("drawer", 2))),)
            ),
            "pbr_tarva_bedside": Design(
                479,
                391,
                619,
                136,
                "pine_board",
                "flat",
                "wood",
                (Bay((("drawer", 1), ("open", 1))),),
            ),
            "pbr_hemnes_end_table": Design(
                460, 349, 698, 516, "eeeee9", "table", "knob", (Bay((("drawer", 1),)),)
            ),
            "pbr_vikhammer_bedside": Design(
                600, 391, 651, 333, "powder", "table", "edge", (Bay((("drawer", 1), ("open", 1))),)
            ),
            "pbr_blastasen_bedside": Design(
                498, 371, 759, 570, "eeeee9", "table", "silver", (Bay((("drawer", 1),)),)
            ),
            "pbr_hauga_bedside": Design(
                397, 356, 625, 32, "f1ecdf", "rim", "knob", (Bay((("open", 3), ("drawer", 2))),)
            ),
            "pbr_kronoren_bedside": Design(
                391,
                321,
                549,
                367,
                "pine_board",
                "table",
                "wood",
                (Bay((("open", 1), ("drawer", 1))),),
            ),
            "pbr_ikea_ps_flip_down": Design(
                298, 298, 498, 25, "pine_board", "flat", "hole", (Bay((("open", 1), ("drop", 1))),)
            ),
            "pbr_stall_four_shoe": Design(
                959,
                171,
                899,
                92,
                "eeeee9",
                "flat",
                "edge",
                (
                    Bay((("tilt", 1), ("tilt", 1))),
                    Bay((("tilt", 1), ("tilt", 1))),
                ),
            ),
            "pbr_brusali_shoe": Design(
                610,
                298,
                1299,
                132,
                "eeeee9",
                "frame",
                "knob",
                (Bay((("tilt", 1), ("tilt", 1), ("tilt", 1))),),
            ),
            "pbr_gullaberg_shoe": Design(
                879,
                298,
                1219,
                144,
                "f1ecdf",
                "frame",
                "silver",
                (Bay((("tilt", 3), ("tilt", 3), ("split", 1))),),
            ),
            "pbr_stall_tall_shoe": Design(
                791,
                289,
                1480,
                124,
                "eeeee9",
                "line",
                "slot",
                (Bay((("tilt", 1), ("tilt", 1), ("tilt", 1))),),
            ),
            "pbr_bissa_three_shoe": Design(
                489,
                279,
                1349,
                43,
                "eeeee9",
                "flat",
                "slot",
                (Bay((("tilt", 1), ("tilt", 1), ("tilt", 1))),),
            ),
            "pbr_trones_shoe": Design(
                521, 181, 391, 0, "powder", "flat", "scoop", (Bay((("tilt", 1),)),)
            ),
            "pbr_mackapar_shoe": Design(
                800, 349, 1019, 118, "eeeee9", "flat", "slot", (Bay((("bypass", 1),)),)
            ),
            "pbr_valtorp_bench": Design(
                1029, 460, 470, 117, "sage", "upholstered", "slot", (Bay((("bench", 1),)),)
            ),
            "pbr_gullaberg_bench": Design(
                1480,
                429,
                521,
                186,
                "f1ecdf",
                "frame",
                "silver",
                (
                    Bay((("drawer", 1),)),
                    Bay((("drawer", 1),)),
                ),
            ),
            "pbr_inndyr_bench": Design(
                1219, 511, 470, 58, "flax", "upholstered", "slot", (Bay((("bench", 1),)),)
            ),
            "pbr_kallax_drawer_shelf": Design(
                1464,
                391,
                416,
                0,
                "white_oak",
                "flat",
                "silver",
                (
                    Bay((("drawer", 1), ("drawer", 1))),
                    Bay((("drawer", 1), ("drawer", 1))),
                    Bay((("open", 1),)),
                    Bay((("open", 1),)),
                ),
            ),
        },
    ),
    (
        "display_and_office",
        "office",
        {
            "pbr_havsta_glazed": Design(
                810, 470, 2121, 75, "eeeee9", "frame", "knob", (Bay((("pair", 2), ("glazed", 3))),)
            ),
            "pbr_billy_oxberg_display": Design(
                800, 298, 2019, 68, "eeeee9", "flat", "dot", (Bay((("pair", 3), ("open", 4))),)
            ),
            "pbr_havsta_covered": Design(
                810, 470, 2121, 80, "cbc2b2", "frame", "knob", (Bay((("pair", 2), ("pair", 3))),)
            ),
            "pbr_skruvby_combination": Design(
                1899,
                381,
                899,
                93,
                "283c54",
                "counter",
                "gold",
                (
                    Bay((("left", 1),)),
                    Bay((("open", 1),)),
                    Bay((("right", 1),)),
                ),
            ),
            "pbr_hauga_wall": Design(
                698, 460, 1159, 61, "8a8c88", "rim", "knob", (Bay((("pair", 2), ("open", 1))),)
            ),
            "pbr_havsta_double_slide": Design(
                1210,
                470,
                2121,
                87,
                "cbc2b2",
                "panes",
                "knob",
                (Bay((("bypass", 2), ("bypass", 3))),),
            ),
            "pbr_blaliden_tower": Design(
                349, 321, 1511, 89, "powder", "glass", "dot", (Bay((("glass", 1),)),)
            ),
            "pbr_baggebo_vitrine": Design(
                340, 298, 1159, 119, "eeeee9", "glass", "bar", (Bay((("glass", 1),)),)
            ),
            "pbr_idasen_steel": Design(
                800, 470, 1191, 116, "365744", "metal", "bar", (Bay((("split", 1), ("pair", 3))),)
            ),
            "pbr_trotten_green": Design(
                698, 349, 1099, 145, "abbfb3", "metal", "bar", (Bay((("pair", 1),)),)
            ),
            "pbr_ikea_ps_pink_case": Design(
                724, 359, 1603, 164, "e4aeb8", "glass", "dot", (Bay((("glazed", 1),)),)
            ),
            "pbr_billy_navy_glass": Design(
                800, 298, 2019, 64, "283c54", "panes", "silver", (Bay((("glazed", 1),)),)
            ),
            "pbr_idanas_glass": Design(
                1210,
                498,
                1349,
                150,
                "eeeee9",
                "frame",
                "silver",
                (
                    Bay((("drawer", 1), ("glazed", 3))),
                    Bay((("drawer", 1), ("glazed", 3))),
                ),
            ),
            "pbr_hauga_display": Design(
                1051, 359, 1159, 62, "f1ecdf", "rim", "knob", (Bay((("glazed", 1),)),)
            ),
            "pbr_alex_file": Design(
                359,
                581,
                698,
                18,
                "eeeee9",
                "flat",
                "scoop",
                (Bay((("drawer", 3), ("drawer", 1), ("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_galant_file_pair": Design(
                800,
                451,
                800,
                65,
                "eeeee9",
                "office",
                "edge",
                (Bay((("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_galant_double_bank": Design(
                1600,
                451,
                800,
                76,
                "eeeee9",
                "office",
                "edge",
                (
                    Bay((("drawer", 1), ("drawer", 1))),
                    Bay((("drawer", 1), ("drawer", 1))),
                ),
            ),
            "pbr_galant_file_tower": Design(
                511,
                451,
                1200,
                68,
                "stained_wood",
                "office",
                "bar",
                (Bay((("drawer", 1), ("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_trotten_mobile": Design(
                400,
                470,
                559,
                57,
                "eeeee9",
                "wheels",
                "edge",
                (Bay((("drawer", 2), ("drawer", 1))),),
            ),
            "pbr_mittzon_mobile": Design(
                800,
                600,
                800,
                87,
                "powder",
                "wheels",
                "bar",
                (Bay((("drawer", 3), ("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_mittzon_wall_combo": Design(
                1600,
                451,
                1289,
                72,
                "eeeee9",
                "office",
                "bar",
                (
                    Bay((("drawer", 1), ("drawer", 1), ("lift", 1))),
                    Bay((("drawer", 1), ("drawer", 1), ("lift", 1))),
                ),
            ),
            "pbr_bror_locker": Design(
                851, 400, 1911, 64, "powder", "metal", "dot", (Bay((("pair", 1),)),)
            ),
            "pbr_bror_workstation": Design(
                3400,
                400,
                1911,
                82,
                "powder",
                "metal",
                "bar",
                (
                    Bay((("pair", 1),)),
                    Bay(
                        (("drawer", 1), ("drawer", 1), ("drawer", 1), ("drawer", 1)),
                        share=2,
                        height=889,
                    ),
                    Bay((("pair", 1),)),
                ),
            ),
            "pbr_bror_bench": Design(
                851,
                400,
                889,
                98,
                "powder",
                "counter",
                "bar",
                (Bay((("drawer", 1), ("drawer", 1), ("drawer", 1), ("drawer", 1))),),
            ),
            "pbr_billy_oxberg_split": Design(
                800, 298, 2019, 67, "eeeee9", "panels", "knob", (Bay((("pair", 1),)),)
            ),
        },
    ),
)
MOTION200 = {
    name: (family, room, design)
    for family, room, designs in GROUPS
    for name, design in designs.items()
}
