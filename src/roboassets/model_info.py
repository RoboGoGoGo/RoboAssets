"""Physical metadata for catalog models in their local axes."""

from functools import lru_cache
from math import dist

from . import captures
from .collection import dough_whisk, infuser, koncis_press, oxo_press, pizza_wheels
from .collection.cheese_planes import PLANES
from .collection.daily import MODELS as PRODUCTS
from .collection.ladles import LADLES
from .collection.pans import PANS, SKILLET
from .collection.parts import STOCK
from .collection.peelers import PEELERS
from .collection.scoops import SCOOPS, scoop_info
from .collection.tongs import TONGS
from .collection.tool_contact import TOOLS, scale
from .collection.whisks import WHISKS
from .fresh import alternatives, specimen_info
from .glassware import PICARDIE
from .grip import _opposing_grasp, _variant_contacts
from .library import _INDEX, catalog_status, load
from .object_types import DETAILS, PRODUCE, models_for, object_type
from .selection import check_seed, fit_test, pick


@lru_cache(maxsize=4096)
def _measurements(key):
    # Keep only immutable measurements. Do not pin large meshes or share
    # mutable model_info dictionaries with callers as limits change.
    info = model_info(key)
    return tuple(info["size_mm"]), info.get("grip_width_mm"), info["mass_g"]


def variants_for(
    name,
    *,
    max_size_mm=None,
    grasp_mm=None,
    max_mass_g=None,
    interaction=None,
    include_extended=False,
):
    """Return compatible variant keys for an object type or one of its IDs.

    Produce uses whole specimen keys. Other groups use catalog IDs, active by
    default. A requested grip interval excludes missing contact pairs and scans
    with box proxies. Local-axis limits never rotate or rescale the asset.
    An interaction requires an exact action tag on the selected variant.
    """
    kind = object_type(name) or name
    if kind in PRODUCE:
        return tuple(
            row.key
            for row in alternatives(
                name,
                max_size_mm=max_size_mm,
                grasp_mm=grasp_mm,
                max_mass_g=max_mass_g,
                interaction=interaction,
            )
        )
    fits = fit_test(max_size_mm, grasp_mm, max_mass_g, interaction)
    keys = tuple(
        key
        for key in models_for(kind)
        if (include_extended or catalog_status(key) == "active")
        and (interaction is None or interaction in _INDEX[key].interactions)
    )
    if max_size_mm is None and grasp_mm is None and max_mass_g is None:
        return keys

    return tuple(key for key in keys if fits(*_measurements(key), _INDEX[key].interactions))


def pick_variant(name, seed, *, slot="", **limits):
    """Resolve one reproducible key. Store it with the requested name for replay."""
    check_seed(seed, slot)
    choices = variants_for(name, **limits)
    if not choices:
        raise ValueError(f"No compatible variant of {name!r} at {slot!r}")
    return pick(choices, seed, slot)


def load_variant(name, key, *, fidelity=None):
    """Build an exact variant, keeping catalog IDs intact and cultivar requests narrow."""
    kind = object_type(name) or name
    if kind in PRODUCE:
        return specimen_info(key).build(
            as_name=name, fidelity="L1" if fidelity is None else fidelity
        )
    if key not in models_for(kind):
        raise ValueError(f"Variant {key!r} is incompatible with {name!r}")
    asset = load(key) if fidelity is None else load(key, fidelity=fidelity)
    return _variant_contacts(asset)


def model_info(name, *, variant=None):
    """Describe the actual selection, without constructing a room."""
    if variant is None:
        if name in PRODUCE:
            name = PRODUCE[name][0]
        return item_info(_variant_contacts(load(name)))
    asset = load_variant(name, variant)
    info = item_info(asset)
    info["variant"] = variant
    if asset.specimen:
        spec = specimen_info(variant)
        info.update(
            label=spec.label,
            shape=spec.shape,
            color=spec.color,
            state="whole",
            size_source="estimated",
            materials=[p.material.name for p in asset.parts if p.material],
            interactions=list(spec.interactions),
        )
        # A catalog example for a generic base is not evidence for a particular fruit.
        info.pop("example", None)
    return info


def _scan_info(key):
    """Source details travel with the selected item, including exports."""
    spec = captures.MODELS[key]
    polyhaven = key.startswith("prop_")
    return {
        "name": DETAILS.get(key, {}).get("name", spec["name"]),
        "source": spec["source"],
        "credit": spec["credit"],
        "license": "CC0 1.0" if polyhaven else "CC BY 4.0",
        "license_url": (
            "https://creativecommons.org/publicdomain/zero/1.0/"
            if polyhaven
            else "https://creativecommons.org/licenses/by/4.0/"
        ),
        "sha256": spec["sha256"],
        "pack": spec["pack"],
        "contact": "solid_box",
    }


