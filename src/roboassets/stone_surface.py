"""Whole stone fruit with a single suture between unequal cheeks."""

import numpy as np

from .fruit_skin import pigment, spots

# Angle and twist of the suture along the fruit, radial depth, shoulder sag.
_CHEEKS = {
    "yellow_peach": (1.16, 0.31, 0.158, 0.173),
    "white_peach": (0.84, -0.25, 0.154, 0.185),
    "blush_apricot": (0.84, 0.17, 0.117, 0.111),
    "gold_apricot": (1.41, -0.32, 0.086, 0.107),
    "prune": (1.19, 0.24, 0.075, 0.028),
    "black_plum": (1.04, -0.19, 0.058, 0.046),
    "ruby_plum": (1.54, 0.33, 0.082, 0.075),
}


def _suture(spec, a, t):
    angle, twist, *_ = _CHEEKS[spec.key]
    return a + angle - twist * (t - 0.5) + 0.08 * np.sin(5 * t)


def bend(points, spec, size, phase):
    """Pull the meridian into the stalk socket, fading toward the blossom end."""
    width, height = size
    x, y, z = points.T
    t = z / height + 0.5
    r, a = np.hypot(x, y) / width, np.arctan2(y, x)
    seam = _suture(spec, a, t)
    _, _, depth, sag = _CHEEKS[spec.key]
    crease = np.cos(seam) - 1
    free = 1 - np.exp(-18 * (1 - r) - 2.4 * np.sin(2 * a) ** 2)
    groove = (0.67 * np.exp(107 * crease) + 0.33 * np.exp(11 * crease)) * depth
    cheek = (0.024 if spec.key == "prune" else 0.013) * (1 + np.cos(2 * seam + 0.24))
    drift = 0.019 * (1 + np.cos(a + phase - 2.6 * t))
    scale = 1 - free * (groove * (0.35 + t) + cheek + drift)
    # Keep the shoulder opposite the indentation at its authored maximum.
    drop = sag * np.maximum(np.cos(seam), 0) ** 7
    drop += 0.024 * np.maximum(np.sin(seam), 0) ** 2
    z = z - height * t**6 * r * drop * free
    return np.column_stack((x * scale, y * scale, z))


def plum_skin(spec, phase, coordinates, fields, maps):
    """Dark waxy skin with uneven bloom, rubbed patches and scattered flecks."""
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    seam = _suture(spec, a, z)
    light = 0.5 + 0.5 * np.cos(a + phase - 1.8 * z)
    blush = 0.61 * light + 0.20 * noise(5, 4) + 0.11 * cloud + 0.053 * speck
    if spec.key == "prune":
        tint[:] = (29, 18, 35)
        mix(blush, (85, 33, 55))
        deposit, dust = 0.73, (109, 134, 156)
    elif spec.key == "black_plum":
        tint[:] = (30, 13, 29)
        mix(blush, (84, 18, 41))
        deposit, dust = 0.55, (111, 123, 152)
    else:
        tint[:] = (149, 12, 29)
        mix(0.19 + blush, (218, 44, 25))
        mix(light**2 * (0.34 + 0.12 * cloud + 0.10 * speck), (250, 120, 31))
        deposit, dust = 0.21, (246, 172, 165)
    # A wax layer is easier to rub off at the widest part of the cheek.
    track = r * np.exp(-3 * (np.cos(a + 1.3 * z + phase) + 0.33 * np.sin(z * 6)) ** 2)
    rub = 0.58 * track + 0.29 * noise(7, 5) + 0.16 * cloud + 0.08 * speck
    remaining = 0.73 - rub + 0.062 * pore + 0.03 * grain
    # Handling breaks the film into islands with ragged edges. The thin,
    # translucent layer on a red plum is less pronounced.
    if spec.key != "ruby_plum":
        wipe = np.tanh(7 * (remaining + 0.044 * noise(89, 66) - 0.38))
        remaining = 0.79 * remaining + 0.19 * wipe + 0.14
    wax = deposit * np.clip(remaining, 0, 1)
    mix(wax, dust)
    roughness += 0.33 * wax - 0.04 * np.clip(rub, 0, 1)
    freckles, halo = spots(spec, r, 2300, 0.23)
    pale = (245, 195, 120) if spec.key == "ruby_plum" else (225, 193, 159)
    amount = 0.52 if spec.key == "ruby_plum" else 0.32
    mix((freckles + halo * 0.12) * (amount - 0.42 * wax), pale)
    stroke = np.exp(1100 * (np.cos(seam + 0.01 * speck) - 1))
    relief += 0.07 * freckles - stroke * 0.16 + 0.018 * grain
    shade -= 0.12 * stroke + 0.052 * np.exp(25 * (np.cos(seam) - 1))
    top = v > 0.5
    socket = r < np.where(top, 0.084, 0.029) * (1 + 0.11 * speck)
    mix(socket, (111, 64, 29))
    mix(socket * (0.5 + 0.27 * grain + 0.20 * pore), (192, 145, 61))
    relief -= 0.26 * socket
    roughness += 0.18 * socket


