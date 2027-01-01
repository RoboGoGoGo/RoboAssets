"""Check every selectable combination of neighbors without enumerating whole households."""

import numpy as np
import pytest
from test_environments import _boxes, _intersects

from roboassets.kitchen_design import ORDER, STOCK, _arrange, slots

TOL = 1e-6


def _rows(inventory):
    # Include every coffee service, sink setting, mug offset and board position.
    # Re-evaluate each choice from the original layout, never from another offset.
    rows = [p for s in inventory for p in s.choices]
    variable = [
        p for p in rows if p.name in ("sink", "cortado_mug") or p.asset.name in ("tomato", "lemon")
    ]
    extra = {}
    for stock in STOCK:
        # The two independent placement axes each have five possible offsets.
        for n in range(5):
            for p in _arrange(variable, stock, n * 6):
                if p.name != "sink":
                    extra[p.name, p.asset.name, p.center] = p
    return rows + list(extra.values())


def _overlap(lo, hi, a, b):
    return np.flatnonzero(np.all((lo + TOL < b) & (a + TOL < hi), axis=1))


def _sweep(centers, radii, frames, fixed):
    """Indices of obstacles touched by a straight slide or sampled hinge motion."""
    rot = frames[:, :3, :3]
    mid = centers @ rot.transpose(0, 2, 1) + frames[:, None, :3, 3]
    half = radii @ abs(rot).transpose(0, 2, 1)
    # A door and all of its bin contents move together. Reject distant obstacles
    # against their combined envelope before testing individual members.
    low, high = (mid - half).min(axis=0), (mid + half).max(axis=0)
    c, h, names = fixed
    nearby = _overlap(c - h, c + h, low.min(axis=0), high.max(axis=0))
    if not len(nearby):
        return set()
    c, h, names = c[nearby], h[nearby], names[nearby]
    touched = set()
    for k in range(len(centers)):
        ii = _overlap(c - h, c + h, low[k], high[k])
        if not len(ii):
            continue
        if len(frames) == 2:
            # The union of an axis-aligned box in straight travel is its swept box.
            touched.update(names[ii])
            continue
        diff = c[ii] - mid[:, k, None, :]
        t, j = np.nonzero(np.all(abs(diff) + TOL < h[ii] + half[:, k, None, :], axis=2))
        if not len(t):
            continue
        # The joint rotates around a world axis. Check the moving box axes too.
        local = np.einsum("ni,nij->nj", diff[t, j], rot[t])
        bounds = radii[k] + np.einsum("ni,nij->nj", h[ii[j]], abs(rot[t]))
        touched.update(names[ii[j[np.all(abs(local) + TOL < bounds, axis=1)]]])
    return touched


def _stack(groups):
    positions, extents = map(np.concatenate, zip(*(pair for _, pair in groups), strict=True))
    names = np.asarray([name for name, (c, _) in groups for _ in c])
    # Many models share identical package geometry. Test it once per placement.
    _, indices = np.unique(np.column_stack((positions, extents)), axis=0, return_index=True)
    return positions[indices], extents[indices], names[indices]


@pytest.mark.parametrize("template, index", ORDER)
def test_independent_inventory_fit(template, index):
    inventory = slots(template, index)
    selectable = {s.choices[0].name: s.carrier for s in inventory if s.swappable}
    rows = _rows(inventory)
    parts = [_boxes(p) for p in rows]
    low = np.array([(c - h).min(0) for c, h in parts])
    high = np.array([(c + h).max(0) for c, h in parts])
    for i, obj in enumerate(rows):
        if obj.name not in selectable:
            continue
        for j in _overlap(low, high, low[i], high[i]):
            other = rows[j]
            if other.name == obj.name or (other.name in selectable and j < i):
                continue
            assert not _intersects(parts[i], parts[j]), (
                obj.name,
                obj.asset.name,
                other.name,
                other.asset.name,
            )

    candidates = [(p.name, b) for p, b in zip(rows, parts, strict=True) if p.name in selectable]
    for owner in (p for p in rows if p.asset.joints):
        for joint in owner.asset.joints:
            link = owner.name, joint.name
            cargo = [(name, b) for name, b in candidates if selectable[name] == link]
            obstacles = [(name, b) for name, b in candidates if selectable[name] != link]
            # Hinge samples include both stops. Drawer and rack slides are linear.
            steps = 41 if joint.pivot is not None else 2
            frames = np.array(
                [owner.root @ joint.transform(q) for q in np.linspace(0, joint.travel, steps)]
            )
            moving = [p for p in owner.asset.parts if p.visible and p.link == joint.name]
            if moving:
                c, h = np.array([p.center for p in moving]), np.array([p.half for p in moving])
                assert not _sweep(c, h, frames, _stack(obstacles)), link
            if cargo:
                fixed = [
                    (p.name, b)
                    for p, b in zip(rows, parts, strict=True)
                    if p.name != owner.name and selectable.get(p.name) != link
                ]
                c, h, _ = _stack(cargo)
                local = (c - owner.center) @ owner.root[:3, :3]
                assert not _sweep(local, h @ abs(owner.root[:3, :3]), frames, _stack(fixed)), link
