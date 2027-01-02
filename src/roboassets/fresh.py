"""Whole produce alternatives. The slot identifies the object, the specimen its realization.

Dimensions describe representative specimens in their modeled pose, in millimetres.
They are author estimates, not measurements of individual fruit. See docs/fresh.md.
"""

from dataclasses import dataclass
from functools import lru_cache

from .object_types import PRODUCE as _FOODS
from .selection import check_seed, fit_test, pick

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
    interactions = ("grasp",)

    @property
    def bulb(self):
        return self.food in ("garlic", "red_onion", "shallot")

    @property
    def aliases(self):
        return tuple(k for k in _FOODS[self.food] if _FIXED.get(k, self.key) == self.key)

    @property
    def model(self):
        """The primary catalog ID can differ from the ingredient name."""
        return _FOODS[self.food][0]

    @property
    def loft(self):
        from .produce_loft import LOFTS

        return LOFTS.get(self.shape)

    @property
    def size_mm(self):
        width = self.loft.x_mm if self.loft else self.diameter_mm
        depth = self.loft.width(self) if self.loft else self.diameter_mm
        return (width, depth, self.body_mm + self.crown_mm)

    @property
    def grip_height_mm(self):
        from .fruit_shape import profile

        if self.loft:
            return round(self.loft.grip(self)[1], 6)
        return round(max(profile(self))[1] * 1000, 6)

    def metadata(self):
        """JSON-friendly record, also used by the kitchen browser and the dataset."""
        return {
            "key": self.key,
            "label": self.label,
            "food": self.food,
            "state": "whole",
            "interactions": list(self.interactions),
            "shape": self.shape,
            "color": self.color,
            "size_mm": list(self.size_mm),
            "mass_g": self.mass_g,
            "grip_width_mm": self.diameter_mm,
            "grip_height_mm": self.grip_height_mm,
            "source": "estimated",
            **({"loft": self.loft.metadata(self)} if self.loft else {}),
        }

    def build(self, *, as_name=None, fidelity="L1"):
        """Materialize at native size without changing the semantic instance ID."""
        from .fruit_shape import build

        name = self.model if as_name is None or as_name == self.food else as_name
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
    Specimen("valencia", "Oval Valencia orange", "juicing_orange", "valencia", "orange", 62, 66, 1, 123, (243, 125, 10), .39, 9, .011),
    Specimen("salustiana", "Round sweet orange", "juicing_orange", "salustiana", "gold", 67, 63, 1, 137, (245, 152, 21), .36, 10, .009),
    Specimen("ueno", "Low Ueno satsuma", "satsuma", "ueno", "orange", 63, 43, 1, 82, (239, 122, 10), .38, 10, .022),
    Specimen("winter_satsuma", "Full satsuma", "satsuma", "mandarin", "orange", 65, 47, 1, 95, (245, 137, 13), .31, 11, .017),
    Specimen("marsh", "Yellow Marsh grapefruit", "white_grapefruit", "marsh", "yellow", 95, 81, 1, 347, (228, 202, 77), .42, 12, .008),
    Specimen("pale_grapefruit", "Pale white grapefruit", "white_grapefruit", "grapefruit", "cream", 88, 83, 1, 301, (239, 204, 133), .44, 9, .009),
    Specimen("blush_apricot", "Blushed apricot", "apricot", "apricot", "orange", 40, 42, 0, 34, (250, 159, 59), .57),
    Specimen("gold_apricot", "Round apricot", "apricot", "round_apricot", "gold", 42, 37, 0, 32, (244, 179, 58), .54),
    Specimen("yellow_peach", "Yellow peach", "peach", "peach", "red", 72, 73, 0, 185, (250, 177, 60), .6),
    Specimen("white_peach", "Cream peach", "peach", "white_peach", "pink", 66, 60, 0, 130, (248, 215, 162), .65),
    Specimen("mission_fig", "Dark fig", "fig", "mission", "purple", 41, 51, 3, 33, (68, 40, 66), .5, 8, .046),
    Specimen("green_fig", "Green fig", "fig", "adriatic", "green", 47, 45, 4, 45, (164, 174, 60), .53, 9, .04),
    Specimen("purple_passion", "Smooth passion fruit", "passion_fruit", "passion", "purple", 48, 56, 0, 53, (104, 46, 68), .37),
    Specimen("ripe_passion", "Wrinkled passion fruit", "passion_fruit", "ripe_passion", "purple", 50, 51, 0, 49, (81, 35, 61), .49, 8, .024),
    Specimen("green_kiwi", "Fuzzy kiwifruit", "kiwi", "hayward", "brown", 51, 63, 0, 88, (154, 105, 63), .77),
    Specimen("gold_kiwi", "Gold kiwifruit", "kiwi", "gold_kiwi", "gold", 48, 64, 0, 77, (174, 130, 61), .45),
    Specimen("fuyu", "Fuyu persimmon", "persimmon", "fuyu", "orange", 81, 58, 5, 201, (232, 89, 14), .3, 4, .046),
    Specimen("flat_persimmon", "Flat persimmon", "persimmon", "flat_kaki", "orange", 76, 49, 4, 147, (244, 128, 18), .29, 4, .073),
    Specimen("ruby_pomegranate", "Red pomegranate", "pomegranate", "pomegranate", "red", 87, 80, 12, 292, (164, 30, 42), .35, 6, .046),
    Specimen("dark_pomegranate", "Dark pomegranate", "pomegranate", "dark_pomegranate", "burgundy", 77, 74, 9, 215, (74, 22, 32), .3, 5, .035),
    Specimen("aubergine", "Black eggplant", "eggplant", "aubergine", "purple", 80, 141, 21, 374, (44, 23, 48), .22, 4, .03),
    Specimen("violet_eggplant", "Long violet eggplant", "eggplant", "long_eggplant", "violet", 55, 158, 18, 239, (104, 39, 116), .25, 5, .022),
    Specimen("butternut", "Butternut squash", "butternut_squash", "butternut", "tan", 107, 199, 11, 934, (211, 164, 100), .55, 9, .014),
    Specimen("honeynut", "Honeynut squash", "butternut_squash", "honeynut", "ochre", 87, 151, 10, 486, (206, 117, 40), .51, 8, .021),
    Specimen("red_beet", "Red beet", "beetroot", "beet", "burgundy", 66, 67, 10, 145, (110, 42, 51), .64, 7, .041),
    Specimen("gold_beet", "Golden beet", "beetroot", "gold_beet", "ochre", 61, 57, 12, 101, (191, 97, 27), .62, 6, .035),
    Specimen("globe_radish", "Red globe radish", "radish", "radish", "red", 31, 32, 7, 14, (207, 33, 58), .34, 5, .02),
    Specimen("white_tip", "White-tip radish", "radish", "white_tip", "pink", 24, 35, 6, 11, (222, 43, 72), .37, 5, .014),
    Specimen("green_kohlrabi", "Green kohlrabi", "kohlrabi", "green_kohlrabi", "green", 86, 67, 11, 266, (181, 203, 107), .48, 7, .032),
    Specimen("violet_kohlrabi", "Purple kohlrabi", "kohlrabi", "violet_kohlrabi", "purple", 80, 70, 9, 218, (113, 61, 112), .44, 8, .035),
    Specimen("brown_button", "Closed chestnut mushroom", "chestnut_mushroom", "closed_cap", "tan", 36, 33, 0, 15, (171, 123, 84), .63),
    Specimen("brown_cap", "Open chestnut mushroom", "chestnut_mushroom", "open_cap", "brown", 47, 37, 0, 27, (126, 78, 52), .59),
    Specimen("netted_melon", "Netted cantaloupe", "cantaloupe", "netted_melon", "tan", 124, 126, 0, 932, (165, 151, 82), .67, 10, .012),
    Specimen("petit_gris", "Petit Gris cantaloupe", "cantaloupe", "ribbed_melon", "yellow", 114, 111, 0, 724, (215, 154, 43), .46, 10, .038),
    Specimen("red_bell", "Red block bell pepper", "bell_pepper", "block_bell", "red", 80, 86, 15, 195, (207, 25, 13), .22, 4, .22),
    Specimen("green_bell", "Squat green bell pepper", "bell_pepper", "wide_bell", "green", 82, 74, 15, 171, (63, 97, 21), .24, 4, .24),
    Specimen("yellow_bell", "Long yellow bell pepper", "bell_pepper", "long_bell", "yellow", 73, 96, 14, 191, (252, 185, 7), .23, 4, .185),
    Specimen("orange_bell", "Rounded orange bell pepper", "bell_pepper", "tapered_bell", "orange", 76, 79, 13, 163, (244, 90, 9), .22, 3, .21),
    Specimen("ataulfo", "Honey mango", "mango", "honey_mango", "gold", 57, 108, 0, 215, (248, 171, 26), .38),
    Specimen("tommy_atkins", "Tommy Atkins mango", "mango", "tommy_mango", "red", 71, 115, 0, 368, (190, 54, 36), .33),
    Specimen("keitt", "Keitt mango", "mango", "keitt_mango", "green", 76, 126, 0, 462, (134, 157, 43), .39),
    Specimen("russet_burbank", "Russet Burbank potato", "potato", "long_russet", "tan", 65, 59, 0, 278, (194, 144, 101), 0.71),
    Specimen("yukon_gold", "Yukon Gold potato", "potato", "oval_gold", "gold", 71, 61, 0, 228, (226, 182, 128), 0.55),
    Specimen("red_norland", "Red Norland potato", "potato", "round_norland", "red", 60, 54, 0, 151, (161, 56, 65), 0.44),
    Specimen("covington", "Covington sweet potato", "sweet_potato", "blocky_covington", "rose", 73, 69, 0, 369, (175, 100, 65), 0.6),
    Specimen("carolina_ruby", "Carolina Ruby sweet potato", "sweet_potato", "tapered_ruby", "red", 67, 61, 0, 317, (163, 60, 46), 0.57),
    Specimen("purple_splendor", "Purple Splendor sweet potato", "sweet_potato", "broad_purple", "purple", 75, 67, 0, 332, (94, 55, 65), 0.66),
    Specimen("bolero", "Bolero carrot", "carrot", "blunt_nantes", "orange", 32, 29, 0, 102, (225, 94, 22), 0.54),
    Specimen("royal_chantenay", "Royal Chantenay carrot", "carrot", "wide_chantenay", "deep orange", 41, 37, 0, 83, (222, 87, 19), 0.59),
    Specimen("cosmic_purple", "Cosmic Purple carrot", "carrot", "slender_danvers", "purple", 31, 29, 0, 64, (97, 34, 62), 0.48),
    Specimen("telegraph", "Telegraph Improved cucumber", "cucumber", "english_long", "dark green", 43, 42, 0, 321, (49, 106, 40), 0.36),
    Specimen("marketmore_76", "Marketmore 76 cucumber", "cucumber", "garden_slicing", "green", 49, 45, 0, 279, (68, 119, 37), 0.45),
    Specimen("picolino", "Picolino cucumber", "cucumber", "snacking", "green", 34, 33, 0, 79, (59, 114, 34), 0.28),
    Specimen("yellow_banana", "Yellow banana", "banana", "arched_banana", "yellow", 38, 78, 0, 153, (243, 191, 38), 0.42),
    Specimen("baby_banana", "Baby banana", "banana", "small_banana", "gold", 31, 46, 0, 55, (237, 202, 85), 0.51),
    Specimen("red_banana", "Red banana", "banana", "thick_banana", "red", 46, 67, 0, 174, (139, 68, 49), 0.44),
    Specimen("ginger_hand", "Mature ginger hand", "ginger", "branched_hand", "tan", 32, 36, 0, 120, (193, 151, 103), 0.63),
    Specimen("young_ginger", "Young ginger", "ginger", "pink_rhizome", "cream", 27, 31, 0, 72, (230, 208, 154), 0.44),
    Specimen("ginger_knuckle", "Ginger knuckle", "ginger", "short_rhizome", "gold", 37, 33, 0, 55, (202, 167, 110), 0.56),
    Specimen("gold_standard", "Gold Standard yellow sweet corn", "sweet_corn", "tapered_ear", "yellow", 46, 199, 0, 239, (249, 188, 39), 0.26, 18),
    Specimen("temptress", "Temptress bicolor sweet corn", "sweet_corn", "filled_ear", "bicolor", 48, 194, 0, 277, (248, 192, 40), 0.25, 16),
    Specimen("diamond_mine", "Diamond Mine white sweet corn", "sweet_corn", "pearl_ear", "white", 47, 197, 0, 252, (235, 227, 197), 0.22, 16),
    Specimen("brown_coconut", "Brown coconut", "coconut", "hard_shell", "brown", 111, 124, 0, 602, (110, 64, 35), 0.73),
    Specimen("diamond_coconut", "Diamond-cut young coconut", "coconut", "diamond_husk", "ivory", 119, 141, 0, 1000, (225, 213, 184), 0.61),
    Specimen("shaved_coconut", "Round shaved coconut", "coconut", "round_husk", "cream", 102, 109, 0, 492, (231, 217, 193), 0.57),
    Specimen("calabrese", "Calabrese broccoli", "broccoli", "open_calabrese", "green", 39, 145, 0, 303, (49, 89, 35), 0.64),
    Specimen("green_magic", "Green Magic broccoli", "broccoli", "tight_crown", "blue-green", 36, 128, 0, 264, (30, 73, 44), 0.65),
    Specimen("purple_magic", "Purple Magic broccoli", "broccoli", "purple_dome", "violet", 42, 146, 0, 403, (65, 48, 78), 0.54),
    Specimen("white_cauliflower", "White cauliflower", "cauliflower", "wrapped_curd", "ivory", 158, 133, 0, 794, (237, 223, 184), 0.73),
    Specimen("cheddar_cauliflower", "Cheddar orange cauliflower", "cauliflower", "loose_curd", "orange", 152, 129, 0, 691, (244, 153, 40), 0.68),
    Specimen("graffiti_cauliflower", "Graffiti purple cauliflower", "cauliflower", "dome_curd", "purple", 161, 138, 0, 815, (83, 25, 91), 0.7),
)
# fmt: on
_INDEX = {row.key: row for row in _ITEMS}