def _velvet(spec, phase, coordinates, fields, maps, *, amount):
    """Fine diffuse hairs, a thin line in the suture and a recessed stalk scar."""
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    seam = _suture(spec, a, z)
    line = np.exp(292 * (np.cos(seam) - 1))
    mix(line * (0.24 + 0.09 * cloud), (197, 94, 38))
    shade -= 0.035 * line
    nap = np.clip(0.36 + 0.38 * grain + 0.14 * speck, 0, 1)
    mix(nap * amount, (255, 226, 186))
    relief += 0.051 * grain + 0.035 * pore - 0.14 * line
    roughness += 0.105 + 0.085 * nap
    # The adherent stem has been removed, leaving an uneven edge in the socket.
    top = v > 0.5
    d = r + 0.009 * speck + 0.004 * grain
    rim = top & (d < 0.097)
    stub = top & (d < 0.061)
    tip = ~top & (d < 0.029)
    mix(rim, (163, 104, 41))
    mix(stub, (111, 71, 27))
    mix(stub * (0.57 + 0.24 * pore + 0.18 * grain), (211, 165, 96))
    mix(tip, (145, 78, 41))
    roughness += 0.12 * rim
    relief += 0.17 * rim + 0.16 * grain * stub


def apricot_skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    blush = spec.key == "blush_apricot"
    tint[:] = (242, 143, 47) if blush else (238, 164, 55)
    light = 0.42 + 0.27 * np.sin(a + phase + z) + 0.079 * cloud
    mix(light, (253, 182, 90) if blush else (252, 198, 84))
    sunny = 0.26 + 0.63 * np.cos(a + 0.15 - 0.68 * z) + 0.29 * z + 0.12 * cloud + 0.046 * speck
    mix((0.65 if blush else 0.36) * sunny, (213, 77, 55) if blush else (243, 115, 45))
    mix(z**7 * (0.4 + 0.14 * cloud), (185, 162, 65))
    fleck, halo = spots(spec, r, 790, 0.157)
    mix(0.51 * fleck + 0.21 * halo, (151, 76, 32))
    mix(0.14 * grain - 0.094, (253, 218, 153))
    shade += 0.013 * grain - 0.014 * cloud
    _velvet(spec, phase, coordinates, fields, maps, amount=0.235)


def peach_skin(spec, phase, coordinates, fields, maps):
    """Red color breaks around the crease with finer flecks along the sides."""
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    white = spec.key == "white_peach"
    tint[:] = (245, 207, 152) if white else (247, 158, 53)
    mix(0.39 + 0.19 * cloud + 0.076 * speck, (255, 233, 202) if white else (255, 190, 84))
    seam = np.cos(_suture(spec, a, z))
    stripe = noise(72, 9) + 0.43 * noise(123, 16)
    exposure = np.cos(a + 0.88 + 0.38 * phase - 0.96 * z)
    flush = 0.22 * cloud + 0.09 * speck + 0.043 * pore + 0.031 * stripe
    if white:
        blush = 0.55 + 0.44 * exposure + 0.25 * (1 - z) + flush
        mix(blush, (236, 123, 111))
        mix(0.85 * (blush - 0.32) + 0.044 * stripe, (173, 52, 51))
        mix(0.24 * speck + 0.12 * pore - 0.16, (255, 213, 173))
    else:
        blush = 0.64 + 0.435 * exposure + 0.13 * z + flush
        mix(blush, (230, 81, 45))
        mix(1.27 * (blush - 0.57) + 0.053 * stripe, (149, 30, 46))
        mix(0.13 * speck + 0.12 * pore - 0.12, (254, 176, 96))
    mix(
        z**9 * (0.44 + 0.19 * speck) + 0.19 * np.exp(39 * (seam - 1)),
        (246, 203, 116) if not white else (251, 222, 173),
    )
    dot, halo = spots(spec, r, 4200, 0.175)
    mix(0.47 * dot + 0.11 * halo, (255, 235, 194))
    shade += 0.021 * grain - 0.013 * cloud + 0.011 * stripe
    relief += 0.037 * stripe + 0.048 * pore
    _velvet(spec, phase, coordinates, fields, maps, amount=0.29)
