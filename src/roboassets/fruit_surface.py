"""One skin for the GLB, Studio and live RGB, depth and instance cameras."""

from collections.abc import Callable
from dataclasses import dataclass, field
from functools import lru_cache
from math import tau
from zlib import crc32

import numpy as np

from . import (
    avocado_surface,
    banana_surface,
    broccoli_surface,
    bulb_surface,
    carrot_surface,
    cauliflower_surface,
    citrus_surface,
    coconut_surface,
    cucumber_surface,
    eggplant_surface,
    fig_surface,
    fruit_skin,
    ginger_surface,
    kiwi_surface,
    mango_surface,
    melon_surface,
    mushroom_surface,
    passion_surface,
    pepper_surface,
    persimmon_surface,
    pome_surface,
    pomegranate_surface,
    potato_surface,
    root_surface,
    squash_surface,
    stone_surface,
    sweet_corn_surface,
    sweet_potato_surface,
    tomato_surface,
)
from .fresh import specimen_info
from .surface_maps import deform, unwrap


@dataclass(frozen=True)
class _Surface:
    """Shape, maps and attachments share the same azimuth for each specimen."""

    bend: Callable
    skin: Callable
    parts: dict[str, Callable] = field(default_factory=dict)
    profile: Callable | None = None
    texture_size: tuple[int, int] = (384, 576)


_SURFACES = {
    "cauliflower": _Surface(
        cauliflower_surface.bend,
        cauliflower_surface.skin,
        {"leaves": cauliflower_surface.leaves},
        texture_size=(480, 768),
    ),
    "broccoli": _Surface(
        broccoli_surface.bend,
        broccoli_surface.skin,
        {
            "sprays": broccoli_surface.sprays,
            "florets": broccoli_surface.florets,
            "leaves": broccoli_surface.leaves,
        },
        texture_size=(288, 384),
    ),
    "coconut": _Surface(
        coconut_surface.bend,
        coconut_surface.skin,
        {"coir": coconut_surface.coir},
        texture_size=(640, 896),
    ),
    "sweet_corn": _Surface(
        sweet_corn_surface.bend, sweet_corn_surface.skin, texture_size=(896, 512)
    ),
    "ginger": _Surface(ginger_surface.bend, ginger_surface.skin, texture_size=(512, 512)),
    "banana": _Surface(banana_surface.bend, banana_surface.skin, texture_size=(768, 416)),
    "cucumber": _Surface(cucumber_surface.bend, cucumber_surface.skin, texture_size=(800, 384)),
    "carrot": _Surface(carrot_surface.bend, carrot_surface.skin, texture_size=(704, 384)),
    "sweet_potato": _Surface(
        sweet_potato_surface.bend, sweet_potato_surface.skin, texture_size=(512, 640)
    ),
    "potato": _Surface(potato_surface.bend, potato_surface.skin, texture_size=(512, 640)),
    "mango": _Surface(mango_surface.bend, mango_surface.skin, texture_size=(512, 640)),
    "bell_pepper": _Surface(
        pepper_surface.bend, pepper_surface.skin, {"crown": pepper_surface.crown}
    ),
    "tomato": _Surface(
        tomato_surface.bend,
        tomato_surface.skin,
        {"calyx": tomato_surface.calyx, "stem": tomato_surface.stem},
        texture_size=(256, 384),
    ),
    "pomegranate": _Surface(
        pomegranate_surface.bend, pomegranate_surface.skin, {"crown": pomegranate_surface.crown}
    ),
    "cantaloupe": _Surface(melon_surface.bend, melon_surface.skin),
    "chestnut_mushroom": _Surface(
        mushroom_surface.bend, mushroom_surface.skin, profile=mushroom_surface.profile
    ),
    "butternut_squash": _Surface(
        squash_surface.bend, squash_surface.skin, {"crown": squash_surface.crown}
    ),
    "eggplant": _Surface(
        eggplant_surface.bend, eggplant_surface.skin, {"crown": eggplant_surface.crown}
    ),
    "fig": _Surface(fig_surface.bend, fig_surface.skin, {"crown": fig_surface.crown}),
    "passion_fruit": _Surface(passion_surface.bend, passion_surface.skin),
    "kiwi": _Surface(kiwi_surface.bend, kiwi_surface.skin),
    "persimmon": _Surface(
        persimmon_surface.bend, persimmon_surface.skin, {"crown": persimmon_surface.crown}
    ),
    "apple": _Surface(pome_surface.apple, pome_surface.apple_skin, {"stem": fruit_skin.stalk}),
    "pear": _Surface(pome_surface.pear, pome_surface.pear_skin, {"stem": fruit_skin.stalk}),
    "satsuma": _Surface(
        citrus_surface.satsuma, citrus_surface.satsuma_skin, {"crown": citrus_surface.button}
    ),
    "white_grapefruit": _Surface(
        citrus_surface.grapefruit, citrus_surface.grapefruit_skin, {"crown": citrus_surface.button}
    ),
    "juicing_orange": _Surface(
        citrus_surface.orange, citrus_surface.orange_skin, {"crown": citrus_surface.button}
    ),
    "lemon": _Surface(citrus_surface.bend, citrus_surface.skin, profile=citrus_surface.profile),
    "lime": _Surface(citrus_surface.bend, citrus_surface.skin, profile=citrus_surface.profile),
    "peach": _Surface(stone_surface.bend, stone_surface.peach_skin),
    "apricot": _Surface(stone_surface.bend, stone_surface.apricot_skin),
    "plum": _Surface(stone_surface.bend, stone_surface.plum_skin, {"stem": fruit_skin.stalk}),
    "avocado": _Surface(avocado_surface.bend, avocado_surface.skin),
    "garlic": _Surface(
        bulb_surface.garlic,
        bulb_surface.garlic_skin,
        {"stem": bulb_surface.hardneck, "roots": bulb_surface.roots},
    ),
    "red_onion": _Surface(
        bulb_surface.onion,
        bulb_surface.onion_skin,
        {"stem": bulb_surface.papery_neck, "roots": bulb_surface.roots},
    ),
    "shallot": _Surface(
        bulb_surface.shallot,
        bulb_surface.shallot_skin,
        {"stem": bulb_surface.papery_neck, "roots": bulb_surface.roots},
    ),
    "radish": _Surface(
        root_surface.radish,
        root_surface.radish_skin,
        {"crown": root_surface.crown},
        profile=root_surface.profile,
    ),
    "beetroot": _Surface(
        root_surface.beet,
        root_surface.beet_skin,
        {"crown": root_surface.crown},
        profile=root_surface.profile,
    ),
    "kohlrabi": _Surface(
        root_surface.kohlrabi, root_surface.kohlrabi_skin, {"crown": root_surface.crown}
    ),
}


