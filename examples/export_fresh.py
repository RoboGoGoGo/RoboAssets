"""Export independently cacheable GLB and native kitchen specimens for Studio."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np

import roboassets as ra
from roboassets.exchange import _glb
from roboassets.fresh import _FAMILY, _ITEMS, slot_choices
from roboassets.fruit_surface import surface

STUDIO = Path(__file__).resolve().parents[1] / "studio"


def build(folder=STUDIO / "public/produce", index=STUDIO / "data/produce.json"):
    folder.mkdir(parents=True, exist_ok=True)
    records = {}
    for row in _ITEMS:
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
    slots = {k: [s.key for s in slot_choices(ra.load(k, fidelity="L1"))] for k in _FAMILY}
    index.write_text(json.dumps({"items": records, "slots": slots}, indent=2) + "\n")
    return len(records)


if __name__ == "__main__":
    print(f"Published {build()} specimens")
