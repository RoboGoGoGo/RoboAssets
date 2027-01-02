"""Summarize catalog coverage without loading any geometry."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import roboassets as ra
from roboassets.object_types import DETAILED_MODELS


def inventory():
    groups = defaultdict(list)
    for entry in ra.search():
        if not entry.object_type:
            raise ValueError(f"No object type for {entry.name}")
        groups[entry.object_type].append(entry)
    for key in sorted(groups):
        entries = groups[key]
        names = {e.name for e in entries}
        indexed = ra.models_for(key, catalog=True)
        if len(indexed) != len(entries) or names != set(indexed):
            raise ValueError(f"Ambiguous membership for {key}")
        active = [e for e in entries if ra.catalog_status(e.name) == "active"]
        yield {
            "object_type": key,
            "active_ids": len(active),
            "extended_ids": len(entries) - len(active),
            # Series widths share a line. Other forms of reuse still exist.
            "lines": len({ra.design_for(e.name).key for e in entries}),
            "families": len({e.family for e in entries}),
            "detailed_ids": len(names & DETAILED_MODELS),
            "example_id": (active or entries)[0].name,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="Write one row per type")
    args = parser.parse_args()
    rows = list(inventory())
    print(f"{len(rows):,} object types in the native library")
    for scope in ("active", "extended"):
        ids = [row[scope + "_ids"] for row in rows]
        print(f"{sum(ids):,} {scope} IDs across {sum(bool(n) for n in ids):,} types")
    print(f"{sum(row['lines'] > 1 for row in rows):,} types have multiple catalog lines")
    if args.csv:
        with args.csv.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
