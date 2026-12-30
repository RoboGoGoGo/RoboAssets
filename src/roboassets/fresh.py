"""Whole produce alternatives. The slot identifies the object, the specimen its realization.

Dimensions describe representative specimens, in millimetres, with the stem up.
They are author estimates, not measurements of individual fruit. See docs/fresh.md.
"""

from dataclasses import dataclass
from functools import lru_cache
from math import isfinite
from numbers import Real

# These are aliases for the same whole ingredient. Slices, packages, purees,
# other fruits in the same storage bin and attached greenhouse fruit are distinct.
_FOODS = {
    "garlic": ("garlic",),
    "red_onion": ("red_onion",),
    "shallot": ("shallot",),
    "tomato": ("tomato", "salad_tomato"),
    "apple": ("apple", "granny_smith"),
    "pear": ("pear", "conference_pear"),
    "lemon": ("lemon",),
    "lime": ("lime",),
    "plum": ("plum",),
    "avocado": ("avocado", "hass_avocado"),
}
_FAMILY = {alias: family for family, aliases in _FOODS.items() for alias in aliases}
# A named cultivar is a narrower request than the generic ingredient.
_FIXED = {"granny_smith": "green_apple", "conference_pear": "long_pear", "hass_avocado": "hass"}


@dataclass(frozen=True)
class Specimen:
    key: str
    label: str
    food: str
    shape: str
    color: str
    diameter_mm: int
    body_mm: int
    crown_mm: int
    mass_g: int
    rgb: tuple
    roughness: float
    ribs: int = 0
    depth: float = 0

    @property
    def bulb(self):
        return self.food in ("garlic", "red_onion", "shallot")

    @property
    def aliases(self):
        return tuple(k for k in _FOODS[self.food] if _FIXED.get(k, self.key) == self.key)

    @property
    def size_mm(self):
        return (self.diameter_mm, self.diameter_mm, self.body_mm + self.crown_mm)

    @property
    def grip_height_mm(self):
        from .fruit_shape import profile

        return round(max(profile(self))[1] * 1000, 6)

    def metadata(self):
        """JSON-friendly record, also used by the kitchen browser and the dataset."""
        return {
            "key": self.key,
            "label": self.label,
            "food": self.food,
            "state": "whole",
            "shape": self.shape,
            "color": self.color,
            "size_mm": list(self.size_mm),
            "mass_g": self.mass_g,
            "grip_width_mm": self.diameter_mm,
            "grip_height_mm": self.grip_height_mm,
            "source": "estimated",
        }

    def build(self, *, as_name=None, fidelity="L1"):
        """Materialize at native size without changing the semantic instance ID."""
        from .fruit_shape import build

        name = self.food if as_name is None else as_name
        if name not in self.aliases or fidelity not in ("L0", "L1"):
            raise ValueError("Incompatible specimen, food or fidelity")
        return build(self, name, fidelity)


