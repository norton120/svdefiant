"""Contract checks for data/captain.json and its About-page wiring.

data/captain.json is pushed by the personal app; the Hugo partial at
layouts/partials/captain-progress.html renders it. Hugo isn't needed here.
"""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "captain.json"
PARTIAL = ROOT / "layouts" / "partials" / "captain-progress.html"
SHORTCODE = ROOT / "layouts" / "shortcodes" / "captain-progress.html"
ABOUT = ROOT / "content" / "about.md"


@pytest.fixture(scope="module")
def data() -> dict:
    return json.loads(DATA.read_text())


def test_data_has_required_top_level_fields(data):
    date.fromisoformat(data["generated"])
    assert isinstance(data["rule"], str) and data["rule"]
    assert isinstance(data["total_days"], int) and data["total_days"] >= 0
    assert isinstance(data["average_hours"], (int, float))
    assert set(data["waters"]) == {"shoreward", "seaward", "great_lakes"}
    assert isinstance(data["years"], list)
    assert isinstance(data["licences"], list)
    assert isinstance(data["series"], list)
    if "footnote" in data:
        assert isinstance(data["footnote"], str)


def test_waters_sum_to_total(data):
    assert sum(data["waters"].values()) == data["total_days"]


def test_years_sum_to_total(data):
    assert all(isinstance(y["year"], int) for y in data["years"])
    assert sum(y["days"] for y in data["years"]) == data["total_days"]


def test_series_is_cumulative_and_ends_at_totals(data):
    series = data["series"]
    assert len(series) == data["total_days"]
    dates = [date.fromisoformat(p["date"]) for p in series]
    assert dates == sorted(set(dates))
    assert dates[-1] <= date.fromisoformat(data["generated"])
    for prev, cur in zip(series, series[1:]):
        assert cur["all"] >= prev["all"]
        assert cur["seaward"] >= prev["seaward"]
    assert series[-1]["all"] == data["total_days"]
    assert series[-1]["seaward"] == data["waters"]["seaward"]


def test_licence_requirements_are_well_formed(data):
    assert data["licences"]
    for lic in data["licences"]:
        assert isinstance(lic["name"], str) and lic["name"]
        assert lic["status"] in ("earned", "not_yet")
        assert lic["requirements"]
        for req in lic["requirements"]:
            assert isinstance(req["label"], str) and req["label"]
            assert isinstance(req["count"], int) and req["count"] >= 0
            assert isinstance(req["required"], int) and req["required"] > 0
            if "note" in req:
                assert isinstance(req["note"], str)


def test_about_page_includes_shortcode():
    assert re.search(r"\{\{<\s*captain-progress\s*>\}\}", ABOUT.read_text())
    assert 'partial "captain-progress.html"' in SHORTCODE.read_text()


def test_partial_reads_data_and_guards_absence():
    body = PARTIAL.read_text()
    # All rendering sits inside the `with site.Data.captain` guard.
    m = re.search(r"\{\{-?\s*with site\.Data\.captain\s*-?\}\}", body)
    assert m
    before = body[: m.start()]
    assert "<" not in re.sub(r"\{\{-?\s*/\*.*?\*/\s*-?\}\}", "", before, flags=re.S).strip()
    assert body.rstrip().endswith("{{- end -}}")