def _skin(recipe, spec, part, phase, coarse):
    if spec.food == "broccoli":
        profile = broccoli_surface.stalk(spec)
        size = spec.diameter_mm / 2000, spec.body_mm / 1000
    elif spec.loft:
        profile = spec.loft.profile(spec)
        size = spec.diameter_mm / 2000, spec.loft.axes(spec)[0] / 1000
    else:
        profile = recipe.profile(spec, part) if recipe.profile else part.profile
        size = part.size
    if not coarse:
        profile = fruit_skin.smooth(profile)
    sides = 36 if coarse else 96
    if spec.food == "cauliflower":
        profile = fruit_skin.smooth(profile)
        sides = 96 if coarse else 208
    if spec.food == "sweet_corn":
        profile, sides = sweet_corn_surface.grid(spec, profile, coarse)
    if spec.food == "coconut":
        # Carry each eye depression across multiple rings near the pole.
        profile = fruit_skin.smooth(profile)
        sides = 72 if coarse else 144
    if spec.key == "ripe_passion":
        # Sample the folded rind with enough points between adjacent creases.
        profile = fruit_skin.smooth(profile)
        sides = 64 if coarse else 144
    xyz, faces, normals, uv, distance, path = unwrap(profile, sides)

    def bend(points):
        shaped = recipe.bend(points, spec, size, phase)
        if spec.loft and spec.loft.grip_at is None:
            return spec.loft.bend(shaped, spec, points[:, 2])
        return shaped

    deform(xyz, normals, bend, size[0])
    maps = _paint(recipe, spec, part.finish.rgb, distance, path, phase)
    return xyz, faces, normals, uv, maps