def specimen_info(key):
    """Look up an exact choice, failing closed if a saved key is not installed."""
    if not isinstance(key, str) or key not in _INDEX:
        raise ValueError(f"Unknown fresh food specimen {key!r}")
    return _INDEX[key]


def alternatives(
    food,
    *,
    state="whole",
    max_size_mm=None,
    grasp_mm=None,
    clear_pad_path=False,
    max_mass_g=None,
    color=None,
    shape=None,
    interaction=None,
):
    """List same-food candidates that fit the slot and parallel gripper, without scaling."""
    fits = fit_test(max_size_mm, grasp_mm, max_mass_g, interaction, clear_pad_path)
    return tuple(
        row
        for row in _ITEMS
        if state == "whole"
        and (food == row.food or food in row.aliases)
        and fits(row.size_mm, row.diameter_mm, row.mass_g, row.interactions, row.key, specimen=True)
        and (color is None or row.color == color)
        and (shape is None or row.shape == shape)
    )


def pick_specimen(food, seed, *, slot="", key=None, **limits):
    """Deterministic choice per placement. A pinned choice must still fit."""
    check_seed(seed, slot)
    choices = alternatives(food, **limits)
    if key is not None:
        selected = specimen_info(key)
        if selected not in choices:
            raise ValueError(f"{key!r} is incompatible with {food!r} at {slot!r}")
        return selected
    if not choices:
        raise ValueError(f"No compatible {food!r} specimen at {slot!r}")
    return pick(choices, seed, slot)


def slot_choices(asset):
    """Existing clearances bound the stock choice in each of the three axes."""
    if asset.name not in _FAMILY:
        return ()
    return _fits(asset)


@lru_cache(maxsize=64)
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
                resolved[p.name] = pick(choices, seed, p.name).key
        else:
            chosen = specimen_info(selection[p.name])
            if chosen not in choices:
                raise ValueError(f"{chosen.key!r} does not fit {p.asset.name!r} at {p.name!r}")
            resolved[p.name] = chosen.key
    if selection is not True and selection.keys() != resolved.keys():
        raise ValueError("Unknown produce placement in this kitchen")
    return resolved
