"""Index stock sizes, movable mass and named grip spans for mesh-free search."""

import argparse
import json
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import roboassets as ra

OUTPUT = Path(__file__).resolve().parents[1] / "src/roboassets/data/model_fit.json"


def measurements(key):
    """Use the same reference frame and precision as the published model metadata."""
    info = ra.model_info(key)
    # Fixed assemblies can declare masses only on the moving links. These
    # partial sums are not estimates of the mass a gripper would have to lift.
    mass = info["mass_g"] if info["movable"] else None
    values = [*info["size_mm"], mass, info.get("grip_width_mm")]
    if not all(math.isfinite(v) and v > 0 for v in values if v is not None):
        raise ValueError(f"Invalid measurements for {key}: {values}")
    return [int(v) if v is not None and int(v) == v else v for v in values]


def build(keys, jobs):
    if jobs == 1:
        return {k: measurements(k) for k in keys}
    with ProcessPoolExecutor(jobs) as pool:
        return dict(zip(keys, pool.map(measurements, keys, chunksize=32), strict=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare with the published index")
    parser.add_argument("--only", nargs="+", help="Refresh just these stock IDs")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    names = {entry.name for entry in ra.search()}
    if args.only and (unknown := set(args.only) - names):
        parser.error(f"Unknown stock models {sorted(unknown)}")
    if args.jobs < 1:
        parser.error("Choose at least one worker")
    previous = json.loads(OUTPUT.read_text()) if OUTPUT.exists() else {}
    keys = sorted(set(args.only) if args.only else names)
    updated = build(keys, args.jobs)
    index = previous | updated if args.only else updated
    if index.keys() != names:
        parser.error("Model IDs changed. Rebuild the complete index.")
    if args.check:
        stale = sorted(k for k in index.keys() | previous.keys() if index.get(k) != previous.get(k))
        if stale:
            parser.error(
                f"Run index_model_fit.py. {len(stale)} stale records including {stale[:5]}"
            )
    else:
        lines = [
            f'  "{name}": {json.dumps(index[name], separators=(",", ":"))}'
            for name in sorted(index)
        ]
        OUTPUT.write_text("{\n" + ",\n".join(lines) + "\n}\n")
    print(f"{len(keys):,} stock models measured. {len(index):,} indexed.")


if __name__ == "__main__":
    main()