# Width, body height, crown projection, mass, skin, roughness, lobes, lobe depth.
# Order is part of the sampler. Persist keys in recipes, never list positions.
# fmt: off
_ITEMS = (
    Specimen("cherry", "Red cherry", "tomato", "cherry", "red", 23, 23, 2, 6, (202, 31, 17), .25, 4, .014),
    Specimen("grape", "Red grape", "tomato", "grape", "red", 24, 34, 0, 11, (193, 31, 17), .28),
    Specimen("honey", "Golden cocktail", "tomato", "cocktail", "gold", 39, 36, 4, 29, (246, 151, 14), .28, 5, .021),
    Specimen("campari", "Red cocktail", "tomato", "cocktail", "red", 43, 40, 4, 39, (207, 38, 18), .26, 5, .032),
    Specimen("cocoa", "Brown cocktail", "tomato", "cocktail", "brown", 45, 39, 4, 42, (138, 48, 33), .29, 5, .04),
    Specimen("baby_roma", "Small plum", "tomato", "roma", "red", 39, 52, 0, 43, (202, 43, 22), .34, 3, .025),
    Specimen("roma", "Roma", "tomato", "roma", "red", 47, 64, 0, 78, (191, 36, 18), .33, 3, .036),
    Specimen("vine", "Red vine", "tomato", "round", "red", 54, 47, 6, 71, (189, 30, 17), .25, 6, .051),
    Specimen("salad", "Salad", "tomato", "round", "red", 60, 51, 2, 93, (214, 48, 25), .3, 5, .04),
    Specimen("fluted", "Fluted heirloom", "tomato", "ribbed", "red", 65, 49, 6, 109, (187, 38, 27), .31, 9, .155),
    Specimen("sunrise", "Striped slicer", "tomato", "slicer", "orange", 74, 59, 5, 166, (235, 104, 26), .32, 7, .065),
    Specimen("beefsteak", "Pink beefsteak", "tomato", "ribbed", "pink", 93, 68, 8, 286, (204, 65, 68), .33, 10, .11),
    Specimen("lunch_apple", "Small red apple", "apple", "gala", "red", 61, 57, 5, 103, (184, 28, 32), .34, 5, .04),
    Specimen("gala", "Striped Gala", "apple", "gala", "red", 69, 64, 4, 144, (176, 32, 32), .36, 5, .046),
    Specimen("green_apple", "Granny Smith", "apple", "pippin", "green", 76, 72, 7, 188, (155, 185, 52), .37, 5, .056),
    Specimen("orchard", "Golden apple", "apple", "pippin", "yellow", 73, 71, 6, 166, (205, 182, 64), .41, 5, .05),
    Specimen("red_pear", "Red Bartlett", "pear", "bartlett", "red", 61, 82, 11, 133, (158, 49, 32), .46),
    Specimen("bartlett", "Yellow Bartlett", "pear", "bartlett", "yellow", 69, 92, 12, 181, (204, 190, 53), .48),
    Specimen("long_pear", "Conference pear", "pear", "conference", "green", 64, 102, 10, 160, (152, 159, 58), .54),
    Specimen("eureka", "Eureka lemon", "lemon", "lemon", "yellow", 59, 82, 0, 126, (242, 196, 31), .41),
    Specimen("lisbon", "Lisbon lemon", "lemon", "pointed", "yellow", 62, 91, 0, 145, (238, 191, 16), .43),
    Specimen("meyer", "Meyer lemon", "lemon", "meyer", "gold", 56, 64, 0, 98, (245, 176, 26), .36),
    Specimen("key_lime", "Key lime", "lime", "key", "green", 42, 45, 0, 43, (159, 176, 42), .37),
    Specimen("persian", "Persian lime", "lime", "tahiti", "green", 51, 63, 0, 80, (88, 142, 33), .36),
    Specimen("orchard_lime", "Small green lime", "lime", "tahiti", "green", 47, 55, 0, 62, (74, 133, 27), .4),
    Specimen("prune", "European prune plum", "plum", "damson", "purple", 41, 54, 3, 50, (75, 44, 85), .49),
    Specimen("black_plum", "Black plum", "plum", "plum", "purple", 54, 52, 0, 79, (71, 25, 48), .39),
    Specimen("ruby_plum", "Red plum", "plum", "plum", "red", 58, 55, 2, 93, (146, 32, 49), .35),
    Specimen("hass", "Hass avocado", "avocado", "hass", "brown", 64, 88, 0, 162, (60, 43, 34), .5),
    Specimen("fuerte", "Fuerte avocado", "avocado", "fuerte", "green", 67, 105, 0, 205, (74, 111, 36), .44),
    Specimen("white_garlic", "White hardneck", "garlic", "hardneck", "ivory", 53, 41, 15, 46, (226, 218, 193), .61, 6, .125),
    Specimen("purple_stripe", "Purple stripe", "garlic", "striped_garlic", "purple", 45, 35, 12, 29, (228, 210, 192), .62, 9, .11),
    Specimen("red_globe", "Red globe", "red_onion", "onion", "red", 65, 62, 9, 131, (137, 47, 60), .44, 6, .017),
    Specimen("red_flat", "Flat red onion", "red_onion", "flattened", "purple", 73, 52, 11, 126, (111, 37, 66), .42, 7, .021),
    Specimen("long_shallot", "Long rose shallot", "shallot", "elongated", "rose", 30, 54, 13, 21, (172, 78, 60), .52, 3, .044),
    Specimen("copper_shallot", "Copper shallot", "shallot", "teardrop", "copper", 32, 44, 12, 19, (179, 93, 51), .49, 4, .038),
    Specimen("button_shallot", "Round shallot", "shallot", "button", "gold", 31, 30, 7, 14, (183, 104, 54), .48, 5, .022),
)
# fmt: on
_INDEX = {row.key: row for row in _ITEMS}


