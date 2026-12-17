"""Unpowered products with dimensioned controls, panels and connector faces."""

from . import construction as c
from .construction import Block, rod, row
from .displays import Display

_TOP = (0, 0, 1)
_FRONT = (0, -1, 0)


def _network():
    group = Display("network_hardware", "server_room")
    # Ports are recessed cells with continuous dividers, not printed black squares.
    for name, w, d, h, grams, stock, count, tiers, antennas in [
        ("fiber_gateway", 154, 115, 39, 380, c.white, 3, 1, 0),
        ("wifi_router", 220, 138, 33, 545, c.iron, 5, 1, 3),
        ("mesh_base", 126, 126, 87, 590, c.mint, 2, 1, 0),
        ("edge_switch", 163, 101, 28, 430, c.blue, 8, 1, 0),
        ("rack_switch", 440, 251, 44, 3100, c.iron, 24, 1, 0),
        ("distribution_switch", 442, 315, 62, 4800, c.steel, 24, 2, 0),
        ("industrial_gateway", 118, 104, 70, 700, c.teal, 4, 2, 1),
        ("wireless_bridge", 137, 85, 32, 325, c.white, 2, 1, 2),
        ("poe_injector", 81, 140, 35, 290, c.iron, 2, 1, 0),
        ("firewall_appliance", 282, 183, 48, 1650, c.red, 6, 1, 0),
    ]:
        depth = 13
        port_width = 16 * count + 2
        port_height = 13 * tiers + 2
        y = -d / 2 - depth / 2
        z = (h - port_height) / 2
        parts = [
            Block(stock, w, d, h, name="case"),
            Block(c.rubber, port_width, 1, port_height, y=-d / 2 - 0.5, z=z, name="ports"),
            *row(count + 1, 16, Block(c.steel, 2, depth - 1, port_height - 4, y=y - 0.5, z=z + 2)),
            *row(
                2,
                port_height - 2,
                Block(c.steel, port_width, depth - 1, 2, y=y - 0.5, z=z + (port_height - 2) / 2),
                "z",
            ),
        ]
        if tiers == 2:
            parts.extend(row(count, 16, Block(c.steel, 14, depth - 1, 2, y=y - 0.5, z=z + 13)))
        parts.extend(row(3, 6, Block(c.green, 3, 5, 1, x=-w / 2 + 14, y=-d / 2 + 10, z=h)))
        parts.extend(row(6, 8, Block(c.rubber, 4, d * 0.36, 1, x=w / 5, y=0, z=h)))
        for i in range(antennas):
            x = (i - (antennas - 1) / 2) * w * 0.4
            parts.extend(
                [
                    rod(c.iron, "z", 12, 14, x, d / 2 - 10, h),
                    rod(stock, "z", 135, 8, x, d / 2 - 10, h + 12),
                ]
            )
        group.product(
            name,
            grams,
            *parts,
            target=(
                "connect",
                1,
                (-(count - 1) * 16 / port_width, -1, -13 * (tiers - 1) / port_height),
            ),
        )
    return group.arrange()


