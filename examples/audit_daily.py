"""Group everyday products by visible part layout after scaling each axis to unit length."""

import csv
import io
from collections import defaultdict
from pathlib import Path

import roboassets as ra
from roboassets.collection import daily

if __package__:
    from .audit_catalog import geometry
else:
    from audit_catalog import geometry


def report():
    groups = defaultdict(list)
    for name in daily.MODELS:
        _, _, layout, positions = geometry(ra.load(name))
        groups[layout, tuple(positions)].append(name)
    numbers = {n: i for i, n in enumerate(daily.MODELS, 1)}
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["group_first_number", "group_size", "number", "pack", "form", "id", "product"])
    for names in sorted(groups.values(), key=lambda ids: -len(ids)):
        for name in names:
            spec = daily.MODELS[name]
            writer.writerow(
                [
                    numbers[names[0]],
                    len(names),
                    numbers[name],
                    spec.pack,
                    spec.form,
                    name,
                    ra.product(name).name,
                ]
            )
    return stream.getvalue()


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "docs" / "daily-layouts.csv"
    path.write_bytes(report().encode())
