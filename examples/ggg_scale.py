"""Measure binary recipes, clustered storage and lazy lookup on the local machine."""

import argparse
import random
import statistics
import time
from itertools import chain, islice
from pathlib import Path

import roboassets as ra
from roboassets import ggg


def rows(count):
    # Distinct parameter combinations, not a million independently authored objects.
    sources = [("reference", n) for n in ra.REFERENCES]
    sources.extend(("design", e.name) for e in ra.search())
    q, r = divmod(count, len(sources))
    for i, (kind, name) in enumerate(sorted(sources)):
        for j in range(q + int(i < r)):
            key = f"core/{kind}/{name}/{j:06d}"
            yield key, ggg.recipe(**{kind: name}, scale=1 + j / 1000, pin=False)


def rss():
    status = Path("/proc/self/status")
    if status.exists():
        return next(
            int(s.split()[1]) for s in status.read_text().splitlines() if s.startswith("VmRSS:")
        )
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--count", type=int, default=1_000_000)
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--flat", action="store_true", help="Also write a single lexical pack")
    parser.add_argument(
        "--fixed", action="store_true", help="Also write lexical groups of 10,000 records"
    )
    args = parser.parse_args()
    start = time.perf_counter()
    if args.build:
        ggg.build_catalog(args.path, rows(args.count))
        print(f"Built catalog in {time.perf_counter() - start:.2f} s", flush=True)
        if args.flat:
            start = time.perf_counter()
            ggg.pack(args.path.with_suffix(".ggg"), rows(args.count), presorted=True)
            print(f"Built flat pack in {time.perf_counter() - start:.2f} s", flush=True)
        if args.fixed:
            dest = args.path.with_suffix(".fixed")
            dest.mkdir()
            stream = rows(args.count)
            for i, first in enumerate(stream):
                ggg.pack(
                    dest / f"{i:06d}.ggg", chain((first,), islice(stream, 9999)), presorted=True
                )
        return
    files = list(args.path.glob("*.ggg"))
    print(f"{len(files) - 1} packs and one index, {sum(f.stat().st_size for f in files):,} bytes")
    before = rss()
    start = time.perf_counter()
    with ggg.Catalog(args.path) as c:
        print(
            f"{len(c):,} IDs, open {(time.perf_counter() - start) * 1e3:.2f} ms, Linux RSS delta {rss() - before} KiB"
        )
        start = time.perf_counter()
        hits = c.matches("cool air", interaction="turn")
        print(f"Semantic count {hits:,} in {(time.perf_counter() - start) * 1e3:.2f} ms")
        assert len(list(c.search("cool air", interaction="turn"))) == hits
        keys = [c.key_at(i) for i in random.Random(42).sample(range(len(c)), min(1000, len(c)))]
        print("First airflow matches", list(islice(c.search(effect="airflow"), 3)))
        measure(c, keys)
        related = list(c.search("heat food", fidelity="L2"))
        print("Heat food", c.clusters("heat food", fidelity="L2"))
    if related:
        with ggg.Catalog(args.path) as c:
            files = {c.pack_path(key) for key in related}
            print(f"{len(related)} heating records use {len(files)} clustered pack(s)")
        fixed = args.path.with_suffix(".fixed")
        if fixed.exists():
            selected = set(related)
            used = 0
            matches = 0
            for path in fixed.glob("*.ggg"):
                with ggg.Catalog(path) as c:
                    first, last = c.key_at(0), c.key_at(len(c) - 1)
                    keys_in_range = [k for k in selected if first <= k <= last]
                    used += bool(keys_in_range)
                    for key in keys_in_range:
                        c.record(key)
                        matches += 1
            assert matches == len(related)
            print(f"Fixed lexical grouping needs {used} packs for the same records")
    baseline = args.path.with_suffix(".ggg")
    if baseline.exists():
        print(f"Single lexical pack, {baseline.stat().st_size:,} bytes")
        with ggg.Catalog(baseline) as c:
            measure(c, keys)


def measure(c, keys):
    times = []
    for key in keys:
        start = time.perf_counter()
        c.record(key)
        times.append((time.perf_counter() - start) * 1e6)
    print(
        f"Random record reads, median {statistics.median(times):.1f} µs, p95 {sorted(times)[int(len(times) * 0.95)]:.1f} µs"
    )
    start = time.perf_counter()
    for key in keys:
        assert c[key].name
    print(f"Resolved {len(keys):,} assets in {time.perf_counter() - start:.2f} s")


if __name__ == "__main__":
    main()