def _bench():
    group = Display("bench_instruments", "electronics_lab")
    for name, w, d, h, s, m, screen, knobs, ports in [
        ("bench_multimeter", 222, 267, 93, c.mint, 2560, 112, 1, 5),
        ("digital_oscilloscope", 335, 155, 161, c.white, 3400, 174, 4, 4),
        ("waveform_generator", 246, 257, 106, c.white, 2460, 115, 2, 2),
        ("electronic_load", 285, 340, 124, c.iron, 5100, 138, 1, 4),
        ("rf_analyzer", 385, 312, 202, c.blue, 7800, 212, 3, 2),
        ("impedance_meter", 275, 238, 112, c.teal, 2680, 141, 2, 5),
        ("frequency_counter", 222, 295, 88, c.iron, 2380, 133, 0, 3),
        ("temperature_logger", 188, 140, 91, c.mint, 1280, 87, 1, 6),
        ("dual_channel_supply", 325, 324, 136, c.white, 5800, 142, 4, 6),
        ("logic_probe_station", 256, 181, 98, c.purple, 1990, 151, 0, 8),
    ]:
        face = -d / 2
        x = -(w - screen) / 2 + 12
        parts = [
            Block(s, w, d, h, z=8),
            *c.feet(c.rubber, w - 26, d - 24, 8, 18),
            Block(c.iron, screen, 6, h - 48, x, face - 3, 47),
            Block(c.glass, screen - 12, 2, h - 60, x, face - 7, 53, name="display"),
        ]
        parts.extend(row(ports, 22, rod(c.steel, "y", 14, 14, x, face - 7, 21)))
        parts.extend(row(ports, 22, rod(c.rubber, "y", 2, 8, x, face - 15, 24)))
        control_x = screen / 2 + 5
        for i in range(knobs):
            parts.append(
                rod(
                    c.iron,
                    "y",
                    22,
                    23,
                    control_x + (i % 2 - 0.5) * 32,
                    face - 11,
                    h - 25 - 30 * (i // 2),
                )
            )
        parts.extend(row(3, 16, Block(c.yellow, 11, 5, 8, control_x, face - 2.5, 21)))
        parts.extend(row(7, 9, Block(c.iron, 4, d * 0.45, 1, x=w / 4, z=h + 8)))
        group.product(name, m, *parts, target=("read", 6, _FRONT))
    return group.arrange()


def _studio():
    group = Display("studio_audio", "recording_studio")
    for name, w, d, stock, grams, tracks, knobs, keys, meters in [
        ("fader_bank", 274, 179, c.iron, 1170, 8, 1, 1, False),
        ("podcast_mixer", 340, 235, c.blue, 1590, 6, 2, 2, True),
        ("dj_controller", 435, 255, c.iron, 2200, 4, 3, 3, True),
        ("monitor_controller", 218, 156, c.steel, 850, 2, 1, 3, True),
        ("synth_module", 388, 158, c.purple, 1850, 10, 3, 1, False),
        ("lighting_console", 513, 273, c.iron, 4280, 12, 1, 2, True),
        ("drum_machine", 289, 201, c.red, 1400, 8, 2, 4, False),
        ("sampler_pad", 247, 220, c.iron, 1350, 4, 1, 4, True),
        ("field_mixer", 202, 142, c.teal, 940, 5, 1, 2, False),
        ("loop_station", 312, 193, c.iron, 1840, 5, 2, 2, True),
    ]:
        step = (w - 20) / tracks
        parts = [Block(stock, w, d, 34), Block(c.rubber, w - 6, d - 6, 6, z=34, name="panel")]
        for j in range(knobs):
            parts.extend(row(tracks, step, rod(c.steel, "z", 14, 15, y=d / 2 - 17 - j * 23, z=40)))
        for j in range(keys):
            parts.extend(
                row(
                    tracks,
                    step,
                    Block(
                        c.orange if j == 0 else c.white,
                        step * 0.72,
                        15,
                        4,
                        y=-d / 2 + 17 + j * 19,
                        z=40,
                    ),
                )
            )
        low = -d / 2 + keys * 19 + 15
        high = d / 2 - knobs * 23 - 15
        if meters:
            parts.append(Block(c.glass, w - 32, 19, 3, y=high - 10, z=40))
            high -= 25
        if high > low + 22:
            parts.extend(
                row(tracks, step, Block(c.steel, 3, high - low, 2, y=(high + low) / 2, z=40))
            )
            for i in range(tracks):
                parts.append(
                    Block(
                        c.white,
                        18,
                        9,
                        7,
                        (i - (tracks - 1) / 2) * step,
                        low + (high - low) * (0.25 + 0.2 * (i % 3)),
                        42,
                    )
                )
        group.product(name, grams, *parts, target=("adjust", 1, (0, 0, 1)))
    return group.arrange()


def _meters(family, environment, specs):
    group = Display(family, environment)
    for name, w, d, h, grams, stock, display, keys, tip in specs:
        # Handheld instruments rest on their backs, readout facing upwards.
        parts = [
            Block(stock, w, d, h),
            *row(2, w + 4, Block(c.rubber, 4, d * 0.8, h * 0.82, z=h * 0.08)),
            Block(c.iron, w - 12, display, 3, y=d / 2 - 10 - display / 2, z=h),
            Block(
                c.glass, w - 18, display - 6, 1, y=d / 2 - 10 - display / 2, z=h + 3, name="screen"
            ),
        ]
        for j in range(keys):
            parts.extend(
                row(
                    3,
                    (w - 12) / 3,
                    Block(
                        c.orange if not j else c.white,
                        (w - 18) / 4,
                        9,
                        4,
                        y=d / 2 - display - 22 - j * 14,
                        z=h,
                    ),
                )
            )
        if tip == "dial":
            parts.append(rod(c.iron, "z", 14, w * 0.51, y=-d / 2 + w * 0.37, z=h))
            parts.append(Block(c.yellow, 5, w * 0.4, 2, y=-d / 2 + w * 0.37, z=h + 14))
        elif tip == "wand":
            parts.extend(
                [
                    rod(c.steel, "y", 82, 6, 0, d / 2 + 41, h / 2 - 3),
                    rod(c.iron, "y", 16, 10, 0, d / 2 + 90, h / 2 - 5),
                ]
            )
        elif tip == "socket":
            parts.extend(row(2, w * 0.38, rod(c.steel, "y", 11, 10, y=d / 2 + 5.5, z=h / 2 - 5)))
        elif tip == "optical":
            parts.extend(
                [
                    Block(c.iron, w - 10, 12, h - 6, y=d / 2 + 6, z=3),
                    rod(c.glass, "y", 5, 12, y=d / 2 + 14.5, z=h / 2 - 6),
                ]
            )
        elif tip == "grille":
            parts.extend(row(5, 7, Block(c.rubber, 3, 22, 1, y=-d / 2 + 21, z=h)))
        elif tip == "aerial":
            parts.append(rod(c.rubber, "y", 58, 8, -w / 4, d / 2 + 29, h / 2 - 4))
        elif tip == "dome":
            parts.extend(
                [
                    rod(c.iron, "z", 5, 34, y=-d / 2 + 25, z=h),
                    rod(c.white, "z", 13, 24, y=-d / 2 + 25, z=h + 5),
                ]
            )
        else:
            raise ValueError(tip)
        group.product(name, grams, *parts, target=("read", 4, _TOP))
    return group.arrange()


def _field():
    return _meters(
        "field_meters",
        "field_service",
        [
            ("climate_meter", 62, 148, 32, 180, c.blue, 49, 2, "grille"),
            ("illuminance_meter", 74, 176, 38, 245, c.orange, 51, 2, "dome"),
            ("laser_distance_meter", 51, 113, 27, 127, c.red, 35, 3, "optical"),
            ("moisture_meter", 66, 145, 33, 198, c.green, 43, 2, "socket"),
            ("inspection_thermometer", 49, 116, 24, 91, c.white, 34, 2, "wand"),
            ("handheld_multimeter", 92, 201, 42, 486, c.yellow, 58, 1, "dial"),
            ("portable_signal_meter", 76, 157, 39, 365, c.teal, 58, 3, "aerial"),
            ("optical_tachometer", 65, 164, 36, 210, c.blue, 46, 1, "optical"),
            ("coating_gauge", 63, 131, 27, 162, c.orange, 47, 2, "socket"),
            ("air_quality_monitor", 87, 173, 47, 354, c.white, 72, 2, "grille"),
        ],
    )


def _care():
    return _meters(
        "patient_monitors",
        "clinic",
        [
            ("pulse_monitor", 66, 124, 26, 145, c.white, 52, 1, "socket"),
            ("portable_ecg", 96, 164, 32, 297, c.mint, 65, 3, "socket"),
            ("forehead_thermometer", 46, 118, 32, 116, c.blue, 31, 1, "optical"),
            ("hearing_screening_unit", 83, 162, 38, 346, c.purple, 50, 3, "grille"),
            ("patient_pager", 58, 107, 23, 89, c.teal, 35, 1, "aerial"),
            ("skin_scanner", 71, 156, 41, 280, c.white, 59, 2, "optical"),
            ("handheld_spirometer", 86, 192, 39, 365, c.teal, 78, 2, "grille"),
            ("therapy_controller", 72, 154, 31, 235, c.blue, 41, 2, "dial"),
            ("portable_vitals_display", 114, 205, 44, 637, c.iron, 97, 3, "aerial"),
            ("light_therapy_timer", 70, 145, 33, 198, c.mint, 36, 2, "dome"),
        ],
    )


def _speakers():
    g = Display("sound_systems", "living_room")
    for name, s, w, d, h, m, drivers, tweeter, port in [
        ("bookshelf_speaker", c.wood, 180, 230, 315, 4200, 1, True, True),
        ("floorstanding_speaker", c.iron, 228, 297, 942, 13400, 3, True, True),
        ("satellite_speaker", c.white, 108, 122, 175, 950, 1, True, False),
        ("pa_cabinet", c.iron, 410, 380, 745, 17800, 2, False, True),
        ("guitar_amplifier", c.leather, 470, 215, 422, 11800, 1, False, False),
        ("bass_cabinet", c.iron, 545, 355, 740, 24200, 2, False, False),
        ("active_subwoofer", c.wood, 359, 417, 435, 15600, 1, False, True),
        ("desktop_speaker", c.mint, 84, 110, 154, 480, 1, True, True),
        ("column_array", c.iron, 140, 151, 981, 6750, 7, True, False),
        ("stage_monitor", c.blue, 325, 297, 560, 9840, 1, True, False),
    ]:
        parts = [Block(s, w, d, h, z=8), *c.feet(c.rubber, w - 20, d - 18, 8, 14)]
        top = h - 15
        if tweeter:
            r = min(32, w * 0.17)
            parts.append(rod(c.brass, "y", 9, 2 * r, 0, -d / 2 - 4.5, top - 2 * r))
            top -= 2 * r + 10
        if port:
            parts.append(Block(c.rubber, w * 0.61, 5, 14, y=-d / 2 - 2.5, z=19))
        low = 45 if port else 18
        pitch = (top - low) / drivers
        diameter = min(w * 0.82, pitch * 0.92)
        for i in range(drivers):
            z = low + (i + 0.5) * pitch
            parts.extend(
                [
                    rod(c.rubber, "y", 9, diameter, 0, -d / 2 - 4.5, z - diameter / 2),
                    rod(c.iron, "y", 6, diameter * 0.77, 0, -d / 2 - 12, z - diameter * 0.385),
                    rod(c.steel, "y", 5, diameter * 0.24, 0, -d / 2 - 17.5, z - diameter * 0.12),
                ]
            )
        parts.append(Block(c.brass, 26, 2, 7, y=-d / 2 - 1, z=h - 4, name="badge"))
        g.product(name, m, *parts, target=("read", -1, _FRONT))
    return g.arrange()


GROUPS = (_network(), _bench(), _studio(), _field(), _care(), _speakers())
