"""Screen interchangeable and mirrored parts by three scale-normalized projections."""

import json
import re
from collections import Counter
from pathlib import Path

import numpy as np
from read_parts import CACHE, Source, family, library, meta, projections


def overlap(masks, start=0):
    n = len(masks)
    score = np.zeros((n - start, n), np.float32)
    for view in range(3):
        x = masks[:, view].reshape(n, -1)
        best = np.zeros_like(score)
        area = x.sum(axis=1)
        for sx, sy in [(1, 1), (-1, 1), (1, -1), (-1, -1)]:
            inter = x[start:] @ masks[:, view, ::sx, ::sy].reshape(n, -1).T
            np.maximum(best, inter / (area[start:, None] + area[None, :] - inter), out=best)
        score += best / 3
    np.fill_diagonal(score[:, start:], 0)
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


def volume12(previous, masks_by_path):
    """Check the individually selected parts against one another and packs 1–11."""
    db = library()
    source = Source(db)
    used = {family(row["title"]) for row in previous}
    views = [masks_by_path[row["path"]] for row in previous]
    additions = []
    for code in Path(__file__).with_name("volume12.txt").read_text().split():
        path = f"parts/{code}.dat"
        text = db[path]
        title = " ".join(text.splitlines()[0].split()[1:])
        group = family(title)
        if group in used or not meta(text, "!LDRAW_ORG").startswith(
            ("Part UPDATE", "Part ORIGINAL")
        ):
            raise ValueError(f"Duplicate family or unapproved part: {path}")
        used.add(group)
        vertices, _ = source.read(path)
        views.append(projections(vertices))
        additions.append(
            {
                "path": path,
                "title": title,
                "category": meta(text, "!CATEGORY") or title.split()[0],
            }
        )
    if len(additions) != 200:
        raise ValueError("Expected 200 parts in volume 12")
    scores = overlap(np.asarray(views, dtype="f"), start=len(previous))
    all_rows = previous + additions
    for row, scores_for_part in zip(additions, scores, strict=True):
        peer = int(np.argmax(scores_for_part))
        row["peer"] = all_rows[peer]["path"]
        row["overlap"] = round(float(scores_for_part[peer]), 5)
        if row["overlap"] >= 0.96:
            raise ValueError(f"Review similar geometry: {row}")
    return additions


if __name__ == "__main__":
    masks = np.load(CACHE / "masks.npy").astype("f")
    options = json.loads((CACHE / "options.json").read_text())
    selected = select(options, overlap(masks))
    selected.extend(
        volume12(selected, {row["path"]: mask for row, mask in zip(options, masks, strict=True)})
    )
    print(max(r["overlap"] for r in selected), Counter(r["category"] for r in selected))
    (CACHE / "selected.json").write_text(json.dumps(selected, indent=1))
