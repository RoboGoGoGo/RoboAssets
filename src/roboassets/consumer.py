"""Retail designs. Each row gives ID, stock, estimated grams and shape arguments.

Dimensions are in millimetres. Shape arguments follow the named builder's
signature, omitting the stock argument. Open vessels use diameter, height
and foot radius as a percentage of rim radius.
"""

import json
from dataclasses import replace
from importlib.resources import files

from . import construction as c
from .glassware import PICARDIE
from .model import Finish, Marking, Radial, Site
from .presets import Recipe
from .stock import care, electronics, kitchen, office, play, tools
from .stock import consumer_goods as goods
from .stock import consumer_tools as hand
from .stock.parts import amber, grip, rounded, screen, slate

_STOCK = {key: value for key, value in vars(c).items() if isinstance(value, c.Stock)}
_STOCK.update(
    black=c.Stock("polymer", Finish((32, 33, 38), 0.42), 0.49),
    charcoal=slate,
    clear=c.Stock("polymer", Finish((203, 217, 220), 0.22), 0.46),
    aluminum=c.Stock("aluminum", c.STEEL, 0.42),
    pink=c.Stock("polymer", Finish((229, 141, 157), 0.4), 0.48),
    ivory=c.porcelain,
    amber=amber,
)


def sheet_pan(w, d, h, coat, n):
    yield rounded(coat, w, d, 1.5, corner=0.031)
    yield from c.row(2, w - n, c.Block(coat, n, d, h))
    near = c.Block(coat, w - 2 * n, n, h, y=(n - d) / 2)
    yield from grip(near, opposite=replace(near, y=-near.y))
    yield from c.row(2, d - n, c.rod(coat, "x", w, n, z=h - n), "y")


def pepper_mills(w, d, h, coat, n):
    yield from kitchen.pepper_mills(w, d, h, coat, n)
    # Ring at the adjuster, below the twist site.
    yield c.rod(c.brass, "z", 2, 0.28 * w, z=h * 0.956)


def desktop_calculators(w, d, h, coat, n):
    yield from electronics.desktop_calculators(w, d, h, coat, n)
    yield from c.row(4, 8, c.Block(screen, 7.5, 4, 1, y=0.433 * d, z=h - 0.65))


_BUILDERS = {
    fn.__name__: fn
    for fn in (
        kitchen.sauce_pans,
        kitchen.box_graters,
        pepper_mills,
        sheet_pan,
        goods.bin,
        office.ring_binders,
        office.clipboards,
        office.file_sorters,
        office.tape_dispensers,
        office.stamp_pads,
        goods.notebook,
        desktop_calculators,
        electronics.usb_hubs,
        hand.flashlight,
        goods.phone,
        goods.tracker,
        goods.ssd,
        goods.flash_drive,
        goods.remote,
        hand.mallet,
        tools.putty_knives,
        hand.chisel,
        hand.brush,
        hand.driver,
        hand.lock,
        hand.tape_roll,
        hand.measure,
        hand.knife,
        hand.fork,
        care.pocket_combs,
        care.ointment_tubes,
        care.pump_bottles,
        goods.stick,
        goods.floss,
        goods.balm,
        goods.sponge,
        goods.stapler,
        goods.eraser,
        goods.sharpener,
        goods.glue,
        hand.honey,
        hand.wheel,
        hand.tenderizer,
        hand.peeler,
        hand.spatula,
        hand.scraper,
        play.table_paddles,
        goods.yo_yo,
        goods.harmonica,
        goods.puck,
        goods.deck,
        goods.box,
        goods.can,
        goods.crisp,
        goods.cell,
        goods.coin,
    )
}


class _Round(c.Design):
    """Keep coaxial details on the visual model and a cylindrical L0 envelope."""

    def build(self, name, finish=None):
        model = super().build(name, finish)
        proxy, *parts = model.parts
        w, d, h = proxy.size
        return replace(model, parts=(replace(proxy, size=(max(w, d) / 2, h)), *parts))


def _read(*, previous=False):
    from .collection import pizza_wheels, y_peeler

    designs, vessels, bores = {}, {}, {}
    path = files("roboassets").joinpath("data", "consumer.json")
    for group in json.loads(path.read_text(encoding="utf8")):
        family, env, shape = group["family"], group["environment"], group["shape"]
        rows = group.get("previous", ()) if previous else group["rows"]
        for name, material, grams, *args in rows:
            if not name.isidentifier() or name in designs or name in vessels or grams <= 0:
                raise ValueError(f"Invalid consumer product {name}")
            if name == pizza_wheels.OXO and not previous:
                designs[name] = pizza_wheels.design(grams, args)
                continue
            if name == y_peeler.OXO and not previous:
                designs[name] = y_peeler.design(grams, args)
                continue
            stock = _STOCK[material]
            if name in PICARDIE:
                stock = replace(stock, finish=PICARDIE[name].finish)
            if shape in ("tumblers", "cachepots", "flower_vases"):
                w, h, foot = args
                spec = Recipe(shape, (w, h), grams, stock.finish, foot, name)
                vessels[name] = (family, env, spec, stock)
                continue
            if shape == "tape_roll":
                bores[name] = args[2] / 2000
            parts = tuple(_BUILDERS[shape](*args[:3], stock, *args[3:]))
            blocks = tuple(p for p in parts if isinstance(p, c.Block))
            sites = tuple(p for p in parts if isinstance(p, Site))
            markings = tuple(p for p in parts if isinstance(p, Marking))
            if len(parts) != len(blocks) + len(sites) + len(markings):
                raise TypeError(name)
            actions = tuple(
                dict.fromkeys(["grasp", "place", *(a for s in sites for a in s.actions)])
            )
            cls = (
                _Round
                if shape
                in (
                    "tracker",
                    "tape_roll",
                    "balm",
                    "sponge",
                    "glue",
                    "yo_yo",
                    "puck",
                    "cell",
                    "coin",
                )
                else c.Design
            )
            designs[name] = cls(family, env, actions, grams, blocks, (), None, sites, markings)
    return designs, vessels, bores


PRODUCTS, VESSELS, BORES = _read()
PREVIOUS_PRODUCTS = _read(previous=True)[0]
CONSUMER = PRODUCTS.keys() | VESSELS.keys()


def tape_contact(name, radius, height):
    bore = BORES[name]
    return Radial(0, ((0, radius, bore), (height, radius, bore)), 32)
