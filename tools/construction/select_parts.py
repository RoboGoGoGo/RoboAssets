"""Screen interchangeable and mirrored parts by three scale-normalized projections."""

import json
import re
from collections import Counter

import numpy as np
from read_parts import CACHE


def overlap(masks):
    n = len(masks)
    score = np.zeros((n, n), np.float32)
    for view in range(3):
        x = masks[:, view].reshape(n, -1)
        best = np.zeros_like(score)
        area = x.sum(axis=1)
        for sx, sy in [(1, 1), (-1, 1), (1, -1), (-1, -1)]:
            inter = x @ masks[:, view, ::sx, ::sy].reshape(n, -1).T
            np.maximum(best, inter / (area[:, None] + area[None, :] - inter), out=best)
        score += best / 3
    np.fill_diagonal(score, 0)
    return score


def select(rows, score):
    exclude = re.compile(
        r"needs work|obsolete|unofficial|incomplete|uncertified|missing|horntail|harry|potter|voldemort|dinosaur body|dragon head|armour|exoforce|buzz lightyear|clone trooper|thanos|goblin|shuriken|skull|crossbow|flamethrower|chainsaw|harpoon|pirate|star wars|revolver|rifle|saw blade|grenade|machine pistol",
        re.I,
    )
    # Keep a single representative per title group. Among similar silhouettes
    # prefer common tools and structural parts to specialized variations.
    good = [i for i, r in enumerate(rows) if not exclude.search(r["title"])]
    good.sort(key=lambda i: (len(rows[i]["title"]), rows[i]["path"]))
    keep = []
    for i in good:
        if not keep or score[i, keep].max() < 0.999:
            keep.append(i)
    while len(keep) > 2200:
        sim = score[np.ix_(keep, keep)]
        maxima = sim.max(1)
        candidates = np.flatnonzero(maxima == maxima.max())
        remove = max(
            candidates, key=lambda k: (np.sum(sim[k] > 0.9), len(rows[keep[k]]["title"]), k)
        )
        keep.pop(remove)
    assert len(keep) == 2200
    for i in keep:
        j = keep[np.argmax(score[i, keep])]
        rows[i]["peer"] = rows[j]["path"]
        rows[i]["overlap"] = round(float(score[i, j]), 5)
    return sorted((rows[i] for i in keep), key=lambda r: (r["category"], r["title"]))


if __name__ == "__main__":
    scores = overlap(np.load(CACHE / "masks.npy").astype("f"))
    selected = select(json.loads((CACHE / "options.json").read_text()), scores)
    print(max(r["overlap"] for r in selected), Counter(r["category"] for r in selected))
    (CACHE / "selected.json").write_text(json.dumps(selected, indent=1))
