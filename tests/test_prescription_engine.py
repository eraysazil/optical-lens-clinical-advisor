"""
Unit Tests for Open-Source Deterministic Optometric Engine & Neutral Clinical Recommender.
"""

from __future__ import annotations

from engine.prescription_rules import EyeRx, UserPrescription
from engine.recommender import (
    MANDATORY_MEDICAL_DISCLAIMER,
    load_lenses_from_sqlite,
    recommend_top_lenses,
)


def test_pediatric_myopia_control_unbiased_evidence():
    rx = UserPrescription(
        right_eye=EyeRx(sph=-2.50, cyl=-0.50, ax=180, add=0.0),
        left_eye=EyeRx(sph=-2.25, cyl=-0.25, ax=175, add=0.0),
        age=10,
        frame_type="Tam",
        screen_hours=3.0,
        night_driving=False,
    )
    res = recommend_top_lenses(rx)
    recs = res["recommendations"]
    assert len(recs) == 4
    assert res["deterministic_filter"]["pediatric_myopia_priority"] is True
    for card in recs:
        assert card["category"] == "Myopia Control"
    assert recs[0]["has_verified_clinical_study"] is True


def test_high_astigmatism_eliminates_stock():
    rx = UserPrescription(
        right_eye=EyeRx(sph=-3.25, cyl=-2.75, ax=95, add=0.0),
        left_eye=EyeRx(sph=-3.00, cyl=-2.25, ax=85, add=0.0),
        age=29,
        frame_type="Tam",
        screen_hours=3.0,
        night_driving=False,
    )
    res = recommend_top_lenses(rx)
    df = res["deterministic_filter"]
    assert df["eliminate_stock_lenses"] is True
    assert df["required_min_index"] == "1.60"
    for card in res["recommendations"]:
        assert card["design_type"] == "FreeForm"
        assert float(card["recommended_index"]) >= 1.60


def test_office_presbyope_includes_progressive_and_office():
    rx = UserPrescription(
        right_eye=EyeRx(sph=+1.25, cyl=-0.50, ax=90, add=2.00),
        left_eye=EyeRx(sph=+1.50, cyl=-0.50, ax=90, add=2.00),
        age=52,
        frame_type="Tam",
        screen_hours=8.5,
        night_driving=False,
    )
    res = recommend_top_lenses(rx)
    assert res["deterministic_filter"]["include_office_companion"] is True
    categories = {c["category"] for c in res["recommendations"]}
    assert "Progressive" in categories
    assert "Office" in categories


def test_night_driver_prioritizes_driving_and_167():
    rx = UserPrescription(
        right_eye=EyeRx(sph=-4.50, cyl=-0.75, ax=180, add=0.0),
        left_eye=EyeRx(sph=-4.75, cyl=-0.50, ax=170, add=0.0),
        age=36,
        frame_type="Tam",
        screen_hours=2.0,
        night_driving=True,
    )
    res = recommend_top_lenses(rx)
    top = res["recommendations"][0]
    assert top["category"] == "Driving"
    assert float(top["recommended_index"]) >= 1.67


def test_rimless_frame_eliminates_brittle_150_and_156():
    rx = UserPrescription(
        right_eye=EyeRx(sph=-1.50, cyl=-0.25, ax=180, add=0.0),
        left_eye=EyeRx(sph=-1.25, cyl=0.00, ax=0, add=0.0),
        age=31,
        frame_type="Faset/Çerçevesiz",
        screen_hours=4.5,
        night_driving=False,
    )
    res = recommend_top_lenses(rx)
    df = res["deterministic_filter"]
    assert "1.50" not in df["allowed_indices"]
    assert "1.56" not in df["allowed_indices"]
    for card in res["recommendations"]:
        assert card["recommended_index"] in {"1.53", "1.59", "1.60"}
    assert res["medical_disclaimer"] == MANDATORY_MEDICAL_DISCLAIMER


def test_no_multifocal_ever_recommended_when_add_is_zero():
    for age in (19, 38, 62):
        for night in (False, True):
            for screen in (2.0, 9.0):
                rx = UserPrescription(
                    right_eye=EyeRx(sph=-2.25, cyl=-0.50, ax=90, add=0.0),
                    left_eye=EyeRx(sph=-2.00, cyl=-0.50, ax=90, add=0.0),
                    age=age,
                    frame_type="Tam",
                    screen_hours=screen,
                    night_driving=night,
                )
                res = recommend_top_lenses(rx)
                for card in res["recommendations"]:
                    assert card["category"] not in {"Progressive", "Office"}


def test_zero_commercial_prices_or_vendor_exclusions():
    lenses = load_lenses_from_sqlite()
    assert len(lenses) >= 400
    brands = {l["brand"] for l in lenses}
    assert {"ZEISS", "HOYA", "SEIKO", "Nikon", "Rodenstock", "Essilor"}.issubset(brands)
    assert any("myopsee" in l["series_name"].lower() for l in lenses)
    assert any("sync iii" in l["series_name"].lower() for l in lenses)
    for l in lenses:
        assert "budget_tier" not in l["prescription_rules"]
        assert "reference_prices_tl" not in l["prescription_rules"]
