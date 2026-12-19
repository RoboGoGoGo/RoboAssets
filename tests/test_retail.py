"""A related SKU with a different package cannot fill a shape gap."""

import runpy
from pathlib import Path

import pytest

import roboassets as ra

audit = runpy.run_path(str(Path(__file__).resolve().parents[1] / "examples/audit_retail.py"))[
    "audit"
]


def test_product_and_packaging_search():
    labels = [
        "mustard squeeze bottle",
        "mustard jar",
        "mustard pouch",
        "can of tuna",
        "bottle of cleaning liquid",
        "spray cleaner bottle",
        "unlisted_product bottle",
    ]
    result = {label: (status, ids) for label, status, ids in audit(labels)}
    assert set(result[labels[0]][1]) == {"mustard_squeeze_bottle", "oval_mustard_squeeze_bottle"}
    assert result[labels[1]][1] == ["mustard_jar_90mm"]
    assert result[labels[2]][0] == "missing package"
    assert "tuna_tin" in result[labels[3]][1]
    assert "cleaner_bottle" in result[labels[4]][1]
    assert "surface_cleaner_bottle" in result[labels[5]][1]
    assert "cleaner_bottle" not in result[labels[5]][1]
    assert result[labels[6]] == ("missing product", [])
    with pytest.raises(ValueError, match="product name"):
        list(audit(["squeeze bottle"]))
    assert {e.name for e in ra.search("mustard bottle")} == {
        "mustard_squeeze_bottle",
        "oval_mustard_squeeze_bottle",
        "mustard_flip_cap_bottle",
    }
