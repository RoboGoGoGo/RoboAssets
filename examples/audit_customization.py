"""Exercise size, appearance, contact material and GGG export on active presets."""

import argparse
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from math import isclose

import numpy as np

import roboassets as ra


def check(name):
    design = ra.design_for(name)
    result = [name, design.default_id, len(design.widths_mm)]
    try:
        original = ra.load(name)
        scale = 1.25
        changed = ra.customize(original, scale=scale, color="#4a859a", finish="steel")
        assert np.allclose(changed.bounds, scale * original.bounds)
        assert any(
            p.visible and p.finish.rgb == (74, 133, 154) and p.finish.pattern == "brushed"
            for p in changed.parts
        )
        for p, q in zip(original.parts, changed.parts, strict=True):
            assert p.link == q.link and p.collision == q.collision
            assert np.allclose(np.array(p.center + p.size) * scale, q.center + q.size)
            assert isclose(p.mass * scale**3, q.mass)
        for j, k in zip(original.joints, changed.joints, strict=True):
            assert np.allclose(np.array(j.handle) * scale, k.handle)
            assert isclose(k.travel, j.travel * (1 if j.pivot else scale))
            if j.pivot:
                assert np.allclose(np.array(j.pivot) * scale, k.pivot)
        part = next(p for p in changed.parts if p.collision)
        material = ra.Material("test_surface", ra.Reading(0.37))
        changed = ra.apply_material(changed, material, part=part.name)
        actual = next(p for p in changed.parts if p.name == part.name)
        assert actual.material == material and actual.friction == 0.37
        assert ra.ggg.loads(ra.ggg.dumps(changed, inline=True)) == changed
        assert ra.load(name) == original
        return result + ["pass", ""]
    except Exception as e:
        return result + ["fail", f"{type(e).__name__} {e}"]


def check_export(row):
    model = ra.ggg.loads(row)
    assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
    contact = next(p for p in model.parts if p.collision)
    assert contact.friction == contact.material.friction.value == 0.37
    assert all(
        p.finish.rgb == (74, 133, 154) and p.finish.metal == 0.93 for p in model.parts if p.visible
    )
    return model.name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--studio", type=argparse.FileType("rb"), help="Also check Studio JSONL")
    args = parser.parse_args()
    names = [e.name for e in ra.search(scope="active")]
    if not names or not __debug__:
        raise RuntimeError("Run with an active catalog and Python assertions enabled")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        ["id", "design", "width_presets", "native_customization", "error", "studio_ggg"]
    )
    failures = 0
    with ProcessPoolExecutor(5) as pool:
        if args.studio:
            checked = list(pool.map(check_export, args.studio, chunksize=12))
            assert sorted(checked) == sorted(names)
        for row in pool.map(check, names, chunksize=12):
            writer.writerow(row + ["pass" if args.studio else ""])
            failures += row[-2] == "fail"
    return int(failures > 0)


if __name__ == "__main__":
    sys.exit(main())
