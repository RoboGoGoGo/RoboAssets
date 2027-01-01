"""Physical metadata for catalog models in their local axes."""

from math import dist

from . import captures
from .collection.pans import PANS, SKILLET
from .library import _INDEX, load
from .object_types import DETAILS, object_type
from .scene import Place


def model_info(name):
    """Describe the default catalog model, without constructing a room."""
    return item_info(load(name))


def _scan_info(key):
    """Source details travel with the selected item, including exports."""
    spec = captures.MODELS[key]
    return {
        "name": DETAILS.get(key, {}).get("name", spec["name"]),
        "source": spec["source"],
        "credit": spec["credit"],
        "license": "CC BY 4.0",
        "license_url": "https://creativecommons.org/licenses/by/4.0/",
        "sha256": spec["sha256"],
        "pack": spec["pack"],
        "contact": "solid_box",
    }


def _grip(asset):
    """Only publish a span when the model actually declares opposing grasp sites."""
    names = {site.name for site in asset.sites if "grasp" in site.actions}
    if not {"left_side", "right_side"} <= names:
        return {}
    points = Place("item", asset).interaction_points()
    left, right = points["left_side"], points["right_side"]
    return {
        "grip_width_mm": round(dist(left, right) * 1000, 3),
        "grip_height_mm": round(float(left[2] + right[2]) * 500, 3),
        "grip_points_mm": [[round(float(x) * 1000, 3) for x in point] for point in (left, right)],
    }


def item_info(asset):
    """Describe one full-size catalog object in its local axes."""
    entry = _INDEX[asset.name]
    lo, hi = asset.bounds
    pan = PANS.get(asset.name)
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
        "interactions": list(entry.interactions),
        "materials": materials,
        **({"scan": _scan_info(asset.name)} if asset.name.startswith("scan_") else _grip(asset)),
        **({"cookware": pan.metadata()} if pan else {}),
        **(
            {"example": {"name": entry.product.name, "source": entry.product.source}}
            if entry.product
            else {}
        ),
    }
