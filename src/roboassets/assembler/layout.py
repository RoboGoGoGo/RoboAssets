"""Deterministic metric placement. Model front is local -Y, positive yaw turns left."""

from dataclasses import dataclass, replace
from math import atan2, cos, radians, sin

import numpy as np

from ..library import load
from ..model import Asset, Finish, Part, _vec
from ..scene import Place
from .plan import rgb, rows


def rotation(angles):
    result = np.eye(3)
    for axis, angle in enumerate(_vec(angles)):
        a = radians(angle)
        r = np.array([[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]])
        result = np.roll(r, (axis, axis), axis=(0, 1)) @ result
    return result


@dataclass(frozen=True, eq=False)
class Instance:
    """One object at its box center. Boxes are in the unrotated, centered frame."""

    name: str
    asset: Asset
    row: dict
    center: np.ndarray
    rotation: np.ndarray
    size: np.ndarray
    origin: np.ndarray
    scale: np.ndarray
    parts: dict

    @property
    def boxes(self):
        if self.row.get("collider") == "bounds":
            return [(np.zeros(3), self.size)]
        return list(self.parts.values())

    @property
    def bounds(self):
        half = abs(self.rotation) @ self.size / 2
        return np.stack([self.center - half, self.center + half])

    @property
    def yaw(self):
        if not np.allclose(self.rotation[:, 2], [0, 0, 1]):
            raise ValueError(f"{self.name}: expected upright orientation")
        return atan2(self.rotation[1, 0], self.rotation[0, 0])

    def surface(self, part=None):
        if part is None:
            return self.center, self.size
        if part not in self.parts:
            raise ValueError(f"{self.name}: unknown support surface {part}")
        center, size = self.parts[part]
        return self.center + self.rotation @ center, size

    def placement(self):
        """Keep original joints and body definitions for native layouts."""
        if {"attached_to", "friction", "collider", "decor"} & self.row.keys():
            raise ValueError(f"{self.name}: native placements require catalog physical properties")
        if not np.allclose(self.scale, 1) or "include" in self.row or "exclude" in self.row:
            raise ValueError(f"{self.name}: resized or partial asset requires GLB export")
        asset = self.asset
        if "mass" in self.row:
            mass = float(self.row["mass"])
            if (
                asset.movable
                or mass <= 0
                or asset.joints
                or asset.behavior
                or len(asset.parts) < 2
                or not all(p.visible and len(p.size) == 3 for p in asset.parts)
            ):
                raise ValueError(f"{self.name}: custom native mass requires fixed box furniture")
            # A native free asset carries mass on one invisible envelope. Compound
            # contact preserves the gaps between the real legs and tabletop.
            proxy = Part(
                "assembly_proxy",
                tuple(self.origin),
                tuple(self.size),
                asset.parts[0].finish,
                link="body",
                mass=mass,
                material=asset.parts[0].material,
                friction=asset.parts[0].friction,
                visible=False,
            )
            pieces = tuple(
                replace(p, link="body", collision=False, material=None) for p in asset.parts
            )
            asset = replace(asset, parts=(proxy, *pieces), compound=True)
        return Place(self.name, asset, self.center - self.rotation @ self.origin, self.yaw)


def geometry(row, cache):
    name = row["id"]
    if "asset" in row:
        key = row["asset"]
        if key not in cache:
            cache[key] = load(key)
        asset = cache[key]
    else:
        style = row["panel"]
        if style not in ("paint", "cloth", "rug", "oak"):
            raise ValueError(f"{name}: unknown panel material {style}")
        finish = Finish(rgb(row["color"]), pattern="oak" if style == "oak" else "plain")
        asset = Asset(name, (Part("panel", (0, 0, 0), _vec(row["size"]), finish),))
    visible = {p.name: p for p in asset.parts if p.visible}
    include = set(row.get("include", visible))
    exclude = set(row.get("exclude", []))
    colors = row.get("colors", {})
    if (include | exclude | colors.keys()) - visible.keys() or not include - exclude:
        raise ValueError(f"Unknown or empty parts in {name}")
    if "color" in row or colors:

        def paint(p):
            color = colors.get(p.name, row.get("color"))
            if color is None or not p.visible:
                return p
            return replace(p, finish=replace(p.finish, rgb=rgb(color)))

        asset = replace(asset, parts=tuple(paint(p) for p in asset.parts))
    parts = [p for p in visible.values() if p.name in include - exclude]
    low = np.min([p.center - p.half for p in parts], axis=0)
    high = np.max([p.center + p.half for p in parts], axis=0)
    origin = (low + high) / 2
    size = np.array(_vec(row.get("size", high - low)))
    if min(size) <= 0:
        raise ValueError(f"{name}: expected positive dimensions")
    scale = size / (high - low)
    boxes = {p.name: ((p.center - origin) * scale, 2 * p.half * scale) for p in parts}
    return asset, size, origin, scale, boxes


