"""A related SKU with a different package cannot fill a shape gap."""

import runpy
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZipFile

import pytest

import roboassets as ra
from roboassets import captures, refrigerators, workbench
from roboassets.collection import craft, habitat, living, operate, originals
from roboassets.library import _PRODUCTS

audit = runpy.run_path(str(Path(__file__).resolve().parents[1] / "examples/audit_retail.py"))[
    "audit"
]


FRENCH_BOTTLES = {
    "mustard_squeeze_bottle",
    "pbr_french_s_classic_yellow_mustard_table_top_squeeze_bo",
    "pbr_french_s_classic_yellow_mustard_squeeze_bottle_30_0",
}
FRENCH_MUSTARD = FRENCH_BOTTLES | {
    "pbr_french_s_dijon_mustard_32_0_oz",
    "pbr_french_s_stone_ground_dijon_mustard_32_0_oz",
    "pbr_french_s_classic_yellow_mustard_105_0_oz",
}
KETCHUP = "pbr_french_s_tomato_ketchup_squeeze_bottle_20_0_oz"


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
    assert set(result[labels[0]][1]) == FRENCH_BOTTLES | {"oval_mustard_squeeze_bottle"}
    assert set(result[labels[1]][1]) == {
        "mustard_jar_90mm",
        "pbr_french_s_dijon_mustard_32_0_oz",
        "pbr_french_s_stone_ground_dijon_mustard_32_0_oz",
        "pbr_zatarain_s_creole_mustard_8_0_lb",
    }
    assert result[labels[2]][0] == "missing package"
    assert "tuna_tin" in result[labels[3]][1]
    assert "cleaner_bottle" in result[labels[4]][1]
    assert "surface_cleaner_bottle" in result[labels[5]][1]
    assert "cleaner_bottle" not in result[labels[5]][1]
    assert result[labels[6]] == ("missing product", [])
    with pytest.raises(ValueError, match="product name"):
        list(audit(["squeeze bottle"]))
    assert {e.name for e in ra.search("mustard bottle")} == FRENCH_BOTTLES | {
        "oval_mustard_squeeze_bottle",
        "mustard_flip_cap_bottle",
    }


def test_product_coverage():
    # Only named retail products should have manufacturer or SKU references.
    docs = Path(__file__).resolve().parents[1] / "docs"
    legacy = set()
    for pack in ("visuals", "sizes"):
        with ZipFile(docs / f"{pack}-0.21.0.zip") as archive:
            legacy.update(Path(f).stem for f in archive.namelist() if f.endswith(".glb"))
    assert len(legacy) == 10355
    names = {e.name for e in ra.search()}
    assert _PRODUCTS.keys() <= names
    # Keep the complete set explicit so a missing product link still fails.
    created = (
        operate.FIXTURES.keys()
        | craft.DESIGNS.keys()
        | craft.FIXTURES.keys()
        | habitat.DESIGNS.keys()
        | habitat.FIXTURES.keys()
        | living.DESIGNS.keys()
        | living.FIXTURES.keys()
        | originals.DESIGNS.keys()
        | originals.FIXTURES.keys()
        | refrigerators.DESIGNS.keys()
        | workbench.DESIGNS.keys()
    )
    props = {name for name in captures.MODELS if name.startswith("prop_")}
    assert names - legacy - _PRODUCTS.keys() == created | props
    for name in created:
        assert ra.quality(name).origin.kind == "created"
    for name in props:
        origin = ra.quality(name).origin
        assert origin.kind == "adapted" and origin.source == captures.MODELS[name]["source"]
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
    for query in ("French's", "frenchs"):
        assert {e.name for e in ra.search(query)} == FRENCH_MUSTARD | {KETCHUP}
    assert {e.name for e in ra.search("French’s mustard")} == FRENCH_MUSTARD
    assert {e.name for e in ra.search("French's squeeze bottle")} == FRENCH_BOTTLES | {KETCHUP}
    assert ra.designs("Cafe Bustelo")[0].default_id == "coffee_can"
    assert ra.product("mustard_jar_90mm").name == "Maille Dijon Original Mustard"
    assert ra.product("mustard_jar_62mm") is None
    with pytest.raises(KeyError):
        ra.product("invalid_preset")
    result = list(audit(["French's mustard squeeze bottle", "Heinz mustard jar"]))
    assert result[0][1] == "candidate"
    assert set(result[0][2]) == FRENCH_BOTTLES
    assert result[1][1] == "missing package"
