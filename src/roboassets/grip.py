"""Guided vertical lift at a pair of authored grasp sites. SI units throughout."""

import json
from dataclasses import dataclass, replace
from functools import lru_cache
from importlib.resources import files
from math import dist, isfinite, sqrt

from .model import Asset, Site
from .scene import Place

_PAIRS = (("grasp_left", "grasp_right"), ("left_side", "right_side"))
_GRAVITY = 9.81


def _opposing_grasp(asset):
    """Choose the same named pair for guided lifts and fit checks."""
    names = {s.name for s in asset.sites if "grasp" in s.actions}
    for a, b in _PAIRS:
        if a in names and b in names:
            sites = Place("target", asset).interaction_points()
            left, right = sites[a], sites[b]
            if abs(left[2] - right[2]) <= 1e-8 and dist(left, right) > 1e-6:
                return (a, b), tuple(left), tuple(right)
    return None


@dataclass(frozen=True)
class GripFrame:
    """Vertical displacements from rest, object velocity and signed pad force sum."""

    time: float
    gap: float
    lift: float
    height: float
    velocity: float
    friction_force: float
    state: str


@dataclass(frozen=True)
class ParallelGrip:
    """Two identical pads pressing horizontally on a guided rigid body.

    This screens lift capacity assuming the named points are reachable. It
    ignores turning moments, deformation and collisions along the approach.
    Force is the normal force of ONE jaw. Opening is the maximum gap.
    """

    opening: float = 0.085
    force: float = 10.0
    pad_friction: float = 0.8
    pad_height: float = 0.012

    def __post_init__(self):
        for x in (self.opening, self.force, self.pad_friction, self.pad_height):
            if type(x) not in (int, float) or not isfinite(x) or x < 0:
                raise ValueError("Expected nonnegative finite grip settings")
        if not self.opening or not self.pad_height:
            raise ValueError("Opening and pad height must be positive")

    def traction(self, span, friction):
        """Total tangential force budget in newtons across the two contacts."""
        if not 0 < span < float("inf") or not 0 <= friction < float("inf"):
            raise ValueError("Invalid contact span or friction")
        if span > self.opening + 1e-10:
            return 0.0
        return 2 * sqrt(friction * self.pad_friction) * self.force

    def bind(self, asset: Asset) -> "GripTrial":
        """Bind to the current collider, including calibrated mass and material."""
        if not isinstance(asset, Asset) or not asset.movable or asset.joints:
            raise ValueError("Expected a free rigid asset")
        bodies = [p for p in asset.parts if p.collision]
        if len(bodies) != 1 or bodies[0].mass <= 0:
            raise ValueError("Expected a single massive collider")
        pair = _opposing_grasp(asset)
        if pair is None:
            raise ValueError("Expected distinct, level grasp sites")
        _, left, right = pair
        return GripTrial(self, bodies[0].mass, bodies[0].friction, left, right)


