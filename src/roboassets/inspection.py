"""Shape reuse and joint-clearance screens for independently driven fixtures."""

import numpy as np


def layout(boxes):
    """Return unit-bounds part locations and spans, independent of name, finish and scale.

    Inputs are (center, half extent) pairs of visible parts in the neutral pose.
    Sorting each column separately deliberately admits false positives such as
    swapped components. A match calls for review, not automatic removal.
    """
    boxes = np.asarray(boxes, dtype=float)
    if boxes.ndim != 3 or boxes.shape[1:] != (2, 3) or not len(boxes):
        raise ValueError("Provide at least one three-dimensional part")
    center, half = boxes[:, 0], boxes[:, 1]
    if not np.isfinite(boxes).all() or np.any(half <= 0):
        raise ValueError("Invalid box")
    origin = (center - half).min(axis=0)
    size = (center + half).max(axis=0) - origin
    return np.sort(np.column_stack(((center - origin) / size, 2 * half / size)), axis=0)


def visible_layout(asset):
    return layout([(p.center, p.half) for p in asset.parts if p.visible])


def clearance_findings(asset, samples=181):
    """Screen collision boxes across joint travel, returning suspect part pairs.

    Each moving link sweeps against the base and each other link. Compare
    against the entire swept box of a linear slide. Hinge pairs use sampled
    poses of both links. Axis-aligned envelopes are conservative at each pose.
    """
    if samples < 2:
        raise ValueError("Include both endpoints")

    def trajectory(name, joint=None):
        parts = [p for p in asset.parts if p.link == name and p.collision]
        if not parts:
            raise ValueError(f"No colliders on {name}")
        center = np.array([p.center for p in parts])
        half = np.array([p.half for p in parts])
        if joint is None:
            return parts, center[None], half[None]
        if joint.pivot is None:
            shift = np.asarray(joint.axis) * joint.travel / 2
            return parts, (center + shift)[None], (half + abs(shift))[None]
        poses = np.stack([joint.transform(q) for q in np.linspace(0, joint.travel, samples)])
        rotations = poses[:, :3, :3].transpose(0, 2, 1)
        return parts, center @ rotations + poses[:, None, :3, 3], half @ abs(rotations)

    targets = [trajectory("fixed")]
    issues = []
    for joint in asset.joints:
        parts, center, half = trajectory(joint.name, joint)
        for other, targets_c, targets_h in targets:
            # Broad phase across the entire stroke, then only compare candidate pairs.
            low, high = (center - half).min(axis=0), (center + half).max(axis=0)
            lo, hi = (targets_c - targets_h).min(axis=0), (targets_c + targets_h).max(axis=0)
            pairs = (high[:, None] > lo + 1e-10) & (low[:, None] < hi - 1e-10)
            for i, k in np.argwhere(pairs.all(axis=-1)):
                dist = abs(center[:, None, i] - targets_c[:, k])
                overlap = half[:, None, i] + targets_h[:, k] - dist
                if overlap.min(axis=-1).max() > 1e-10:
                    issues.append((parts[i].name, other[k].name))
        targets.append((parts, center, half))
    return issues