def seat(target, index, count):
    """Fill opposite long sides first, then the ends. Return direction and tangent shift."""
    long = int(target.size[1] > target.size[0])
    sides = [(1 - long, -1), (1 - long, 1), (long, -1), (long, 1)]
    # Allocate the next chair where it has the widest share of the edge.
    slots = [0] * 4
    assignments = []
    for _ in range(count):
        side = max(range(4), key=lambda i: target.size[1 - sides[i][0]] / (slots[i] + 1))
        assignments.append((side, slots[side]))
        slots[side] += 1
    side, slot = assignments[index]
    axis, sign = sides[side]
    shift = ((slot + 0.5) / slots[side] - 0.5) * target.size[1 - axis]
    return axis, sign, shift


def pose(row, size, resolve):
    name = row["id"]
    relations = [k for k in ("around", "against", "beside", "on") if k in row]
    if len(relations) > 1 or ("center" in row and (relations or "xy" in row)):
        raise ValueError(f"{name}: conflicting placement or support")
    mode = relations[0] if relations else None
    target = resolve(row[mode]) if mode else None
    gap = float(row.get("gap", 0))
    if not 0 <= gap < np.inf:
        raise ValueError(f"{name}: invalid gap")
    if sum(k in row for k in ("rotation", "yaw", "facing")) > 1:
        raise ValueError(f"{name}: conflicting orientation")
    rot = rotation(row.get("rotation", [0, 0, row.get("yaw", 0)]))
    if (
        (("offset" in row or "surface" in row) and mode != "on")
        or ("side" in row and mode not in ("beside", "against"))
        or ("gap" in row and not mode)
    ):
        raise ValueError(f"{name}: misplaced offset, surface, side or gap")
    if mode in ("around", "beside", "against"):
        if not np.allclose(target.rotation[2], [0, 0, 1]):
            raise ValueError(f"{name}: expected an upright target")
        if any(k in row for k in ("xy", "offset", "rotation", "facing")):
            raise ValueError(f"{name}: conflicting relative placement")
        if mode == "around":
            if "yaw" in row:
                raise ValueError(f"{name}: around sets the facing direction")
            axis, sign, shift = seat(target, *row.get("_seat", (0, 1)))
        else:
            sides = {"left": (0, -1), "right": (0, 1), "front": (1, -1), "back": (1, 1)}
            inward = {
                "left_wall": "right",
                "right_wall": "left",
                "back_wall": "front",
                "front_wall": "back",
            }
            side = row.get(
                "side", "right" if mode == "beside" else inward.get(target.name, "front")
            )
            if side not in sides:
                raise ValueError(f"{name}: unknown side {side}")
            axis, sign = sides[side]
            shift = 0
        direction = target.rotation[:, axis] * sign
        if mode == "around":
            yaw = atan2(-direction[0], direction[1])
        elif mode == "against" and "yaw" not in row:
            yaw = atan2(direction[0], -direction[1])
        else:
            yaw = radians(row["yaw"]) if "yaw" in row else target.yaw
        rot = rotation([0, 0, np.degrees(yaw)])
        half = abs(direction @ rot) @ size / 2
        xy = (
            target.center
            + direction * (target.size[axis] / 2 + half + gap)
            + target.rotation[:, 1 - axis] * shift
        )[:2]
    elif "center" in row:
        xy = _vec(row["center"])[:2]
    elif "xy" in row:
        if "offset" in row:
            raise ValueError(f"{name}: choose xy or offset")
        xy = _vec(row["xy"], 2)
    elif mode == "on":
        base, _ = target.surface(row.get("surface"))
        xy = base[:2] + target.rotation[:2, :2] @ _vec(row.get("offset", [0, 0]), 2)
    else:
        raise ValueError(f"{name}: missing location")
    if "facing" in row:
        delta = resolve(row["facing"]).center[:2] - xy
        if np.linalg.norm(delta) < 1e-8:
            raise ValueError(f"{name}: undefined facing direction")
        rot = rotation([0, 0, np.degrees(atan2(delta[0], -delta[1]))])
    z = abs(rot[2]) @ size / 2
    if "center" in row:
        z = row["center"][2]
    if mode == "on":
        if not np.allclose(target.rotation[2], [0, 0, 1]):
            raise ValueError(f"{name}: expected a horizontal support")
        base, extent = target.surface(row.get("surface"))
        z += base[2] + extent[2] / 2 + gap
    return np.array(_vec([*xy, z])), rot


def resolve_layout(plan):
    descriptions = rows(plan)
    resolved, cache, stack = {}, {}, []

    def resolve(name):
        if name in resolved:
            return resolved[name]
        if name in stack:
            raise ValueError("Placement cycle: " + " -> ".join(stack + [name]))
        if name not in descriptions:
            raise ValueError(f"{stack[-1]}: unknown placement target {name}")
        stack.append(name)
        row = descriptions[name]
        model, size, origin, scale, parts = geometry(row, cache)
        center, rot = pose(row, size, resolve)
        stack.pop()
        resolved[name] = Instance(name, model, row, center, rot, size, origin, scale, parts)
        return resolved[name]

    return {name: resolve(name) for name in descriptions}