def _paint(recipe, spec, color, distance, path, phase):
    # Use periodic fields so the longitude seam stays invisible even in a wrist view.
    rng = np.random.default_rng(crc32(spec.key.encode()))
    h, w = recipe.texture_size
    v, u = np.mgrid[0:h, 0:w]
    u, v = (u + 0.5) / w, 1 - (v + 0.5) / h
    radius, z = path.T
    rho = np.interp(v, distance, radius) / max(radius)
    level = (np.interp(v, distance, z) - min(z)) / np.ptp(z)
    angle = tau * u

    def noise(nx, ny, *, planar=False):
        # Use Cartesian sampling for flat cuts and broad caps. A UV
        # stripe at every longitude would converge to a star at the pole.
        if planar:
            u0 = 0.5 + 0.499 * rho * np.cos(angle)
            v0 = 0.5 + 0.499 * rho * np.sin(angle)
        else:
            u0, v0 = u, v
        field = rng.standard_normal((ny + 1, nx))
        x = (u0 * nx).astype(int)
        y = (v0 * ny).astype(int)
        sx, sy = u0 * nx - x, v0 * ny - y
        fx, fy = sx * sx * (3 - 2 * sx), sy * sy * (3 - 2 * sy)
        next_x = (x + 1) % nx
        low = field[y, x] * (1 - fx) + field[y, next_x] * fx
        high = field[y + 1, x] * (1 - fx) + field[y + 1, next_x] * fx
        return low * (1 - fy) + high * fy

    cloud, speck, pore = noise(13, 8), noise(47, 32), noise(151, 105)
    grain = rng.standard_normal(u.shape)
    tint = np.broadcast_to(np.asarray(color), (h, w, 3)).copy()
    roughness = 0.8 + 0.043 * speck + 0.021 * grain
    relief = 0.023 * pore + 0.012 * grain
    shade = 1 + 0.033 * cloud + 0.014 * speck + 0.012 * grain
    recipe.skin(
        spec,
        phase,
        (level, rho, angle, v),
        (cloud, speck, pore, grain, noise),
        (tint, shade, roughness, relief),
    )
    shade -= 0.21 * np.exp(-rho * 8)
    du = (np.roll(relief, -1, 1) - np.roll(relief, 1, 1)) * 0.5
    fade = np.minimum(1, rho * 5)
    normals = np.stack((-du * fade, np.gradient(relief, axis=0) * fade, np.ones_like(du)), axis=-1)
    normals /= np.linalg.norm(normals, axis=-1, keepdims=True)
    metal_rough = np.stack((np.ones_like(du), roughness, np.zeros_like(du)), axis=-1)
    return tuple(
        np.uint8(np.clip(np.rint(x), 0, 255))
        for x in (shade[..., None] * tint, 127.5 * (1 + normals), 255 * metal_rough)
    )


@lru_cache(maxsize=128)
def surface(key, part, coarse=False):
    spec = specimen_info(key)
    recipe = _SURFACES[spec.food]
    # Repeatable azimuth, independent of sampler order and process hash seeds.
    phase = tau * crc32(spec.key.encode()) / 2**32
    if part.name == "skin":
        return _skin(recipe, spec, part, phase, coarse)
    if part.name == "florets":
        return recipe.parts[part.name](spec, part, phase, coarse)
    if spec.loft and spec.loft.branches and part.name.startswith("branch_"):
        index = int(part.name.split("_")[1])
        branch = spec.loft.branches[index]
        phase += 2.4 * (index + 1)
        *mesh, distance, path = ginger_surface.finger(branch, spec, part, phase, coarse)
        bud = _Surface(ginger_surface.bend, ginger_surface.bud, texture_size=(224, 384))
        return (*mesh, _paint(bud, spec, part.finish.rgb, distance, path, phase))
    if part.name not in recipe.parts:
        raise ValueError(f"Unknown {spec.food} surface {part.name!r}")
    return recipe.parts[part.name](spec, part, phase)
