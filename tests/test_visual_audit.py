import csv
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_baseline():
    with ZipFile(ROOT / "docs/reviews/cc843ff.zip") as archive:
        rows = list(csv.DictReader(archive.read("coverage.csv").decode().splitlines()))
        summary = json.loads(archive.read("summary.json"))
    assert len({r["id"] for r in rows}) == len(rows) == 15309
    assert len({r["default_id"] for r in rows}) == 10669
    counts = Counter(r["preview_sha256"] for r in rows)
    assert Counter(counts.values()) == {1: 15271, 2: 19}
    for r in rows:
        assert int(r["identical_previews"]) == counts[r["preview_sha256"]] - 1
        assert (r["comparison"] == "variant") == (r["id"] != r["default_id"])
        assert (r["comparison"] == "measured") == bool(r["mask_iou"])
    for group, totals in summary.items():
        subset = [r for r in rows if r["collection"] == group]
        assert totals["presets"] == len(subset)
        assert totals["measured"] == sum(r["comparison"] == "measured" for r in subset)
        assert totals["photos"] == sum(
            r["comparison"] not in ("variant", "no photo") for r in subset
        )


def test_compare(tmp_path, monkeypatch):
    image = pytest.importorskip("PIL.Image")
    monkeypatch.syspath_prepend(str(ROOT / "examples"))
    from audit_visuals import compare, feature

    def sample(color, width):
        im = image.new("RGBA", (80, 80))
        im.paste(color, (10, 10, 10 + width, 30))
        path = tmp_path / "photo.png"
        im.save(path)
        return feature(path)

    red = sample("red", 20)
    assert compare(red, red) == ("measured", 1, 1, 0)
    assert compare(red, sample("blue", 40)) == ("measured", 1, 2, 360.6)
    assert compare(red, sample("white", 20)) == ("uncertain foreground", "", "", "")


def test_ikea_repair_coverage():
    folder = ROOT / "docs/reviews"

    def read_report(filename):
        with ZipFile(folder / filename) as report:
            return {
                r["id"]: r
                for r in csv.DictReader(report.read("coverage.csv").decode().splitlines())
            }

    before = read_report("cc843ff.zip")
    after = read_report("after-ikea-149.zip")
    assert before.keys() == after.keys()
    assert all(r["foreground"] == "detected" for r in after.values())
    assert sum(int(r["identical_previews"]) for r in after.values()) == 30
    with (folder / "ikea-149.csv").open(encoding="utf8") as stream:
        for change in csv.DictReader(stream):
            name = change["id"]
            assert change["previous_sha256"] != change["sha256"]
            assert before[name]["preview_sha256"] != after[name]["preview_sha256"]
            assert after[name]["comparison"] == "measured"
            assert after[name]["sources"] == change["source"]