def specimen_info(key):
    """Look up an exact choice, failing closed if a saved key is not installed."""
    if not isinstance(key, str) or key not in _INDEX:
        raise ValueError(f"Unknown fresh food specimen {key!r}")
    return _INDEX[key]


def _limits(values, length):
    if (
        not isinstance(values, (tuple, list))
        or len(values) != length
        or any(
            isinstance(n, bool) or not isinstance(n, Real) or not isfinite(n) or n < 0
            for n in values
        )
    ):
        raise ValueError("Expected finite non-negative dimensions")
    return tuple(values)


def alternatives(
    food, *, state="whole", max_size_mm=None, grasp_mm=None, max_mass_g=None, color=None, shape=None
):
    """List same-food candidates that fit the slot and parallel gripper, without scaling."""
    envelope = _limits(max_size_mm, 3) if max_size_mm is not None else None
    grip = _limits(grasp_mm, 2) if grasp_mm is not None else None
    if grip and grip[0] > grip[1]:
        raise ValueError("Invalid grasp interval")
    if max_mass_g is not None:
        _limits([max_mass_g], 1)
    return tuple(
        row
        for row in _ITEMS
        if state == "whole"
        and food in row.aliases
        and (not envelope or all(a <= b for a, b in zip(row.size_mm, envelope, strict=True)))
        and (not grip or grip[0] <= row.diameter_mm <= grip[1])
        and (max_mass_g is None or row.mass_g <= max_mass_g)
        and (color is None or row.color == color)
        and (shape is None or row.shape == shape)
    )


def pick_specimen(food, seed, *, slot="", key=None, **limits):
    """Deterministic choice per placement. A pinned choice must still fit."""
    if type(seed) is not int or seed < 0 or not isinstance(slot, str) or not slot.isascii():
        raise ValueError("Expected a non-negative integer seed and ASCII placement ID")
    choices = alternatives(food, **limits)
    if key is not None:
        selected = specimen_info(key)
        if selected not in choices:
            raise ValueError(f"{key!r} is incompatible with {food!r} at {slot!r}")
        return selected
    if not choices:
        raise ValueError(f"No compatible {food!r} specimen at {slot!r}")
    return _pick(choices, seed, slot)


def _pick(choices, seed, slot):
    # Specified explicitly so Studio can reproduce the choice without a Python PRNG.
    offset = 0
    for c in slot:
        offset = (31 * offset + ord(c)) & 0xFFFFFFFF
    return choices[(seed + offset) % len(choices)]


def slot_choices(asset):
    """Existing clearances bound the stock choice in each of the three axes."""
    if asset.name not in _FAMILY:
        return ()
    return _fits(asset)


@lru_cache(maxsize=32)
def _fits(asset):
    low, high = asset.bounds
    size = [round(float(v) * 1000, 6) for v in high - low]
    return alternatives(asset.name, max_size_mm=size)


def kitchen_produce(places, seed, selection):
    """Resolve once against the actual stock, including shelves and repeated fruit."""
    if selection is not True and not isinstance(selection, dict):
        raise ValueError("Expected produce=True or a placement-to-specimen mapping")
    resolved = {}
    for p in places:
        if selection is not True and p.name not in selection:
            continue
        choices = slot_choices(p.asset)
        if selection is True:
            if choices:
                resolved[p.name] = _pick(choices, seed, p.name).key
        else:
            chosen = specimen_info(selection[p.name])
            if chosen not in choices:
                raise ValueError(f"{chosen.key!r} does not fit {p.asset.name!r} at {p.name!r}")
            resolved[p.name] = chosen.key
    if selection is not True and selection.keys() != resolved.keys():
        raise ValueError("Unknown produce placement in this kitchen")
    return resolved