class GripTrial:
    """One grasp attempt. Reset before trying a new grasp after release or loss."""

    dt = 0.005

    def __init__(self, jaws, mass, friction, left, right):
        self.jaws = jaws
        self.mass = mass
        self.left, self.right = left, right
        self.span = dist(left, right)
        self.fits = self.span <= jaws.opening + 1e-10
        self.capacity = jaws.traction(self.span, friction)
        self.reset()

    def reset(self):
        self._ticks = 0
        self._lost = False
        self._clamped = False
        self.frame = GripFrame(0, self.jaws.opening, 0, 0, 0, 0, "open" if self.fits else "blocked")
        return self.frame

    def step(self, *, gap, lift, squeeze=True):
        """Command a jaw gap and vertical carriage position for one 5 ms step.

        A gap at or below the span engages force control unless squeeze is false. Once the site
        leaves the pad, subsequent motion cannot pull the object back.
        """
        if type(squeeze) is not bool or not (
            0 <= gap <= self.jaws.opening and 0 <= lift < float("inf")
        ):
            raise ValueError("Invalid gap or lift")
        prev = self.frame
        closed = self.fits and squeeze and gap <= self.span + 1e-10
        if self._clamped and not closed:
            self._lost = True
        if closed and abs(prev.lift - prev.height) > self.jaws.pad_height / 2:
            self._lost = True
        self._clamped = closed
        velocity = prev.velocity - _GRAVITY * self.dt
        force = 0.0
        if closed and not self._lost:
            # Project the relative velocity onto sticking, limited by Coulomb friction.
            demand = ((lift - prev.lift) / self.dt - velocity) * self.mass / self.dt
            force = max(-self.capacity, min(self.capacity, demand))
            velocity += force * self.dt / self.mass
        height = prev.height + velocity * self.dt
        if height <= 0:
            height = velocity = 0.0
        slip = abs(lift - height)
        if closed and slip > self.jaws.pad_height / 2:
            self._lost = True
        if not self.fits:
            state = "blocked"
        elif not closed:
            state = "released" if self._lost else "open"
        elif self._lost:
            state = "lost"
        else:
            state = "slipping" if slip > 1e-8 else "holding"
        self._ticks += 1
        self.frame = GripFrame(
            self._ticks * self.dt,
            self.span if closed else gap,
            lift,
            height,
            velocity,
            force,
            state,
        )
        return self.frame

    def cycle(self, height=0.08):
        """Reset, close, lift with a smooth start and stop, hold, release and land."""
        if not 0 < height <= 0.5:
            raise ValueError("Choose a lift in (0, 0.5] metres")
        frames = [self.reset()]
        for tick in range(1, 401):
            closure = max(0.0, min(1.0, tick / 50, (330 - tick) / 50))
            gap = self.jaws.opening - max(0, self.jaws.opening - self.span) * closure
            u = max(0.0, min(1.0, (tick - 50) / 150))
            frames.append(
                self.step(gap=gap, lift=height * u * u * (3 - 2 * u), squeeze=50 <= tick <= 280)
            )
        return tuple(frames)


@lru_cache(maxsize=1)
def _surface_pairs():
    return json.loads(files("roboassets").joinpath("data/surface-grasps.json").read_text("utf8"))


def surface_grasp(name: str) -> Asset:
    """Load a reviewed stock preset with Studio's mesh contacts, or raise KeyError."""
    from .collection.ladles import HJALTE, VARDAGEN
    from .collection.peeler import VARDAGEN as POTATO_PEELER
    from .collection.pizza_wheels import HAVSTULPAN, UPPFYLLD
    from .collection.scoops import IDEALISK
    from .collection.tongs import TONGS
    from .library import load

    if name in (HJALTE, VARDAGEN, IDEALISK, POTATO_PEELER, HAVSTULPAN, UPPFYLLD) or name in TONGS:
        # Preserve the old pair names for callers of the earlier surface presets.
        model = load(name)
        left, right = model.sites[:2]
        return replace(
            model,
            sites=(
                *model.sites,
                Site("grasp_left", left.part, ("grasp",), left.offset),
                Site("grasp_right", right.part, ("grasp",), right.offset),
            ),
        )
    contacts = _surface_pairs()[name]
    return _with_contacts(load(name), contacts)


def _variant_contacts(asset: Asset) -> Asset:
    """Prefer reviewed mesh contacts on stock variants at either fidelity."""
    from . import captures

    if asset.specimen or asset.name in captures.MODELS:
        return asset
    contacts = _surface_pairs().get(asset.name)
    return _with_contacts(asset, contacts) if contacts else asset


def _with_contacts(asset, contacts):
    part, left, right = contacts
    keep = tuple(site for site in asset.sites if site.name not in _PAIRS[0])
    return replace(
        asset,
        sites=(
            *keep,
            Site("grasp_left", part, ("grasp",), left),
            Site("grasp_right", part, ("grasp",), right),
        ),
    )
