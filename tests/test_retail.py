"""A related SKU with a different package cannot fill a shape gap."""

import runpy
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZipFile

import pytest

import roboassets as ra
from roboassets.library import _PRODUCTS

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


def test_product_coverage():
    # Only the original release predates the real-product naming requirement.
    docs = Path(__file__).resolve().parents[1] / "docs"
    legacy = set()
    for pack in ("visuals", "sizes"):
        with ZipFile(docs / f"{pack}-0.21.0.zip") as archive:
            legacy.update(Path(f).stem for f in archive.namelist() if f.endswith(".glb"))
    assert len(legacy) == 10355
    names = {e.name for e in ra.search()}
    assert _PRODUCTS.keys() <= names
    missing = names - legacy - _PRODUCTS.keys()
    assert not missing, f"Add product names and source links for {sorted(missing)}"
    catalog = (docs / "catalog.md").read_text()
    for name, product in _PRODUCTS.items():
        source = urlsplit(product.source)
        assert source.scheme == "https" and source.hostname and source.path.strip("/"), name
        assert product.name == product.name.strip() and product.name
        assert product.name.casefold() != name.replace("_", " ")
        assert ra.load(name).product == ra.product(name) == product
        assert name in {e.name for e in ra.search(product.name)}
        if name == ra.design_for(name).default_id:
            assert ra.design_for(name).product == product
            assert name in {t.default_id for t in ra.designs(product.name)}
            assert f"[{product.name}]({product.source})" in catalog


def test_product_names_are_searchable_alongside_stable_ids():
    assert ra.product("mustard_squeeze_bottle").name == "French's Classic Yellow Mustard"
    for query in ("French's", "frenchs", "French’s mustard", "French's squeeze bottle"):
        assert [e.name for e in ra.search(query)] == ["mustard_squeeze_bottle"]
    assert ra.designs("Cafe Bustelo")[0].default_id == "coffee_can"
    assert ra.product("mustard_jar_90mm").name == "Maille Dijon Original Mustard"
    assert ra.product("mustard_jar_62mm") is None
    with pytest.raises(KeyError):
        ra.product("invalid_preset")
    result = list(audit(["French's mustard squeeze bottle", "Heinz mustard jar"]))
    assert result[0][1:] == ("candidate", ["mustard_squeeze_bottle"])
    assert result[1][1] == "missing package"
