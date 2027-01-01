"""Export GLB and native whole produce models for Studio."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import numpy as np

import roboassets as ra
from roboassets.exchange import _glb
from roboassets.fresh import _FAMILY, _ITEMS, slot_choices
from roboassets.fruit_surface import surface

STUDIO = Path(__file__).resolve().parents[1] / "studio"


def _kept_records(folder, previous, samples):
    """Keep unrelated releases pinned, even across changes of the GLB writer."""
    records = {}
    for row in samples:
        record = previous[row.key]
        expected = {**row.metadata(), "aliases": list(row.aliases), "roughness": row.roughness}
        if any(record.get(k) != v for k, v in expected.items()):
            raise ValueError(f"Unrelated metadata changed for {row.key}. Rebuild that food first.")
        for ext in ("glb", "ggg"):
            path = folder / f"{row.key}.{ext}"
            if sha256(path.read_bytes()).hexdigest() != record["sha256"][ext]:
                raise ValueError(f"Unrelated download changed for {row.key}.{ext}")
        records[row.key] = record
    return records


def build(folder=STUDIO / "public/produce", index=STUDIO / "data/produce.json", *, food=None):
    selected = [row for row in _ITEMS if food is None or row.food == food]
    if not selected:
        raise ValueError(f"Unknown whole food {food!r}")
    records = {}
    slots = {}
    if food is not None:
        previous = json.loads(index.read_text())
        records = _kept_records(
            folder, previous["items"], (row for row in _ITEMS if row.food != food)
        )
        slots = previous["slots"]
        if (set(slots) ^ set(_FAMILY)) - {k for k, v in _FAMILY.items() if v == food}:
            raise ValueError("Ingredient list changed. Rebuild the full produce index.")
    folder.mkdir(parents=True, exist_ok=True)
    for row in selected:
        model = row.build()
        assert model.specimen not in records
        np.testing.assert_allclose(np.ptp(model.bounds, axis=0) * 1000, row.size_mm, atol=1e-7)
        for p in model.parts:
            if p.visible:
                points, _, _, _, _ = surface(row.key, p)
                if np.any(abs(points) > p.half + 1e-9):
                    raise ValueError(f"Surface exceeds bounds: {row.key}.{p.name}")
        files = {"glb": _glb(model), "ggg": ra.ggg.dumps(model, inline=True)}
        assert ra.ggg.loads(files["ggg"]) == model
        for ext, data in files.items():
            (folder / f"{row.key}.{ext}").write_bytes(data)
        records[row.key] = {
            **row.metadata(),
            "aliases": row.aliases,
            "roughness": row.roughness,
            "sha256": {ext: sha256(data).hexdigest() for ext, data in files.items()},
        }
    for name, family in _FAMILY.items():
        if food is None or food == family:
            slots[name] = [s.key for s in slot_choices(ra.load(name, fidelity="L1"))]
    ordered = {row.key: records[row.key] for row in _ITEMS}
    index.write_text(json.dumps({"items": ordered, "slots": slots}, indent=2) + "\n")
    return len(selected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--food", choices=sorted({item.food for item in _ITEMS}))
    print(f"Published {build(food=parser.parse_args().food)} specimens")