def _package_info(name):
    """Describe the package geometry and palette, independent of the retailer's pack count."""
    item = PRODUCTS.get(name)
    if not item or item.pack != "groceries200":
        return {}
    shape = {
        "bar": "wrapped bar",
        "capsule": "capsule box",
        "oil": "glass bottle",
        "pizza": "pizza box",
        "sauce": "long-neck bottle",
        "soda": "crown-cap bottle",
        "squeeze": "squeeze bottle",
        "tea": "box",
    }.get(item.form, item.form)
    # The bottle body in collection.packaged uses tinted glass for oil.
    color = STOCK["tea"][0] if item.form == "oil" else item.coat
    return {
        "state": "packaged",
        "shape": shape,
        "color": "#" + color,
        "accent_color": "#" + item.accent,
        "brand": item.brand,
        "label": item.label.strip(),
    }


def _grip(asset):
    """Only publish a span when the model actually declares opposing grasp sites."""
    pair = _opposing_grasp(asset)
    if pair is None:
        return {}
    names, left, right = pair
    precision = 6 if asset.specimen else 3
    return {
        "grip_sites": list(names),
        "grip_width_mm": round(dist(left, right) * 1000, 3),
        "grip_height_mm": round(float(left[2] + right[2]) * 500, precision),
        "grip_points_mm": [
            [round(float(x) * 1000, precision) for x in point] for point in (left, right)
        ],
    }


def item_info(asset):
    """Describe one full-size catalog object in its local axes."""
    entry = _INDEX[asset.name]
    lo, hi = asset.bounds
    pan = PANS.get(asset.name)
    glass = PICARDIE.get(asset.name)
    factor = scale(asset) if asset.name in TOOLS else None
    actions = list(entry.interactions)
    # Only the stock size of the lever scoop has an articulated release rig.
    if "eject" in actions and asset.name in SCOOPS and factor != 1:
        actions.remove("eject")
    if (
        asset.name in pizza_wheels.WHEELS
        or asset.name in TONGS
        or asset.name in (koncis_press.KONCIS, oxo_press.OXO)
    ) and factor != 1:
        actions = [k for k in actions if k in ("grasp", "place")]
    materials = list(DETAILS.get(asset.name, {}).get("materials", entry.materials))
    if pan:
        materials = (
            ["seasoned cast iron"] if pan is SKILLET else ["stainless steel", "non-stick coating"]
        )
    return {
        "model": asset.name,
        "object_type": object_type(asset.name),
        "family": entry.family,
        "size_mm": [round(float(d) * 1000, 2) for d in hi - lo],
        "size_source": "model_bounds",
        "mass_g": round(sum(p.mass for p in asset.parts) * 1000, 2),
        "mass_source": "product_spec" if pan is SKILLET else "estimated",
        "movable": bool(asset.movable),
        "interactions": actions,
        "materials": materials,
        **({"label": DETAILS[asset.name]["name"]} if asset.name in DETAILS else {}),
        **({"scan": _scan_info(asset.name)} if asset.name in captures.MODELS else _grip(asset)),
        **_package_info(asset.name),
        **(
            LADLES[asset.name].metadata(factor)
            if factor is not None and asset.name in LADLES
            else {}
        ),
        **(
            TONGS[asset.name].metadata(factor) if factor is not None and asset.name in TONGS else {}
        ),
        **(
            oxo_press.metadata(factor) if factor is not None and asset.name == oxo_press.OXO else {}
        ),
        **(
            koncis_press.metadata(factor)
            if factor is not None and asset.name == koncis_press.KONCIS
            else {}
        ),
        **(
            infuser.metadata(factor)
            if factor is not None and asset.name == infuser.IDEALISK
            else {}
        ),
        **(
            pizza_wheels.metadata(asset.name, factor)
            if factor is not None and asset.name in pizza_wheels.WHEELS
            else {}
        ),
        **(
            PEELERS[asset.name].metadata(factor)
            if factor is not None and asset.name in PEELERS
            else {}
        ),
        **(scoop_info(asset.name, factor) if factor is not None and asset.name in SCOOPS else {}),
        **(
            PLANES[asset.name].metadata(factor)
            if factor is not None and asset.name in PLANES
            else {}
        ),
        **(
            WHISKS[asset.name].metadata(factor)
            if factor is not None and asset.name in WHISKS
            else {}
        ),
        **(
            dough_whisk.metadata(factor)
            if factor is not None and asset.name == dough_whisk.VARDAGEN
            else {}
        ),
        **({"cookware": pan.metadata()} if pan else {}),
        **(glass.metadata(asset.radial or load(asset.name, fidelity="L1").radial) if glass else {}),
        **(
            {"example": {"name": entry.product.name, "source": entry.product.source}}
            if entry.product
            else {}
        ),
    }
