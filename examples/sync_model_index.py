"""Refresh named object measurements and actions without rerendering the galleries."""

from pathlib import Path

import roboassets as ra
from roboassets.object_types import DETAILED_MODELS

INDEX = Path(__file__).resolve().parents[1] / "docs/catalog.md"


def updates(markdown):
    """Keep the existing table layout and allow rounding to a whole mm or gram."""
    columns = {}
    for line in markdown.splitlines():
        if line.startswith(("| Asset |", "| Default ID |")):
            columns = {text.strip(): i for i, text in enumerate(line.split("|"))}
        if not line.startswith("| `"):
            continue
        row = line.split("|")
        name = row[1].strip(" `")
        if name not in DETAILED_MODELS:
            continue
        info = ra.model_info(name)
        i = columns["X × Y × Z (mm)"]
        size = [float(x) for x in row[i].split(" × ")]
        gram = info["mass_g"]
        dims = info["size_mm"]
        if any(abs(x - y) > 0.5 for x, y in zip(size, dims, strict=True)):
            row[i] = " " + " × ".join(f"{v:g}" for v in dims) + " "
        if info["movable"] and abs(float(row[i + 1]) - gram) > 0.5:
            row[i + 1] = f" {gram:g} "
        if "Task tags" in columns:
            row[columns["Task tags"]] = " " + ", ".join(info["interactions"]) + " "
        new = "|".join(row)
        if new != line:
            yield name, line, new


def main():
    text = INDEX.read_text("utf-8")
    changes = {line: new for _, line, new in updates(text)}
    if changes:
        INDEX.write_text("\n".join(changes.get(row, row) for row in text.split("\n")), "utf-8")
    print(f"{len(changes)} catalog rows updated")


if __name__ == "__main__":
    main()
